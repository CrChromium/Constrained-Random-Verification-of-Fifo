"""STUDENT STARTER -- Week 3 ALU testbench.

Goal: build a self-checking testbench that compares the DUT to the golden
model (models.alu_model) on enough vectors to *find* the mutants.

Run it:            make                 # Verilator (or: make SIM=icarus)
Score your suite:  cd code && just mutate alu     # reports found/total

Right now this only drives one vector. That is deliberate -- your job is to
raise the found/total by exercising every operation and its corner cases
(zero, max, the sign boundary, and *equal operands*). Fill in the TODOs.
"""
import cocotb, random
from cocotb.triggers import Timer
from models.alu_model import alu_model, OP_NAMES

WIDTH = 8
MASK = (1 << WIDTH) - 1
Corner_cases = [0, MASK, 0x80, 0x7F, 0x01] #Holds the value of corner cases such as the sign and overflow boundaries.
Logical_cases = [0, MASK] #Holds the values of on and off, for logical comparisons
random.seed(5)
randomseed = [random.randint(-128,127) for i in range(20)]

async def check(dut, a, b, op, out):
    dut.a.value = a
    dut.b.value = b
    dut.op.value = op
    await Timer(1, units="ns")
    exp = alu_model(a, b, op, WIDTH)
    if (out == 1):
        assert int(dut.result.value) == exp.result, \
            f"{OP_NAMES[op]} a={a:#04x} b={b:#04x}: result mismatch"
    if (out == 2):
        assert int(dut.zero.value) == exp.zero, \
            f"{OP_NAMES[op]} a={a:#04x} b={b:#04x}: zero mismatch"
    if (out == 3):
        assert int(dut.carry.value) == exp.carry, \
            f"{OP_NAMES[op]} a={a:#04x} b={b:#04x}: carry mismatch"
    if (out == 4):
        assert int(dut.overflow.value) == exp.overflow, \
            f"{OP_NAMES[op]} a={a:#04x} b={b:#04x}: overflow mismatch"


@cocotb.test()
async def test_add(dut): #this test checks the funciontality of the ADD operation, and observes all corner cases.
    for a in Corner_cases:
        for b in Corner_cases:
            await check(dut, a, b, 0, 1)          # result
            await check(dut, a, b, 0, 2)          # zero
            await check(dut, a, b, 0, 3)          # carry
            await check(dut, a, b, 0, 4)          # overflow
    for a in randomseed:
        for b in randomseed:
            await check(dut, a, b, 0, 1)
            await check(dut, a, b, 0, 2)
            await check(dut, a, b, 0, 3)
            await check(dut, a, b, 0, 4)

@cocotb.test()
async def test_sub(dut): #this test checks the functionality of the SUB operation, and observes all corner cases.
    for a in Corner_cases:
        for b in Corner_cases:
            await check(dut, a, b, 1, 1)          # result
            await check(dut, a, b, 1, 2)          # zero
            await check(dut, a, b, 1, 3)          # carry
            await check(dut, a, b, 1, 4)          # overflow
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 1, 1)
                await check(dut, a, b, 1, 2)
                await check(dut, a, b, 1, 3)
                await check(dut, a, b, 1, 4)
    

@cocotb.test()
async def test_slt(dut): #this test checks the functionality of the SLT operation. It checks for signed comparison, zero flag assertion, and equal operands
    await check(dut, 0x01, 0x80, 5, 1)            # result check
    await check(dut, 0x01, 0x80, 5, 2)            # zero check
    await check(dut, 0x80, 0x01, 5, 1)            # result check  
    await check(dut, 0x80, 0x01, 5, 2)            # zero check
    await check(dut, 0x03, 0x03, 5, 1)            # equal operands
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 5, 1)
                await check(dut, a, b, 5, 2)
                await check(dut, a, b, 5, 3)
                await check(dut, a, b, 5, 4)
    

@cocotb.test()
async def test_and(dut): # Covers the AND operation functionality, and covers all keystones of a AND gate truth table
    for a in Logical_cases:
        for b in Logical_cases:
            await check(dut, a, b, 2, 1)          # result
            await check(dut, a, b, 2, 2)          # zero
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 2, 1)
                await check(dut, a, b, 2, 2)
                await check(dut, a, b, 2, 3)
                await check(dut, a, b, 2, 4)
    

@cocotb.test()
async def test_or(dut): # Covers the OR operation functionality, and covers all keystones of a OR gate truth table
    for a in Logical_cases:
        for b in Logical_cases:
            await check(dut, a, b, 3, 1)          # result
            await check(dut, a, b, 3, 2)          # zero
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 3, 1)
                await check(dut, a, b, 3, 2)
                await check(dut, a, b, 3, 3)
                await check(dut, a, b, 3, 4)
    

@cocotb.test()
async def test_xor(dut): # Covers the XOR operation functionality, and covers all keystones of a XOR gate truth table
    for a in Logical_cases:
        for b in Logical_cases:
            await check(dut, a, b, 4, 1)          # result
            await check(dut, a, b, 4, 2)          # zero
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 4, 1)
                await check(dut, a, b, 4, 2)
                await check(dut, a, b, 4, 3)
                await check(dut, a, b, 4, 4)
    

@cocotb.test()
async def test_sll(dut): # Covers the shift left logical operation functionality
    await check(dut, 0x01, 0, 6, 1)          # shift by 0
    await check(dut, 0x01, 7, 6, 1)          # shift by 7
    await check(dut, 0x01, 9, 6, 1)          # shift by 9 (should wrap around)
    await check(dut, 0x01, 1, 6, 2)         # equal operands
    await check(dut, 0x00, 1, 6, 2)         # zero check
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 6, 1)
                await check(dut, a, b, 6, 2)
                await check(dut, a, b, 6, 3)
                await check(dut, a, b, 6, 4)
    

@cocotb.test()
async def test_srl(dut): # Covers the shift right logical operation functionality
    await check(dut, 0x01, 0, 7, 1)          # shift by 0
    await check(dut, 0x80, 7, 7, 1)          # shift by 7
    await check(dut, 0x80, 9, 7, 1)          # shift by 9 (should wrap around)
    await check(dut, 0x80, 1, 7, 2)         # equal operands
    await check(dut, 0x00, 1, 7, 2)         # zero check
    for a in randomseed:
            for b in randomseed:
                await check(dut, a, b, 7, 1)
                await check(dut, a, b, 7, 2)
                await check(dut, a, b, 7, 3)
                await check(dut, a, b, 7, 4)
    