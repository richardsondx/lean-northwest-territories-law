#!/usr/bin/env python3
"""Compile proof shards one at a time to keep memory use bounded."""
from pathlib import Path
import subprocess
from datetime import datetime, timezone
import argparse
ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--instruments-only", action="store_true")
mode.add_argument("--proofs-only", action="store_true")
parser.add_argument("--proof-start", type=int)
parser.add_argument("--proof-end", type=int)
args = parser.parse_args()
if (args.proof_start is None) != (args.proof_end is None):
    parser.error("--proof-start and --proof-end must be provided together")
if args.proof_start is not None and (args.proof_start < 0 or args.proof_end < args.proof_start):
    parser.error("proof range must satisfy 0 <= start <= end")
proof_only = args.proofs_only or args.proof_start is not None
proofs = sorted((ROOT / "Gen" / "Proofs").glob("Shard*.lean"))
if args.proof_start is not None:
    proofs = proofs[args.proof_start:args.proof_end]
instrument_shards = sorted((ROOT / "Gen").glob("Instruments*.lean"))
instrument_outdir = ROOT / ".lake" / "build" / "lib" / "lean" / "Gen"
proof_outdir = instrument_outdir / "Proofs"
instrument_outdir.mkdir(parents=True, exist_ok=True)
proof_outdir.mkdir(parents=True, exist_ok=True)
log_path = ROOT / "results" / "build-log.txt"
log_path.parent.mkdir(parents=True, exist_ok=True)
log = log_path.open("a" if proof_only else "w", encoding="utf-8")
log.write(f"Started {datetime.now(timezone.utc).isoformat()}\n")
log.flush()

def compile_sequentially(paths, target_dir):
    for path in paths:
        target = target_dir / (path.stem + ".olean")
        print(f"Checking {path.relative_to(ROOT)}", flush=True)
        proc = subprocess.run(["lake", "env", "lean", "-o", str(target), str(path)], cwd=ROOT,
                              text=True, capture_output=True)
        log.write(f"{path.relative_to(ROOT)}: exit {proc.returncode}\n{proc.stdout}{proc.stderr}\n")
        log.flush()
        if proc.returncode:
            print(proc.stdout, end="")
            print(proc.stderr, end="")
            raise subprocess.CalledProcessError(proc.returncode, proc.args)
        if proc.stdout:
            print(proc.stdout, end="")
        if proc.stderr:
            print(proc.stderr, end="")

if not proof_only:
    compile_sequentially(instrument_shards, instrument_outdir)
    log.write(f"Checked {len(instrument_shards)} instrument shards sequentially.\n")
if not args.instruments_only:
    compile_sequentially(proofs, proof_outdir)
    log.write(f"Checked {len(proofs)} proof shards sequentially.\n")
log.close()
print("Sequential shard check completed.")
