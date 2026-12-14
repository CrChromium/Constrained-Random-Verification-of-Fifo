# Project 1 report: Constrained-random verification of the FIFO · Caden


> This report is the argument that your FIFO suite is done, with the evidence
> that backs it. A grader should be able to check every claim against your
> repo. Aim for 4 to 6 pages.

**Team:** Caden Roell

**Members:** Caden Roell

**Repo, and the commit or tag graded:** https://github.com/CrChromium/Constrained-Random-Verification-of-Fifo

**Demo video link:**

**Simulator and versions:** 

Python 3.12.13
Verilator 5.050 2026-07-01 rev v5.050-60-g3d2421f3b
1.9.2
Name: pyvsc
Version: 0.9.5.27214109393
Summary: pyvsc (Verification Stimulus and Coverage) is a Python package for generating randomized stimulus and defining and collecting functional coverage.
Home-page: https://github.com/fvutils/pyvsc
Author: Matthew Ballance
Author-email: matt.ballance@gmail.com
License: Apache 2.0
Location: /home/caden-roell/.craft-vv/lib/python3.12/site-packages
Requires: pyboolector, pyucis, toposort
Required-by: 

Name: cocotb-coverage
Version: 1.2.0
Summary: Functional Coverage and Constrained Randomization Extensions for Cocotb
Home-page: https://github.com/mciepluc/cocotb-coverage
Author: Marek Cieplucha
Author-email: 
License: BSD
Location: /home/caden-roell/.craft-vv/lib/python3.12/site-packages
Requires: cocotb, python-constraint, pyyaml
Required-by: 


## 1. Summary



| Measure | Value | Where the evidence is |
|---|---|---|
| Released pool: found / total | 8 / 8 | `FINDINGS.md` |
| Coverage: reached / target | 100% / 100% | the `coverage*.yml` report |
| Tests: directed / constrained-random | 7 / 9 | `tb/`, `crv/` |
| Seeds in the regression | 5, 42 | Section 7 |
| Survivors analyzed | None (at least 2) | Section 6, `FINDINGS.md` |

**What we verified, how, and what is left:**

## 2. Plan and traceability



| Spec requirement (fifo.md section) | Feature ID | Test(s) | Coverpoint or bin | Status |
|---|---|---|---|---|
| Reset  | F1  | test_reset_coverage  | C4, C12  |  Covered |
| Read  |  F3 |  test_write_full, test_read_empty, test_pointers, test_reset_coverage, test_random, test_constrained_random | C7, C10, C12  | Covered  |
|  Write |  F2 | test_write_full, test_read_empty, test_pointers, test_read_write_full, test_read_write, test_reset_coverage, test_random, test_constrained_random  | C7, C9, C  | Covered  |
|  Simultaneous read/write |  F4 |  test_read_write_empty, test_read_write_full, test_read_write, test_reset_coverage, test_random, test_constrained_random | C7, C12  |  Covered |
|  Full Flag |  F5 | test_write_full, test_read_empty, test_pointers, test_reset_coverage, test_random, test_constrained_random  | C3, C6, C8  | Covered  |
|  Ordering |  F6 | test_write_full, test_read_empty, test_pointers, test_read_write_empty, test_read_write_full, test_read_write, test_reset_coverage, test_random, test_constrained_random  | C1-C12  | Covered  |
|  Writes when full are dropped |  F7 | test_write_full, test_random, test_constrained_random  | C3  |  Covered |
|  Reads when empty are ignored |  F8 | test_read_empty, test_random, test_constrained_random  |  C2 |  Covered |
|  Count reflects stored elements |  F9 |  test_write_full, test_read_empty, test_pointers, test_read_write_empty, test_read_write_full, test_read_write, test_reset_coverage, test_random, test_constrained_random | C1-C12  | Covered  |
|  Empty flag |  F10 | test_write_full, test_read_empty, test_pointers, test_read_write_empty, test_reset_coverage, test_random, test_constrained_random  | C6, C8, C2  |  Covered |
|  Rd_data always shows fifo head when !empty |  F11 |  test_write_full, test_read_empty, test_pointers, test_read_write_full, test_read_write, test_reset_coverage, test_random, test_constrained_random |  C1-C12 |  Covered |
|  Pointer wraparound |  F12 | test_write_full, test_read_empty, test_pointers, test_read_write_full, test_reset_coverage, test_random, test_constrained_random  |  C11 | Covered  |

**Requirements with no test, and why:** All requirements have a test

## 3. The environment


![Project Diagram](Environment.png)

_[Figure 1. Our verification environment: generator, driver, FIFO, monitor, scoreboard with its reference queue, and coverage. Replace this line with the image.]_

