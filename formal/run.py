########################################################################################################################
# Copyright (c) 2026 by Oliver Bruendler
# Authors: Oliver Bruendler
########################################################################################################################

########################################################################################################################
# Description
########################################################################################################################
# Runs all formal verification jobs (SymbiYosys *.sby files in test/<area>/<entity>/formal/). Every task of every
# *.sby file is executed as a separate job. Results are summarized on the console and in a JUnit XML file.
#
# Documentation: doc/Formal.md

########################################################################################################################
# Imports
########################################################################################################################

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from glob import glob

########################################################################################################################
# Constants
########################################################################################################################

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
DEFAULT_WORK_DIR = os.path.join(SCRIPT_DIR, "work")
REQUIRED_TOOLS = ["sby", "yosys", "yosys-abc"]

########################################################################################################################
# Functions
########################################################################################################################

def find_jobs():
    """
    Find all formal jobs. Returns a list of (name, sby_file, task) tuples where name is <entity>.<task>.
    """
    jobs = []
    sby_files = sorted(glob(os.path.join(ROOT_DIR, "test", "*", "*", "formal", "*.sby")))
    for sby_file in sby_files:
        entity = os.path.splitext(os.path.basename(sby_file))[0]
        result = subprocess.run(["sby", "--dumptasks", sby_file], capture_output=True, text=True, check=True)
        tasks = result.stdout.split()
        if not tasks:
            jobs.append((entity, sby_file, None))
        for task in tasks:
            jobs.append((f"{entity}.{task}", sby_file, task))
    return jobs


def run_job(job, work_dir, timeout):
    """
    Run a single formal job. Returns a dict with the result.
    """
    name, sby_file, task = job
    job_dir = os.path.abspath(os.path.join(work_dir, name))
    cmd = ["sby", "-f", "-d", job_dir, sby_file]
    if task is not None:
        cmd.append(task)
    start = time.time()
    try:
        # [files] paths in *.sby are relative to the *.sby file, sby resolves them relative to the cwd
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                                cwd=os.path.dirname(sby_file))
        output = result.stdout + result.stderr
        status_file = os.path.join(job_dir, "status")
        if os.path.isfile(status_file):
            with open(status_file, encoding="utf-8") as f:
                status = f.read().split()[0]
        else:
            status = "ERROR"
    except subprocess.TimeoutExpired as e:
        output = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        status = "TIMEOUT"
    duration = time.time() - start
    return {"name": name, "status": status, "duration": duration, "output": output, "dir": job_dir}


def write_junit(results, path):
    """
    Write results to a JUnit XML file.
    """
    suite = ET.Element("testsuite", name="formal", tests=str(len(results)),
                       failures=str(sum(r["status"] != "PASS" for r in results)))
    for r in results:
        entity, _, task = r["name"].partition(".")
        case = ET.SubElement(suite, "testcase", classname=entity, name=task or entity, time=f"{r['duration']:.1f}")
        if r["status"] != "PASS":
            failure = ET.SubElement(case, "failure", message=r["status"])
            failure.text = r["output"]
    root = ET.Element("testsuites")
    root.append(suite)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)

def read_asserts(job_dir):
    """
    Read the names of all assertions of a job (from the witness mapping of the AIGER model).
    """
    ywa = os.path.join(job_dir, "model", "design_aiger.ywa")
    if not os.path.isfile(ywa):
        return set()
    with open(ywa, encoding="utf-8") as f:
        return {".".join(path) for path in json.load(f)["asserts"]}


