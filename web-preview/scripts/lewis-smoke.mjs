import { chromium } from 'playwright-core'
import { preview } from 'vite'
import { mkdir,writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { spawnSync } from 'node:child_process'
import assert from 'node:assert/strict'
const dst=resolve(process.argv[2] || '../validation/latest/m2-sculpt-lab')
await mkdir(dst,{recursive:true})
const server=await preview({build:{outDir:'../validation/latest/lewis-web'},preview:{host:'127.0.0.1',port:0}})
let browser
try {
 browser=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{channel:'chrome'})
 const p=await browser.newPage({viewport:{width:1024,height:840}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto('http://127.0.0.1:'+server.httpServer.address().port+'/lab.html?asset=lewis&qa')
 await p.locator('[data-ready=true]').waitFor()
 const manifest=await p.evaluate(()=>fetch('./assets/lewis/manifest.json').then(response=>response.json()))
 const {sourceFps:fps,frames:end,events:markers}=manifest
 const report=await p.evaluate(({fps,end,markers,records})=>{
   const {clock,intact,fragments}=window.labTest
   const root=intact.parent.parent
   const queen=root.getObjectByName('QueenUnified')
   const throne=root.getObjectByName('ThroneUnified')
   if (!queen?.isSkinnedMesh || !throne?.isMesh || root.getObjectByName('QueenSeatedScan')) {
     throw Error('Expected one persistent skinned queen and one rigid throne')
   }
   let maxGripError=0
   const fingerLength = Math.hypot(.173-.156,.222-.152,.363-.353)*.0984
   for(let frame=markers.GripOn; frame<=end; frame++){
     clock.seek(frame/fps)
     for(const side of ['L','R']){
       const bone=queen.skeleton.bones.find(b=>b.name==='Hand_'+side)
       const tip=bone.localToWorld(bone.position.clone().set(0,fingerLength,0))
       const grip=root.getObjectByName('Grip_'+side)
       maxGripError=Math.max(maxGripError,tip.distanceTo(grip.getWorldPosition(grip.position.clone())))
     }
   }
   const read=frame=>{
     clock.seek(frame/fps)
     const shards=fragments.children.map(obj=>[...obj.position,...obj.quaternion])
     return {frame,seated:queen.morphTargetInfluences[queen.morphTargetDictionary.SeatedDrape],
             intact:intact.visible,broken:fragments.visible,shards}
   }
   const start=read(0), ready=read(markers.ApproachComplete), hit=read(markers.Impact)
   const after=read(markers.Impact+4), endPose=read(end)
   const reconstruct=Math.max(...fragments.children.map((_,i)=>
     Math.hypot(...hit.shards[i].slice(0,3).map((v,j)=>v-records[i].translation[j]))))
   let completed=0
   for(const speed of [.5,1,2]){
     for(let trial=0;trial<7;trial++){
       const {events}=window.labTest
       const before=events.length
       clock.reset()
       clock.play()
       while(clock.playing)clock.advance(.131*speed,false)
       if(events.length-before!==1 || intact.visible || !fragments.visible) throw Error('Invalid re-run')
       clock.skip()
       if(fragments.visible) throw Error('Skip left fragments visible')
       clock.reset()
       if(!intact.visible || fragments.visible) throw Error('Reset left incorrect visibility')
       completed++
     }
   }
   window.labTest.events.length=0
   read(5)
   const replay=read(markers.Impact+4)
   return {maxGripError,reconstruct,completed,start,ready,hit,after,endPose,replay}
 },{fps,end,markers,records:manifest.fragments})
 assert.ok(report.reconstruct < .00001)
 assert.equal(report.completed,21)
 assert.ok(report.maxGripError < .0006, 'Hand lost throne: '+report.maxGripError)
 assert.ok(report.start.intact && report.ready.intact && !report.start.broken)
 assert.ok(report.start.seated>.99 && report.ready.seated>.99 && report.endPose.seated<.01)
 assert.ok(!report.hit.intact && report.hit.broken && report.after.broken)
 assert.notDeepEqual(report.hit.shards,report.after.shards)
 assert.deepEqual(report.replay.shards,report.after.shards)
 report.after.shards.flat().forEach(x=>assert.ok(Number.isFinite(x)))
 const frames=[0,24,36,45,63,68,72,96],images=[]
 for (const view of ['film','side','front','back']){
  await p.selectOption('#view',view)
  const video=[]
  const record=['film','side'].includes(view)
  for(const frame of (record ? Array.from({length:end+1},(_,i)=>i) : frames)){
   const png=await p.evaluate(t=>{window.labTest.clock.seek(t);return window.labTest.capture()},frame/fps)
   const bytes=Buffer.from(png,'base64')
   if(frames.includes(frame)) images.push(bytes)
   if(record) video.push(bytes)
  }
  if(record){
   const rate=String(view==='side' ? fps/2 : fps)
   const run=spawnSync('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',rate,
    '-i','pipe:0','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',
    resolve(dst,view+'.mp4')],{input:Buffer.concat(video)})
   assert.equal(run.status,0,run.stderr?.toString())
  }
 }
 const sheet=spawnSync('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-i','pipe:0','-vf','scale=300:-1,tile=8x4','-frames:v','1',resolve(dst,'poses.jpg')],{input:Buffer.concat(images)})
 assert.equal(sheet.status,0,sheet.stderr?.toString())
 await p.click('#reset')
 await p.click('#play')
 await p.waitForFunction(()=>!window.labTest.clock.playing)
 const info=await p.evaluate(()=>({clip:window.labTest.clip.name,events:window.labTest.events.length,shards:window.labTest.fragments.children.length}))
 assert.equal(info.events,1)
 assert.ok(info.shards>=15 && info.shards<=25)
 assert.deepEqual(errors,[])
 await writeFile(resolve(dst,'browser.json'),JSON.stringify({browser:browser.version(),...info,frames,report},null,2))
 console.log(info)
} finally { await browser?.close();await server.close() }
