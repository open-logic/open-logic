---
name: olo-formal-permutations
description: Sanity check of the formal properties of an Open Logic entity by injecting bugs (mutations) into a copy of the RTL and checking that the properties detect them. Use after adding or changing formal properties.
---

## Goal

- Every assertion fails for at least one injected bug
- Realistic bugs are detected by the properties
- Report assertions that never fail (possibly too weak) and bugs that are not detected (gaps)

## Rules

- Never modify files in the repository: work on copies in the scratchpad
- One bug at a time
- Use BMC for bug finding (finds bugs in seconds), never `prove` (slow for a correct design)
- No `mcy`: too slow (2 to 9 min per configuration for a simple pipeline stage)

## Sequence

1. Read the entity files
   - `test/<area>/<entity>/formal/<entity>.psl` (list of assertions)
   - `test/<area>/<entity>/formal/<entity>.sby` (configurations, files, options)
   - RTL of the entity
2. Prepare the scratchpad directory
   - Copy all files listed in `[files]` of the `*.sby` file
   - Create `m.sby` from the entity `*.sby` file
     - `[tasks]`: one task per configuration (no `prv`/`bmc`/`cvr` split)
     - `[options]`: `mode bmc`, `depth` = depth of the `bmc` tasks (or 14)
     - `[engines]`: `smtbmc bitwuzla` (reports the names of all failing assertions)
     - `[script]`: remove `chformal` lines (all assertions active)
     - `[files]`: paths without directories (local copies)
3. Define the bugs (see [Bug Categories](#bug-categories))
   - At least one targeted bug per assertion
   - Choose the configuration in which the bug is active
4. Run all bugs with a script (see [Script](#script))
5. Check the results
   - `ERROR` instead of `FAIL`: check the log (syntax error in the bug or tool problem)
   - Bug not applied: replacement text not found exactly once
   - Assertion never failing: add a targeted bug, if still not failing the assertion is too weak or vacuous
   - Bug not detected
     - Check if the bug changes observable behavior (equivalent mutant)
     - Observable change: gap in the properties, report it
6. Prove that an assertion fails on its own (optional)
   - Engines report only the first failing assertions
   - Disable the other assertions in the local `*.psl` copy and rerun
7. Report to the user (see [Report](#report))
8. Delete the scratchpad directory

## Bug Categories

- Off-by-one: counters, addresses, size calculations, limits (`=` vs `>=`, `+ 1` missing)
- Wrong condition: `and` vs `or`, missing term, inverted signal
- Missing action: register not updated, flag not cleared, latch never set
- Reset: missing reset of a valid or state register
- Overflow: full or limit detection removed
- Protocol: valid dropped without handshake, data changed while stalled, output depending on ready
- Throughput: ready deasserted unnecessarily
- Latency: additional or missing register stage
- Feature specific: drop, skip, repeat, sizes, status signals (one bug per documented feature)

## Script

```python
import re, subprocess
src = open("<entity>.vhd.orig").read()
bugs = [
    # (name, task, original text, replacement)
    ("B01_level_on_repeat", "full_speed", "and r.RdRepeat = '0' and", "and"),
]
for name, task, a, b in bugs:
    assert src.count(a) == 1, name
    open("<entity>.vhd", "w").write(src.replace(a, b))
    r = subprocess.run(["sby", "-f", "--prefix", "w_" + name, "m.sby", task],
                       capture_output=True, text=True)
    fails = sorted(set(re.findall(r"Assert failed in \S+: (?:\S+_vu\.)?(.*)", r.stdout)))
    step = re.findall(r"failed assertion .* at +step (\d+)", r.stdout)
    print(name, task, re.findall(r"DONE \((\w+)", r.stdout), fails, step[:1], flush=True)
open("<entity>.vhd", "w").write(src)
```

- Keep the original as `<entity>.vhd.orig`, restore after the run
- Use texts that occur exactly once (include surrounding lines if needed)
- Run in the background for many bugs, one bug at a time

## Report

- Table: bug, configuration, result, failing assertions, step
- Assertions never failing
- Bugs not detected (with analysis: equivalent mutant or gap)
- Deepest counterexample step (input for the BMC depth, at least 2x)
