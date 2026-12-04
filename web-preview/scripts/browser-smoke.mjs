import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { mkdir, readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { chromium } from 'playwright-core'
import { preview } from 'vite'

const output = resolve(process.argv[2] ?? '../validation/latest')
await mkdir(output, { recursive: true })
const server = await preview({ preview: { host: '127.0.0.1', port: 0 } })
let browser
try {
  const { port } = server.httpServer.address()
  const url = `http://127.0.0.1:${port}/`
  browser = await chromium.launch(process.env.CHROME_PATH
    ? { executablePath: process.env.CHROME_PATH }
    : { channel: 'chrome' })
  const page = await browser.newPage({ viewport: { width: 960, height: 720 } })
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  const responsePromise = page.waitForResponse(response => response.url() === url + 'assets/cube.glb')
  await page.goto(url)
  const response = await responsePromise
  assert.equal(response.status(), 200)
  const bytes = await response.body()
  assert.deepEqual(bytes, await readFile('../assets/game-ready/m0-smoke/cube.glb'))
  await page.locator('[data-ready=true]').waitFor()
  assert.match(await page.getByRole('status').innerText(), /M0_Cube · 12 triangles · WebGL2/)
  const renderer = await page.locator('canvas').evaluate(canvas => {
    const gl = canvas.getContext('webgl2')
    if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw new Error('WebGL error')
    const info = gl.getExtension('WEBGL_debug_renderer_info')
    return info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)
  })
  await page.screenshot({ path: resolve(output, 'browser.png') })
  // Sample the browser canvas directly. The fixture has no animation tracks.
  const frames = []
  for (let frame = 0; frame < 24; frame++) {
    frames.push(await page.locator('canvas').screenshot())
  }
  assert.ok(!frames[0].equals(frames.at(-1)), 'Camera orbit produced identical endpoint frames')
  const encode = spawnSync('ffmpeg', [
    '-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe',
    '-framerate', '12', '-vcodec', 'png', '-i', 'pipe:0',
    '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p', resolve(output, 'orbit.mp4')
  ], { input: Buffer.concat(frames) })
  if (encode.error) throw encode.error
  assert.equal(encode.status, 0, encode.stderr.toString())
  console.log(JSON.stringify({
    browser: browser.version(), renderer, viewport: page.viewportSize(), mesh: 'M0_Cube',
    triangles: 12, httpStatus: response.status(), bytes: bytes.length,
    sha256: createHash('sha256').update(bytes).digest('hex')
  }, null, 2))
  await page.route('**/assets/cube.glb', route => route.fulfill({ status: 404, body: '' }))
  await page.reload()
  await page.getByRole('status').filter({ hasText: /Cube load failed.*404/ }).waitFor()
  assert.deepEqual(errors, [])
  console.log('PASS loaded cube and rendered a frame; PASS missing asset shows HTTP 404 in status.')
} finally {
  try {
    await browser?.close()
  } finally {
    await server.close()
  }
}
