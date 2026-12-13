from dataclasses import dataclass
from typing import Optional
from coverage import FifoCoverage

import cocotb
import random
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from models.fifo_model import FifoModel

WIDTH, DEPTH = 8, 8
random.seed(5)

class FifoScoreboard:

    def __init__(self):
        self.model = FifoModel(WIDTH, DEPTH)
        self.checked = 0
        self.coverage = FifoCoverage()

    def update(self, obs):
        m = self.model

        previous_count = m.count

        if not obs.rst_n:
            m.reset()
        else:
            m.step(obs.wr_en, obs.wr_data, obs.rd_en)
        
        assert obs.count == m.count, \
            f"cycle {obs.cycle}: count {obs.count} != model {m.count}"
        
        assert obs.full == m.full, \
            f"cycle {obs.cycle}: full {obs.full} != model {m.full}"
        
        assert obs.empty == m.empty, \
            f"cycle {obs.cycle}: empty {obs.empty} != model {m.empty}"
        
        if not m.empty:  # FWFT: head valid only when not empty
            assert obs.rd_data == m.head, \
                f"cycle {obs.cycle}: rd_data {obs.rd_data:#04x} != head {m.head:#04x}"

        self.coverage.sample(previous_count, obs)
        
        self.checked += 1
