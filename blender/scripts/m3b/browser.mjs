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
    // Keep CDP responses small even for dense meshes with multiple morph targets.
    const partSize = 8 * 1024 * 1024
    const parts = Math.ceil(glb.length / partSize)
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
      if (/^part-\d+$/.test(file)) {
        const offset = Number(file.slice(5)) * partSize
        return route.fulfill({contentType:'application/octet-stream', body:glb.subarray(offset,offset+partSize)})
      }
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
    const mantle = process.argv.includes('--mantles') ? name : null
    const saddle = process.argv.includes('--saddle')
    const shields = process.argv.includes('--shields')
    const pose = process.argv.includes('--poses') ? name : null
    const props = process.argv.includes('--props') ? name : null
    const throne = process.argv.includes('--thrones') ? name : null
    const actual = await page.evaluate(async ({ pawn, figure, waist, arms, mantle, saddle, shields, throne, props, pose, parts }) => {
      const T = await import('three')
      const {GLTFLoader} = await import('/examples/jsm/loaders/GLTFLoader.js')
      const loader = new GLTFLoader()
      async function loadParts() {
        const buffers = []
        for (let i=0; i<parts; i++) buffers.push(await (await fetch('/part-'+i)).arrayBuffer())
        return loader.parseAsync(await new Blob(buffers).arrayBuffer(), '')
      }
      const {scene} = await (mantle || throne || pose ? loadParts() : loader.loadAsync('/sample.glb'))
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
      const panels = []
      if (mantle) {
        scene.traverse(obj => {
          if (obj.morphTargetDictionary) panels.push(obj)
        })
        const y = mantle === 'king_cloak' ? .0555 : .0485
        camera.zoom = size / (1.13*y)
        camera.position.set(.015,y,.13)
        camera.lookAt(0,y,0)
        camera.updateProjectionMatrix()
        light.position.set(2,5,4)
        scene.overrideMaterial = new T.MeshStandardMaterial({color:0xede0c4, roughness:.88, side:T.DoubleSide})
      }
      if (pose) {
        const h = pose === 'king' ? .063 : .05
        camera.zoom = size/(pose === 'king' ? .074 : .058)
        camera.position.set(-.078, .093, .19)
        camera.lookAt(0,h,.005)
        camera.updateProjectionMatrix()
        light.position.set(-2,4,3)
      }
      if (pose === 'preview') {
        camera.zoom = size/.208
        camera.position.set(0,.092,.42)
        camera.lookAt(0,.048,0)
        camera.updateProjectionMatrix()
      }
      if (props) {
        const book = props === 'bishop_book'
        camera.zoom = size/(book ? .017 : .011)
        camera.position.set(.085,.034,.104)
        camera.lookAt(0,book ? .008 : 0,.003)
        camera.updateProjectionMatrix()
        light.position.set(-2,4,3)
      }
      if (throne) {
        const height = throne === 'king_throne' ? .08349 : .0636
        camera.zoom = size/(height*.69)
        camera.position.set(.076,.095,.121)
        camera.lookAt(0,height*.5,0)
        camera.updateProjectionMatrix()
        light.position.set(-2,4,3)
      }
      if (shields) {
        camera.zoom = size/.032
        camera.position.set(.074,.011,-.107)
        camera.lookAt(-.005,-.006,.002)
        camera.updateProjectionMatrix()
        light.position.set(-2,4,-3)
      }
      if (saddle) {
        camera.zoom = size/.036
        camera.position.set(.105,.067,.055)
        camera.lookAt(0,.027,.004)
        camera.updateProjectionMatrix()
        light.position.set(3,4,2)
      }
      if (pawn) {
        camera.zoom = size / .035
        camera.updateProjectionMatrix()
        light.position.set(-2,3,4)
        const views = [[0,.03,.1],[.1,.03,0],[0,.03,-.1],[0,-.1,0],[.065,.064,.1]]
        const sheet = document.createElement('canvas')
        sheet.width = 5*380
        sheet.height = 380
        for (const [i, position] of views.entries()) {
          camera.position.set(...position)
          camera.lookAt(0,.0295,0)
          renderer.render(scene,camera)
          sheet.getContext('2d').drawImage(renderer.domElement,i*380,0,380,380)
        }
        window.pawnSheet = sheet.toDataURL()
      }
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
      const morphs = panels.flatMap(obj => Object.keys(obj.morphTargetDictionary))
      if (panels.length) {
        for (const obj of panels) obj.morphTargetInfluences.fill(1)
        renderer.render(scene,camera)
        visible = renderer.info.render.triangles
      }
      return {triangles, visible, ...(mantle && {morphs}), error:renderer.getContext().getError()}
    }, {pawn:name === 'pawn', figure:name !== 'king_scabbard', waist, arms, mantle, saddle, shields, throne, props, pose, parts})
    await page.screenshot({path:resolve(folder, name+'-browser.png')})
    if (name === 'pawn') {
      const sheet = await page.evaluate(() => window.pawnSheet)
      await writeFile(resolve(folder,'pawn-views.png'), Buffer.from(sheet.split(',')[1],'base64'))
    }
    await page.close()
    report[name] = {actual, errors, validator:check.issues, version:check.validatorVersion}
    console.log(name, actual, errors, check.issues)
    await writeFile(resolve(folder,'browser.json'),JSON.stringify(report,null,2))
    assert.equal(actual.triangles,Object.values(meshes).reduce((a,b)=>a+b,0))
    if (mantle) {
      assert.equal(actual.visible,actual.triangles)
      assert.deepEqual(actual.morphs, name === 'bishop_cope' ? ['Lift.L','Lift.R'] : [])
    }
    if (waist || arms) assert.equal(actual.visible,meshes[name+'.figure'])
    assert.equal(actual.error,0)
    assert.equal(check.issues.numErrors,0)
    assert.deepEqual(errors,[])
  }
} finally {
  await browser.close()
}
