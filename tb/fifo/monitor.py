from dataclasses import dataclass
from typing import Optional

import cocotb
import random
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from models.fifo_model import FifoModel

WIDTH, DEPTH = 8, 8
random.seed(5)

@dataclass
class Observed:
    cycle: int
    wr_en: int
    rd_en: int
    wr_data: int
    count: int
    full: bool
    empty: bool
    rd_data: Optional[int]     
    rst_n: int

class FifoMonitor:

    def __init__(self, dut):
        self.dut = dut
        self.cycle = 0

    def capture(self):
        d = self.dut
        self.cycle += 1
        empty = bool(d.empty.value)
        return Observed(cycle=self.cycle,
                        wr_en=int(d.wr_en.value), rd_en=int(d.rd_en.value),
                        wr_data=int(d.wr_data.value), count=int(d.count.value),
                        full=bool(d.full.value), empty=empty,
                        rd_data=None if empty else int(d.rd_data.value), rst_n=int(d.rst_n.value))
