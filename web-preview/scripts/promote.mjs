import { copyFile, mkdir, readFile } from 'node:fs/promises'
import validator from 'gltf-validator'

const file = new URL('../../assets/game-ready/m0-smoke/cube.glb', import.meta.url)
const target = new URL('../public/assets/', import.meta.url)
const report = await validator.validateBytes(await readFile(file), { uri: 'cube.glb' })
console.log(JSON.stringify(report.issues, null, 2))
if (report.issues.numErrors) throw new Error('Cube failed glTF validation')
await mkdir(target, { recursive: true })
await copyFile(file, new URL('cube.glb', target))

const lab = new URL('../../assets/lab/m1/', import.meta.url)
const manifest = JSON.parse(await readFile(new URL('manifest.json', lab), 'utf8'))
const model = new URL(manifest.model, lab)
const proxy = await validator.validateBytes(await readFile(model), { uri: manifest.model })
console.log('M1', JSON.stringify(proxy.issues))
if (proxy.issues.numErrors) throw new Error('M1 proxy failed glTF validation')
const destination = new URL('m1/', target)
await mkdir(destination, { recursive: true })
for (const name of [manifest.model, 'manifest.json']) {
  await copyFile(new URL(name, lab), new URL(name, destination))
}