| Component | File | Its one job | Reused from (HW4, HW5, or new) |
|---|---|---|---|
| Driver | driver.py  |  To drive inputs | Hw4  |
| Monitor | monitor.py  | To monitor changes  |  HW4 |
| Scoreboard (reference queue) |  scoreboard.py |  To score the reference against the design | HW4  |
| Transaction and constraints |  transactions.py | To generate legal constrained-random transactions and perform weighted distributions  |  new |
| Coverage collector |  coverage.py | Samples the executed transactions and records the coverage against defined coverpoints  | new  |

**What the scoreboard checks, and on which cycles:** The scoreboard checks rd_en, wr_en, wr_data, rd_data, full, empty, count, rst_n. It checks all of these on the rising edge.

## 4. Constrained-random stimulus



**Our transaction class and constraints (excerpt from `crv/`)**

```python
@vsc.randobj
class FifoTransaction:

    def __init__(self, width=8, weights=(10, 35, 35, 20)):
        self.operation = vsc.rand_bit_t(2)
        self.wr_data = vsc.rand_bit_t(width)

        self.weights = weights

    @vsc.constraint
    def operation_c(self):
        vsc.dist(self.operation, [
            vsc.weight(0, self.weights[0]),
            vsc.weight(1, self.weights[1]),
            vsc.weight(2, self.weights[2]),
            vsc.weight(3, self.weights[3])
        ])

    def get_transaction(self):
        op = int(self.operation)

        wr_en = (op >> 1) & 1
        rd_en = op & 1

        return wr_en, rd_en, int(self.wr_data)
```

**How the constraints keep every transaction legal:** The operation is chosen by the wr_en and rd_en being generated and shifted into a 2 bit digit. This lets the system choose only legal operations, and the wr_data is only able to be chosen within the specified width of the fifo.

**How they reach the corners:** It reaches the corners by having multiple modes (coverage.py) that cover different styles such as fill, that fills more than drain for example.

**Measured occupancy over one regression run (seed 5, 100 cycles); one column per occupancy, 0 to DEPTH**

| Occupancy | 0 | 1 | 2 | ... | DEPTH-1 | DEPTH (full) |
|---|---|---|---|---|---|---|
| Cycles | 188  | 91  | 48  |  303 | 151  |  219 |

## 5. Coverage closure

**The coverage model**

| Coverpoint or cross | Bins | The bug class it is aimed at |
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
| X1 |   occ_x_request    | Covers occupancy dependent control errors |
| X2|   occ_x_effective    | Covers all legal combinations of occupancy an accepted actions |

**Illegal and ignore bins**

| Bin | Illegal or ignore | Why (spec line, or the argument) |
|---|---|---|
| ("empty", 1)  |  Ignore | This scenario is already covered by a seperate coverpoint  |
| ("empty", 3)  |  Ignore | This scenario is already covered by a seperate coverpoint  |
| ("full", 2)  |  Ignore | This scenario is already covered by a seperate coverpoint  |
| ("full", 3)  |  Ignore | This scenario is already covered by a seperate coverpoint  |

**Coverage report: the lines that show the result**