def summarize(results):
    """
    Summarize results per entity. Returns {entity: (proven, bounded, failing)}.
    - proven: assertions proven unbounded in all configurations (prv tasks)
    - bounded: assertions checked by a bmc task but not proven by the prv task of the same configuration
    Assertions disabled with chformal (e.g. open issues) are not counted.
    """
    entities = {}
    for r in results:
        entity, _, task = r["name"].partition(".")
        e = entities.setdefault(entity, {"failing": False, "configs": {}})
        e["failing"] |= r["status"] != "PASS"
        config, _, mode = task.rpartition("_")
        e["configs"].setdefault(config, {})[mode] = read_asserts(r["dir"])
    summary = {}
    for entity, e in entities.items():
        all_asserts = set()
        bounded = set()
        for modes in e["configs"].values():
            prv = modes.get("prv", set())
            bmc = modes.get("bmc", set())
            all_asserts |= prv | bmc
            bounded |= bmc - prv
        summary[entity] = (len(all_asserts - bounded), len(bounded), e["failing"])
    return summary


def create_badges(summary):
    """
    Upload badges (requires the GCS credentials file in the GCS_FILE environment variable).
    """
    sys.path.insert(0, os.path.join(ROOT_DIR, "sim"))
    from Badge import create_formal_badge, create_formal_version_badge
    for entity, (proven, bounded, failing) in summary.items():
        create_formal_badge(entity, proven, bounded, failing)
    create_formal_version_badge()

########################################################################################################################
# Main
########################################################################################################################

def main():
    parser = argparse.ArgumentParser(description="Run Open Logic formal verification (SymbiYosys)")
    parser.add_argument("patterns", nargs="*", default=["*"],
                        help="Job name patterns (<entity>.<task>, wildcards allowed), default: all")
    parser.add_argument("-p", "--parallel", type=int, default=os.cpu_count(), help="Number of parallel jobs")
    parser.add_argument("-l", "--list", action="store_true", help="List jobs and exit")
    parser.add_argument("--timeout", type=int, default=1800, help="Timeout per job in seconds")
    parser.add_argument("--work-dir", default=DEFAULT_WORK_DIR, help="Working directory for sby results")
    parser.add_argument("--junit", default=None, help="JUnit XML output file (default: <work-dir>/formal_results.xml)")
    parser.add_argument("--badges", action="store_true", help="Upload badges (all jobs must be selected)")
    args = parser.parse_args()

    # Check tools
    missing = [tool for tool in REQUIRED_TOOLS if shutil.which(tool) is None]
    if missing:
        print(f"ERROR: Tools not found on PATH: {', '.join(missing)} (install OSS CAD Suite, see doc/Formal.md)")
        return 1

    # Select jobs
    jobs = [job for job in find_jobs() if any(fnmatch.fnmatch(job[0], p) for p in args.patterns)]
    if args.list:
        for job in jobs:
            print(job[0])
        return 0
    if not jobs:
        print("ERROR: No formal jobs match the given patterns")
        return 1

    # Run jobs
    os.makedirs(args.work_dir, exist_ok=True)
    print(f"Running {len(jobs)} formal jobs with {args.parallel} parallel workers")
    results = []
    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        futures = [pool.submit(run_job, job, args.work_dir, args.timeout) for job in jobs]
        for future in futures:
            r = future.result()
            results.append(r)
            print(f"{r['status']:8} {r['duration']:7.1f}s  {r['name']}", flush=True)

    # Report failures
    failed = [r for r in results if r["status"] != "PASS"]
    for r in failed:
        print("\n" + "#" * 120)
        print(f"# {r['status']}: {r['name']} (details: {r['dir']})")
        print("#" * 120)
        lines = [line for line in r["output"].splitlines()
                 if any(k in line for k in ("summary:", "Assert failed", "Unreached", "ERROR", "error", "DONE"))]
        print("\n".join(lines[-30:]))

    # Summary
    junit = args.junit or os.path.join(args.work_dir, "formal_results.xml")
    write_junit(results, junit)
    summary = summarize(results)
    print("\nAssertions per entity:")
    for entity, (proven, bounded, failing) in summary.items():
        print(f"  {entity}: {proven} proven, {bounded} bounded{' (FAILING)' if failing else ''}")
    if args.badges:
        create_badges(summary)
    print(f"\n{len(results) - len(failed)} of {len(results)} formal jobs passed (JUnit: {junit})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
