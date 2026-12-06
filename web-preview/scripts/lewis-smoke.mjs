import { chromium } from 'playwright-core'
import { preview } from 'vite'
import { mkdir,writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { spawnSync } from 'node:child_process'
import assert from 'node:assert/strict'
const dst=resolve('../validation/latest/m2-scan')
await mkdir(dst,{recursive:true})
const server=await preview({build:{outDir:'../validation/latest/lewis-web'},preview:{host:'127.0.0.1',port:0}})
let browser
try {
 browser=await chromium.launch(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{channel:'chrome'})
 const p=await browser.newPage({viewport:{width:1024,height:840},reducedMotion:'reduce'})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto('http://127.0.0.1:'+server.httpServer.address().port+'/lab.html?asset=lewis&qa')
 await p.locator('[data-ready=true]').waitFor()
 const display=await p.evaluate(()=>{
   const {clock,intact}=window.labTest
   const root=intact.parent
   const scan=root.getObjectByName('QueenSeatedScan')
   const pieces=[]
   root.traverse(o=>{if(o.userData.articulatedQueen) pieces.push(o)})
   return [0,1,32,70,119,120].map(frame=>{
     clock.seek(frame/30)
     return {frame,seated:scan.visible,parts:pieces.length,visible:pieces.filter(o=>o.visible).length}
   })
 })
 for(const sample of display){
   assert.ok(sample.parts>0)
   assert.equal(sample.seated,sample.frame===0 || sample.frame===120)
   assert.equal(sample.visible,sample.seated?0:sample.parts)
 }
 const frames=[0,20,32,51,70,77,102,120],images=[]
 for (const view of ['film','side','front','back']){
  await p.selectOption('#view',view)
  const video=[]
  const record=['film','side'].includes(view)
  for(const frame of (record ? Array.from({length:121},(_,i)=>i) : frames)){
   const png=await p.evaluate(f=>{window.labTest.clock.seek(f/30);return window.labTest.capture()},frame)
   const bytes=Buffer.from(png,'base64')
   if(frames.includes(frame)) images.push(bytes)
   if(record) video.push(bytes)
  }
  if(record){
   const rate=view==='side' ? '15' : '30'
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
 assert.deepEqual(errors,[])
 await writeFile(resolve(dst,'browser.json'),JSON.stringify({browser:browser.version(),...info,frames,display},null,2))
 console.log(info)
} finally { await browser?.close();await server.close() }