```text
fifo:
  cover_percentage: 100.0
  coverage: 85
  size: 85
  type: <class 'cocotb_coverage.coverage.CoverItem'>
fifo.dropped_write:
  at_least: 1
  bins:_hits:
    false: 1887
    true: 200
  cover_percentage: 100.0
  coverage: 2
  size: 2
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.effective:
  at_least: 1
  bins:_hits:
    0: 639
    1: 515
    2: 551
    3: 382
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.ignored_read:
  at_least: 1
  bins:_hits:
    false: 1869
    true: 218
  cover_percentage: 100.0
  coverage: 2
  size: 2
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.logical_wrap:
  at_least: 1
  bins:_hits:
    read: 57
    read_with_write: 53
    write: 66
    write_with_read: 48
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.occ_x_effective:
  at_least: 1
  bins:_hits:
    ('empty', 0): 190
    ('empty', 2): 124
    ('full', 0): 185
    ('full', 1): 65
    ('middle', 0): 162
    ('middle', 1): 288
    ('middle', 2): 278
    ('middle', 3): 229
    ('near_empty', 0): 85
    ('near_empty', 1): 117
    ('near_empty', 2): 82
    ('near_empty', 3): 80
    ('near_full', 0): 17
    ('near_full', 1): 45
    ('near_full', 2): 67
    ('near_full', 3): 73
  cover_percentage: 100.0
  coverage: 16
  size: 16
  type: <class 'cocotb_coverage.coverage.CoverCross'>
  weight: 1
fifo.occ_x_request:
  at_least: 1
  bins:_hits:
    ('empty', 0): 31
    ('empty', 1): 159
    ('empty', 2): 65
    ('empty', 3): 59
    ('full', 0): 15
    ('full', 1): 35
    ('full', 2): 170
    ('full', 3): 30
    ('middle', 0): 162
    ('middle', 1): 288
    ('middle', 2): 278
    ('middle', 3): 229
    ('near_empty', 0): 85
    ('near_empty', 1): 117
    ('near_empty', 2): 82
    ('near_empty', 3): 80
    ('near_full', 0): 17
    ('near_full', 1): 45
    ('near_full', 2): 67
    ('near_full', 3): 73
  cover_percentage: 100.0
  coverage: 20
  size: 20
  type: <class 'cocotb_coverage.coverage.CoverCross'>
  weight: 1
fifo.occupancy:
  at_least: 1
  bins:_hits:
    empty: 314
    full: 250
    middle: 957
    near_empty: 364
    near_full: 202
  cover_percentage: 100.0
  coverage: 5
  size: 5
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.read_burst:
  at_least: 1
  bins:_hits:
    1: 409
    2: 198
    4: 57
    8: 16
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.request:
  at_least: 1
  bins:_hits:
    0: 310
    1: 644
    2: 662
    3: 471
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.reset_occupancy:
  at_least: 1
  bins:_hits:
    empty: 4
    full: 1
    partial: 1
  cover_percentage: 100.0
  coverage: 3
  size: 3
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.reset_request:
  at_least: 1
  bins:_hits:
    0: 3
    1: 1
    2: 1
    3: 1
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.transition:
  at_least: 1
  bins:_hits:
    (0, 0): 190
    (0, 1): 124
    (1, 0): 117
    (1, 2): 82
    (2, 1): 76
    (6, 7): 48
    (7, 6): 45
    (7, 8): 67
    (8, 7): 65
    (8, 8): 185
  cover_percentage: 100.0
  coverage: 10
  size: 10
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.write_burst:
  at_least: 1
  bins:_hits:
    1: 425
    2: 205
    4: 62
    8: 16
  cover_percentage: 100.0
  coverage: 4
  size: 4
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1
fifo.write_data:
  at_least: 1
  bins:_hits:
    ones: 2
    other: 864
    zero: 14
  cover_percentage: 100.0
  coverage: 3
  size: 3
  type: <class 'cocotb_coverage.coverage.CoverPoint'>
  weight: 1

```

![Coverage Graph](./tb/fifo_cov/coverage_curve.png)

**The last holes, and what closed them**

| Hole | Why it was rare | What closed it (constraint change, or a directed test and why) |
|---|---|---|
| reset_request coverpoint  |  The constrained-random suite never provoked resets in the testing |  test_reset_coverage was chosen because using random resets can make it harder to hit corners such as read bursts |
|  reset_occupancy |  The constrained-random suite never provoked resets in the testing | test_reset_coverage was chosen because using random resets can make it harder to hit corners such as read bursts  |

**Why the curve flattened where it did:** It reached full coverage

## 6. Mutation results and survivors



**Released pool, as run**

