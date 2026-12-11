#!/usr/bin/env python3
"""Download the official PDFs named in the captured GNWT catalogue.

Run from the repository root. Source PDFs stay in ignored src-data/pdfs/;
only the manifest of URLs, hashes and statuses is retained for provenance.
"""
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request


ROOT = pathlib.Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "sources" / "catalogue.json"
DATA = ROOT / "src-data"
PDF_DIR = DATA / "pdfs"
MANIFEST = DATA / "download-manifest.json"


def read_manifest():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []


def main():
    pause = float(sys.argv[1]) if len(sys.argv) > 1 else 0.25
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    entries = json.loads(CATALOGUE.read_text())
    entries = [x for x in entries if x.get("instrument_type") != "Unclassified"]
    manifest = {x["index"]: x for x in read_manifest()}
    failures429 = 0
    for index, row in enumerate(entries):
        path = PDF_DIR / f'{index:04d}-{row["source_filename"]}'
        old = manifest.get(index, {})
        if path.exists() and old.get("sha256"):
            continue
        request = urllib.request.Request(
            row["pdf_url"],
            headers={"User-Agent": "Mozilla/5.0 (compatible; Steward research; https://github.com/richardsondx/steward)"},
        )
        result = {"index": index, "title": row["title"], "url": row["pdf_url"], "file": None, "bytes": 0, "sha256": None, "error": None}
        for attempt, delay in enumerate((0, 3, 10, 30)):
            if delay:
                time.sleep(delay)
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    payload = response.read()
                if not payload.startswith(b"%PDF-"):
                    raise ValueError("download does not start with a PDF signature")
                path.write_bytes(payload)
                result.update(file=str(path.relative_to(ROOT)), bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
                failures429 = 0
                break
            except urllib.error.HTTPError as error:
                result["error"] = f"HTTP {error.code}: {error.reason}"
                if error.code == 429:
                    failures429 += 1
                    if failures429 >= 3:
                        manifest[index] = result
                        MANIFEST.write_text(json.dumps([manifest[k] for k in sorted(manifest)], ensure_ascii=False, indent=2) + "\n")
                        print(f"Rate limited after index {index}; progress manifest saved.", flush=True)
                        return 2
                else:
                    break
            except Exception as error:
                result["error"] = f"{type(error).__name__}: {error}"
                break
        manifest[index] = result
        if index % 25 == 24:
            MANIFEST.write_text(json.dumps([manifest[k] for k in sorted(manifest)], ensure_ascii=False, indent=2) + "\n")
            print(f"processed through {index}; downloaded {sum(not x.get('error') for x in manifest.values())}", flush=True)
        time.sleep(pause)
    MANIFEST.write_text(json.dumps([manifest[k] for k in sorted(manifest)], ensure_ascii=False, indent=2) + "\n")
    print(f"Complete: {sum(not x.get('error') for x in manifest.values())}/{len(entries)} PDFs downloaded.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
