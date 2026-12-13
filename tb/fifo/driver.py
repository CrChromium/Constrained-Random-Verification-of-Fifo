from dataclasses import dataclass
from typing import Optional

import cocotb
import random
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from models.fifo_model import FifoModel

WIDTH, DEPTH = 8, 8
random.seed(5)

class FifoDriver:

    def __init__(self, dut, period_ns=10):
        self.dut = dut
        cocotb.start_soon(Clock(dut.clk, period_ns, units="ns").start())

    async def reset(self):
        d = self.dut
        d.wr_en.value = 0
        d.rd_en.value = 0
        d.wr_data.value = 0
        d.rst_n.value = 0

        for _ in range(3):
            await RisingEdge(d.clk)
        await FallingEdge(d.clk)
        d.rst_n.value = 1

    async def cycle(self, wr_en, rd_en, wr_data, rst_n=1):
        d = self.dut
        await FallingEdge(d.clk)
        d.rst_n.value = rst_n
        d.wr_en.value = wr_en
        d.rd_en.value = rd_en
        d.wr_data.value = wr_data
        await RisingEdge(d.clk)
        await Timer(1, units="ns")