```bash
$ just mutate fifo_cov
make -C tb/fifo_cov SIM=verilator
make: Entering directory '/home/caden-roell/craft-vv-student-fall2026/craft-vv-student/code/tb/fifo_cov'
rm -f results.xml
"make" -f Makefile results.xml
make[1]: Entering directory '/home/caden-roell/craft-vv-student-fall2026/craft-vv-student/code/tb/fifo_cov'
rm -f results.xml
MODULE=test_fifo TESTCASE= TOPLEVEL=fifo TOPLEVEL_LANG=verilog \
         sim_build/Vtop    
     -.--ns INFO     gpi                                ..mbed/gpi_embed.cpp:108  in set_program_name_in_venv        Using Python virtual environment interpreter at /home/caden-roell/.craft-vv/bin/python
     -.--ns INFO     gpi                                ../gpi/GpiCommon.cpp:101  in gpi_print_registered_impl       VPI registered
     0.00ns INFO     cocotb                             Running on Verilator version 5.050 2026-07-01
     0.00ns INFO     cocotb                             Running tests with cocotb v1.9.2 from /home/caden-roell/.craft-vv/lib/python3.12/site-packages/cocotb
     0.00ns INFO     cocotb                             Seeding Python random module with 1797194587
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_write_full
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_read_empty
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_pointers
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_read_write_empty
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_read_write_full
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_read_write
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_reset_coverage
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_random
     0.00ns INFO     cocotb.regression                  Found test test_fifo.test_constrained_random
     0.00ns INFO     cocotb.regression                  running test_write_full (1/9)
   201.00ns INFO     cocotb.regression                  test_write_full passed
   201.00ns INFO     cocotb.regression                  running test_read_empty (2/9)
   412.00ns INFO     cocotb.regression                  test_read_empty passed
   412.00ns INFO     cocotb.regression                  running test_pointers (3/9)
   693.00ns INFO     cocotb.regression                  test_pointers passed
   693.00ns INFO     cocotb.regression                  running test_read_write_empty (4/9)
   744.00ns INFO     cocotb.regression                  test_read_write_empty passed
   744.00ns INFO     cocotb.regression                  running test_read_write_full (5/9)
   875.00ns INFO     cocotb.regression                  test_read_write_full passed
   875.00ns INFO     cocotb.regression                  running test_read_write (6/9)
   946.01ns INFO     cocotb.regression                  test_read_write passed
   946.01ns INFO     cocotb.regression                  running test_reset_coverage (7/9)
  1207.01ns INFO     cocotb.regression                  test_reset_coverage passed
  1207.01ns INFO     cocotb.regression                  running test_random (8/9)
 11248.01ns INFO     cocotb.regression                  test_random passed
 11248.01ns INFO     cocotb.regression                  running test_constrained_random (9/9)
/home/caden-roell/.craft-vv/lib/python3.12/site-packages/vsc/model/field_scalar_model.py:93: DeprecationWarning: __int__ returned non-int (type ValueInt).  The ability to return an instance of a strict subclass of int is deprecated, and may be removed in a future version of Python.
  self.val.v = int(val)
/home/caden-roell/.craft-vv/lib/python3.12/site-packages/vsc/visitors/dist_constraint_builder.py:102: DeprecationWarning: __int__ returned non-int (type ValueInt).  The ability to return an instance of a strict subclass of int is deprecated, and may be removed in a future version of Python.
  weight = int(w.weight.val())
/home/caden-roell/.craft-vv/lib/python3.12/site-packages/vsc/model/variable_bound_in_propagator.py:32: DeprecationWarning: __int__ returned non-int (type ValueInt).  The ability to return an instance of a strict subclass of int is deprecated, and may be removed in a future version of Python.
  else [int(e.val()),int(e.val())], self.in_e.rl))
/home/caden-roell/.craft-vv/lib/python3.12/site-packages/vsc/model/expr_literal_model.py:42: DeprecationWarning: __int__ returned non-int (type ValueInt).  The ability to return an instance of a strict subclass of int is deprecated, and may be removed in a future version of Python.
  return btor.Const(int(self.val()), ctx_width)
/home/caden-roell/.craft-vv/lib/python3.12/site-packages/vsc/model/solvegroup_swizzler_partsel.py:177: DeprecationWarning: __int__ returned non-int (type ValueInt).  The ability to return an instance of a strict subclass of int is deprecated, and may be removed in a future version of Python.
  ExprLiteralModel(int(val), f.is_signed, f.width))
 11389.01ns INFO     cocotb.fifo                        Transactions: 10, CRV Coverage: 100.00%
 11489.01ns INFO     cocotb.fifo                        Transactions: 20, CRV Coverage: 100.00%
 11589.01ns INFO     cocotb.fifo                        Transactions: 30, CRV Coverage: 100.00%
 11689.01ns INFO     cocotb.fifo                        Transactions: 40, CRV Coverage: 100.00%
 11789.01ns INFO     cocotb.fifo                        Transactions: 50, CRV Coverage: 100.00%
 11889.01ns INFO     cocotb.fifo                        Transactions: 60, CRV Coverage: 100.00%
 11989.01ns INFO     cocotb.fifo                        Transactions: 70, CRV Coverage: 100.00%
 12089.01ns INFO     cocotb.fifo                        Transactions: 80, CRV Coverage: 100.00%
 12189.01ns INFO     cocotb.fifo                        Transactions: 90, CRV Coverage: 100.00%
 12289.01ns INFO     cocotb.fifo                        Transactions: 100, CRV Coverage: 100.00%
 12389.01ns INFO     cocotb.fifo                        Transactions: 110, CRV Coverage: 100.00%
 12489.01ns INFO     cocotb.fifo                        Transactions: 120, CRV Coverage: 100.00%
 12589.01ns INFO     cocotb.fifo                        Transactions: 130, CRV Coverage: 100.00%
 12689.01ns INFO     cocotb.fifo                        Transactions: 140, CRV Coverage: 100.00%
 12789.01ns INFO     cocotb.fifo                        Transactions: 150, CRV Coverage: 100.00%
 12889.01ns INFO     cocotb.fifo                        Transactions: 160, CRV Coverage: 100.00%
 12989.01ns INFO     cocotb.fifo                        Transactions: 170, CRV Coverage: 100.00%
 13089.01ns INFO     cocotb.fifo                        Transactions: 180, CRV Coverage: 100.00%
 13189.01ns INFO     cocotb.fifo                        Transactions: 190, CRV Coverage: 100.00%
 13289.01ns INFO     cocotb.fifo                        Transactions: 200, CRV Coverage: 100.00%
 13389.01ns INFO     cocotb.fifo                        Transactions: 210, CRV Coverage: 100.00%
 13489.01ns INFO     cocotb.fifo                        Transactions: 220, CRV Coverage: 100.00%
 13589.01ns INFO     cocotb.fifo                        Transactions: 230, CRV Coverage: 100.00%
 13689.01ns INFO     cocotb.fifo                        Transactions: 240, CRV Coverage: 100.00%
 13789.01ns INFO     cocotb.fifo                        Transactions: 250, CRV Coverage: 100.00%
 13889.01ns INFO     cocotb.fifo                        Transactions: 260, CRV Coverage: 100.00%
 13989.01ns INFO     cocotb.fifo                        Transactions: 270, CRV Coverage: 100.00%
 14089.01ns INFO     cocotb.fifo                        Transactions: 280, CRV Coverage: 100.00%
 14189.01ns INFO     cocotb.fifo                        Transactions: 290, CRV Coverage: 100.00%
 14289.01ns INFO     cocotb.fifo                        Transactions: 300, CRV Coverage: 100.00%
 14389.01ns INFO     cocotb.fifo                        Transactions: 310, CRV Coverage: 100.00%
 14489.01ns INFO     cocotb.fifo                        Transactions: 320, CRV Coverage: 100.00%
 14589.01ns INFO     cocotb.fifo                        Transactions: 330, CRV Coverage: 100.00%
 14689.01ns INFO     cocotb.fifo                        Transactions: 340, CRV Coverage: 100.00%
 14789.01ns INFO     cocotb.fifo                        Transactions: 350, CRV Coverage: 100.00%
 14889.01ns INFO     cocotb.fifo                        Transactions: 360, CRV Coverage: 100.00%
 14989.01ns INFO     cocotb.fifo                        Transactions: 370, CRV Coverage: 100.00%
 15089.01ns INFO     cocotb.fifo                        Transactions: 380, CRV Coverage: 100.00%
 15189.01ns INFO     cocotb.fifo                        Transactions: 390, CRV Coverage: 100.00%
 15289.01ns INFO     cocotb.fifo                        Transactions: 400, CRV Coverage: 100.00%
 15389.01ns INFO     cocotb.fifo                        Transactions: 410, CRV Coverage: 100.00%
 15489.01ns INFO     cocotb.fifo                        Transactions: 420, CRV Coverage: 100.00%
 15589.01ns INFO     cocotb.fifo                        Transactions: 430, CRV Coverage: 100.00%
 15689.01ns INFO     cocotb.fifo                        Transactions: 440, CRV Coverage: 100.00%
 15789.01ns INFO     cocotb.fifo                        Transactions: 450, CRV Coverage: 100.00%
 15889.01ns INFO     cocotb.fifo                        Transactions: 460, CRV Coverage: 100.00%
 15989.01ns INFO     cocotb.fifo                        Transactions: 470, CRV Coverage: 100.00%
 16089.01ns INFO     cocotb.fifo                        Transactions: 480, CRV Coverage: 100.00%
 16189.01ns INFO     cocotb.fifo                        Transactions: 490, CRV Coverage: 100.00%
 16289.01ns INFO     cocotb.fifo                        Transactions: 500, CRV Coverage: 100.00%
 16389.01ns INFO     cocotb.fifo                        Transactions: 510, CRV Coverage: 100.00%
 16489.01ns INFO     cocotb.fifo                        Transactions: 520, CRV Coverage: 100.00%
 16589.01ns INFO     cocotb.fifo                        Transactions: 530, CRV Coverage: 100.00%
 16689.01ns INFO     cocotb.fifo                        Transactions: 540, CRV Coverage: 100.00%
 16789.01ns INFO     cocotb.fifo                        Transactions: 550, CRV Coverage: 100.00%
 16889.01ns INFO     cocotb.fifo                        Transactions: 560, CRV Coverage: 100.00%
 16989.01ns INFO     cocotb.fifo                        Transactions: 570, CRV Coverage: 100.00%
 17089.01ns INFO     cocotb.fifo                        Transactions: 580, CRV Coverage: 100.00%
 17189.01ns INFO     cocotb.fifo                        Transactions: 590, CRV Coverage: 100.00%
 17289.01ns INFO     cocotb.fifo                        Transactions: 600, CRV Coverage: 100.00%
 17389.01ns INFO     cocotb.fifo                        Transactions: 610, CRV Coverage: 100.00%
 17489.01ns INFO     cocotb.fifo                        Transactions: 620, CRV Coverage: 100.00%
 17589.01ns INFO     cocotb.fifo                        Transactions: 630, CRV Coverage: 100.00%
 17689.01ns INFO     cocotb.fifo                        Transactions: 640, CRV Coverage: 100.00%
 17789.01ns INFO     cocotb.fifo                        Transactions: 650, CRV Coverage: 100.00%
 17889.01ns INFO     cocotb.fifo                        Transactions: 660, CRV Coverage: 100.00%
 17989.01ns INFO     cocotb.fifo                        Transactions: 670, CRV Coverage: 100.00%
 18089.01ns INFO     cocotb.fifo                        Transactions: 680, CRV Coverage: 100.00%
 18189.01ns INFO     cocotb.fifo                        Transactions: 690, CRV Coverage: 100.00%
 18289.01ns INFO     cocotb.fifo                        Transactions: 700, CRV Coverage: 100.00%
 18389.01ns INFO     cocotb.fifo                        Transactions: 710, CRV Coverage: 100.00%
 18489.01ns INFO     cocotb.fifo                        Transactions: 720, CRV Coverage: 100.00%
 18589.01ns INFO     cocotb.fifo                        Transactions: 730, CRV Coverage: 100.00%
 18689.01ns INFO     cocotb.fifo                        Transactions: 740, CRV Coverage: 100.00%
 18789.01ns INFO     cocotb.fifo                        Transactions: 750, CRV Coverage: 100.00%
 18889.01ns INFO     cocotb.fifo                        Transactions: 760, CRV Coverage: 100.00%
 18989.01ns INFO     cocotb.fifo                        Transactions: 770, CRV Coverage: 100.00%
 19089.01ns INFO     cocotb.fifo                        Transactions: 780, CRV Coverage: 100.00%
 19189.01ns INFO     cocotb.fifo                        Transactions: 790, CRV Coverage: 100.00%
 19289.01ns INFO     cocotb.fifo                        Transactions: 800, CRV Coverage: 100.00%
 19389.01ns INFO     cocotb.fifo                        Transactions: 810, CRV Coverage: 100.00%
 19489.01ns INFO     cocotb.fifo                        Transactions: 820, CRV Coverage: 100.00%
 19589.01ns INFO     cocotb.fifo                        Transactions: 830, CRV Coverage: 100.00%
 19689.01ns INFO     cocotb.fifo                        Transactions: 840, CRV Coverage: 100.00%
 19789.01ns INFO     cocotb.fifo                        Transactions: 850, CRV Coverage: 100.00%
 19889.01ns INFO     cocotb.fifo                        Transactions: 860, CRV Coverage: 100.00%
 19989.01ns INFO     cocotb.fifo                        Transactions: 870, CRV Coverage: 100.00%
 20089.01ns INFO     cocotb.fifo                        Transactions: 880, CRV Coverage: 100.00%
 20189.01ns INFO     cocotb.fifo                        Transactions: 890, CRV Coverage: 100.00%
 20289.01ns INFO     cocotb.fifo                        Transactions: 900, CRV Coverage: 100.00%
 20389.01ns INFO     cocotb.fifo                        Transactions: 910, CRV Coverage: 100.00%
 20489.01ns INFO     cocotb.fifo                        Transactions: 920, CRV Coverage: 100.00%
 20589.01ns INFO     cocotb.fifo                        Transactions: 930, CRV Coverage: 100.00%
 20689.01ns INFO     cocotb.fifo                        Transactions: 940, CRV Coverage: 100.00%
 20789.01ns INFO     cocotb.fifo                        Transactions: 950, CRV Coverage: 100.00%
 20889.01ns INFO     cocotb.fifo                        Transactions: 960, CRV Coverage: 100.00%
 20989.01ns INFO     cocotb.fifo                        Transactions: 970, CRV Coverage: 100.00%
 21089.01ns INFO     cocotb.fifo                        Transactions: 980, CRV Coverage: 100.00%
 21189.01ns INFO     cocotb.fifo                        Transactions: 990, CRV Coverage: 100.00%
 21289.01ns INFO     cocotb.fifo                        Transactions: 1000, CRV Coverage: 100.00%
 21289.01ns INFO     cocotb.fifo                        Seed: 42
 21289.01ns INFO     cocotb.fifo                        Transactions: 1000
 21289.01ns INFO     cocotb.fifo                        Occupancy 0: 188 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 1: 91 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 2: 48 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 3: 47 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 4: 84 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 5: 85 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 6: 87 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 7: 151 cycles
 21289.01ns INFO     cocotb.fifo                        Occupancy 8: 219 cycles
 21289.01ns INFO     cocotb.fifo                        Operations: {(1, 1): 220, (0, 1): 339, (1, 0): 378, (0, 0): 63}
 21289.01ns INFO     cocotb.fifo                        fifo : <cocotb_coverage.coverage.CoverItem object at 0x79ceb72bd520>, coverage=85, size=85 
 21289.01ns INFO     cocotb.fifo                           fifo.dropped_write : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72bde80>, coverage=2, size=2 
 21289.01ns INFO     cocotb.fifo                              BIN False : 1887
 21289.01ns INFO     cocotb.fifo                              BIN True : 200
 21289.01ns INFO     cocotb.fifo                           fifo.effective : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72bde20>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN 0 : 639
 21289.01ns INFO     cocotb.fifo                              BIN 1 : 515
 21289.01ns INFO     cocotb.fifo                              BIN 2 : 551
 21289.01ns INFO     cocotb.fifo                              BIN 3 : 382
 21289.01ns INFO     cocotb.fifo                           fifo.ignored_read : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72bdeb0>, coverage=2, size=2 
 21289.01ns INFO     cocotb.fifo                              BIN False : 1869
 21289.01ns INFO     cocotb.fifo                              BIN True : 218
 21289.01ns INFO     cocotb.fifo                           fifo.logical_wrap : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be4e0>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN write : 66
 21289.01ns INFO     cocotb.fifo                              BIN read : 57
 21289.01ns INFO     cocotb.fifo                              BIN write_with_read : 48
 21289.01ns INFO     cocotb.fifo                              BIN read_with_write : 53
 21289.01ns INFO     cocotb.fifo                           fifo.occ_x_effective : <cocotb_coverage.coverage.CoverCross object at 0x79ceb72bdf40>, coverage=16, size=16 
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 0) : 190
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 2) : 124
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 0) : 85
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 1) : 117
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 2) : 82
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 3) : 80
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 0) : 162
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 1) : 288
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 2) : 278
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 3) : 229
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 0) : 17
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 1) : 45
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 2) : 67
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 3) : 73
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 0) : 185
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 1) : 65
 21289.01ns INFO     cocotb.fifo                           fifo.occ_x_request : <cocotb_coverage.coverage.CoverCross object at 0x79ceb7287290>, coverage=20, size=20 
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 0) : 31
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 1) : 159
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 2) : 65
 21289.01ns INFO     cocotb.fifo                              BIN ('empty', 3) : 59
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 0) : 85
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 1) : 117
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 2) : 82
 21289.01ns INFO     cocotb.fifo                              BIN ('near_empty', 3) : 80
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 0) : 162
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 1) : 288
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 2) : 278
 21289.01ns INFO     cocotb.fifo                              BIN ('middle', 3) : 229
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 0) : 17
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 1) : 45
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 2) : 67
 21289.01ns INFO     cocotb.fifo                              BIN ('near_full', 3) : 73
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 0) : 15
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 1) : 35
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 2) : 170
 21289.01ns INFO     cocotb.fifo                              BIN ('full', 3) : 30
 21289.01ns INFO     cocotb.fifo                           fifo.occupancy : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72bd010>, coverage=5, size=5 
 21289.01ns INFO     cocotb.fifo                              BIN empty : 314
 21289.01ns INFO     cocotb.fifo                              BIN near_empty : 364
 21289.01ns INFO     cocotb.fifo                              BIN middle : 957
 21289.01ns INFO     cocotb.fifo                              BIN near_full : 202
 21289.01ns INFO     cocotb.fifo                              BIN full : 250
 21289.01ns INFO     cocotb.fifo                           fifo.read_burst : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be450>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN 1 : 409
 21289.01ns INFO     cocotb.fifo                              BIN 2 : 198
 21289.01ns INFO     cocotb.fifo                              BIN 4 : 57
 21289.01ns INFO     cocotb.fifo                              BIN 8 : 16
 21289.01ns INFO     cocotb.fifo                           fifo.request : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb7dd6f60>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN 0 : 310
 21289.01ns INFO     cocotb.fifo                              BIN 1 : 644
 21289.01ns INFO     cocotb.fifo                              BIN 2 : 662
 21289.01ns INFO     cocotb.fifo                              BIN 3 : 471
 21289.01ns INFO     cocotb.fifo                           fifo.reset_occupancy : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be2d0>, coverage=3, size=3 
 21289.01ns INFO     cocotb.fifo                              BIN empty : 4
 21289.01ns INFO     cocotb.fifo                              BIN partial : 1
 21289.01ns INFO     cocotb.fifo                              BIN full : 1
 21289.01ns INFO     cocotb.fifo                           fifo.reset_request : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be300>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN 0 : 3
 21289.01ns INFO     cocotb.fifo                              BIN 1 : 1
 21289.01ns INFO     cocotb.fifo                              BIN 2 : 1
 21289.01ns INFO     cocotb.fifo                              BIN 3 : 1
 21289.01ns INFO     cocotb.fifo                           fifo.transition : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72bde50>, coverage=10, size=10 
 21289.01ns INFO     cocotb.fifo                              BIN (0, 1) : 124
 21289.01ns INFO     cocotb.fifo                              BIN (1, 0) : 117
 21289.01ns INFO     cocotb.fifo                              BIN (1, 2) : 82
 21289.01ns INFO     cocotb.fifo                              BIN (2, 1) : 76
 21289.01ns INFO     cocotb.fifo                              BIN (6, 7) : 48
 21289.01ns INFO     cocotb.fifo                              BIN (7, 6) : 45
 21289.01ns INFO     cocotb.fifo                              BIN (7, 8) : 67
 21289.01ns INFO     cocotb.fifo                              BIN (8, 7) : 65
 21289.01ns INFO     cocotb.fifo                              BIN (0, 0) : 190
 21289.01ns INFO     cocotb.fifo                              BIN (8, 8) : 185
 21289.01ns INFO     cocotb.fifo                           fifo.write_burst : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be3c0>, coverage=4, size=4 
 21289.01ns INFO     cocotb.fifo                              BIN 1 : 425
 21289.01ns INFO     cocotb.fifo                              BIN 2 : 205
 21289.01ns INFO     cocotb.fifo                              BIN 4 : 62
 21289.01ns INFO     cocotb.fifo                              BIN 8 : 16
 21289.01ns INFO     cocotb.fifo                           fifo.write_data : <cocotb_coverage.coverage.CoverPoint object at 0x79ceb72be240>, coverage=3, size=3 
 21289.01ns INFO     cocotb.fifo                              BIN zero : 14
 21289.01ns INFO     cocotb.fifo                              BIN ones : 2
 21289.01ns INFO     cocotb.fifo                              BIN other : 864
 21289.01ns INFO     cocotb.fifo                        FIFO coverage: 100.00%
 21289.01ns INFO     cocotb.regression                  test_constrained_random passed
 21289.01ns INFO     cocotb.regression                  *******************************************************************************************
                                                        ** TEST                               STATUS  SIM TIME (ns)  REAL TIME (s)  RATIO (ns/s) **
                                                        *******************************************************************************************
                                                        ** test_fifo.test_write_full           PASS         201.00           0.01      17050.10  **
                                                        ** test_fifo.test_read_empty           PASS         211.00           0.01      36965.97  **
                                                        ** test_fifo.test_pointers             PASS         281.00           0.01      36210.13  **
                                                        ** test_fifo.test_read_write_empty     PASS          51.00           0.00      46092.16  **
                                                        ** test_fifo.test_read_write_full      PASS         131.00           0.00      39351.00  **
                                                        ** test_fifo.test_read_write           PASS          71.00           0.00      38680.32  **
                                                        ** test_fifo.test_reset_coverage       PASS         261.00           0.01      31037.33  **
                                                        ** test_fifo.test_random               PASS       10041.00           0.25      39629.68  **
                                                        ** test_fifo.test_constrained_random   PASS       10041.00           2.24       4480.38  **
                                                        *******************************************************************************************
                                                        ** TESTS=9 PASS=9 FAIL=0 SKIP=0                   21289.01           3.11       6852.45  **
                                                        *******************************************************************************************
                                                        
- :0: Verilog $finish
make[1]: Leaving directory '/home/caden-roell/craft-vv-student-fall2026/craft-vv-student/code/tb/fifo_cov'
make: Leaving directory '/home/caden-roell/craft-vv-student-fall2026/craft-vv-student/code/tb/fifo_cov'

```

