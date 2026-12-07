import * as THREE from 'three'

const STEP = 1 / 60

// Simulate in square units to keep Rapier's tolerances away from the millimetre scale.
// Store only the fixed-step poses so backward seeks and alternate speeds agree.
export async function createLewisDebris(group, records, contact, direction, square, lifetime) {
  const RAPIER = (await import('@dimforge/rapier3d-compat')).default
  await RAPIER.init()
  const origin = group.getWorldPosition(new THREE.Vector3())
  const orientation = group.getWorldQuaternion(new THREE.Quaternion())
  const inverse = orientation.clone().invert()
  const forward = direction.clone().add(new THREE.Vector3(-.20,0,0)).normalize()
  const across = new THREE.Vector3(-forward.z,0,forward.x)
  const shards = records.map((record, index) => {
    const mesh = group.getObjectByName(record.node)
    if (!mesh || !(record.mass > 0)) throw Error('Mảnh mã thiếu mesh hoặc khối lượng')
    const position = mesh.getWorldPosition(new THREE.Vector3()).divideScalar(square)
    const points = Float32Array.from(record.collider, value => value/square)
    const collider = RAPIER.ColliderDesc.convexHull(points)
    if (!collider) throw Error('Không tạo được collider ' + record.node)
    collider.setMass(record.mass).setFriction(.76).setRestitution(.18)
    return {mesh, position, collider, index}
  })

  let poses
  function simulate() {
    const world = new RAPIER.World({x:0, y:-9.81/square, z:0})
    world.timestep = STEP
    world.integrationParameters.lengthUnit = 1
    world.createCollider(RAPIER.ColliderDesc.cuboid(4,.06,4)
      .setTranslation(0,-.06,0).setFriction(.78).setRestitution(.18))
    try {
      const bodies = shards.map(({position, collider, index}) => {
        const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic()
          .setTranslation(position.x,position.y,position.z).setRotation(orientation)
          .setCcdEnabled(true).setLinearDamping(.38).setAngularDamping(.74))
        world.createCollider(collider,body)
        const offset = position.clone().multiplyScalar(square).sub(contact)
        const near = Math.max(0,1-offset.length()/(square*.75))
        const base = THREE.MathUtils.smoothstep(position.y,.10,.45)
        const mass = body.mass()
        const impulse = forward.clone().multiplyScalar(.45 + base*(1.9 + near*3.1))
        impulse.addScaledVector(across,Math.sin(index*2.4)*base*1.05)
        impulse.y = base*(.25 + near*1.7)
        body.applyImpulse(impulse.multiplyScalar(mass),true)
        const spin = across.clone().multiplyScalar(.10 + base*(.12 + near*.14))
        spin.y = Math.sin(index*2.4)*.20*base
        body.applyTorqueImpulse(spin.multiplyScalar(mass),true)
        return body
      })
      const samples = []
      for (let step=0; step<=Math.ceil(lifetime/STEP); step++) {
        samples.push(bodies.map(body => [body.translation(),body.rotation()]))
        world.step()
      }
      return samples
    } finally {
      world.free()
    }
  }

  const point = new THREE.Vector3()
  const spin = new THREE.Quaternion()
  return function sample(age, clear = false) {
    group.visible = !clear && age >= 0
    if (!group.visible) {
      poses = undefined
      return
    }
    poses ??= simulate()
    const t = Math.min(poses.length-1,age/STEP)
    const frame = Math.floor(t)
    const after = poses[Math.min(frame+1,poses.length-1)]
    shards.forEach(({mesh},i) => {
      const [[p,q],[nextP,nextQ]] = [poses[frame][i],after[i]]
      mesh.position.copy(p).lerp(point.copy(nextP),t-frame).multiplyScalar(square)
        .sub(origin).applyQuaternion(inverse)
      mesh.quaternion.copy(q).slerp(spin.copy(nextQ),t-frame).premultiply(inverse)
    })
  }
}
