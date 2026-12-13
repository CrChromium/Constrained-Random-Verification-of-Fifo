# Project 1 report: Constrained-random verification of the FIFO · Caden


> This report is the argument that your FIFO suite is done, with the evidence
> that backs it. A grader should be able to check every claim against your
> repo. Aim for 4 to 6 pages.

**Team:**

**Members:**

**Repo, and the commit or tag graded:**

**Demo video link:**

**Simulator and versions:** [e.g. Icarus 12.0 or Verilator 5.020, cocotb 1.9.2, pyvsc]

## 1. Summary

<!--
     Graded under **Report**: is the report clear about what was verified,
     how, and what is left?
     Fill in the table, then write three sentences under it: what you
     verified, how you verified it, and what is left.
-->

| Measure | Value | Where the evidence is |
|---|---|---|
| Released pool: found / total | __ / __ | `FINDINGS.md` |
| Coverage: reached / target | __% / __% | the `coverage*.yml` report |
| Tests: directed / constrained-random | __ / __ | `tb/`, `crv/` |
| Seeds in the regression | __ | Section 7 |
| Survivors analyzed | __ (at least 2) | Section 6, `FINDINGS.md` |

**What we verified, how, and what is left:**

## 2. Plan and traceability

<!--
     Graded under **Report**: is every result traceable to the plan?
     Show that every test traces to a requirement in `dut/specs/fifo.md`, and
     that every requirement has a test or an honest gap. Use the same feature
     IDs as `vplan.md`. Check the design against the spec: the RTL is what
     you are testing, so it cannot be the reference.
     Status is one of: covered, partly covered (say what is missing), or not
     covered (say why).
-->

| Spec requirement (fifo.md section) | Feature ID | Test(s) | Coverpoint or bin | Status |
|---|---|---|---|---|
|   |   |   |   |   |
|   |   |   |   |   |
|   |   |   |   |   |

**Requirements with no test, and why:**

## 3. The environment

<!--
     Graded under **Environment**:
     - clean layering, each piece with one job: driver, monitor, scoreboard,
       and constrained-random transactions;
     - reuse of your HW4/HW5 components rather than a rewrite;
     - a reference-queue scoreboard that checks `count`, `full`, `empty`, and
       the head every cycle.
     Draw the environment (boxes and arrows are enough), then fill in the
     table.
-->

_[Figure 1. Our verification environment: generator, driver, FIFO, monitor, scoreboard with its reference queue, and coverage. Replace this line with the image.]_

| Component | File | Its one job | Reused from (HW4, HW5, or new) |
|---|---|---|---|
| Driver |   |   |   |
| Monitor |   |   |   |
| Scoreboard (reference queue) |   |   |   |
| Transaction and constraints |   |   |   |
| Coverage collector |   |   |   |

**What the scoreboard checks, and on which cycles:**

## 4. Constrained-random stimulus

<!--
     Show the constraints, say how they keep every transaction legal, and say
     how they push toward the corners: near-full and near-empty occupancy,
     bursts of reads and writes, and a read and a write in the same cycle.
     Then report the distribution your constraints produce, measured from a
     run. A table of cycles at each occupancy is enough.
-->

**Our transaction class and constraints (excerpt from `crv/`)**

```python
# paste the constraint block here
```

**How the constraints keep every transaction legal:**

**How they reach the corners:**

**Measured occupancy over one regression run (seed __, __ cycles); one column per occupancy, 0 to DEPTH**

| Occupancy | 0 | 1 | 2 | ... | DEPTH-1 | DEPTH (full) |
|---|---|---|---|---|---|---|
| Cycles |   |   |   |   |   |   |

## 5. Coverage closure

<!--
     Graded under **Coverage**:
     - the report reaches the target your vplan declared (or comes close,
       with the gap explained);
     - the model has crosses aimed at named bugs (occupancy × operation or
       better), and every illegal or ignore bin is justified;
     - the convergence argument: coverage closed by changing the constraints,
       and why the curve flattened where it did.
     Closing a hole with a constraint change is preferred. If you closed one
     with a directed test, say why. The full argument can live in
     `closure.md`; summarize it here.
-->

**The coverage model**

| Coverpoint or cross | Bins | The bug class it is aimed at |
|---|---|---|
|   |   |   |
|   |   |   |
|   |   |   |

**Illegal and ignore bins**

| Bin | Illegal or ignore | Why (spec line, or the argument) |
|---|---|---|
|   |   |   |

