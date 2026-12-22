#!/usr/bin/env python3
"""Run all development replay suites and account for their visual comparisons."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from build_english import DEVELOPMENT
from test import TESTS, TOOLS
from test_names import visual_reference


def inventory():
    suites = {}
    for script in sorted(TOOLS.glob("test*.py")):
        name = script.stem.removeprefix("test_")
        suites[script] = {
            "test": ["menus", "english-dev"],
            "descriptions": [],  # Checks the line count of each Info window.
            "weapon_status": ["weapon_status", "vision"],
            "shield_status": ["shield_status", "shield_vision", "shield_seal_slow"],
        }.get(name, [name])
    # The pilot also contributes to the combined reference built by test_names.
    expected = {p.stem for p in TESTS.glob("*.json")} - {"english-pilot", "japanese-v248"}
    actual = [ref for refs in suites.values() for ref in refs]
    if sorted(expected) != sorted(actual):
        raise ValueError(f"check suite coverage against {TESTS}: {expected ^ set(actual)}")
    sizes = {ref: len(visual_reference() if ref == "names" else
                      json.loads((TESTS / f"{ref}.json").read_text())) for ref in actual}
    return {script: sorted(sizes[r] for r in refs) for script, refs in suites.items()}


def digest():
    return hashlib.sha1(DEVELOPMENT.read_bytes()).hexdigest()


def run(script, counts, sha, folder):
    log = folder / f"{script.stem}.log"
    cmd = [sys.executable, "-B", "-u", script]
    if script.name == "test.py":
        cmd.extend([DEVELOPMENT, "--cores", "--menus"])
    if digest() != sha:
        raise ValueError("development build changed")
    with log.open("w") as stream:
        result = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT)
    if digest() != sha:
        raise ValueError("development build changed")
    observed = sorted(map(int, re.findall(r"^PASS  (\d+) rendered text regions$",
                                          log.read_text(), re.MULTILINE)))
    if result.returncode or observed != counts:
        raise ValueError(f"exit {result.returncode}, regions {observed}, expected {counts}. See {log}")
    return sum(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1, help="parallel suites (each uses up to four workers)")
    parser.add_argument("--sha1", help="require this development build")
    args = parser.parse_args()
    sha = digest()
    if args.sha1 and args.sha1 != sha:
        parser.error(f"unexpected development build {sha}")
    suites = inventory()
    folder = Path(tempfile.mkdtemp(prefix="full-", dir=DEVELOPMENT.parent))
    total = sum(map(sum, suites.values()))
    print(f"{folder}  ROM {sha}  {len(suites)} suites  {total} regions", flush=True)
    failures = []
    checked = 0
    # Start the long replays early. Keep the boot matrix and story movies in the mix.
    first = ["test", "test_guest_clears", "test_story", "test_shield_status",
             "test_fusion", "test_results", "test_weapon_status"]
    order = [TOOLS / f"{name}.py" for name in first]
    order.extend(sorted(suites.keys() - set(order), key=lambda s: (-sum(suites[s]), s)))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        jobs = {pool.submit(run, path, suites[path], sha, folder): path for path in order}
        for i, job in enumerate(as_completed(jobs), 1):
            name = jobs[job].stem
            try:
                checked += job.result()
                print(f"{i}/{len(suites)} PASS {name}  {checked}/{total} regions", flush=True)
            except (OSError, ValueError) as exc:
                failures.append(name)
                print(f"{i}/{len(suites)} FAIL {name}  {exc}", flush=True)
    if failures:
        sys.exit("Failed suites: " + ", ".join(failures))
    print(f"PASS  {len(suites)} suites  {checked} regions  ROM {sha}")


if __name__ == "__main__":
    main()
