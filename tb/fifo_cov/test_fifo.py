from dataclasses import dataclass
from typing import Optional

import cocotb
import random
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from models.fifo_model import FifoModel
from monitor import FifoMonitor
from driver import FifoDriver
from scoreboard import FifoScoreboard
from coverage import report_coverage, coverage_db

import os
import vsc

from collections import Counter
from crv.transactions import FifoTransaction

WIDTH, DEPTH = 8, 8
random.seed(5)

async def run_sequence(drv, mon, sb, seq):
    for wr, rd, data in seq:
        await drv.cycle(wr, rd, data)
        sb.update(mon.capture())


@cocotb.test()
async def test_write_full(dut): #Fill to full, then attempt an overwrite
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = []

    for i in range(DEPTH + 1):
        seq.append((1, 0 , i))

    for i in range(DEPTH):
        seq.append((0, 1, 0))

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_read_empty(dut): #Read till empty, empty at 0
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = []

    for i in range(DEPTH):
        seq.append((1, 0 , i))

    for i in range(DEPTH + 1):
        seq.append((0, 1, 0))

    

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_pointers(dut): #Checks pointer functionality
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = []

    for i in range(DEPTH):
        seq.append((1, 0 , i))

    for i in range(4):
        seq.append((0, 1, 0))

    for i in range(4):
        seq.append((1, 0, i + DEPTH))

    for i in range(DEPTH):
        seq.append((0, 1, 0))

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_read_write_empty(dut): #Simultaneous read/write at EMPTY
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = [
        (1, 1, 0xA0)
    ]

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_read_write_full(dut): #Simultaneous read/write at FULL
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = []

    for i in range(DEPTH):
        seq.append((1, 0, i))

    seq.append((1, 1, 0xA0))

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_read_write(dut): #Simultaneous read/write
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seq = []

    for i in range(2):
        seq.append((1, 0, i))

    seq.append((1, 1, 0xA0))

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_random(dut): #Simultaneous read/write
    drv = FifoDriver(dut)
    await drv.reset()
    mon, sb = FifoMonitor(dut), FifoScoreboard()

    rng = random.Random(5)

    seq = []

    for i in range(1000):
        wr = rng.randint(0,1)
        rd = rng.randint(0,1)
        wr_data = rng.randint(0,255)

        seq.append((wr, rd, wr_data))
    

    await run_sequence(drv, mon, sb, seq)

@cocotb.test()
async def test_constrained_random(dut):

    drv = FifoDriver(dut)
    await drv.reset()

    mon, sb = FifoMonitor(dut), FifoScoreboard()

    seed = int(os.getenv("FIFO_SEED", "42"))
    cycles = int(os.getenv("FIFO_CYCLES", "1000"))

    rng = random.Random(seed)

    modes = {
        "Balanced": FifoTransaction(WIDTH, (10, 35, 35, 20)),
        "Fill": FifoTransaction(WIDTH, (5, 5, 80, 10)),
        "Drain": FifoTransaction(WIDTH, (5, 80, 5, 10)),
        "Simultaneous": FifoTransaction(WIDTH, (5, 10, 10, 75))
    }

    for i, transaction in enumerate(modes.values()):
        transaction.set_randstate(
            vsc.RandState.mkFromSeed(seed + i)
        )

    occupancy = Counter()
    operations = Counter()

    mode = "balanced"

    for i in range(cycles):

        # Select a mode every 16 transactions.
        if i % 16 == 0:
            mode = rng.choice(list(modes))

        transaction = modes[mode]
        transaction.randomize()

        wr, rd, data = transaction.get_transaction()

        # Record occupancy before the operation.
        occupancy[sb.model.count] += 1
        operations[(wr, rd)] += 1

        await drv.cycle(wr, rd, data)

        obs = mon.capture()
        sb.update(obs)

        if (i + 1) % 100 == 0:
            percentage = coverage_db["fifo"].cover_percentage

            dut._log.info(
                f"Transactions: {i + 1}, "
                f"Coverage: {percentage:.2f}%"
            )

    dut._log.info(f"Seed: {seed}")
    dut._log.info(f"Transactions: {cycles}")

    for count in range(DEPTH + 1):
        dut._log.info(
            f"Occupancy {count}: {occupancy[count]} cycles"
        )

    dut._log.info(f"Operations: {dict(operations)}")
    report_coverage(dut._log)