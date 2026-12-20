# Multi-Agent Formal Verification Plan

## Goal

Formally verify all Open Logic entities component by component, and use the same roles when a new entity gets
formal checks. The single-entity workflow is defined by the skills
[olo-formal-check](../.claude/skills/olo-formal-check/SKILL.md) and
[olo-formal-permutations](../.claude/skills/olo-formal-permutations/SKILL.md). This plan adds the roles around them
and the batch mode across the library. If this plan and a skill disagree, the skill wins and this plan is fixed.

## Roles

| Role                  | Job                                                                                         | Skill steps                         |
| --------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------- |
| Orchestrator          | Walks the library bottom-up, keeps the status ledger, runs batches, resumes after a pause   | None (batch mode only)              |
| Verification engineer | One per entity. Properties from the doc, runs, debugging, collects contradictions and gaps  | `olo-formal-check` steps 1-4, 6, 9  |
| Maintainer            | One logical role for the whole library. Classifies A/B/C consistently, guards consistency   | `olo-formal-check` steps 5 and 8    |
| Reviewer              | Independent check of the properties (fresh context) plus the mutation gate                  | `olo-formal-check` step 7           |

Rules:

- The engineer never reads the architecture before the doc-derived properties exist (skill step 1.3 and 4.1).
- Properties come from the documentation, never from the code. Code-derived behavior is only classified (A/B/C).
- The reviewer does not see the engineer's reasoning, only the doc, the properties, and the RTL.
- Roles do not talk to each other directly. They exchange results through files (see [State](#state)).

### Maintainer

Consistency is kept by a persisted decisions log, not by one long-lived agent (agent memory degrades as the context
fills and is lost at the end of a session). Every maintainer call reads the log and appends to it.

The maintainer does three jobs for every entity, including new entities:

1. **Classification (skill step 5).** Pre-classify every contradiction and code-derived candidate as A, B or C
   (see the classification table in the skill), by comparing with:
   - the decisions log (same question decided before)
   - sibling entities (level of doc detail, what they document, what they leave open)
2. **Consistency check (skill step 8).** Check the doc additions, the property table in `doc/Formal.md` and the
   property naming against other verified entities.
3. **Reuse (skill steps 5 and 8).** Find property patterns and model parts that repeat across entities or are
   generic (e.g. AXI-S rules), and propose reusable checkers in `formal/vhdl/`. Candidates are recorded in the
   section "Reuse candidates" of `formal/decisions.md`.

What the maintainer may decide alone, and what it may not:

| Decision                                     | Maintainer alone                    | Needs the user                       |
| -------------------------------------------- | ----------------------------------- | ------------------------------------ |
| A: correct, missing in the doc               | Yes, if the log has a matching rule | Otherwise                            |
| C: unspecified, may change                   | Yes, if the log has a matching rule | Otherwise                            |
| B: wrong (code or doc)                       | Never                               | Always (it opens a GitHub issue)     |
| Conflict with an earlier decision            | Never                               | Always                               |
| Change of a checker that other entities use  | Never                               | Always (refactoring, rerun all jobs) |
| Doc interpretation is ambiguous              | Never                               | Always                               |

Reason for "B always needs the user": the skill defines the user's answer B as the approval to open the issue. An
issue reaches other people and cannot be undone.

### Reviewer

Reviews in a fresh context. Use a different model than the engineer if available, otherwise use the same model with
the adversarial brief. Independence of context matters more than the model.

Checks:

1. Every documented behavior has a property, and the property matches the quoted doc passage.
2. Every assumption is justified by the doc or the protocol standard.
3. No property is vacuous (all covers reachable, see "Covers and Vacuity" in the skill).
4. Existing reusable checkers are used wherever they apply.
5. Mutation gate: run `olo-formal-permutations`. Every assertion fails for at least one injected bug. Every
   non-equivalent mutant is detected.

The reviewer reports findings. The engineer fixes them. The reviewer does not edit the properties.

## State

All state is in files, so that any role and any session can continue. Files are created on first use.

| File                      | Content                                                                                       |
| ------------------------- | --------------------------------------------------------------------------------------------- |
| `formal/status.md`        | Ledger: entity, dependencies, state (todo, engineer, review, maintainer, done, blocked), notes |
| `formal/decisions.md`     | Decisions log: rule, rationale, entity where it was first decided, date                        |
| `formal/questions.md`     | Queue of open questions for the user (unattended mode), with counterexample as cycle table     |

Entity state is derived from the repository (`test/*/*/formal/*.sby` exists and the entity is in the
`doc/Formal.md` table), the ledger only adds the in-progress states.

## Batch Mode

1. Order the entities bottom-up by instantiation (leaf entities first). A verified sub-entity is trusted when
   verifying the entities that instantiate it.
2. Process a batch of N entities per run. Independent entities may run in parallel (2 to 3 at a time), each in its
   own scratchpad directory. Parallel runs share nothing but the ledger, which only the orchestrator writes.
3. Per entity: engineer, maintainer (classification), engineer (apply), reviewer, maintainer (consistency),
   engineer (finish).
4. Unattended: a question that needs the user goes to `formal/questions.md`, the entity is marked `blocked`, the
   orchestrator continues with the next independent entity. In an attended run, ask with AskUserQuestion as the skill
   says.
5. After the batch: update the ledger, report per entity (runtime per job, bounded properties, open issues, not
   checked behavior, questions), stop.

### Usage Limit

The orchestrator cannot read the usage meter of the session. Therefore:

- The batch size N is the budget (tuned after measuring the cost of one entity).
- Continuation after a pause: a scheduled message to the session at a time given by the user (the reset time). The
  ledger tells where to resume. A running process does not survive between replies, so the orchestrator never sleeps.

## Models

Assuming Opus, Sonnet and Haiku are available:

| Role                  | Model                                                                  |
| --------------------- | ---------------------------------------------------------------------- |
| Orchestrator          | Sonnet                                                                 |
| Verification engineer | Sonnet, Opus for a hard entity after two failed attempts               |
| Maintainer            | Opus (a wrong decision spreads across entities)                        |
| Reviewer              | Opus, different from the engineer                                      |
| Mechanical steps      | Haiku (running tools, parsing logs). Never for writing or judging properties |

Without Opus: Sonnet for all roles, reviewer in a fresh context, rely harder on the mutation gate.

## Environment

- Tools: OSS CAD Suite, version pinned in `.github/actions/setup-environment/action.yml`. The skill downloads it
  if it is not on the `PATH`.
- Network: the workspace only reaches package registries and GitHub. The download of the OSS CAD Suite must be tested
  first in a new environment.
- Persistence: workspace files are not permanent. Commit the ledger, the decisions log and the results to the
  branch regularly. Pushing needs push access to the repository.

## Open Questions

1. Number of entities per batch.
2. Reset time of the usage limit (for the scheduled continuation).
3. Push access to the repository or fork for batch runs.
