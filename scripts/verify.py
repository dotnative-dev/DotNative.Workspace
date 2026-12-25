"""Verify the committed workspace pins locally or against GitHub."""
import argparse
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("DotNative", "DotNative.Plugins", "DotNative.Studio")


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def verify(name, remote):
    prefix = f"submodule.{name}."
    repo = f"dotnative-dev/{name}"
    for key, expected in (("path", name), ("url", f"https://github.com/{repo}.git")):
        value = git("config", "--blob", "HEAD:.gitmodules", "--get", prefix + key)
        if value != expected:
            raise ValueError(f"{name} has unexpected {key} {value}")
    entry = git("ls-tree", "HEAD", "--", name).split()
    if len(entry) != 4 or entry[:2] != ["160000", "commit"]:
        raise ValueError(f"{name} is missing its Git submodule entry")
    pin = entry[2]
    if remote:
        with urlopen(f"https://api.github.com/repos/{repo}/commits/{pin}", timeout=30) as response:
            actual = json.load(response)["sha"]
    else:
        module = ROOT / name
        if not (module / ".git").exists():
            raise ValueError(f"{name} is uninitialized. Run git submodule update --init --recursive")
        actual = git("rev-parse", "HEAD", cwd=module)
    if pin != actual:
        raise ValueError(f"{name} expected {pin}, found {actual}")
    print(f"OK {name} {pin}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remote", action="store_true", help="Check GitHub instead of local submodules")
    args = parser.parse_args()
    for component in NAMES:
        try:
            verify(component, args.remote)
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            raise SystemExit(f"Verification failed for {component}. {error}") from error
