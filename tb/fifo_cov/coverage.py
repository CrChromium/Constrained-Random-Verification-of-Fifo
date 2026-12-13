
from cocotb_coverage.coverage import CoverPoint, CoverCross, coverage_db

WIDTH, DEPTH = 8, 8
OCCUPANCIES = ["empty", "near_empty", "middle", "near_full", "full"]
OPERATIONS = [0, 1, 2, 3]  # idle, read, write, read+write
BOUNDARY_TRANSITIONS = [
    (0, 1), (1, 0), (1, 2), (2, 1),
    (DEPTH - 2, DEPTH - 1), (DEPTH - 1, DEPTH - 2),
    (DEPTH - 1, DEPTH), (DEPTH, DEPTH - 1),
    (0, 0), (DEPTH, DEPTH),
]

def crv_coverage_percentage(): #Takes the reset out of the coverage bins for constrained random testing, since it isn't reasonable to implement resets into them.
    total = coverage_db["fifo"].size
    covered = coverage_db["fifo"].coverage

    reset_items = [
        "fifo.reset_occupancy",
        "fifo.reset_request"
    ]

    for name in reset_items:
        total -= coverage_db[name].size
        covered -= coverage_db[name].coverage

    return 100 * covered / total


def occupancy(count):
    if count == 0:
        return "empty"
    if count == 1:
        return "near_empty"
    if count == DEPTH:
        return "full"
    if count == DEPTH - 1:
        return "near_full"
    return "middle"


def operation(wr, rd):
    return (int(bool(wr)) << 1) | int(bool(rd))

def effective(pre, wr, rd):
    return operation(wr and pre < DEPTH, rd and pre > 0)


def data_pattern(data):
    if data == 0:
        return "zero"
    if data == (1 << WIDTH) - 1:
        return "ones"
    if data in (0x55, 0xAA):
        return "alternating"
    if data & (data - 1) == 0:
        return "walking_one"
    return "other"


# Decorator order matters: coverpoints are sampled before the crosses.
@CoverPoint("fifo.occupancy", xf=lambda pre, post, wr, rd: occupancy(pre), bins=OCCUPANCIES)
@CoverPoint("fifo.request", xf=lambda pre, post, wr, rd: operation(wr, rd), bins=OPERATIONS)
@CoverPoint("fifo.effective", xf=lambda pre, post, wr, rd: effective(pre, wr, rd), bins=OPERATIONS)
@CoverPoint("fifo.transition", xf=lambda pre, post, wr, rd: (pre, post), bins=BOUNDARY_TRANSITIONS)
@CoverPoint("fifo.dropped_write", xf=lambda pre, post, wr, rd: bool(wr and pre == DEPTH), bins=[False, True])
@CoverPoint("fifo.ignored_read", xf=lambda pre, post, wr, rd: bool(rd and pre == 0), bins=[False, True])
@CoverCross("fifo.occ_x_request", items=["fifo.occupancy", "fifo.request"])
@CoverCross("fifo.occ_x_effective", items=["fifo.occupancy", "fifo.effective"],
            ign_bins=[("empty", 1), ("empty", 3), ("full", 2), ("full", 3)])
def sample_cycle(pre, post, wr, rd):
    pass


@CoverPoint("fifo.write_data", xf=data_pattern,
            bins=["zero", "ones", "other"])
def sample_write_data(data):
    pass


@CoverPoint("fifo.reset_occupancy", xf=lambda pre, wr, rd: (
    "empty" if pre == 0 else "full" if pre == DEPTH else "partial"),
    bins=["empty", "partial", "full"])
@CoverPoint("fifo.reset_request", xf=lambda pre, wr, rd: operation(wr, rd), bins=OPERATIONS)
def sample_reset(pre, wr, rd):
    pass


# Threshold bins measure whether a streak reaches at least 1, 2, 4, or 8
# consecutive accepted operations. A streak can hit multiple thresholds.
@CoverPoint("fifo.write_burst", bins=[1, 2, 4, 8])
def sample_write_burst(length):
    pass


@CoverPoint("fifo.read_burst", bins=[1, 2, 4, 8])
def sample_read_burst(length):
    pass


# Logical wrap events derived from accepted operations, not internal RTL signals.
@CoverPoint("fifo.logical_wrap", bins=["write", "read", "write_with_read", "read_with_write"])
def sample_wrap(event):
    pass


class FifoCoverage:
    def __init__(self):
        self.clear_history()

    def clear_history(self):
        self.write_streak = 0
        self.read_streak = 0
        self.writes = 0
        self.reads = 0

    def sample(self, pre_count, obs):
        #Sample a cycle after scoreboard checks pass; pre_count is pre-edge.
        if not obs.rst_n:
            sample_reset(pre_count, obs.wr_en, obs.rd_en)
            self.clear_history()
            return

        wr, rd = obs.wr_en, obs.rd_en
        sample_cycle(pre_count, obs.count, wr, rd)

        do_wr = bool(wr and pre_count < DEPTH)
        do_rd = bool(rd and pre_count > 0)

        self.write_streak = self.write_streak + 1 if do_wr else 0
        self.read_streak = self.read_streak + 1 if do_rd else 0

        if do_wr:
            sample_write_data(obs.wr_data)
            sample_write_burst(self.write_streak)
            self.writes += 1
            if self.writes % DEPTH == 0:
                sample_wrap("write_with_read" if do_rd else "write")

        if do_rd:
            sample_read_burst(self.read_streak)
            self.reads += 1
            if self.reads % DEPTH == 0:
                sample_wrap("read_with_write" if do_wr else "read")


def report_coverage(log, filename="coverage.yml"):
    """Print all bins and uncovered bins, and save a YAML report."""
    coverage_db.report_coverage(log.info, bins=True)
    coverage_db.export_to_yaml(filename=filename)
    log.info(f"FIFO coverage: {coverage_db['fifo'].cover_percentage:.2f}%")
    for name in coverage_db:
        if not name.startswith("fifo."):
            continue
        item = coverage_db[name]
        for bin_value, hits in item.detailed_coverage.items():
            if hits == 0:
                log.info(f"UNCOVERED: {name}: {bin_value}")