**Coverage report: the lines that show the result**

```text
# paste the report lines here
```

_[Figure 2. Coverage versus transactions for seed __. Mark where each late hole closed. Replace this line with the image.]_

**The last holes, and what closed them**

| Hole | Why it was rare | What closed it (constraint change, or a directed test and why) |
|---|---|---|
|   |   |   |
|   |   |   |

**Why the curve flattened where it did:**

## 6. Mutation results and survivors

<!--
     Graded under **Report**: an honest survivor analysis, with at least two
     survivors (or residual fault classes), each with what would catch it.
     Paste the released-pool result. The hidden pool is run at grading, so
     you only report the released one.
     For each survivor, say whether your stimulus reached the broken behavior
     (reachability) and whether your checks could see it (observability).
     They have different fixes.
-->

**Released pool, as run**

```bash
$ just mutate fifo_cov
# paste the found/total line here
```

| Mutant (released id) | What it changes | Reached? | Observed? | Why we missed it | What would catch it |
|---|---|---|---|---|---|
|   |   | yes / no | yes / no |   |   |
|   |   | yes / no | yes / no |   |   |

**What we changed, and which survivors it caught:**

## 7. Reproducibility

<!--
     Graded under **Reproducibility**: a seeded regression that reproduces,
     with the seed and command line as the source of truth. The released
     found/total in `FINDINGS.md` must match what the grader gets when it
     re-runs your suite.
     Give the exact commands. Someone with your repo should get your numbers
     by pasting them.
-->

**The exact commands for every number in this report**

```bash
# from code/ on eustis, after activating the course environment
$ 
$ 
```

| Seed | Command | found / total (released) | Coverage |
|---|---|---|---|
|   |   |   |   |
|   |   |   |   |

## 8. Illegal and undefined behavior

<!--
     The packet's security thread: one coverpoint, or one assertion, for a
     control combination that is illegal or undefined, such as a write during
     reset, or a read and a write racing at the empty boundary.
     Say what you added, whether it was ever hit, and what it showed.
-->

**What we added (coverpoint or assertion):**

**Was it hit, and what did it show?**

## 9. What this suite does not establish

<!--
     Name the fault classes your suite still cannot catch, stated plainly.
     Name a class of bug (for example, "a write dropped at full is never
     checked"); a mutant id alone is too narrow. Say whether each gap is
     reachability or observability, and what you would do next.
-->

1. [Write here.]
2. [Write here.]

**If we had another day:**

## 10. AI use

<!--
     Summarize `ai_log.md`: what you asked an AI tool to draft (the coverage
     model or a block of constraints), what you predicted it would get wrong,
     what you measured, and every fix you made. The grade is for your
     verification work; what the AI wrote earns nothing by itself.
-->

**Summary of ai_log.md:**

## 11. Team

<!--
     Say who led which layer and how you reviewed each other. The full record
     is `CONTRIBUTIONS.md`, and it should match the git history.
-->

| Member | Led | Reviewed |
|---|---|---|
|   |   |   |
|   |   |   |
|   |   |   |

## Graduate extension (required for EEE 5703 teams, optional bonus for EEE 4701)

<!--
     Delete this section if your team is not doing it. It analyzes the
     stimulus distribution with numbers, in three parts.
     **A.** Plot the occupancy histogram your constraints produce next to a
     uniform one, and say what the difference buys you.
     **B.** Pick a corner, such as `full` with a read in the same cycle.
     Derive a constraint that reaches it with probability greater than p
     within N draws, then report the rate you measured.
     **C.** Across your regression, does closing coverage holes find more
     mutants? Give the table and one sentence on what it shows.
-->

_[Figure 3. Occupancy histogram from our constraints, with a uniform distribution for comparison. Replace this line with the image.]_

**A. What the difference from uniform buys us:**

**B. The corner, the constraint, the derivation, and the measured rate:**

**C. Coverage versus found / total across the regression**

| Seed | Coverage | found / total (released) |
|---|---|---|
|   |   |   |
|   |   |   |

**C. What the table shows:**

<!--
     Before you export:
     - Every heading is still there, in order.
     - All guidance is deleted: the gray text in Word, or the comment blocks
       in Markdown.
     - Every number has a pasted transcript or a file behind it, and matches
       `FINDINGS.md`.
     - Feature IDs match `vplan.md`.
     - The report is 4 to 6 pages, exported as `REPORT.pdf` at the top of the
       team repo.
-->
