import json
import os
from pathlib import Path
import re
import statistics
import subprocess

workspace = Path(os.environ["GITHUB_WORKSPACE"])
data = workspace / "run-data"
output = workspace / "results"
output.mkdir(exist_ok=True)
sides = ("baseline", "candidate")
binaries = {side: str(workspace / side / ".build/release/KernelMissBench") for side in sides}
environment = dict(os.environ, SWIFT_DETERMINISTIC_HASHING="1", LC_ALL="C.UTF-8")
workloads = [
    "composer-first-letter-4", "composer-first-letter-10", "composer-first-letter-50",
    "search-letter-none-10", "search-letter-four-10", "search-letter-ten-10",
    "list-search-forum-10", "list-typing-10", "change-holds-50",
    "change-misses-once-50", "change-alternates-50", "change-one-in-five-50",
    "change-always-misses-50",
]
for binary in binaries.values():
    listed = subprocess.check_output([binary, "list"], cwd=data, env=environment, text=True)
    assert set(workloads) <= {line.split("\t")[0] for line in listed.splitlines()}, listed

results = {}
for name in workloads:
    row = {side: {"hashes": [], "counts": [], "slopes": []} for side in sides}
    for repetition, side in enumerate((*sides, *reversed(sides))):
        binary = binaries[side]
        for operations in (1, 4):
            digest = subprocess.check_output([binary, "hash", name, str(operations)], cwd=data, env=environment, text=True).strip()
            assert re.fullmatch(r"[0-9a-fA-F]+", digest), (name, side, digest)
            row[side]["hashes"].append(digest)
        totals = {}
        for operations in (0, 1, 4):
            trace = output / f"callgrind-{name}-{repetition}-{operations}.out"
            subprocess.run([
                "valgrind", "--quiet", "--tool=callgrind", "--dump-line=no", "--demangle=no",
                "--aspace-minaddr=0x200000000", f"--callgrind-out-file={trace}",
                binary, "run", name, str(operations),
            ], cwd=data, env=environment, check=True)
            match = re.search(rb"^summary: (\d+)", trace.read_bytes(), re.M)
            assert match, (name, side, operations)
            totals[operations] = int(match[1])
            trace.unlink()
        assert totals[4] > totals[1] > totals[0] > 1000, (name, side, totals)
        row[side]["counts"].append(totals)
        row[side]["slopes"].append((totals[4] - totals[1]) / 3)
    assert row["baseline"]["hashes"] == row["candidate"]["hashes"], (name, row)
    assert all(r["hashes"][:2] == r["hashes"][2:] for r in row.values()), (name, row)
    baseline, candidate = [statistics.median(row[side]["slopes"]) for side in sides]
    row["instruction_delta_percent"] = (candidate / baseline - 1) * 100
    results[name] = row
    (output / "comparison.json").write_text(json.dumps(results, indent=2) + "\n")
    print(name, f"{baseline:.0f} → {candidate:.0f}: {row['instruction_delta_percent']:+.2f}%", flush=True)
