import assert from 'node:assert/strict'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { spawnSync } from 'node:child_process'
import { resolve } from 'node:path'
import { chromium } from 'playwright-core'
import { preview } from 'vite'

const out = resolve(process.argv[2] || '../validation/latest/m1')
await mkdir(out,{recursive:true})
const reference = JSON.parse(await readFile('../validation/m1/blender-samples.json'))
const manifest = JSON.parse(await readFile('../assets/lab/m1/manifest.json'))
const pageErrors = []
const server = await preview({preview:{host:'127.0.0.1',port:0}})
let browser
const distance = (a,b) => Math.hypot(...a.map((v,i)=>v-b[i]))
function encode(args,input) {
  const result = spawnSync('ffmpeg',['-loglevel','error','-y',...args],{input})
  assert.equal(result.status,0,result.stderr?.toString() || result.error?.message)
}
try {
  browser = await chromium.launch(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'})
  const page = await browser.newPage({viewport:{width:960,height:780}})
  page.on('pageerror',err=>pageErrors.push(err.message))
  const url = 'http://127.0.0.1:'+server.httpServer.address().port+'/lab.html?qa'
  await page.goto(url)
  await page.locator('[data-ready=true]').waitFor()
  const samples = await page.evaluate(names=>{
    const {clock,location,clip,impactGap} = window.labTest
    const rows = []
    for (let f=0; f<=120; f++) {
      clock.seek(f/30)
      rows.push(Object.fromEntries(names.map(n=>[n,location(n)])))
    }
    const floorErrors = window.labTest.fragments.children.map(part=>{
      const vertices = part.geometry.attributes.position
      let bottom = Infinity
      for (let i=0; i<vertices.count; i++) {
        bottom = Math.min(bottom,part.localToWorld(part.position.clone().fromBufferAttribute(vertices,i)).y)
      }
      return Math.abs(bottom)
    })
    clock.seek(70/30)
    const rimErrors = ['Grip_L','Grip_R'].map(name=>window.labTest.rimDistance(name))
    return {rows,gap:impactGap(),rimErrors,maxFragmentFloorError:Math.max(...floorErrors),tracks:clip.tracks.map(t=>t.name)}
  },Object.keys(reference[0]))
  assert.ok(samples.tracks.some(n=>n.startsWith('ThroneRoot.')))
  assert.ok(samples.tracks.some(n=>n.startsWith('Fore_L.')))
  const metrics = {}
  function peak(name,values,limit) {
    const worst = values.reduce((a,b)=>a.value>=b.value?a:b)
    metrics[name] = worst
    console.log(name,worst)
    assert.ok(worst.value<=limit,name+' exceeds '+limit)
  }
  const {rows} = samples
  const s = manifest.squareMeters
  const measured = (fn,first,last) => rows.slice(first,last+1).map((row,i)=>({frame:first+i,value:fn(row,first+i)/s}))
  // Front of the queen's face versus the e5 target, projected onto the board.
  function facing(frame) {
    const {FaceFront,FaceCenter} = rows[frame]
    const dx = FaceFront[0]-FaceCenter[0], dz = FaceFront[2]-FaceCenter[2]
    const tx = .5*s-FaceCenter[0], tz = -.5*s-FaceCenter[2]
    return (dx*tx + dz*tz)/(Math.hypot(dx,dz)*Math.hypot(tx,tz))
  }
  function sweptDegrees(from,to) {
    const angles = rows.slice(from,to+1).map(({ImpactSocket,ThroneRoot})=>
      Math.atan2(ImpactSocket[2]-ThroneRoot[2],ImpactSocket[0]-ThroneRoot[0]))
    return angles.slice(1).reduce((sum,angle,i)=>{
      const delta = angle-angles[i]
      return sum+Math.atan2(Math.sin(delta),Math.cos(delta))*180/Math.PI
    },0)
  }
  const motion = {facingAtStart:facing(0),facingAtImpact:facing(70),
    sweepDegrees:sweptDegrees(61,70),followThroughDegrees:sweptDegrees(70,77)}
  assert.ok(motion.facingAtStart>.95 && motion.facingAtImpact>.8)
  assert.ok(distance(rows[20].QueenRoot,[.5*s,0,-.5*s]) < distance(rows[0].QueenRoot,[.5*s,0,-.5*s]))
  assert.ok(motion.sweepDegrees > 90 && motion.followThroughDegrees > 25)
  peak('topRim',[{frame:70,value:Math.max(...samples.rimErrors)/s}],.001)
  peak('BlenderBrowser',measured((row,f)=>Math.max(...Object.keys(row).map(n=>distance(row[n],reference[f][n]))),0,120),.001)
  for (const side of ['L','R']) {
    peak('grip'+side,measured(row=>distance(row['Fore_'+side],row['Grip_'+side]),32,102),.03)
    const foot = 'Sole_'+side
    const steps = manifest.steps[side]
    const intervals = steps.map(([first],i)=>[i ? steps[i-1][1] : 0,first])
    intervals.push([steps.at(-1)[1],manifest.frames])
    peak('foot'+side,intervals.flatMap(([a,b])=>measured(row=>distance(row[foot],rows[a][foot]),a,b)),.02)
  }
  peak('supportFoot',measured(row=>Math.abs(Math.min(row.Sole_L[1],row.Sole_R[1])-.035*s),0,120),.001)
  peak('impactSurface',[{frame:70,value:samples.gap/s}],.05)
  peak('settledFragments',[{frame:120,value:samples.maxFragmentFloorError/s}],.001)
  peak('restCenter',[{frame:120,value:distance(rows[120].QueenRoot,[.5*s,0,-.5*s])/s}],.01)
  peak('poseClosure',Object.keys(rows[0]).map(name=>{
    const local = f=>rows[f][name].map((p,i)=>p-rows[f].QueenRoot[i])
    return {frame:120,name,value:distance(local(0),local(120))/s}
  }),.01)
  const sequence = []
  for (const speed of ['0.5','1','2']) {
    await page.click('#reset')
    await page.selectOption('#speed',speed)
    await page.click('#play')
    await page.waitForFunction(()=>!window.labTest.clock.playing)
    const event = await page.evaluate(()=>window.labTest.events.at(-1))
    assert.equal(event.id,sequence.length+1)
    assert.equal(event.time,70/30)
    assert.ok(distance(event.socket,rows[70].ImpactSocket)<.00001)
    const delayMs = (event.next-event.time)*1000/Number(speed)
    assert.ok(delayMs <= event.renderIntervalMs + .001)
    sequence.push({...event,speed,delayMs})
  }
  const cases = await page.evaluate(()=>{
    const {clock,events,intact,fragments} = window.labTest
    const count = ()=>events.length
    const visible = ()=>[intact.visible,fragments.visible]
    clock.reset(); clock.play(); clock.advance(1,false); clock.reset()
    const before = count()
    clock.play(); clock.advance(3,false)
    const drop = events.at(-1)
    clock.seek(1); clock.advance(2,false)
    const scrub = count()
    clock.reset()
    const reset = visible()
    clock.play(); clock.advance(7,true)
    const loops = count()-scrub
    clock.reset()
    return {before,scrub,drop,reset,loops}
  })
  assert.equal(cases.before,3)
  assert.equal(cases.scrub,4)
  assert.equal(cases.loops,1)
  assert.deepEqual(cases.reset,[true,false])
  assert.ok(distance(cases.drop.socket,rows[70].ImpactSocket)<.00001)
  const cycles = await page.evaluate(() => {
    const {clock, events, intact, fragments, location} = window.labTest
    const click = id => document.getElementById(id).click()
    const snapshots = []
    click('loop')
    for (let i = 0; i < 20; i++) {
      const count = events.length
      click('play')
      const id = clock.id
      clock.advance(i % 2 ? 3 : 1, true)
      click('stop')
      const paused = clock.time
      clock.advance(1, true)
      const stable = clock.time === paused
      click('play')
      const resumed = clock.id === id && clock.playing
      click('skip')
      click('skip')
      clock.advance(1, true)
      snapshots.push({stable, resumed, id, impacts:events.length-count,
        frame:document.querySelector('#frame').value, ended:!clock.playing,
        clean:!intact.visible && !fragments.visible, root:location('QueenRoot')})
    }
    click('reset')
    click('loop')
    return {snapshots, reset:intact.visible && !fragments.visible && clock.time === 0}
  })
  assert.ok(cycles.reset)
  assert.equal(new Set(cycles.snapshots.map(s => s.id)).size, 20)
  for (const [i, s] of cycles.snapshots.entries()) {
    assert.ok(s.stable && s.resumed && s.ended && s.clean)
    assert.equal(s.frame, '120')
    assert.equal(s.impacts, i % 2)
    assert.ok(distance(s.root, rows[120].QueenRoot) < .00001)
  }
  await page.click('#play')
  await page.click('#stop')
  const t = await page.evaluate(()=>window.labTest.clock.time)
  await page.waitForTimeout(100)
  assert.equal(await page.evaluate(()=>window.labTest.clock.time),t)
  await page.locator('#seek').fill('70')
  assert.deepEqual(await page.evaluate(()=>[window.labTest.intact.visible,window.labTest.fragments.visible]),[false,true])
  await page.click('#reset')
  await page.selectOption('#view','top')
  await page.screenshot({path:resolve(out,'top.png')})
  await page.click('#camera')
  assert.equal(await page.inputValue('#view'),'default')
  const cameraPosition = () => page.evaluate(()=>window.labTest.camera.position.toArray())
  const original = await cameraPosition()
  const box = await page.locator('canvas').boundingBox()
  await page.mouse.move(box.x+100,box.y+100)
  await page.mouse.down()
  await page.mouse.move(box.x+180,box.y+120,{steps:5})
  await page.mouse.up()
  assert.ok(distance(original,await cameraPosition())>.001)
  const rotated = await cameraPosition()
  await page.mouse.wheel(0,-150)
  await page.waitForFunction(p=>window.labTest.camera.position.toArray().some((v,i)=>Math.abs(v-p[i])>.001),rotated)
  await page.click('#camera')
  assert.ok(distance(original,await cameraPosition())<1e-6)
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.selectOption('#view','battle')
  const battleEnd = await cameraPosition()
  assert.ok(distance(original,battleEnd)>.02)
  await page.click('#camera')
  await page.emulateMedia({reducedMotion:'no-preference'})
  const positions = await page.evaluate(async () => {
    const select = document.querySelector('#view')
    const position = () => window.labTest.camera.position.toArray()
    select.value = 'battle'
    select.dispatchEvent(new Event('change'))
    const points = [position()]
    const start = performance.now()
    do {
      await new Promise(requestAnimationFrame)
      points.push(position())
    } while (performance.now()-start < 650)
    return points
  })
  assert.ok(distance(positions[0],original)<1e-6)
  assert.ok(positions.some(p=>distance(p,original)>.001 && distance(p,battleEnd)>.001))
  assert.ok(distance(positions.at(-1),battleEnd)<1e-6)
  const puff = await page.evaluate(() => {
    const {clock,dust,location} = window.labTest
    const state = () => dust.children.map(p=>p.position.toArray())
    clock.seek(69/30)
    const before = dust.visible
    clock.play()
    clock.advance(clock.impact-clock.time,false)
    const atHit = dust.visible
    const source = dust.position.distanceTo(dust.position.clone().fromArray(location('ImpactSocket')))
    clock.advance(.1,false)
    const during = state()
    document.querySelector('#stop').click()
    clock.advance(1,false)
    const paused = state()
    clock.skip()
    const skipped = dust.visible
    clock.seek(73/30)
    const scrubbed = state()
    clock.seek(86/30)
    const expired = dust.visible
    clock.reset()
    return {before,atHit,source,during,paused,skipped,scrubbed,expired,reset:dust.visible}
  })
  assert.ok(!puff.before && puff.atHit && !puff.skipped && !puff.expired && !puff.reset)
  assert.ok(puff.source < 1e-6)
  assert.deepEqual(puff.paused,puff.during)
  assert.ok(puff.during.some(p=>Math.hypot(...p)>.001))
  puff.scrubbed.forEach((p,i)=>assert.ok(distance(p,puff.during[i])<1e-6))
  await page.locator('#seek').fill('73')
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.waitForFunction(()=>window.labTest.dust.visible && !window.labTest.dust.parent.visible)
  await page.emulateMedia({reducedMotion:'no-preference'})
  await page.waitForFunction(()=>window.labTest.dust.parent.visible)
  const dustImages = []
  for (const frame of [69,70,73,77,81,86]) {
    const png = await page.evaluate(f=>{
      window.labTest.clock.seek(f/30)
      return window.labTest.capture()
    },frame)
    dustImages.push(Buffer.from(png,'base64'))
  }
  encode(['-f','image2pipe','-i','pipe:0','-vf',
    'crop=iw*.40:ih*.64:iw*.14:ih*.16,tile=3x2','-frames:v','1',resolve(out,'dust.png')],
    Buffer.concat(dustImages))
  const battleFrames = [32,61,70,77,90,120]
  const battleImages = []
  for (const frame of battleFrames) {
    const png = await page.evaluate(f=>{
      window.labTest.clock.seek(f/30)
      return window.labTest.capture()
    },frame)
    battleImages.push(Buffer.from(png,'base64'))
  }
  encode(['-f','image2pipe','-i','pipe:0','-vf','scale=440:-1,tile=3x2','-frames:v','1',
    resolve(out,'battle.jpg')],Buffer.concat(battleImages))
  await page.selectOption('#view','top')
  await page.click('#camera')
  await page.waitForTimeout(500)
  assert.ok(distance(original,await cameraPosition())<1e-6)
  const sheetFrames = [0,20,32,51,61,67,70,77,102,120]
  const sheet = []
  for (const view of ['default','side','front','back','near','top']) {
    await page.selectOption('#view',view)
    const video = []
    for (const f of (['default','side'].includes(view) ? Array.from({length:121},(_,i)=>i) : sheetFrames)) {
      const bytes = Buffer.from(await page.evaluate(frame=>{
        window.labTest.clock.seek(frame/30)
        return window.labTest.capture()
      },f),'base64')
      if (sheetFrames.includes(f)) sheet.push(bytes)
      video.push(bytes)
    }
    if (video.length===121) encode(['-f','image2pipe','-framerate','30','-i','pipe:0','-vf',
      'pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',resolve(out,view+'.mp4')],Buffer.concat(video))
  }
  encode(['-f','image2pipe','-i','pipe:0','-vf','scale=225:-1,tile=10x6','-frames:v','1',resolve(out,'contacts.jpg')],Buffer.concat(sheet))
  const overhead = []
  for (const frame of [61,65,68,70,73,77]) {
    const png = await page.evaluate(f=>{
      const {clock,camera,capture} = window.labTest
      clock.seek(f/30)
      camera.position.set(-.025,.44,-.049)
      camera.lookAt(-.025,0,-.05)
      return capture()
    },frame)
    overhead.push(Buffer.from(png,'base64'))
  }
  encode(['-f','image2pipe','-i','pipe:0','-vf','crop=ih:ih,scale=270:270,tile=3x2','-frames:v','1',
    resolve(out,'sweep.jpg')],Buffer.concat(overhead))
  await page.route('**/assets/m1/proxy.glb',r=>r.fulfill({status:404,body:''}))
  await page.reload()
  await page.getByRole('status').filter({hasText:/Lỗi tài nguyên.*404/}).waitFor()
  await page.screenshot({path:resolve(out,'missing.png')})
  assert.deepEqual(pageErrors,[])
  await writeFile(resolve(out,'results.json'),JSON.stringify({browser:browser.version(),motion,metrics,sequence,cases,cycles,tracks:samples.tracks},null,2)+'\n')
  console.log('PASS T-01, T-02 numeric checks, T-03 and lab controls')
} finally {
  await browser?.close()
  await server.close()
}
