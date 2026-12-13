# Verification plan — <FIFO>

**Author: Caden Roell** **Spec version: 1** **Date: 12/13/26**

> A vplan is an argument that "done" is definable before you write tests. Every
> row here should be something you could defend in a signoff meeting. Rows you
> cannot defend are the honest content of the Risk section, not omissions.

## 1. Scope

**In scope:** This plan verifies the DUT 
**Out of scope:** <what it does not — say so plainly; this is not a weakness>
**Assumptions about the environment:** <clock, reset, protocol legality>

## 2. Feature list

One row per behavior the spec requires. `Req` cites a line or section of the
spec — if you cannot cite one, that is a spec gap and it belongs in section 5.

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 |    Reset: while rst_n==0, on the next clock edge count→0, empty=1, full=0.     |  Behavior   | H    | directed / CRV / assertion / formal |
| F2 |    Write: iff wr_en && !full      |  Behavior   |    H      |  |
| F3 |    Read:   iff rd_en && !empty   |  Behavior   |    H      |  |
| F4 |    Simultaneous Read/Write: Both happen on the same edge and count is unchanged.  |  Behavior   |    H      |  |
| F5 |    Full Flag == (count==DEPTH)   |  Behavior   |    H      |  |
| F6 |    Ordering: strictly first in first out      |  Behavior   |    H      |  |
| F7 |    Writes when full are dropped      |  Behavior   |    H      |  |
| F8 |    Reads when empty are ignored      |  Behavior   |    H      |  |
| F9 |    Count reflects stored elements      |  Ports   |    H      |  |
| F10 |    Empty flag == (count==0)      |  Behavior   |    H      |  |
| F11 |    Rd_data always shows the head of the fifo when not empty      |  Behavior   |    H      |  |
| F12 |    Pointer Wraparound      |  Corner Cases   |    H      |  |


## 3. Coverage model

Coverpoints and their bins. A cross earns its place only if the interaction is
where a bug would hide — say which bug.

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 |     Write_permissions      |  [Accepted, Denied]    | They cover whether or not you can write to the fifo |
| C2 |     Read_permissions      |  [Accepted, Ignored]    | They cover whether or not you can read from the fifo |
| C3 |     Count_change      |  [Increased, Decreased, Unchanged, Reset]    | They cover all possible changes to the count |
| C4 |     Reset_occupancy      |  [Empty, Partially Full, Full]    | They cover all states that could cause a difference to the reset operation |
| C5 |     Write_contents      |  [Zero, Maximum, Other]    | They cover all notable contents for a write operation |
| C6 |     Occupancy      |  [0, 1, 2...6, 7, 8]    | They cover all notable occupancies for the fifo |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 |       |  |

**Illegal / ignore bins:** <what is excluded and on what authority in the spec>

## 4. Test matrix

Every feature maps to at least one test; every test traces back to a feature.
An untraceable test is a test nobody can defend.

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
|      |          | directed / random / assertion / formal | |

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 |                   |                   | asked / assumed / tested both | |

## 6. Closure criteria

State the numbers *before* you start, so closure is a measurement and not a
negotiation.

- Functional coverage target: **__%** of the model in section 3
- Mutation target: **__/__** on the hidden pool
- Assertions: every property paired with a passing `cover` (no vacuous passes)
- What I will report as **not verified**:
