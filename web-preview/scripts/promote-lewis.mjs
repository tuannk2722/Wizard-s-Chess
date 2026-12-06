import { createHash } from 'node:crypto'
import { cp, copyFile, mkdir, readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import validator from 'gltf-validator'

const root=resolve(process.argv[2] || '../validation/latest/m2-sculpt-lab')
const manifest=JSON.parse(await readFile(resolve(root,'manifest.json')))
const data=await readFile(resolve(root,'lewis.glb'))
if (manifest.model !== 'lewis.glb' || createHash('sha256').update(data).digest('hex')!==manifest.sha256) {
  throw new Error('Mã băm GLB không khớp manifest')
}
const result=await validator.validateBytes(data,{uri:'lewis.glb',maxIssues:50})
console.log(JSON.stringify(result.issues,null,2))
if (result.issues.numErrors) throw new Error('GLB Lewis có lỗi')
// Verify the baked albedos and the photographic knight texture.
const jsonEnd = 20 + data.readUInt32LE(12)
const gltf = JSON.parse(data.toString('utf8', 20, jsonEnd))
const imageHashes = gltf.images.map(image => {
  const view = gltf.bufferViews[image.bufferView]
  const start = jsonEnd + 8 + (view.byteOffset || 0)
  return createHash('sha256').update(data.subarray(start, start + view.byteLength)).digest('hex')
})
const expected = [
  manifest.albedoHashes.QueenUnified_Albedo,
  manifest.albedoHashes.ThroneUnified_Albedo,
  '8e4d16132eb383f8e9c5e5bc9db78354d80e0862c160ef327adaa74004db618b'
]
if (imageHashes.length !== expected.length || !expected.every(hash => imageHashes.includes(hash))) {
  throw new Error('Texture nhúng khác bản quét nguồn')
}
const localBuild=new URL('../../validation/latest/lewis-web/',import.meta.url)
await cp(new URL('../dist/',import.meta.url),localBuild,{recursive:true})
const dst=new URL('assets/lewis/',localBuild)
await mkdir(dst,{recursive:true})
for (const file of ['lewis.glb','manifest.json']) await copyFile(resolve(root,file),new URL(file,dst))
