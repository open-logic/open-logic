---
name: olo-formal-check
description: Add formal verification (SymbiYosys, GHDL, PSL) to an Open Logic entity. Properties are derived from the documentation, code-derived behavior is classified together with the user. Use when asked to formally verify an entity.
---

## Inputs

- Entity name (ask if not given)
- Read first: [doc/Formal.md](../../../doc/Formal.md), existing examples in `test/base/olo_base_pl_stage/formal/` and
  `test/base/olo_base_fifo_packet/formal/`

## Workflow

### 1. Setup

1. Check OSS CAD Suite is on the `PATH` (`sby`, `yosys`, `ghdl`)
   - Not available: download the release pinned in `.github/actions/setup-environment/action.yml` into the scratchpad
   - Add only `<oss-cad-suite>/bin` to the `PATH`, never source `environment`
2. Read the entity documentation `doc/<area>/<entity>.md` completely
3. Read only the entity declaration of the RTL (generics, ports, used packages and sub-entities)
   - Do NOT read the architecture yet (avoids deriving properties from the code)
4. Check that GHDL can synthesize the entity (all relevant generic configurations)
   - `yosys -p "plugin -i ghdl; ghdl --std=08 -frelaxed -fpsl -g<Generic>=<Value> <files> -e <entity>; prep"`

### 2. Properties from the Documentation

