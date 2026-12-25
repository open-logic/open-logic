#Usage: python3 AnalyzeCoverage.py [--badges] [--min_coverage=<percent>] [--simulator=<sim>] [--filter=<pattern>]
########################################################################################################################
# Imports
########################################################################################################################
import os
import json
from Badge import create_coverage_version_badge, create_coverage_badge, create_branch_badge
import sys
import argparse
import atexit
import fnmatch

########################################################################################################################
# Parse Arguments
########################################################################################################################
parser = argparse.ArgumentParser(description="Analyze coverage data and optionally update badges.")
parser.add_argument(
    "--badges",
    action="store_true",
    help="Update badges based on coverage data."
)
parser.add_argument(
    "--min_coverage",
    type=float,
    default=0.0,
    help="Minimum coverage percentage required (default: 0.0)."
)
parser.add_argument(
    "--simulator",
    choices=["modelsim", "nvc"],
    default="modelsim",
    help="Simulator to use for coverage analysis (default: modelsim)."
)
parser.add_argument(
    "--filter",
    default="*",
    help="Only analyze entities whose name matches this wildcard pattern, e.g. 'olo_base_*' (default: all)."
)
args = parser.parse_args()

########################################################################################################################
# Types
########################################################################################################################
class EntityModelsim:
    def __init__(self):
        self.name = None
        self.statements = None
        self.branches = 100.0 #Default 100%, if there are no branches the default is never modified

    def parse_name_line(self, line : str):
        filename = line.split("/")[-1]
        self.name = filename.split(".")[0]

    def parse_statement_line(self, line : str):
        parts = line.split()
        self.statements = float(parts[-1].replace("%", ""))

    def parse_branch_line(self, line : str):
        parts = line.split()
        self.branches = float(parts[-1].replace("%", ""))

class EntityNvc:
    def __init__(self):
        self.name = None
        self.statements = None
        self.branches = 100.0 #Default 100%, if there are no branches the default is never modified

    def parse_name_line(self, line : str):
        filename = line.split(":")[-1]
        self.name = filename.split(".")[0].strip()

    def parse_statement_line(self, line : str):
        parts = line.split(":")
        self.statements = parts[-1].split("%")[0].strip()
        if self.statements == "N.A.":
            self.statements = 100.0
            print("Warning: Statement coverage is N.A., setting to 100% for entity " + self.name)
        else:
            self.statements = float(self.statements)

    def parse_branch_line(self, line : str):
        parts = line.split(":")
        self.branches = parts[-1].split("%")[0].strip()
        # If there are no branches, the coverage is 100%
        if self.branches == "N.A.":
            self.branches = 100.0
        else:
            self.branches = float(self.branches)


########################################################################################################################
# Script
########################################################################################################################
#*** Parse Coverage File from Modelsim ***
if args.simulator == "modelsim":
    os.system("vcover report -byfile -nocomment coverage_data > coverage_report.txt")
    filename = "coverage_report.txt"
elif args.simulator == "nvc":
    filename = "nvc_coverage.txt"
else:
    raise ValueError(f"Unsupported simulator: {args.simulator}")
fd = open(filename)

entities = []
for line in fd.readlines():

    # Modelsim Parsing
    if args.simulator == "modelsim":
        if "File:" in line:
            entity = EntityModelsim()
            entity.parse_name_line(line)
        if "Branches" in line:
            entity.parse_branch_line(line)
        if "Statements" in line:
            entity.parse_statement_line(line)
            entities.append(entity)

    # NVC Parsing
    elif args.simulator == "nvc":
        if "code coverage results for:" in line:
            entity = EntityNvc()
            entity.parse_name_line(line)
        if "branch:" in line:
            entity.parse_branch_line(line)
        if "statement:" in line:
            entity.parse_statement_line(line)
            entities.append(entity)

#*** Filter entities ***
entities = [entity for entity in entities if fnmatch.fnmatchcase(entity.name, args.filter)]

#*** NVC Note (printed at the very end, also if the minimum coverage check fails) ***
if args.simulator == "nvc":
    atexit.register(print, "WARNING: NVC coverage is not yet fully reliable. Reported numbers are not always correct, "
                           "especially for large test sets.\n"
                           "         Results are mostly right when running the tests of individual entities.")

#*** Generate Output ***
print("Entity:                        Statements Branches")
for entity in sorted(entities, key=lambda e: e.name):
    #Do not show TBs
    if entity.name.endswith("_tb"):
        continue
    # Skip non OLO entities
    if not entity.name.startswith("olo_"):
        continue
    # Print coverage
    print(f"{entity.name:40}: {entity.statements:9}% {entity.branches:9}%")
    # Crate badge
    if args.badges:
        create_coverage_badge(entity.name, entity.statements)
        create_branch_badge(entity.name, entity.branches)
if args.badges:
    create_coverage_version_badge()

# Check if minimum coverage is met (after creating badges). We do
# .. not want to hide bad coverage!
for entity in entities:
    # SKip TBs
    if entity.name.endswith("_tb"):
        continue
    # Skip non OLO entities
    if not entity.name.startswith("olo_"):
        continue
    # Check coverage
    if entity.statements < args.min_coverage:
        print(f"ERROR - Statement coverage for {entity.name} is {entity.statements}, minimum is {args.min_coverage}")
        sys.exit(1)
    if entity.branches < args.min_coverage:
        print(f"ERROR - Branch coverage for {entity.name} is {entity.branches}, minimum is {args.min_coverage}")
        sys.exit(1)




