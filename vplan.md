# Verification plan — FIFO

**Author: Caden Roell** **Spec version: 1** **Date: 12/13/26**

> A vplan is an argument that "done" is definable before you write tests. Every
> row here should be something you could defend in a signoff meeting. Rows you
> cannot defend are the honest content of the Risk section, not omissions.

## 1. Scope

**In scope:** This plan verifies the DUT according to the specification in fifo.md. This includes: reads, writes, resets, idles, flags, and ordering.
**Out of scope:** Nondefault parameter configurations, physical timing constraints, formal verification, and transient signal glitches.
**Assumptions about the environment:** Fifo uses a rising edge clock and active-low synchronous reset

## 2. Feature list

One row per behavior the spec requires. `Req` cites a line or section of the
spec — if you cannot cite one, that is a spec gap and it belongs in section 5.

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 |    Reset: while rst_n==0, on the next clock edge count→0, empty=1, full=0.     |  Behavior   | H    | directed / CRV / assertion / formal |
| F2 |    Write: iff wr_en && !full      |  Behavior   |    H      |  |
| F3 |    Read:   iff rd_en && !empty   |  Behavior   |    H      |  |
| F4 |    Simultaneous Read/Write: Both happen on the same edge and count is unchanged if not empty or full.  |  Behavior   |    H      |  |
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
| C1 |     Request      |  [0, 1, 2, 3]    | Covers all operations (idle, read, write, simultaneous) |
| C2 |     ignored_read      |  [False, True]    | Measures whether a fifo read is ignored because it's empty |
| C3 |     dropped_write      |  [False, True]    | Measures whether a write request is dropped because it's full |
| C4 |     Reset_occupancy      |  [Empty, Partial, Full]    | They cover all states that could cause a difference to the reset operation |
| C5 |     Write_contents      |  [Zero, Ones, Other]    | Covers potentially risky data inputs|
| C6 |     Occupancy      |  [0, 1, 2...DEPTH-2, DEPTH-1, DEPTH]    | They cover all notable occupancy ranges for the fifo |
| C7 |     Effective_operations      |  [0, 1, 2, 3]    | Covers all actual output operations that are accepted |
| C8 |     Transition      |  [(0, 1), (1, 0), (1, 2), (2, 1), (DEPTH - 2, DEPTH - 1), (DEPTH - 1, DEPTH - 2), (DEPTH - 1, DEPTH), (DEPTH, DEPTH - 1), (0, 0), (DEPTH, DEPTH)]    | They cover all transitions between occupancies at the boundaries |
| C9 |     Write_burst      |  [1, 2, 4, 8]    | They cover reasonable lengths of write bursts |
| C10 |     Read_burst      |  [1, 2, 4, 8]    | They cover reasonable lengths of read bursts |
| C11 |     logical_wrap      |  [write, read, write_with_read, read_with_write]    | Covers all cases where the pointer may wrap |
| C12 |     reset_request      |  [0, 1, 2, 3]    | Covers all operations (idle, read, write, simultaneous) triggered during reset |


**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 |   occ_x_request    | Covers occupancy dependent control errors |
| X2|   occ_x_effective    | Covers all legal combinations of occupancy an accepted actions |


**Illegal / ignore bins:** Ignore from occ_x_effective [("empty", 1), ("empty", 3), ("full", 2), ("full", 3)]
Ignored because they are covered in their own coverpoints already

## 4. Test matrix

Every feature maps to at least one test; every test traces back to a feature.
An untraceable test is a test nobody can defend.

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
|   test_write_full   |     F2, F3, F5 - F7, F9 - F12     | directed | Matches the golden model the entire time |
|   test_read_empty   |     F2, F3, F5, F6, F8 - F12     | directed | Matches the golden model the entire time |
|   test_pointers   |     F2, F3, F5, F6, F9 - F12     | directed | Matches the golden model the entire time |
|   test_read_write_empty   |     F4, F6, F10, F9     | directed | Matches the golden model the entire time |
|   test_read_write_full   |     F2, F4, F5, F6, F9, F11     | directed | Matches the golden model the entire time |
|   test_read_write   |     F2, F4, F6, F9, F11    | directed | Matches the golden model the entire time |
|   test_reset_coverage   |     F1 - F6, F9 - F12    | directed | Matches the golden model the entire time |
|   test_random   |     F2 - F12     | random | Matches the golden model the entire time |
|   test_constrained_random   |     F2-F12     | random | Matches the golden model the entire time |


## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 |        Simultaneous Read/Write at Full           |         Behavior          | assumed the write was dropped | Model treats read/writes as reads at full |
| 2 |        Simultaneous Read/Write at Empty           |         Behavior          | assumed the read was ignored | Model treats read/writes as writes at empty|
| 3 |        Requests during reset           |         Behavior          | assumed the reset took precedence | Resets override all requests during the reset |
| 4 |        FWFT output timing           |         Ports         | assumed rd_data updated on the following rising edge | The model updates on the rising edge of the clock |

## 6. Closure criteria

State the numbers *before* you start, so closure is a measurement and not a
negotiation.

- Functional coverage target: **100%** of the model in section 3
- Mutation target: **9/10** on the hidden pool
- Assertions: 
- What I will report as **not verified**:
It is uncertain how nondefault parameters and transient outputs between cycles work. This report does not exhaustively cover every single combination, and it also does not report hidden mutant found/total as they are unavailable.