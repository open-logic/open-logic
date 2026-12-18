<img src="../doc/Logo.png" alt="Logo" width="400">

[Back to **Readme**](../Readme.md)

# Formal Verification

## Overview

Selected _Open Logic_ entities are formally verified in addition to being simulated. Formal verification proves
properties for all reachable states and all input sequences, instead of only for the stimuli a testbench applies.

The flow is fully open source:

- [SymbiYosys](https://github.com/YosysHQ/sby) (`sby`) drives the verification jobs
- [GHDL](https://github.com/ghdl/ghdl) with the [ghdl-yosys-plugin](https://github.com/ghdl/ghdl-yosys-plugin) reads
  the VHDL code and the properties
- [Yosys](https://github.com/YosysHQ/yosys) and the solvers (ABC PDR for proofs, Bitwuzla for covers) do the actual
  work

All tools are part of the [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build).

Properties are written in PSL (part of the VHDL-2008 standard) in separate files. Production code is not modified.
The properties are used for formal verification only, they are not evaluated in simulations.

## Formally Verified Entities

| Entity                                                  | Verified Properties                                                       |
| ------------------------------------------------------- | ------------------------------------------------------------------------- |
| [olo_base_pl_stage](./base/olo_base_pl_stage.md)        | AXI-S compliance, no data loss/duplication/reordering, throughput, latency |

## Run Formal Verification

### Prerequisites

1. Download the [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build/releases) and extract it
   - The version used in CI is defined in
     [.github/actions/setup-environment/action.yml](../.github/actions/setup-environment/action.yml)
2. Add `<oss-cad-suite>/bin` to the _PATH_ environment variable
   - Do NOT source `<oss-cad-suite>/environment`. It is not required and it replaces the Python installation used by
     the other _Open Logic_ tooling.

### Run from Commandline

Run from the repository root:

```shell
python3 formal/run.py                          # all formal jobs
python3 formal/run.py -p 4                     # 4 jobs in parallel (default: number of CPUs)
python3 formal/run.py -l                       # list all jobs
python3 formal/run.py "olo_base_pl_stage.*"    # all jobs of one entity
python3 formal/run.py "*_prv"                  # all proofs
```

Each task of each `*.sby` file is executed as a separate job named `<entity>.<task>`. Results are written to
_formal/work/_ (one directory per job) and summarized in _formal/work/formal_results.xml_ (JUnit format).

### Debug Failures

For a failing proof, `sby` writes a counterexample trace. For an unreached cover, no trace exists. The runner prints
the location of the trace, for example _formal/work/olo_base_pl_stage.rdy_s1_prv/engine_0/trace.vcd_. Open it in
GTKWave:

```shell
gtkwave formal/work/olo_base_pl_stage.rdy_s1_prv/engine_0/trace.vcd
```

The full log of each job is in _formal/work/\<job\>/logfile.txt_.

## File Structure

Formal files are located next to the testbench of the entity:

```text
test/<area>/<entity>/formal/
    <entity>.psl    -- PSL vunit: helper logic, assumptions, assertions and covers
    <entity>.sby    -- SymbiYosys file: one task per generic configuration and mode
```

Reusable checkers (see [Reusable Checkers](#reusable-checkers)) are located in _formal/vhdl/_.

The runner [formal/run.py](../formal/run.py) finds all _test/\*/\*/formal/\*.sby_ files automatically, no registration
is required.

### PSL File

The PSL file contains exactly one `vunit` bound to the architecture of the entity:

```vhdl
vunit olo_base_pl_stage_vu (olo_base_pl_stage(rtl)) {
    ...
}
```

The vunit can access all generics, ports and internal signals of the entity. It can contain VHDL declarations
(constants, signals), processes, concurrent assignments and generate statements. This is used for helper logic, for
example transaction counters.

Naming conventions:

| Prefix | Meaning                                                          |
| ------ | ---------------------------------------------------------------- |
| `a_`   | Assumption (`assume`): constraint on the inputs of the entity    |
| `p_`   | Assertion (`assert`): property that must be proven               |
| `c_`   | Cover (`cover`): scenario that must be reachable                 |

Free constants (e.g. the index of a tracked transaction) are declared using the `anyconst` attribute:

```vhdl
signal TrkIdx : unsigned(3 downto 0);
attribute anyconst : boolean;
attribute anyconst of TrkIdx : signal is true;
```

### Reusable Checkers

Checks that apply to many entities are implemented as VHDL entities in _formal/vhdl/_ and instantiated inside the vunit
of the entity under verification (once per interface). They are used for formal verification only.

| Checker                     | Purpose                                                                            |
| --------------------------- | ---------------------------------------------------------------------------------- |
| `olo_formal_axis`           | AXI4-Stream like (valid/ready) protocol: assumed for inputs, asserted for outputs  |
| `olo_formal_axis_transport` | Data integrity for entities transporting transactions 1:1 from input to output     |

**olo_formal_axis** - Generics:

| Name                   | Default | Description                                                                             |
| ---------------------- | ------- | --------------------------------------------------------------------------------------- |
| `Width_g`              | -       | Width of `Data`                                                                         |
| `IsInput_g`            | -       | `true`: Protocol is assumed (input of the entity), `false`: asserted (output)           |
| `HasReady_g`           | `true`  | `false` for interfaces without back-pressure (stability rules are not checked)          |
| `ValidLowAfterReset_g` | `false` | Assert that `Valid` is low in the cycle after reset (outputs only)                      |

Checked rules: `Valid` stays asserted and `Data` stays stable until the handshake. A cover checks that transfers
happen. Sideband signals (e.g. Last, Keep, User) are concatenated into `Data`.

**olo_formal_axis_transport** - Generics:

| Name         | Default | Description                                                               |
| ------------ | ------- | ------------------------------------------------------------------------- |
| `Width_g`    | -       | Width of `In_Data` and `Out_Data`                                         |
| `Capacity_g` | -       | Maximum number of transactions the entity can hold (in flight)            |

Checked rules: never more than `Capacity_g` transactions in flight (also detects outputs without inputs) and no data
loss, duplication or reordering (a transaction with an index chosen freely by the solver is tracked from input to
output). A cover checks that `Capacity_g` transactions in flight is reachable.

The checker only applies to entities that output every input transaction unchanged (e.g. pipeline stages, FIFOs).
Entities that convert widths or drop data need their own properties.

Example (from _olo_base_pl_stage.psl_):

```vhdl
i_out : entity work.olo_formal_axis
    generic map (
        Width_g              => Width_g,
        IsInput_g            => false,
        HasReady_g           => UseReady_g,
        ValidLowAfterReset_g => Stages_g > 0
    )
    port map (
        Clk   => Clk,
        Rst   => Rst,
        Valid => Out_Valid,
        Ready => Out_Ready,
        Data  => Out_Data
    );
```

Checker files must be added to the `[files]` section and the `ghdl` command of the `*.sby` file (before the `*.psl`
file).

Rules for writing checkers:

- Properties are written as `-- psl` comments, because VSG cannot parse native PSL statements. Checkers are linted
  like all other VHDL files.
- VSG cannot determine the indentation of comments that are not followed by a statement (e.g. at the end of a
  generate statement). Disable the rule locally using `-- vsg_off comment_010` and `-- vsg_on comment_010`.
- GHDL interprets every comment starting with `psl` (case insensitive) as PSL code. Do not start normal comments with
  the word "PSL".

### SBY File

Each generic configuration is verified in two modes:

- `prv` (`mode prove`): proves all assertions for all reachable states (unbounded proof, ABC PDR)
- `cvr` (`mode cover`): checks that all covers are reachable. This detects vacuous proofs (e.g. assumptions that are
  too strong).

Tasks are named `<configuration>_<mode>` and tagged with the configuration and the mode:

```text
[tasks]
rdy_s1_prv rdy_s1 prv
rdy_s1_cvr rdy_s1 cvr

[options]
prv: mode prove
cvr: mode cover
cvr: depth 20

[engines]
prv: abc pdr
cvr: smtbmc bitwuzla

[script]
plugin -i ghdl
rdy_s1: ghdl --std=08 -fpsl -gWidth_g=4 -gUseReady_g=true -gStages_g=1 <vhdl-files> <entity>.psl -e <entity>
prep -top <entity>

[files]
../../../../formal/vhdl/olo_formal_axis.vhd
../../../../src/base/vhdl/olo_base_pkg_attribute.vhd
...
```

Paths in the `[files]` section are relative to the `*.sby` file. Use small data widths (e.g. 4 bits) where the data
width does not affect the control logic. This keeps proofs fast.

## Writing Properties

### Rules

The following rules are based on limitations of the GHDL PSL implementation (OSS CAD Suite 2026-12-17):

- **Only one vunit per entity.** If multiple vunits are bound to the same entity, GHDL silently uses only the last one.
- **No `inherit`.** Inheriting vunits crashes GHDL.
- **Use generate statements for generic-dependent properties.** Do not guard properties with generics in the
  property expression (e.g. `always UseReady_g -> ...`). GHDL generates a cover for the left side of every
  implication (vacuity check). A guard that is false for a configuration makes this cover unreachable and the `cvr`
  task fails. Use `g_xxx : if <condition> generate ... end generate;` inside the vunit instead.
- **Repetition counts and `prev()` depths must be locally static.** Generics are not allowed (e.g. `[*Stages_g]`).
  Use helper counters or shift registers in the vunit instead.
- **Reset in the first cycle.** Use `a_rst : assume Rst;` (without `always`, the assumption applies to the first
  cycle only).
- **Only safety properties.** Liveness properties (e.g. `eventually!`) are not supported reliably. Express progress as
  bounded properties (e.g. "In_Ready is asserted after N cycles of Out_Ready").

### Typical Properties

- **Protocol compliance** of outputs (e.g. AXI-S: Valid and Data stable until handshake), assuming protocol compliant
  inputs: use `olo_formal_axis`
- **Data integrity** (no loss, duplication or reordering) and **level bounds**: use `olo_formal_axis_transport` where
  applicable, otherwise follow the same principle (count input and output transactions, track the data of one
  transaction with a freely chosen index using the `anyconst` attribute)
- **Throughput and latency** using helper counters in the vunit

### Sanity Check

A passing proof is only meaningful if the properties are able to detect bugs. When adding formal verification for an
entity:

1. Make sure all covers are reachable (`cvr` tasks pass)
2. Inject a bug into the production code (temporarily) for every assertion and check that the proof fails with a
   counterexample