1. List every documented behavior and keep the doc passage for each
2. Use the reusable checkers for all valid/ready interfaces (see [Reusable Checkers](#reusable-checkers))
3. Write a reference model in the vunit where needed (see [Modeling](#modeling))
4. Write the properties, mark each with its source:
   - `-- Source: Doc` (documentation)
   - `-- Source: AXI-S` (protocol standard)
5. Add covers for all documented scenarios (one cover per feature)
6. Choose configurations covering all generic modes (see [Configurations](#configurations))
7. Write the `*.sby` file (see [SBY File](#sby-file))

### 3. Run and Debug

1. Run `python3 formal/run.py "<entity>.*"`
2. Analyze every failure with the counterexample (see [Debugging](#debugging))
   - Error in the property or model: fix the property
   - Doc-derived property fails on the code: collect as contradiction for step 5, do NOT adapt the property
3. Make all covers reachable
   - Unreachable cover of a generic-dependent property: move it into a `generate` block
   - Unreachable cover of a documented scenario: collect as contradiction for step 5

### 4. Candidates from the Code

1. Now read the architecture
2. Collect behavior that is relevant for users but not documented, examples:
   - Exact latencies, timing of status signals
   - Behavior for corner cases (inputs between transactions, generic value 0, ...)
   - Guarantees such as "no back-pressure while dropping"
3. Collect structural guarantees that properties cannot check (e.g. "registered outputs")

### 5. Summary and Classification (Maintainer, with the user)

1. Maintainer pre-classification (see [Roles](#roles))
   - Read `formal/decisions.md` (if it exists) and the docs and property tables of sibling entities
     (same area, same kind of interface)
   - Pre-classify every contradiction and every code-derived candidate as A, B, C or "ask"
   - A and C only if a rule in `formal/decisions.md` or a sibling entity clearly applies, name the rule
   - B, a conflict with an earlier decision and an ambiguous doc passage are always "ask"
2. Present a table of all doc-derived properties
   - Columns: property, doc passage (quote), checked (unbounded / bounded)
   - Ask the user to review the interpretation of the doc
3. Present the pre-classified A and C items in one table (item, class, applied rule), the user may overrule any row
4. For every item classified "ask", ask the user one by one (AskUserQuestion)
   - Contradiction: show the counterexample as cycle table, options: doc wrong (fix doc, like A), code wrong (B),
     unspecified (C)
   - Code-derived candidate: show code location and an example, options: A, B, C (see
     [Classification](#classification))
   - Show the maintainer's recommendation and its reason
   - Unattended run: append the question to `formal/questions.md` instead, mark the entity blocked, never guess
5. Look for reuse (see [Reuse](#reuse))
6. Append every decision to `formal/decisions.md` (see [Decisions Log](#decisions-log))
7. List what is not checked (structural guarantees, timing, resources)

### 6. Apply the Decisions

- A: extend the doc, write the property with `-- Source: Doc`
- B: open a GitHub issue (see [GitHub Issue for B](#github-issue-for-b)), write the property for the correct behavior,
  remove it temporarily with `chformal` and a comment referencing the issue
- C: check only the documented envelope (e.g. "latency 0 or 1 cycles"), never the current exact behavior
- Doc wrong: fix the doc, keep the property

### 7. Review and Sanity Check (Reviewer)

1. Independent review of the properties in a fresh context (see [Roles](#roles))
   - Every documented behavior has a property and the property matches the quoted doc passage
   - Every assumption is justified by the doc or the protocol standard
   - No property is vacuous (see [Covers and Vacuity](#covers-and-vacuity))
2. Use the skill `olo-formal-permutations`
3. Every assertion must fail for at least one injected bug
4. Findings go back to the engineer, the reviewer does not edit the properties

### 8. Consistency Check (Maintainer)

1. Compare with the other formally verified entities
   - Level of detail of the doc additions (is something documented here that is deliberately left open elsewhere?)
   - Property naming, `-- Source:` markers and the property table in `doc/Formal.md`
   - Handling of the same situation (e.g. latency, drop, reset) in sibling entities
2. Check for reuse (see [Reuse](#reuse))
3. Inconsistency: fix it, or log a new rule in `formal/decisions.md` if the difference is intended

### 9. Finish

1. Update [doc/Formal.md](../../../doc/Formal.md)
   - Entry in the table of formally verified entities
   - Property table: property, description, source, checked (unbounded / bounded)
2. Add the formal badge to the entity doc, after the issues badge
   - Copy the line from `doc/base/olo_base_fifo_packet.md`, replace the entity name
   - Check the counts printed by `formal/run.py` ("Assertions per entity")

3. Run all formal jobs: `python3 formal/run.py -p 4`
4. Lint: VSG for changed `formal/vhdl/*.vhd`, markdownlint for changed `*.md`
5. Commit (author is the human developer, no co-authorship), push, check the `Formal-Check` workflow
6. Report to the user: runtime per job, bounded properties, open issues, not checked behavior

## Roles

The workflow is run by three roles. Batch mode across the library (orchestrator, ledger, usage budget) is described in
[formal/multi-agent-plan.md](../../../formal/multi-agent-plan.md).

| Role                  | Steps         | Task                                                                          |
| --------------------- | ------------- | ----------------------------------------------------------------------------- |
| Verification engineer | 1-4, 6, 9     | Properties from the doc, runs, debugging, collects contradictions and gaps    |
| Maintainer            | 5, 8          | Classifies A/B/C consistently, guards consistency and reuse across entities   |
| Reviewer              | 7             | Independent review (fresh context) and mutation gate                          |

- Run each role as a subagent if the Agent tool is available, otherwise as a separate pass with its own instructions
  and without the reasoning of the previous role
- The reviewer should use a different (or stronger) model than the engineer if available, a fresh context and an
  adversarial brief (find what the properties fail to prove) matter more than the model
- Roles exchange results through files, not through each other
- The maintainer decides A and C only where a logged rule applies, B always goes to the user (it opens a GitHub issue)
- The same roles run when formal checks are added for a new entity

## Reuse

The maintainer looks for parts that should be shared instead of written again per entity, like
`olo_formal_axis` for valid/ready interfaces (see [Reusable Checkers](#reusable-checkers)).

- An existing checker applies but the entity does not use it: use it
- The same property pattern or model part appears in two or more entities, or is clearly generic (protocol rules,
  handshake behavior, level counting, status flag rules): propose a new reusable checker in `formal/vhdl/`
- Copied code between `*.psl` files is a reuse candidate
- Record candidates in the section "Reuse candidates" of `formal/decisions.md` (pattern, entities, proposal)
- A new checker used only by the current entity is part of the entity work
- Changing or adding a checker that other entities use, or moving their properties onto it, is a refactoring:
  propose it to the user, never do it alone, and rerun the formal jobs of all affected entities afterwards

## Decisions Log

`formal/decisions.md` keeps the decisions consistent across entities and sessions. Create it if it does not exist.
The maintainer reads it before every classification and appends to it afterwards.

- One entry per decision: rule (general wording), class (A, B or C), rationale, entity and date of the first decision
- Write the rule so that it applies to other entities (e.g. "Exact latency is C, document only the envelope")
- Never delete an entry, a changed rule is a new entry that references the old one
- A situation that conflicts with an entry is a question for the user

## Classification

| Option | Meaning                        | Action                                                |
| ------ | ------------------------------ | ----------------------------------------------------- |
| A      | Correct, missing in the doc    | Extend the doc, check the behavior                    |
| B      | Wrong                          | GitHub issue, property for correct behavior, disabled |
| C      | Unspecified, may change        | Do not document, do not check the exact behavior      |

## GitHub Issue for B

- The user answering B is the approval to open the issue
- Labels
  - `potential-bug` (not `confirmed-bug`, confirmation requires a reproduction in simulation)
  - Entity label (e.g. `olo_base_fifo_packet`), create it if missing:
    `gh api repos/open-logic/open-logic/labels -f name=<entity>`
- Create: `gh api repos/open-logic/open-logic/issues -f title="<entity>: <short description>" -f body=@<file>
  -f "labels[]=potential-bug" -f "labels[]=<entity>"`
- Body sections
  - Description: expected behavior (doc quote) and observed behavior
  - How it was identified: formal verification, property name, configuration (generics)
  - How to reproduce: branch, command (`python3 formal/run.py "<entity>.<task>"`), counterexample as cycle table
  - Suggested simulation test case
  - Footer: `---` and `_Generated by [Claude Code](https://claude.ai/code)_`
- In the `*.sby` file (same for `bmc`)
  - Comment line: `# Disabled until fixed: Issue #<n>`
  - Next line: `prv: chformal -assert -remove */*vu.<property>`

## File Structure

- `test/<area>/<entity>/formal/<entity>.psl`: one vunit, helper logic, assumptions, assertions, covers
- `test/<area>/<entity>/formal/<entity>.sby`: tasks per configuration and mode
- `formal/vhdl/`: reusable checkers
- No registration required, `formal/run.py` finds all `test/*/*/formal/*.sby`

## PSL Rules (GHDL Limitations)

- Exactly one vunit per entity: GHDL silently ignores all but the last vunit bound to an entity
- No `inherit`: crashes GHDL
- Generic-dependent properties go into `generate` blocks inside the vunit
  - Never guard with generics in the expression (`always UseReady_g -> ...`)
  - Reason: GHDL creates a vacuity cover for each implication, an unreachable guard fails the `cvr` task
- Repetition counts (`[*N]`) and `prev(x, N)` depths must be locally static: use helper counters instead
- The vunit shares the namespace of the bound architecture: no duplicate names (e.g. constants of the RTL)
- Never start a normal comment with "PSL": GHDL parses it as PSL code
- Packages: context clause before `vunit` (`library work; use work.olo_base_pkg_string.all;`)
- Do not mix `boolean` and `std_logic` in one PSL expression: use `std_logic` helper signals
- Reset: `a_rst : assume Rst;` (first cycle only), guard assertions with `not Rst`
  - Registers are arbitrary in the reset cycle
- Only safety properties, express progress as bounded properties (helper counters)
- Free constants: `attribute anyconst of <signal> : signal is true;`
- Naming: `a_` assume, `p_` assert, `c_` cover, `x_` temporary (never commit)

## Reusable Checkers

- `olo_formal_axis`: valid/ready protocol (Valid and Data stable until handshake)
  - `IsInput_g=true`: assumed (input of the entity), `false`: asserted (output)
  - `HasReady_g=false` for interfaces without back-pressure
  - `ValidLowAfterReset_g=true` for registered outputs
  - Sideband signals (Last, Keep, ...) concatenated into `Data`
- `olo_formal_axis_transport`: 1:1 data integrity and level bound (`Capacity_g`)
  - Only for entities outputting every input transaction unchanged
- Writing new checkers
  - Properties as `-- psl` comments (VSG cannot parse native PSL)
  - `-- vsg_off comment_010` / `-- vsg_on comment_010` around comment-only blocks
  - Architecture name `sim`

## Modeling

- Track one transaction with free indices (`anyconst`), e.g. packet index and beat index
  - Record data at the input, compare at the output
  - Clear the tracking state when the index is reused (e.g. after drops)
  - Bypass for zero latency (input and output of the tracked item in the same cycle)
- Count input and output transactions, level = difference
  - Counter width: no wrap within the maximum level, as small as possible (proof runtime)
  - Saturating counters for unbounded values
- Model every side condition as `std_logic` helper signal (handshakes, drop, skip, ...)
- Use the documentation for the model, never copy conditions from the RTL

## Configurations

- One task group per generic mode (feature sets, optimizations, special values from the doc)
- Small sizes: data width 1 is sufficient for data-independent designs, depth 4
- String generics: `-gFeatureSet_g=DROP_ONLY`
- `olo_base_ram_sdp` and other shared-variable RAMs: GHDL option `-frelaxed`

## SBY File

```text
[tasks]
<cfg>_prv <cfg> prv
<cfg>_bmc <cfg> bmc
<cfg>_cvr <cfg> cvr

[options]
prv: mode prove
bmc: mode bmc
bmc: depth 14
cvr: mode cover
cvr: depth 30

[engines]
prv: abc pdr
bmc: abc bmc3
cvr: smtbmc bitwuzla

[script]
plugin -i ghdl
<cfg>: ghdl --std=08 -frelaxed -fpsl -gWidth_g=1 <files> <entity>.psl -e <entity>
prep -top <entity>
flatten
prv: chformal -assert -remove */*vu.<slow_property>

[files]
../../../../formal/vhdl/olo_formal_axis.vhd
../../../../src/<area>/vhdl/<file>.vhd
<entity>.psl
```

- `flatten` is required for designs with RAMs (otherwise solver errors about undefined signals)
- `bmc` task only if some properties do not converge unbounded

## Bounded vs Unbounded

1. Run `prv` with all properties and a timeout (e.g. 600 s)
2. Per-property status: `sby --statusfmt csv formal/work/<entity>.<cfg>_prv` (from the `*.sby` directory)
3. Properties not proven: remove from `prv` with `chformal`, check them in `bmc` only
4. BMC depth
   - At least 2x the deepest counterexample of injected bugs
   - Runtime grows exponentially with depth (example: 12 steps 9 s, 17 steps 9 min), measure it
5. Target: each job below about 1 min, entity below about 2 min wall time on 4 cores
6. Learnings
   - Removing hard properties from `prv` speeds up the remaining ones massively
   - `aiger rIC3` gives one result for all properties (no partial results), did not help
   - Data integrity through RAMs typically does not converge unbounded (RAM content not visible to the vunit)

## Covers and Vacuity

- GHDL creates a cover for the antecedent of every implication (`<property>.cover`)
- An unreachable antecedent means the property is vacuous: fix it, never ignore it
- `p : assert always {a[*2]} |-> not a` style properties have unreachable antecedents by construction
- Measuring bounds (latencies) with temporary `x_` covers is allowed, but the result is code-derived (classify it)

## Debugging

- Counterexample: `formal/work/<job>/engine_0/trace.vcd` (GTKWave)
- Cover traces: `formal/work/<job>/engine_0/trace<n>.vcd`
- Cycle table for reports: parse the VCD, one row per clock cycle (every 10 time units), top-level signals only
- With `abc`, the last step of a counterexample is incomplete (outputs not evaluated)
- `abc bmc3` may crash converting a counterexample (`yosys-witness` AssertionError): rerun with `smtbmc bitwuzla`

## Not Checkable with Properties

- Structural guarantees (e.g. "all outputs registered", "no combinational path from Ready to Ready")
- Timing, resources, clock domain crossings (multi-clock designs not supported yet)
- List them in the summary to the user
