import os
from pathlib import Path
import shutil
import subprocess

workspace = Path(os.environ["GITHUB_WORKSPACE"])
reference = workspace / "reference"
telegram = workspace / "telegram"
side = os.environ["SIDE"]
assert side in {"baseline", "candidate"}
source = workspace / side
patches = workspace / "verification/verification/kernel-first-miss"
subprocess.run(["git", "apply", str(patches / "regressions.patch")], cwd=source, check=True)
if side == "candidate":
    subprocess.run(["git", "apply", str(patches / "production.patch")], cwd=source, check=True)
manifest = source / "Package.swift"
manifest.write_text(manifest.read_text() + '''
let measuredTargets: Set<String> = ["LoomCompiler", "LoomCore", "LoomCoreAnimation", "LoomGeometry", "LoomSIMD", "LoomPortableSIMD", "LoomGame", "LoomWireBytes", "LoomTiledImport", "LoomAsepriteImport", "LoomZlib"]
package.targets.removeAll { !measuredTargets.contains($0.name) }
package.products.removeAll { !measuredTargets.contains($0.name) }
package.targets.append(.executableTarget(name: "KernelMissBench", dependencies: ["LoomCompiler", "LoomCore"], path: "KernelBench"))
package.products.append(.executable(name: "KernelMissBench", targets: ["KernelMissBench"]))
package.targets.append(.testTarget(name: "KernelDocumentCacheTests", dependencies: ["LoomCompiler", "LoomCore"], path: "Tests/LoomTests", sources: ["DocumentCacheTests.swift", "FixedMeasurer.swift"]))
''')
bench = source / "KernelBench"
bench.mkdir()
text = (reference / "drivers/plain/driver.swift").read_text().replace("@testable import LoomCore", "import LoomCore")
a = text.index("func documents() throws -> [Workload]")
b = text.index("func changes() -> [Workload]")
text = text[:a] + text[b:]
text = text[:text.index('try count([Workload("leaves"')] + "try count(cases() + changes())\n"
(bench / "main.swift").write_text(text)
shutil.copyfile(reference / "drivers/Harness.swift", bench / "Harness.swift")
data = workspace / "run-data"
if data.exists():
    raise SystemExit(0)
data.mkdir()
for line in (reference / "drivers/plain/files.txt").read_text().splitlines():
    path = telegram / line.split("/", 3)[3]
    dest = data / path.name
    if path.is_dir():
        shutil.copytree(path, dest)
    else:
        shutil.copyfile(path, dest)
for name in ["cases.json", "strings.json"]:
    shutil.copyfile(reference / "drivers/plain" / name, data / name)
