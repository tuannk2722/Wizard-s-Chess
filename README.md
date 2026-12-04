# Wizard Chess Lab

An offline-first, real-time 3D chess project about living medieval sculptures. This checkout reaches the **M0 Foundation** review gate. Its executable fixture is a single Blender cube. The authoritative product, engineering and asset-production requirements live in [docs/SPEC.md](docs/SPEC.md).

| Review item | Location |
| --- | --- |
| Environment, cost audit, results and open issues | [M0 report](docs/validation/M0.md) |
| Decisions awaiting owner review | [ADR baseline](docs/decisions/baseline.md) |
| Next gate and planned measurements | [M1 test plan](docs/validation/M1-test-plan.md) |
| Captured output | [Browser still](validation/m0/browser.png), [sampled orbit](validation/m0/orbit.mp4), [hashes](validation/m0/SHA256SUMS.txt) |

## Run the verified fixture

From the repository root in PowerShell, use Node 24.22.3, npm 11.19.1, installed Chrome and FFmpeg on PATH. The small source scene and validated GLB are included. The browser loads all runtime files locally.

```powershell
cd web-preview
npm ci --ignore-scripts --no-fund
npm run build
npm run smoke
npm run dev
```

Open the loopback URL printed by Vite. Stop the dev server with Ctrl+C. The smoke command serves the production build on an ephemeral loopback port, starts isolated headless Chrome, saves a still and MP4 to `validation/latest/`, checks an HTTP 404 and closes the server and browser. Set `$env:CHROME_PATH` to an installed Chrome executable if its location differs. The browser test needs an FFmpeg build with libx264 for the MP4.

## Rebuild the source fixture

Use Blender 4.5.9 LTS, including its bundled Python and glTF exporter. On the audited host the portable build is under `.local-tools`. On a fresh machine, unpack the official Windows x64 ZIP there after checking its SHA-256 against the publisher's manifest. The verified ZIP digest is `41da973b9bf95bb312cbeff4d1982feb13259b43c821686b9bafea4dfe5477cf`. [Blender release archive](https://download.blender.org/release/Blender4.5/)

Run from the repository root. Use a scratch output root to keep the reviewed evidence intact.

```powershell
$blenderExe = '.\.local-tools\blender-4.5.9-windows-x64\blender.exe'
& $blenderExe --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/smoke_cube.py -- validation/latest
Get-FileHash validation/latest/assets/game-ready/m0-smoke/cube.glb
```

The final argument is the destination root. Using `.` rebuilds the repository fixture in `blender/scenes/` and `assets/game-ready/m0-smoke/`. The script starts from an empty scene, saves and reopens the blend, then exports the mesh. Both `npm run build` and `npm run dev` validate the source GLB and promote it to the generated public directory. To recover a missing public copy, run either command again. A failed source validation requires repairing or regenerating the source. Preserve previous reviewed artifacts before replacing them.
