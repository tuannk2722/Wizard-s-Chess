import assert from 'node:assert/strict'
import { readFile, writeFile } from 'node:fs/promises'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createServer } from 'vite'
import { chromium } from 'playwright-core'
import validator from 'gltf-validator'

const out = resolve(process.argv[2])
const data = await readFile(resolve(out, 'lewis-seated.glb'))
const stats = JSON.parse(await readFile(resolve(out, 'seated-mesh.json')))
assert.equal(createHash('sha256').update(data).digest('hex'), stats.glbSha256)
const result = await validator.validateBytes(data, { uri: 'lewis-seated.glb', maxIssues: 20 })
await writeFile(resolve(out, 'glb-validation.json'), JSON.stringify(result.issues, null, 2))
assert.equal(result.issues.numErrors, 0, JSON.stringify(result.issues.messages))

const server = await createServer({
  root: resolve(dirname(fileURLToPath(import.meta.url)), '..'),
  server: { host: '127.0.0.1', port: 0 },
  plugins: [{
    name: 'seated-review-asset',
    configureServer(app) {
      app.middlewares.use('/review.glb', (_req, res) => {
        res.setHeader('Content-Type', 'model/gltf-binary')
        res.end(data)
      })
    }
  }]
})
let browser
try {
  await server.listen()
  browser = await chromium.launch(process.env.CHROME_PATH ?
    { executablePath: process.env.CHROME_PATH } : { channel: 'chrome' })
  const page = await browser.newPage({ viewport: { width: 800, height: 800 } })
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  await page.route('**/seated-review', route => route.fulfill({
    contentType: 'text/html', body: '<html lang="vi"><title>Háº­u Lewis</title><body style="margin:0"><canvas></canvas></body></html>'
  }))
  await page.goto('http://127.0.0.1:' + server.httpServer.address().port + '/seated-review')
  const result = await page.evaluate(async () => {
    const T = await import('/node_modules/three/build/three.module.js')
    // Vite resolves the addon's internal bare import to the same Three build.
    const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js')
    const file = await new GLTFLoader().loadAsync('/review.glb')
    const r = new T.WebGLRenderer({ canvas: document.querySelector('canvas'), antialias: true, preserveDrawingBuffer: true })
    r.setSize(800, 800)
    const scene = new T.Scene()
    scene.background = new T.Color('#30393f')
    scene.add(file.scene, new T.HemisphereLight(0xfff6e8, 0xb7a38b, 1.75))
    const key = new T.DirectionalLight(0xfff1de, 2.2)
    key.position.set(-.18, .29, .32)
    scene.add(key)
    const cam = new T.OrthographicCamera(-.065, .065, .065, -.065, .0003, 2)
    cam.position.set(-.13, .092, .30)
    cam.lookAt(0, .049, 0)
    const clip = file.animations.find(a => a.name === 'Arm_Range_Of_Motion')
    if (!clip) throw Error('Thiáº¿u bÃ i thá»­ duá»—i khuá»·u')
    const mixer = new T.AnimationMixer(file.scene)
    const action = mixer.clipAction(clip)
    action.setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    const wrists = ['Hand_L', 'Hand_R'].map(n => file.scene.getObjectByName(n))
    const skin = []
    file.scene.traverse(o => { if (o.isSkinnedMesh) skin.push(o) })
    if (skin.length === 0 || !file.scene.getObjectByName('ThroneUnified')) throw Error('Thiáº¿u skin hoáº·c ngai')
    function render(t) {
      action.reset().play()
      mixer.setTime(t)
      r.render(scene, cam)
      return wrists.map(b => b.getWorldPosition(new T.Vector3()).toArray())
    }
    render(clip.duration)
    const ray = new T.Raycaster(new T.Vector3(-.065 * .0984, .76 * .0984, .15), new T.Vector3(0, 0, -1))
    const cheek = ray.intersectObjects(skin)[0]
    if (!cheek || !cheek.object.material.name.startsWith('Ivory') || !cheek.object.material.map || cheek.uv.x === 0) {
      throw Error('Recovered cheek must use the sampled ivory material')
    }
    const start = render(0)
    window.rangeProof = render
    return { duration: clip.duration, start, skinPrimitives: skin.length, tracks: clip.tracks.length, calls: r.info.render.calls }
  })
  await page.screenshot({ path: resolve(out, 'browser-seated.png') })
  const end = await page.evaluate(t => window.rangeProof(t), result.duration)
  await page.screenshot({ path: resolve(out, 'browser-extended.png') })
  const frames = []
  for (let i = 0; i <= 24; i++) {
    const png = await page.evaluate(t => {
      window.rangeProof(t)
      return document.querySelector('canvas').toDataURL('image/png').split(',')[1]
    }, i * result.duration / 24)
    frames.push(Buffer.from(png, 'base64'))
  }
  const encode = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '15',
    '-i', 'pipe:0', '-vf', 'tpad=start_duration=0.5:stop_duration=0.8:start_mode=clone:stop_mode=clone',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', resolve(out, '03-thu-duoi-tay.mp4')],
    { input: Buffer.concat(frames) })
  assert.equal(encode.status, 0, encode.stderr?.toString())
  const travelled = result.start.map((p, i) => Math.hypot(...p.map((x, k) => end[i][k] - x)))
  assert.ok(travelled.every(m => m > .012))
  const again = await page.evaluate(() => window.rangeProof(0))
  assert.deepEqual(again, result.start)
  assert.deepEqual(errors, [])
  await writeFile(resolve(out, 'browser-seated.json'), JSON.stringify({ ...result, travelled, errors, browser: browser.version() }, null, 2))
  console.log('PASS', result.duration, travelled, browser.version())
} finally {
  await browser?.close()
  await server.close()
}
