import * as THREE from 'three'

// A small, reusable puff in world space. Sampling clip time also supports scrubbing.
export function createImpactDust(contact, direction, square, cinematic = false) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 32
  const ctx = canvas.getContext('2d')
  const gradient = ctx.createRadialGradient(16,16,0,16,16,16)
  gradient.addColorStop(0,'rgba(255,255,255,1)')
  gradient.addColorStop(.45,'rgba(255,255,255,.55)')
  gradient.addColorStop(1,'rgba(255,255,255,0)')
  ctx.fillStyle = gradient
  ctx.fillRect(0,0,32,32)
  const map = new THREE.CanvasTexture(canvas)
  const material = new THREE.SpriteMaterial({map, color:0xd7c09c, transparent:true, depthWrite:false})
  const cloud = new THREE.Group()
  cloud.position.copy(contact)
  const across = new THREE.Vector3(-direction.z,0,direction.x)
  const drifts = []
  for (let i = 0; i < (cinematic ? 44 : 12); i++) {
    const angle = 2.4*i
    const drift = direction.clone().multiplyScalar(cinematic ? .24 + .08*(i%11) : .15 + .07*(i%5))
    drift.addScaledVector(across,.23*Math.cos(angle))
    drift.y = .12 + .19*(1+Math.sin(angle))
    drifts.push(drift.multiplyScalar(square))
    cloud.add(new THREE.Sprite(material))
  }
  const flash = new THREE.PointLight(0xffd29e, 0, square*.85)
  if (cinematic) cloud.add(flash)
  function sample(age) {
    const t = age/(cinematic ? .38 : .5)
    cloud.visible = t >= 0 && t < 1
    if (!cloud.visible) {
      flash.intensity = 0
      return
    }
    const spread = 1 - (1-t)**(cinematic ? 3 : 2)
    if (cinematic) flash.intensity = .028*Math.max(0,1-age/.085)**2
    material.opacity = cinematic ? .29*(1-t)**1.65 : .42*(1-t)
    cloud.children.forEach((puff,i) => {
      if (puff === flash) return
      puff.position.copy(drifts[i]).multiplyScalar(spread)
      puff.position.y -= square*.12*t*t
      puff.scale.setScalar(square*(cinematic ? .022+.012*(i%7)+.125*t : .055+.014*(i%4)+.11*t))
    })
  }
  return {cloud, sample}
}
