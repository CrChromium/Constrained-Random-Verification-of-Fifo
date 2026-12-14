# Contributions — Caden Roell · FIFO

> This file and the git history are cross-checked against each other, and
> against every member's confidential peer eval. Where the three disagree, the
> conversation happens *before* the Professionalism row is scored — so make
> them agree. A file written the night of M4 will not survive that check, and
> the way it fails is by being vague.

**Members:** Caden 643745
**Repo:** https://github.com/CrChromium/Constrained-Random-Verification-of-Fifo
**Track:** FIFO Project
**Last updated:** 12/13/26

---

## How to read this file

Each milestone section lists what each member owned, with the commits, files, or
tags that show it. "Helped with the testbench" is not a contribution record.
"Wrote the constrained-random sequence and its coverage bins — `tb/seq_rw.py`,
commits `a1b2c3d`..`e4f5g6h`" is.

Work that is genuinely shared gets its own row and says how it was shared
(pairing, review, a split you can describe). Do not inflate, and do not
flatten real differences into a polite fiction — an honest record of an uneven
milestone reads far better than a uniform one nobody believes.

---

## M1

| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|--------------:|
|   Caden Roell     |        All of it         |               The github repo                   |      100%         |

**Shared or paired work:** None

**What slipped, and who picked it up:** Nothing slipped


## Whole-project summary

One row per member, across all four milestones. This is the row a reader checks
first, so it must be consistent with the four sections above.

| Member | Principal contributions (all four milestones) | Overall share |
|--------|-----------------------------------------------|--------------:|
|   Caden Roell     |                  All of it                             |       100%        |

**The three things this team did that we would each defend in an interview:**

1. Created a constrained-random test bench for a synchronous fifo
2. Identified potential ambiguity faults in a design specification
3. Created an entire verification plan test suite that managed to reach 100% coverage for the identified bins

## Non-code contributions

Real work that leaves a thin git trace — and is graded all the same. Cite the
artifact where one exists.

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
|    Caden Roell    |  vplan authorship | vplan.md|

## AI assistance

Consistent with the course policy and your `ctm` record: name where an assistant
was used on capstone work, and who verified the output. The verifier is a named
person, always.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
|   Planning out overall structure    |    Assitance in planning and dividing the workload across time      |       Caden Roell      |              All project deliverables                |
|   test_constrained_random    |    Gave the idea to use multiple modes that it switches through      |       Caden Roell      |              test_fifo.py                |
|   coverage model    |    Drafting general coverpoints and crosses in python format      |       Caden Roell      |              coverage.py                |

---

## Attestation

- [X] Every claim above can be traced to the repo history.
- [X] This file was updated at each milestone, not reconstructed at the end.
- [X] Every member has read this file and agrees it is accurate.
- [X] Each member has separately submitted their **confidential individual peer
      eval** — teammates' main contributions, an equity judgment, one sentence
      of evidence each — outside this repo, by the M4 deadline.

<!-- The peer eval is individual and confidential. It does NOT go in the repo,
     and it is not this file. A missing eval is a professionalism problem of
     its own, independent of how good the project is. -->
