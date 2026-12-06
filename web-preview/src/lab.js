import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Playback } from './playback.js'
import { createImpactDust } from './impact-dust.js'

const $ = selector => document.querySelector(selector)
const status = $('[role=status]')
const controls = [...document.querySelectorAll('button,input,select')]
controls.forEach(el => { el.disabled = true })

async function start() {
  const study = new URLSearchParams(window.location.search).get('asset') === 'lewis'
  const base = study ? './assets/lewis/' : './assets/m1/'
  if (study) $('header p').textContent = 'M2 · Lewis Chessmen · The British Museum · CC BY-NC-SA 4.0'
  const response = await fetch(base + 'manifest.json')
  if (!response.ok) throw Error('manifest.json · HTTP ' + response.status)
  const manifest = await response.json()
  const gltf = await new GLTFLoader().loadAsync(base + manifest.model)
  const canvas = $('canvas')
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  const scene = new THREE.Scene()
  scene.background = new THREE.Color('#322925')
  scene.add(new THREE.HemisphereLight(0xffedd9, 0x9d7978, 2))
  const key = new THREE.DirectionalLight(0xffe6bd, 2.6)
  key.position.set(-1, 2, 1)
  scene.add(key, gltf.scene)
  const square = manifest.squareMeters
  const tile = new THREE.BoxGeometry(square, square*.12, square)
  const colors = [0x584138, 0xb79a79].map(color => new THREE.MeshStandardMaterial({ color }))
  for (let rank = 0; rank < 8; rank++) {
    for (let file = 0; file < 8; file++) {
      const mesh = new THREE.Mesh(tile, colors[(rank + file) % 2])
      mesh.position.set((file-3.5)*square, -square*.06, (3.5-rank)*square)
      scene.add(mesh)
    }
  }

  const camera = new THREE.PerspectiveCamera(34, 1, .001, 3)
  const orbit = new OrbitControls(camera, canvas)
  orbit.minDistance = .10
  orbit.maxDistance = 1.1
  orbit.maxPolarAngle = Math.PI*.48
  orbit.enablePan = false
  const views = { default:[.21,.145,-.10], near:[.196,.105,-.091], top:[0,.86,.001],
    front:[-.19,.09,-.19], side:[.165,.084,-.165], back:[.19,.09,.19], battle:[.147,.095,-.133] }
  if (study) {
    views.film = [.185,.175,.036]
    $('#view').add(new Option('Góc đối chiếu phim','film',true,true))
  }
  let shot
  let currentView
  let move
  function view(animate = false) {
    const name = $('#view').value
    const focus = new THREE.Vector3()
    if (name !== 'top') focus.set(-.006, name === 'near' || name === 'battle' ? .043 : .037, -.066)
    const offset = new THREE.Vector3(...views[name])
    if (study && name !== 'top') {
      focus.y += .011
      offset.multiplyScalar(1.20)
    }
    const cinematic = name === 'battle' || currentView === 'battle'
    currentView = name
    shot = undefined
    move = null
    if (animate && cinematic && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      const from = new THREE.Spherical().setFromVector3(camera.position.clone().sub(orbit.target))
      const to = new THREE.Spherical().setFromVector3(offset)
      // Take the shorter arc even after the viewer has orbited behind the board.
      const angle = to.theta - from.theta
      to.theta = from.theta + Math.atan2(Math.sin(angle), Math.cos(angle))
      move = { start:performance.now(), from, to, origin:orbit.target.clone(), focus }
    } else {
      orbit.target.copy(focus)
      camera.position.copy(focus).add(offset)
      orbit.update()
    }
  }
  function advanceView(ms) {
    if (!move) return
    const {start, from, to, origin, focus} = move
    const t = THREE.MathUtils.smoothstep(ms - start, 0, 450)
    const lerp = THREE.MathUtils.lerp
    orbit.target.lerpVectors(origin, focus, t)
    camera.position.setFromSphericalCoords(lerp(from.radius,to.radius,t),
      lerp(from.phi,to.phi,t), lerp(from.theta,to.theta,t)).add(orbit.target)
    orbit.update()
    if (t === 1) move = null
  }
  view()
  orbit.addEventListener('start', () => { move = null })
  orbit.addEventListener('start', () => { if (currentView === 'film') shot = 'manual' })
  $('#view').onchange = () => view(true)
  $('#camera').onclick = () => { $('#view').value = 'default'; view() }
  const resize = new ResizeObserver(() => {
    renderer.setSize(canvas.clientWidth, canvas.clientHeight, false)
    camera.aspect = canvas.clientWidth/canvas.clientHeight
    camera.updateProjectionMatrix()
  })
  resize.observe(canvas)
  const node = name => {
    const obj = gltf.scene.getObjectByName(name)
    if (!obj) throw Error('Thiếu node ' + name)
    return obj
  }
  const mixer = new THREE.AnimationMixer(gltf.scene)
  const clip = gltf.animations[0]
  const duration = manifest.frames / manifest.sourceFps
  if (!clip || Math.abs(clip.duration-duration) > .0001) throw Error('Thời lượng clip sai')
  const action = mixer.clipAction(clip)
  action.setLoop(THREE.LoopOnce, 1)
  action.clampWhenFinished = true
  action.play()
  const intact = node('KnightIntact')
  const fragments = node('KnightFragments')
  const seatedScan = study ? node('QueenSeatedScan') : null
  const articulated = []
  if (seatedScan) gltf.scene.traverse(obj => { if (obj.userData.articulatedQueen) articulated.push(obj) })
  const origins = fragments.children.map(part => part.position.clone())
  const landingAngles = fragments.children.map((_,i) => 1.15 - (i%4)*.25)
  const landingHeights = fragments.children.map((part,i) => {
    const angle = landingAngles[i]
    let bottom = Infinity
    part.traverse(mesh => {
      if (!mesh.isMesh) return
      const vertices = mesh.geometry.attributes.position
      for (let j=0; j<vertices.count; j++) {
        bottom = Math.min(bottom,vertices.getX(j)*Math.sin(angle) + vertices.getY(j)*Math.cos(angle))
      }
    })
    return -bottom
  })
  const impact = manifest.events.Impact / manifest.sourceFps
  const socket = node('ImpactSocket')
  mixer.setTime(impact - 1/manifest.sourceFps)
  const beforeHit = socket.getWorldPosition(new THREE.Vector3())
  mixer.setTime(impact)
  const contact = socket.getWorldPosition(new THREE.Vector3())
  const sweep = contact.clone().sub(beforeHit)
  sweep.y = 0
  const dust = createImpactDust(contact, sweep.normalize(), square)
  const dustLayer = new THREE.Group()
  dustLayer.add(dust.cloud)
  scene.add(dustLayer)
  const motionPreference = matchMedia('(prefers-reduced-motion: reduce)')
  const updateDustPreference = () => { dustLayer.visible = !motionPreference.matches }
  motionPreference.addEventListener('change', updateDustPreference)
  updateDustPreference()
  const location = name => {
    const obj = node(name)
    const tail = manifest.tailLengths[name] ?? 0
    return obj.localToWorld(new THREE.Vector3(0, tail, 0)).toArray()
  }
  const qa = new URLSearchParams(window.location.search).has('qa')
  const events = []
  let renderIntervalMs = 0
  const clock = new Playback(duration, impact, (time, { clearDebris = false } = {}) => {
    action.paused = false
    mixer.setTime(time)
    if (seatedScan) {
      seatedScan.visible = time <= 0 || time >= duration
      for (const obj of articulated) obj.visible = !seatedScan.visible
    }
    intact.visible = time < impact
    fragments.visible = !intact.visible && !clearDebris
    if (clearDebris) dust.cloud.visible = false
    else dust.sample(time-impact)
    const u = Math.min(1, Math.max(0, (time-impact)/.48))
    const tip = 1 - (1-u)**2
    const spread = THREE.MathUtils.smoothstep(u,.16,1)
    fragments.children.forEach((part, index) => {
      part.position.copy(origins[index])
      // The knight first tips as one figure in the direction of the sweep.
      const angle = tip*.78
      const origin = origins[index]
      part.position.x = origin.x*Math.cos(angle) - origin.y*Math.sin(angle) -
        square*(.30*tip + .052*index*spread)
      const tiltedHeight = origin.x*Math.sin(angle) + origin.y*Math.cos(angle)
      part.position.y = THREE.MathUtils.lerp(tiltedHeight,landingHeights[index],spread) +
        square*.16*Math.sin(Math.PI*u)
      part.position.z += square*((index%3)-1)*.35*spread
      part.rotation.z = THREE.MathUtils.lerp(angle,landingAngles[index],spread)
    })
    const frame = time * manifest.sourceFps
    if (currentView === 'film' && shot !== 'manual') {
      const close = frame >= manifest.events.Impact - 8
      if (shot !== close) {
        shot = close
        orbit.target.set(close ? .004 : -.006, .046, close ? -.053 : -.066)
        const offset = close ? new THREE.Vector3(.155,.114,.106) : new THREE.Vector3(...views.film)
        camera.position.copy(orbit.target).addScaledVector(offset, 1.36)
        orbit.update()
      }
    }
    $('#seek').value = frame
    $('#frame').value = Math.round(frame)
  }, (id,time,next) => {
    if (qa) events.push({ id, time, next, socket:location('ImpactSocket'), wallMs:performance.now(), renderIntervalMs })
  })
  function update() {
    const playLabel = clock.time === duration ? 'Phát lại' : clock.started && !clock.playing ? 'Tiếp tục' : 'Phát'
    if ($('#play').textContent !== playLabel) $('#play').textContent = playLabel
    status.textContent = (clock.playing ? 'Đang phát' : clock.time===duration ? 'Đã phát hết' : 'Đã dừng') +
      ' · Hậu dùng ngai · Va chạm trong lượt: ' + Number(clock.fired)
  }
  $('#play').onclick = () => { clock.play(); update() }
  $('#stop').onclick = () => { clock.playing = false; update() }
  $('#skip').onclick = () => { clock.skip(); update() }
  $('#reset').onclick = () => { clock.reset(); update() }
  $('#seek').max = manifest.frames
  $('#seek').oninput = () => {
    clock.playing = false
    clock.seek(Number($('#seek').value)/manifest.sourceFps)
    update()
  }
  let previous
  document.addEventListener('visibilitychange', () => { previous = undefined })
  renderer.setAnimationLoop(ms => {
    advanceView(ms)
    if (clock.playing && previous !== undefined && !document.hidden) {
      renderIntervalMs = ms-previous
      clock.advance(renderIntervalMs/1000 * Number($('#speed').value), $('#loop').checked)
      update()
    }
    previous = ms
    renderer.render(scene,camera)
  })
  if (qa) window.labTest = {
    location, events, clock, clip, intact, fragments, camera, dust:dust.cloud,
    rimDistance(name) {
      const rim = node('BackRim')
      rim.geometry.computeBoundingBox()
      const point = rim.worldToLocal(new THREE.Vector3(...location(name)))
      const top = point.clone().clamp(rim.geometry.boundingBox.min,rim.geometry.boundingBox.max)
      top.y = rim.geometry.boundingBox.max.y
      return top.distanceTo(point)
    },
    capture() {
      renderer.render(scene, camera)
      return canvas.toDataURL('image/png').split(',')[1]
    },
    impactGap() {
      const muzzle = node('Muzzle')
      const socket = muzzle.worldToLocal(new THREE.Vector3(...location('ImpactSocket')))
      muzzle.geometry.computeBoundingBox()
      const box = muzzle.geometry.boundingBox
      const surface = socket.clone().clamp(box.min, box.max)
      surface.x = box.max.x // The clockwise swing reaches the opposite face.
      return muzzle.localToWorld(surface).distanceTo(new THREE.Vector3(...location('ImpactSocket')))
    }
  }
  controls.forEach(el => { el.disabled = false })
  update()
  status.dataset.ready = 'true'
}

start().catch(error => { status.textContent = 'Lỗi tài nguyên · ' + error.message })
