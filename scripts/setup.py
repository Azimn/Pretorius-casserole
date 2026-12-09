"""Install exact source checkouts. Never update or reset existing donor work."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
def run(*args):
    subprocess.run(args, check=True)
def main():
    lock = json.loads((ROOT / "sources.lock.json").read_text())
    for name, entry in lock["sources"].items():
        path = ROOT / ".donors" / name
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            run("git", "clone", "--no-checkout", "https://github.com/" + entry["repository"] + ".git", str(path))
            run("git", "-C", str(path), "checkout", "--detach", entry["sha"])
        actual = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
        dirty = subprocess.check_output(["git", "-C", str(path), "status", "--porcelain", "--untracked-files=no"], text=True)
        if actual != entry["sha"] or dirty:
            raise SystemExit("Refusing modified or unpinned donor: " + name)
        if name != "dialogue":
            run(sys.executable, "-m", "pip", "install", "-e", str(path))
    run(sys.executable, "-m", "pip", "install", "-e", str(ROOT))
if __name__ == "__main__":
    main()
