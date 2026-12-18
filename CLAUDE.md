# CLAUDE.md

Guidance for AI coding agents working in this repository.

_Open Logic_ is a VHDL library of FPGA building blocks (areas: `base`, `axi`, `intf`, `fix`, `ft`), usable from both
VHDL and Verilog. Sources live in `src/<area>/vhdl`, testbenches in `test/<area>/<entity>`, documentation in
`doc/<area>`.

## Conventions

**Read [doc/Conventions.md](./doc/Conventions.md) before writing or modifying any code.** It is the authoritative
source for naming (entities, ports, generics `_g`, constants `_c`, variables `_v`, types `_t`), file structure,
comment banners and coding style. Additional references:

- [Contributing.md](./Contributing.md) - contribution workflow, branch naming, PR rules.
- [doc/HowTo.md](./doc/HowTo.md) - detailed instructions for all tooling described below.
- [doc/fix/olo_fix_principles.md](./doc/fix/olo_fix_principles.md) - concepts behind the `olo_fix` area.
- [doc/ft/olo_ft_principles.md](./doc/ft/olo_ft_principles.md) - concepts behind the `olo_ft` (fault-tolerance)
  area (SECDED ECC, error injection, error status flags).
- `.claude/skills/olo-fix-new-entity/` - step-by-step skill for adding a new `olo_fix` entity.
- For Headers, NEVER add "all rights reserved" (it is in conflict with the license of this repository).
- NEVER add "Co-Authorship" for AI tools in Commit Messages. The Author still is the human developer.
- Whenever you suspect I instructed you wrong or you see a CLEARLY better approach, raise it immediately.

Every new entity needs: production code, a self-checking VUnit testbench, documentation in `doc/<area>` and a link
from [doc/EntityList.md](./doc/EntityList.md).

## VHDL Code (`*.vhd`)

- Do limit the entity descriptions in file-headers to 1-2 sentences. Detailed descriptions are provided
  in the documentation that's linked from the header.
- Write code in two-process method (with a record for registers and combinatorial/sequential process)
  - Exceptions: Very simple entities, code that clearly belongs to component instantiations goes there
- Prefer shorthand conversions from Open Logic packages over nested `numeric_std` conversions.
  - Example: use `fromUslv()` instead of `to_integer(unsigned(...))` for conversions from `std_logic_vector`.
  - Example: use `toUslv()` instead of `std_logic_vector(to_unsigned(...))` for conversions to `std_logic_vector`.

## Fixed-Point Code (`olo_fix`)

**All arithmetic in `olo_fix` components must be done through `olo_fix` entities or `en_cl_fix_pkg` functions -
never with plain `ieee.numeric_std` `signed`/`unsigned` arithmetic.**

- Prefer instantiating existing entities (`olo_fix_add`, `olo_fix_sub`, `olo_fix_mult`, `olo_fix_madd`,
  `olo_fix_resize`, `olo_fix_round`, `olo_fix_saturate`, `olo_fix_limit`, ...) over writing custom RTL.
- In VHDL-only code paths, `cl_fix_*` functions from `work.en_cl_fix_pkg` (`cl_fix_add`, `cl_fix_mult`,
  `cl_fix_resize`, `cl_fix_add_fmt`, `cl_fix_width`, ...) are the alternative. Both are fully supported.
- Formats, rounding and saturation are passed as strings on generics (e.g. `"(1,8,23)"`, `"Trunc_s"`, `"Sat_s"`)
  so that entities remain instantiable from Verilog. Convert with `cl_fix_format_from_string()` /
  `to_string()` inside the architecture.
- `numeric_std` conversions are acceptable only for non-arithmetic purposes, e.g. `fromUslv(Addr)` for table/RAM
  addressing.

Rationale: doing the math in `olo_fix`/`en_cl_fix` keeps the VHDL bit-true against the Python model in
`src/fix/python/olo_fix`, and keeps rounding/saturation behaviour consistent across the library.

Each `olo_fix` entity has a bit-true Python model in `src/fix/python/olo_fix/` with unit tests in
`src/fix/python/tests/`, and a cosim script in `test/fix/<entity>/cosim.py`. Keep the VHDL and the Python model in
sync; the testbenches compare against the model.

## Running Python Unit Tests

The `olo_fix` Python models are tested with pytest. From the repository root:

```shell
python3 -m pytest src/fix/python/tests/                  # all model tests
python3 -m pytest src/fix/python/tests/test_olo_fix_sin.py -v   # a single model
```

CI additionally reports coverage; **100% statement coverage of the Python models is required**:

```shell
python3 -m pytest src/fix/python/tests/ --cov=src/fix/python/olo_fix --cov-report=term-missing
```

Note: `--cov` occasionally fails to collect locally (scipy reload interaction). If that happens, run plain
`pytest` and check coverage in CI.

## Running Simulations

Simulations are VUnit based. Prerequisites: `pip3 install vunit_hdl` plus a simulator on the `PATH`
(GHDL by default, Questasim for coverage). Run from the `sim` directory:

```shell
python3 run.py                 # all tests, GHDL (default)
python3 run.py --nvc           # NVC
python3 run.py --modelsim      # Modelsim/Questasim
python3 run.py -p 16           # 16 threads, much faster
python3 run.py "*olo_fix_sin*" # filter by test-name pattern
python3 run.py <testcase> --gui  # open waveforms (GTKWave for GHDL/NVC)
```

