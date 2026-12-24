import json
import os
from pathlib import Path
import re
import subprocess
import time

workspace = Path(os.environ["GITHUB_WORKSPACE"])
source = workspace / "source"
data = workspace / "run-data"
output = workspace / "results"
output.mkdir(exist_ok=True)
binary = str(source / ".build/release/KernelMissBench")
environment = dict(os.environ, SWIFT_DETERMINISTIC_HASHING="1", LC_ALL="C.UTF-8")
workloads = ["search-letter-none-10", "search-letter-four-10", "search-letter-ten-10", "list-search-forum-10", "composer-first-letter-10", "list-typing-10", "change-holds-50", "change-misses-once-50", "change-alternates-50", "change-one-in-five-50", "change-always-misses-50"]
listed = subprocess.check_output([binary, "list"], cwd=data, env=environment, text=True)
known = {line.split("\t")[0] for line in listed.splitlines()}
assert set(workloads) <= known, set(workloads) - known
results = {"side": os.environ["SIDE"], "workloads": {}}
for name in workloads:
    entry = {"process_seconds_including_setup": [], "hashes": [], "instructions": []}
    for _ in range(5):
        begin = time.perf_counter()
        digest = subprocess.check_output([binary, "hash", name, "3"], cwd=data, env=environment, text=True).strip()
        entry["process_seconds_including_setup"].append(time.perf_counter() - begin)
        entry["hashes"].append(digest)
    assert len(set(entry["hashes"])) == 1, (name, entry["hashes"])
    entry["instruction_samples"] = []
    for iteration in range(2):
        totals = {}
        for operations in [0, 1, 4]:
            counts = output / f"callgrind-{name}-{iteration}-{operations}.out"
            subprocess.run(["valgrind", "--quiet", "--tool=callgrind", "--dump-line=no", "--demangle=no", "--aspace-minaddr=0x200000000", f"--callgrind-out-file={counts}", binary, "run", name, str(operations)], cwd=data, env=environment, check=True)
            match = re.search(r"^summary: (\d+)", counts.read_text(), re.M)
            assert match and int(match[1]) > 1000, name
            totals[operations] = int(match[1])
        entry["instruction_samples"].append(totals)
        assert totals[4] > totals[1] > totals[0], (name, totals)
        entry["instructions"].append((totals[4] - totals[1]) / 3)
    results["workloads"][name] = entry
    (output / "measurements.json").write_text(json.dumps(results, indent=2))
    print(name, entry["instructions"], flush=True)
