// Local QA only. Use the project's installed packages without running promotion.
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { readFile, writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'

const [repo, folder] = process.argv.slice(2)
const require = createRequire(resolve(repo, 'web-preview/package.json'))
const { chromium } = require('playwright-core')
const { validateBytes } = require('gltf-validator')
const three = resolve(repo, 'web-preview/node_modules/three')
const counts = JSON.parse(await readFile(resolve(folder, 'mesh-counts.json')))
const report = {}
const browser = await chromium.launch(process.env.CHROME_PATH
  ? { executablePath: process.env.CHROME_PATH } : { channel: 'chrome' })
try {
  for (const [name, meshes] of Object.entries(counts)) {
    const glb = await readFile(resolve(folder, name+'.glb'))
    const check = await validateBytes(glb, {maxIssues: 10})
    const page = await browser.newPage({viewport: {width: 760, height: 760}})
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    const files = ['build/three.module.js', 'build/three.core.js',
      'examples/jsm/loaders/GLTFLoader.js', 'examples/jsm/utils/BufferGeometryUtils.js',
      'examples/jsm/utils/SkeletonUtils.js']
    await page.route('**/*', async route => {
      const file = new URL(route.request().url()).pathname.slice(1)
      if (!file) return route.fulfill({contentType:'text/html', body:
        '<body style="margin:0"><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script></body>'})
      if (file === 'sample.glb') return route.fulfill({contentType:'model/gltf-binary', body:glb})
      if (!files.includes(file)) return route.abort()
      return route.fulfill({contentType:'text/javascript', path:resolve(three, file)})
    })
    await page.goto('http://localhost/')
    const waist = process.argv.includes('--waist')
      ? JSON.parse(await readFile(resolve(folder, name+'-profile.json')))
      : null
    const arms = process.argv.includes('--arms')
      ? JSON.parse(await readFile(resolve(folder, name+'-joints.json')))
      : null
    const actual = await page.evaluate(async ({ figure, waist, arms }) => {
      const T = await import('three')
      const {GLTFLoader} = await import('/examples/jsm/loaders/GLTFLoader.js')
      const {scene} = await new GLTFLoader().loadAsync('/sample.glb')
      const renderer = new T.WebGLRenderer({antialias:true, preserveDrawingBuffer:true})
      renderer.setSize(760, 760)
      renderer.setClearColor(0x192633)
      document.body.append(renderer.domElement)
      const size = figure ? .023 : .006
      const camera = new T.OrthographicCamera(-size,size,size,-size,.00001,2)
      camera.position.set(.012,-.09,.055)
      camera.lookAt(0,0,0)
      const light = new T.DirectionalLight(0xffffff,2.3)
      light.position.set(-1,-2,1)
      scene.add(light, new T.HemisphereLight(0xfff8eb,0xe2f1ff,1.7))
      if (arms) scene.traverse(obj => { if (obj.isMesh) obj.frustumCulled = false })
      renderer.render(scene,camera)
      const triangles = renderer.info.render.triangles
      let visible = triangles
      if (waist) {
        scene.traverse(obj => {
          // Count the whole body including boots outside the close-up.
          if (obj.isMesh) obj.frustumCulled = false
          if (obj.name.includes('fabric')) obj.visible = false
        })
        const y = (waist.seam+waist.knee)*.0005
        camera.position.set(.017,y,.09)
        camera.lookAt(0,y,0)
        camera.zoom = 2*size / ((waist.seam-waist.knee)*.00136)
        camera.updateProjectionMatrix()
        renderer.render(scene,camera)
        visible = renderer.info.render.triangles
      }
      if (arms) {
        scene.traverse(obj => {
          if (/fabric|sleeve/.test(obj.name)) obj.visible = false
        })
        scene.overrideMaterial = new T.MeshStandardMaterial({color:0xeed8b5, roughness:.82})
        light.position.set(2,5,4)
        const {center, frame, start} = arms.L
        const [x,y,z] = center.map((v,i) => (v + frame[i][2]*start*.43)*.001)
        camera.position.set(x+.028,z+.009,-y+.085)
        camera.lookAt(x,z,-y)
        camera.zoom = 2*size / ((29-start)*.001)
        camera.updateProjectionMatrix()
        renderer.render(scene,camera)
        visible = renderer.info.render.triangles
      }
      return {triangles, visible, error:renderer.getContext().getError()}
    }, {figure:name !== 'king_scabbard', waist, arms})
    await page.screenshot({path:resolve(folder, name+'-browser.png')})
    await page.close()
    report[name] = {actual, errors, validator:check.issues, version:check.validatorVersion}
    console.log(name, actual, errors, check.issues)
    await writeFile(resolve(folder,'browser.json'),JSON.stringify(report,null,2))
    assert.equal(actual.triangles,Object.values(meshes).reduce((a,b)=>a+b,0))
    if (waist || arms) assert.equal(actual.visible,meshes[name+'.figure'])
    assert.equal(actual.error,0)
    assert.equal(check.issues.numErrors,0)
    assert.deepEqual(errors,[])
  }
} finally {
  await browser.close()
}