No mutants were left unfound.

## 7. Reproducibility

**The exact commands for every number in this report**

```bash
just mutate fifo_cov 2>&1 | tee evidence/baseline_mutation.txt
FIFO_SEED=5 FIFO_CYCLES=1000 \
make -C tb/fifo_cov SIM=verilator TESTCASE=test_constrained_random \
2>&1 | tee evidence/crv_seed5.log
python plot_convergence.py
{
    python --version
    verilator --version
    cocotb-config --version
    python -m pip show pyvsc cocotb-coverage
} > evidence/versions.txt
```

| Seed | Command | found / total (released) | Coverage |
|---|---|---|---|
|  5 |  just test fifo_cov |  8/8 | 100%  |
| 5  | just mutate fifo_cov  | 8/8  | 100%  |
| 5  | FIFO_SEED=5 FIFO_CYCLES=1000 make -C tb/fifo_cov SIM=verilator TESTCASE=test_constrained_random  | 8/8  | 100%  |
| 5  | python plot_convergence.py  | 8/8  | 100%  |
| 5  | just mutate fifo_cov  | 8/8  | 100%  |

## 8. Illegal and undefined behavior


**What we added (coverpoint or assertion):**
I implemented the fifo.reset_request coverpoint to make sure we ran each operation during a reset. 

**Was it hit, and what did it show?** It was hit and matched the model despite having instructions intermixed with resets. 

## 9. What this suite does not establish

1. Cannot catch any bugs located outside of the default parameters. 
2. Cannot catch any bugs that could occur when an operation happens during reset at a boundary

**If I had another day:** If I had another day, I would create a new cross between reset_x_occ_x_effective. This is what I would focus because that is most likely to be where any future bugs reside.

## 10. AI use


**Summary of ai_log.md:**
I had the AI model draft the coverage model for the FIFO spec and I predicted that it would miss a coverpoint. It did in fact miss a coverpoint. Not only did it provide the output in SystemVerilog, it also missed the coverpoints for reads when empty and writes when dropped. I converted the coverage model to python and added the two coverpoints for read at empty and write at full.

## 11. Team


| Member | Led | Reviewed |
|---|---|---|
|  Caden |  Caden | Caden  |
