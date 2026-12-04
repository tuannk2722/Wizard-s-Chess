import { copyFile, mkdir, readFile } from 'node:fs/promises'
import validator from 'gltf-validator'

const file = new URL('../../assets/game-ready/m0-smoke/cube.glb', import.meta.url)
const target = new URL('../public/assets/', import.meta.url)
const report = await validator.validateBytes(await readFile(file), { uri: 'cube.glb' })
console.log(JSON.stringify(report.issues, null, 2))
if (report.issues.numErrors) throw new Error('Cube failed glTF validation')
await mkdir(target, { recursive: true })
await copyFile(file, new URL('cube.glb', target))
