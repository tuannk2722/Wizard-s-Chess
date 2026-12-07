import * as THREE from 'three'

export function createProxyDebris(fragments, square) {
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
  return age => {
    const u = Math.min(1, Math.max(0, (age)/.48))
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
  }
}
