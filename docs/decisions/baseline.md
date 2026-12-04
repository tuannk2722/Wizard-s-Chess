# Decision baseline at M0

Owner review is pending for all ten product decisions in SPEC §14. The M0 experiment exercises the smallest part of ADR-001 needed to test asset transport. It establishes no commercial, production-stack or art approval.

| Record | Proposal and reason | Decision still needed |
| --- | --- | --- |
| ADR-001 | Desktop web, React/TypeScript, R3F/Three and Vite. For M0, Vite and Three's GLTFLoader directly test the actual export with few dependencies. Background Blender scripts avoid an interactive server. | Owner selects the platform and engine. Evaluate the React/R3F integration in the proxy lab. |
| ADR-002 | Original Lewis-inspired small tabletop sculptures. Prioritize the queen's throne strike. | Approve the visual interpretation and acceptable deviations in contact and recovery. |
| ADR-003 | Use Wizard Chess Lab as an internal working title. | Decide public branding, release intent and rights before distribution. |
| ADR-004 | Test proxies with local bpy. Meshy is the proposed first production provider. | Approve provider, rights, inputs, task, credit ceiling and retry allowance before a billable request. |
| ADR-005 | Test seated locomotion for king/queen and distinct movement for other archetypes. | Choose styles after reviewing proxy contact, silhouette and clearance. |
| ADR-006 | Casual automatic repetition and 50-move draws proposed for M3. | Approve draw policy before implementing game-end tests. |
| ADR-007 | Use the measured Windows/Chrome host for M0 evidence. English and Vietnamese are candidate UI languages. | Define supported devices, browsers, resolution and languages. |
| ADR-008 | Share geometry and textures, isolate runtime animation per piece. | Decide LOD and loading budgets after M2/M3 measurements. |
| ADR-009 | Original medieval common room proposed for M4. The film tabletop reference is in the Great Hall. | Approve later environment and modes separately. |
| ADR-010 | The documented throne strike informs the signature. Exact hand path, frame timing and board position are unknown. | Supply legally usable timecoded reference if stricter fidelity is desired. |

The M0 toolchain pins only dependencies it uses in the npm lockfile. This keeps a working baseline available for inspection without selecting later chess, physics or provider integrations. The primitive has no external art inputs. The portable Blender archive stays outside version control.
