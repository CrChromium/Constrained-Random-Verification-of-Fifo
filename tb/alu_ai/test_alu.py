import cocotb
from cocotb.triggers import Timer


def alu_reference(a: int, b: int, op: int, width: int = 8):
    """Reference model matching the ALU specification."""
    mask = (1 << width) - 1
    msb_mask = 1 << (width - 1)
    sh_bits = (width - 1).bit_length()

    result = 0
    carry = 0
    overflow = 0

    if op == 0:  # OP_ADD
        add_ext = a + b
        result = add_ext & mask
        carry = (add_ext >> width) & 1
        a_msb = (a & msb_mask) >> (width - 1)
        b_msb = (b & msb_mask) >> (width - 1)
        res_msb = (result & msb_mask) >> (width - 1)
        overflow = 1 if (a_msb == b_msb) and (res_msb != a_msb) else 0

    elif op == 1:  # OP_SUB
        sub_ext = (a - b) & ((1 << (width + 1)) - 1)
        result = sub_ext & mask
        carry = (sub_ext >> width) & 1
        a_msb = (a & msb_mask) >> (width - 1)
        b_msb = (b & msb_mask) >> (width - 1)
        res_msb = (result & msb_mask) >> (width - 1)
        overflow = 1 if (a_msb != b_msb) and (res_msb != a_msb) else 0

    elif op == 2:  # OP_AND
        result = a & b

    elif op == 3:  # OP_OR
        result = a | b

    elif op == 4:  # OP_XOR
        result = a ^ b

    elif op == 5:  # OP_SLT
        # Convert unsigned to signed integers
        a_signed = a if a < msb_mask else a - (1 << width)
        b_signed = b if b < msb_mask else b - (1 << width)
        result = 1 if a_signed < b_signed else 0

    elif op == 6:  # OP_SLL
        shift_amount = b & ((1 << sh_bits) - 1)
        result = (a << shift_amount) & mask

    elif op == 7:  # OP_SRL
        shift_amount = b & ((1 << sh_bits) - 1)
        result = (a >> shift_amount) & mask

    zero = 1 if result == 0 else 0

    return result, zero, carry, overflow


async def drive_and_check(dut, a: int, b: int, op: int):
    """Helper coroutine to apply inputs and assert expected outputs."""
    dut.a.value = a
    dut.b.value = b
    dut.op.value = op

    # Allow combinational propagation delay
    await Timer(1, units="ns")

    exp_res, exp_zero, exp_carry, exp_overflow = alu_reference(a, b, op)

    assert dut.result.value == exp_res, (
        f"Mismatch on op={op}, a={a}, b={b}: "
        f"got result={dut.result.value.integer}, expected={exp_res}"
    )
    assert dut.zero.value == exp_zero, (
        f"Mismatch on op={op}, a={a}, b={b}: "
        f"got zero={dut.zero.value.integer}, expected={exp_zero}"
    )
    assert dut.carry.value == exp_carry, (
        f"Mismatch on op={op}, a={a}, b={b}: "
        f"got carry={dut.carry.value.integer}, expected={exp_carry}"
    )
    assert dut.overflow.value == exp_overflow, (
        f"Mismatch on op={op}, a={a}, b={b}: "
        f"got overflow={dut.overflow.value.integer}, expected={exp_overflow}"
    )


@cocotb.test()
async def test_alu_add(dut):
    """Test ADD operation including carry and overflow flag conditions."""
    # Simple addition
    await drive_and_check(dut, a=10, b=20, op=0)
    # Zero result flag test
    await drive_and_check(dut, a=0, b=0, op=0)
    # Unsigned Carry out (200 + 100 = 300 -> 44 with Carry=1)
    await drive_and_check(dut, a=200, b=100, op=0)
    # Signed Overflow test (120 + 10 = 130 -> -126 in 8-bit signed)
    await drive_and_check(dut, a=120, b=10, op=0)


@cocotb.test()
async def test_alu_sub(dut):
    """Test SUB operation including borrow carry and overflow flag conditions."""
    # Simple subtraction
    await drive_and_check(dut, a=50, b=20, op=1)
    # Equal subtraction yielding zero
    await drive_and_check(dut, a=42, b=42, op=1)
    # Underflow / borrow check
    await drive_and_check(dut, a=10, b=20, op=1)
    # Overflow check (-120 - 20)
    await drive_and_check(dut, a=136, b=20, op=1)


@cocotb.test()
async def test_alu_bitwise(dut):
    """Test AND, OR, and XOR operations."""
    a, b = 0b10101010, 0b11001100

    await drive_and_check(dut, a=a, b=b, op=2)  # AND -> 0b10001000
    await drive_and_check(dut, a=a, b=b, op=3)  # OR  -> 0b11101110
    await drive_and_check(dut, a=a, b=b, op=4)  # XOR -> 0b01100110


@cocotb.test()
async def test_alu_slt(dut):
    """Test Signed Set-Less-Than operation."""
    # Positive < Positive (True)
    await drive_and_check(dut, a=10, b=20, op=5)
    # Positive < Positive (False)
    await drive_and_check(dut, a=20, b=10, op=5)
    # Negative (-10 = 246) < Positive (5) -> True
    await drive_and_check(dut, a=246, b=5, op=5)
    # Positive (5) < Negative (-10 = 246) -> False
    await drive_and_check(dut, a=5, b=246, op=5)


@cocotb.test()
async def test_alu_shifts(dut):
    """Test SLL and SRL logic shift operations."""
    val = 0b00001111  # 15

    # Shift Left Logic by 2 -> 0b00111100 (60)
    await drive_and_check(dut, a=val, b=2, op=6)
    # Shift Right Logic by 2 -> 0b00000011 (3)
    await drive_and_check(dut, a=val, b=2, op=7)
    # Test shift amount truncation via b[SH-1:0] (8-bit width uses lower 3 bits)
    await drive_and_check(dut, a=val, b=10, op=6)  # 10 % 8 = shift by 2


@cocotb.test()
async def test_alu_exhaustive_small_sample(dut):
    """Comprehensive test iterating across all operations for targeted vector sets."""
    test_vectors = [0, 1, 127, 128, 254, 255]

    for op in range(8):
        for a in test_vectors:
            for b in test_vectors:
                await drive_and_check(dut, a=a, b=b, op=op)