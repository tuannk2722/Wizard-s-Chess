"""Freeze the inputs and compare their bytes after the M3A run."""

import argparse
import hashlib
import json
from pathlib import Path


def snapshot(repo, assets, scans):
    roots = {"project": repo, "asset_workspace": assets, "museum_scans": scans}
    selected = {
        "project": [repo / "AGENTS.md", repo / "README.md", repo / "docs", repo / ".agents",
                    repo / "references", repo / "assets", repo / "blender" / "scenes"],
        "asset_workspace": [assets / name for name in ("assets", "assemblies", "reports")],
        "museum_scans": [scans],
    }
    validation = repo / "validation"
    selected["project"].extend(path for path in validation.iterdir() if path.name != "latest")
    # The M2 review also refers to working scenes and derived reports in the ignored output tree.
    selected["project"].extend((validation / "latest").glob("m2*"))
    for base, paths in selected.items():
        files = set()
        for path in paths:
            if not path.exists():
                raise FileNotFoundError(path)
            candidates = path.rglob("*") if path.is_dir() else [path]
            files.update(p for p in candidates if p.is_file() and p.suffix != ".pyc")
        for path in sorted(files):
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            yield f"{base}/{path.relative_to(roots[base]).as_posix()}", {
                "bytes": path.stat().st_size, "sha256": digest
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "assets", "scans", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--after", action="store_true")
    args = parser.parse_args()
    phase = "after" if args.after else "before"
    files = dict(snapshot(args.repo, args.assets, args.scans))
    (args.output / f"sources-{phase}.json").write_text(json.dumps(files, indent=2) + "\n", encoding="utf-8")
    print(f"{phase}: {len(files)} files, {sum(row['bytes'] for row in files.values()):,} bytes")
    if args.after:
        before = json.loads((args.output / "sources-before.json").read_text(encoding="utf-8"))
        changed = sorted(name for name in files.keys() | before.keys() if files.get(name) != before.get(name))
        result = {"count_before": len(before), "count_after": len(files), "changed": changed, "identical": not changed}
        (args.output / "source-integrity.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(result)
        if changed:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
