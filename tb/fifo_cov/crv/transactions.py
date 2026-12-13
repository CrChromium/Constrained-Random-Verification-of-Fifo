import vsc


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