New testbenches must be registered in `sim/test_configs/olo_<area>.py`. New entities also need an entry in
`tools/inference_test/yaml/<area>.yml`.

Code coverage (Questasim only):

```shell
python3 run.py --modelsim --coverage
python3 ./AnalyzeCoverage.py
```

## Running Formal Verification

Selected entities are formally verified with the OSS CAD Suite (SymbiYosys + GHDL plugin + Yosys). Properties are PSL
vunits in `test/<area>/<entity>/formal/<entity>.psl`, jobs are defined in `test/<area>/<entity>/formal/<entity>.sby`.
Details and rules in [doc/Formal.md](./doc/Formal.md). Prerequisite: `<oss-cad-suite>/bin` on the `PATH` (do not source
its `environment` script). From the repository root:

```shell
python3 formal/run.py                        # all formal jobs
python3 formal/run.py "olo_base_pl_stage.*"  # one entity
```

Key GHDL PSL limitations (details in doc/Formal.md): only one vunit per entity (others are silently ignored), no
`inherit`, generic-dependent properties go into `generate` blocks inside the vunit, repetition counts and `prev()`
depths must be locally static, the vunit shares the namespace of the bound architecture (no duplicate names). Never
start a normal comment with "PSL" (GHDL parses it as PSL code). After adding properties, inject bugs temporarily to
verify every assertion can fail.

Properties that do not converge unbounded in reasonable time (e.g. data integrity through RAMs) are removed from the
`prv` task with `chformal` and checked by a bounded `bmc` task only. Document which properties are bounded in
doc/Formal.md.

Reusable checkers in `formal/vhdl/` (instantiated inside the vunit): `olo_formal_axis` (valid/ready protocol, assumed
for inputs, asserted for outputs) and `olo_formal_axis_transport` (1:1 data integrity and level bound). Use them for
every valid/ready interface before writing entity-specific properties.

## Running the Linter

VHDL is linted with [VSG](https://github.com/jeremiah-c-leary/vhdl-style-guide). The **exact** version matters:

```shell
pip3 install vsg==3.27
```

Both production code and testbenches must lint clean (no errors, no warnings) - CI enforces this.

```shell
python3 lint/script/script.py            # all files
python3 lint/script/script.py --debug    # file by file, stop at first error
```

Single file:

```shell
vsg -c lint/config/vsg_config.yml -f <path-to-file>
# VUnit verification components (test/tb) use an additional overlay:
vsg -c lint/config/vsg_config.yml lint/config/vsg_config_overlay_vc.yml -f <path-to-file>
```

VSCode tasks _Run VSG Lint_, _Run VSG Lint - All Files_ and _Run VSG Lint - VC_ are preconfigured in
`.vscode/tasks.json`.

Markdown is linted too (`.markdownlint.json`, max line length 120):

```shell
npx markdownlint-cli2 --config .markdownlint.json "**/*.md"
```

## Resource Consumption Assessment

Ground Rule: NEVER run synthesis and resource optimizations without asking the user first. They consume time. Only
consider doing so when you already suspect resource issues or if the user asks for it explicitly.

Resource usage (LUTs/ALMs, registers, RAM, DSP) is assessed by synthesizing entities with the inference test tool in
`tools/inference_test` (details in [tools/inference_test/inference_test.md](./tools/inference_test/inference_test.md)).
The synthesis tools must be installed and on the `PATH`. Run from `tools/inference_test`:

```shell
python3 ./InferenceTest.py --entity=<entity> --yml ./yaml/<area>.yml --tool=<tool>   # one entity
python3 ./InferenceTest.py --entity=<entity> --config=<config> --yml ./yaml/<area>.yml --tool=<tool>
python3 ./InferenceTest.py --yml ./yaml/<area>.yml --tool=<tool> --check-coverage    # all entities of an area
```

Supported tools: `vivado`, `quartus`, `gowin`, `efinity`, `libero`, `cologne`. A resource table is printed per
configuration; results are also written to `tools/inference_test/results/`.

- Configurations (generics, `in_reduce`/`out_reduce`, `omitted_ports`) are defined in `yaml/<area>.yml`. To assess a
  specific generics combination, add a configuration there (keep it if it adds value, otherwise remove it again).
- To find out _where_ resources are used, inspect the reports of the last run in `tools/inference_test/project/`
  (e.g. for Quartus `tutorial_prj.fit.rpt`, section _DSP Block Details_, and `tutorial_prj.map.rpt` for the
  per-hierarchy utilization).
- Default generics apply to everything not set in the YAML (e.g. gain correction enabled by default). Check them
  before interpreting unexpected numbers.
- When optimizing, compare the numbers before and after the change and report both.

## Before Declaring a Task Complete

1. Simulations pass (`sim/run.py`).
2. VSG lint clean for production code and testbenches.
3. Python unit tests pass with 100% statement coverage (for `olo_fix` changes).
4. Formal verification passes (`formal/run.py`) for entities with formal properties.
5. Documentation added/updated and linked from [doc/EntityList.md](./doc/EntityList.md).

## Style Notes

- Never use em-dashes in code, comments or documentation.
- Use UTF-8 characters only.
- VSG rejects identifiers with three or more consecutive uppercase letters (`SigIqFile_c`, not `SigIQFile_c`).
- Section comment banners are 99 characters wide in total, so dashes must be shortened inside indented blocks
  (e.g. 4 spaces + 95 dashes inside a `generate`).
