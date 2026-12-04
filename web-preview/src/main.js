import { Color, DirectionalLight, HemisphereLight, PerspectiveCamera, Scene, WebGLRenderer } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const canvas = document.querySelector('canvas')
const status = document.querySelector('[role=status]')

async function renderCube() {
  const renderer = new WebGLRenderer({ canvas, antialias: true })
  renderer.setSize(640, 480, false)
  const scene = new Scene()
  scene.background = new Color('#332f2b')
  scene.add(new HemisphereLight(0xfff3df, 0x625047, 2))
  const key = new DirectionalLight(0xffebd0, 2.5)
  key.position.set(2, 3, 1)
  scene.add(key)
  const camera = new PerspectiveCamera(35, 4 / 3, 0.1, 20)
  const asset = await new GLTFLoader().loadAsync('./assets/cube.glb')
  const cube = asset.scene.getObjectByName('M0_Cube')
  if (!cube?.isMesh) throw new Error('Missing M0_Cube mesh')
  scene.add(asset.scene)
  // Orbit the static fixture so the browser preview shows three faces.
  renderer.setAnimationLoop((time) => {
    const angle = 0.65 + time * 0.00025
    camera.position.set(3 * Math.sin(angle), 1.8, 3 * Math.cos(angle))
    camera.lookAt(0, 0, 0)
    renderer.render(scene, camera)
    if (!status.dataset.ready) {
      status.textContent = `M0_Cube · ${renderer.info.render.triangles} triangles · WebGL2`
      status.dataset.ready = 'true'
    }
  })
}

renderCube().catch(error => {
  status.textContent = `Cube load failed · ${error.message}`
})
