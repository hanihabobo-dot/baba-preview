#!/usr/bin/env python3
"""Make the launch upload: the production site, ready for the firm's hosting.

    python3 src/package_production.py              # writes baba-law-firm-site.zip next to the repository folder
    python3 src/package_production.py --dir DIR    # writes the same files into DIR (new or empty) instead

It copies the repository to a temporary folder, runs the production build there (no password page,
indexable, no /baba-preview/ paths, robots.txt with the sitemap, an Apache .htaccess) and keeps only the
files a web server needs: no src/, no .git or .github, no preview redirect stubs. The repository itself stays
the preview. Unzip the result into the web root (public_html on cPanel) so that index.html sits at the top.
The GitHub workflow .github/workflows/upload-production.yml uses --dir and uploads the folder with
src/upload_production.sh.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import site_config as C  # noqa: E402

SKIP_TOP = {"src", ".git", ".github", ".gitignore", ".nojekyll", "login.html", "README.md", "__pycache__"}

args = argparse.ArgumentParser(description="Build the production site as a zip or into a folder.")
args.add_argument("--dir", type=Path, help="write the files into this folder (new or empty, outside the repository)")
args = args.parse_args()
if args.dir:
    out_dir = args.dir.resolve()
    if out_dir == ROOT or ROOT in out_dir.parents:
        raise SystemExit(f"package_production: --dir must be outside the repository, not {out_dir}")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise SystemExit(f"package_production: {out_dir} is not empty")


def site_files(work):
    """The files a web server needs, as (path, path relative to the site root)."""
    for f in sorted(work.rglob("*")):
        rel = f.relative_to(work)
        if f.is_dir() or rel.parts[0] in SKIP_TOP or f.suffix in {".py", ".pyc"}:
            continue
        yield f, rel


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp) / "site"
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
    for old in C.LEGACY_REDIRECTS:                      # preview-only stubs
        (work / old).unlink(missing_ok=True)
    shutil.rmtree(work / "people", ignore_errors=True)
    subprocess.run([sys.executable, str(work / "src" / "build.py"), "--production"], check=True)
    count = 0
    if args.dir:
        for f, rel in site_files(work):
            (out_dir / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out_dir / rel)
            count += 1
        print(f"Wrote {count} files to {out_dir}.")
    else:
        out = ROOT.parent / "baba-law-firm-site.zip"
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f, rel in site_files(work):
                z.write(f, rel.as_posix())
                count += 1
        print(f"Wrote {out} ({count} files, {out.stat().st_size // 1024} KB). Unzip it into the web root (public_html).")
