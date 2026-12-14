import torch
import triton
import triton.language as tl


@triton.jit
def _mul_combine(a, b):
    return a * b


@triton.jit
def t052_s0_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr):
    _acc0 = tl.zeros([512], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 2):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 512) + tl.arange(0, 512)) < 576) & (((((tl.program_id(0) // 126) % 126) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3)) < 128) & (((tl.program_id(0) % 126) + (((_lv0 * 512) + tl.arange(0, 512)) % 3)) < 128))), (tl.load(in0_ptr + ((((((((tl.program_id(0) // 2032128) * 64) + (((_lv0 * 512) + tl.arange(0, 512)) // 9)) * 128) + (((tl.program_id(0) // 126) % 126) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3))) * 128) + ((tl.program_id(0) % 126) + (((_lv0 * 512) + tl.arange(0, 512)) % 3))) + 0 * tl.arange(0, 512)), mask=((((_lv0 * 512) + tl.arange(0, 512)) < 576) & (((((tl.program_id(0) // 126) % 126) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3)) < 128) & (((tl.program_id(0) % 126) + (((_lv0 * 512) + tl.arange(0, 512)) % 3)) < 128))), other=0.0) * tl.load(in1_ptr + (((((((((tl.program_id(0) // 15876) % 128) * 64) + (((_lv0 * 512) + tl.arange(0, 512)) // 9)) * 3) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3)) * 3) + (((_lv0 * 512) + tl.arange(0, 512)) % 3)) + 0 * tl.arange(0, 512)), mask=((((_lv0 * 512) + tl.arange(0, 512)) < 576) & (((((tl.program_id(0) // 126) % 126) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3)) < 128) & (((tl.program_id(0) % 126) + (((_lv0 * 512) + tl.arange(0, 512)) % 3)) < 128))), other=0.0)), 0.0))
    _v = (tl.sum(_acc0, axis=0) + tl.load(in2_ptr + (((tl.program_id(0) // 15876) % 128))))
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s0(out, ins):
    grid = (130056192,)
    t052_s0_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4])
    return out


@triton.jit
def t052_s1_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), tl.log(((1.0 * (1.0 / 1.0)) + tl.exp(tl.load(in5_ptr + ((((((((tl.program_id(0) // 2032128) * 128) + ((tl.program_id(0) // 15876) % 128)) * 126) + ((tl.program_id(0) // 126) % 126)) * 126) + (tl.program_id(0) % 126)) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)))), 0.0))
    _v = (2.0 * tl.sigmoid(2.0 * (tl.sum(_acc0, axis=0))) - 1.0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s1(out, ins):
    grid = (130056192,)
    t052_s1_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5])
    return out


@triton.jit
def t052_s2_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), (tl.load(in6_ptr + ((((((((tl.program_id(0) // 2032128) * 128) + ((tl.program_id(0) // 15876) % 128)) * 126) + ((tl.program_id(0) // 126) % 126)) * 126) + (tl.program_id(0) % 126)) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) * tl.load(in5_ptr + ((((((((tl.program_id(0) // 2032128) * 128) + ((tl.program_id(0) // 15876) % 128)) * 126) + ((tl.program_id(0) // 126) % 126)) * 126) + (tl.program_id(0) % 126)) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s2(out, ins):
    grid = (130056192,)
    t052_s2_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6])
    return out


@triton.jit
def t052_s3_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 4):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), tl.load(in7_ptr + (tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - 130056191, 0), 0) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), other=0.0), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s3(out, ins):
    grid = (32768,)
    t052_s3_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7])
    return out


@triton.jit
def t052_s4_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr):
    _acc0 = tl.zeros([256], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 256) + tl.arange(0, 256)) < 256) & True), tl.load(in8_ptr + (((tl.program_id(0) * 256) + ((_lv0 * 256) + tl.arange(0, 256))) + 0 * tl.arange(0, 256)), mask=((((_lv0 * 256) + tl.arange(0, 256)) < 256) & True), other=0.0), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s4(out, ins):
    grid = (128,)
    t052_s4_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8])
    return out


@triton.jit
def t052_s5_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr, in9_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 4):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), ((tl.load(in7_ptr + (tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - 130056191, 0), 0) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), other=0.0) - (tl.load(in9_ptr + (tl.maximum((tl.program_id(0) // 256) - tl.maximum((tl.program_id(0) // 256) - 127, 0), 0) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), other=0.0) * (1.0 * (1.0 / 1016064.0)))) * (tl.load(in7_ptr + (tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - tl.maximum(((((((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) // 15876) * 128) + (tl.program_id(0) // 256)) * 15876) + ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) % 15876)) - 130056191, 0), 0) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), other=0.0) - (tl.load(in9_ptr + (tl.maximum((tl.program_id(0) // 256) - tl.maximum((tl.program_id(0) // 256) - 127, 0), 0) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 3969) & ((((tl.program_id(0) % 256) * 3969) + ((_lv0 * 1024) + tl.arange(0, 1024))) < 1016064)), other=0.0) * (1.0 * (1.0 / 1016064.0))))), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s5(out, ins):
    grid = (32768,)
    t052_s5_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8], ins[9])
    return out


@triton.jit
def t052_s6_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr, in9_ptr, in10_ptr):
    _acc0 = tl.zeros([256], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 256) + tl.arange(0, 256)) < 256) & True), tl.load(in10_ptr + (((tl.program_id(0) * 256) + ((_lv0 * 256) + tl.arange(0, 256))) + 0 * tl.arange(0, 256)), mask=((((_lv0 * 256) + tl.arange(0, 256)) < 256) & True), other=0.0), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s6(out, ins):
    grid = (128,)
    t052_s6_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8], ins[9], ins[10])
    return out


@triton.jit
def t052_s7_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr, in9_ptr, in10_ptr, in11_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), ((((tl.load(in7_ptr + (tl.program_id(0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) - (tl.load(in9_ptr + (tl.maximum(((tl.program_id(0) // 15876) % 128) - tl.maximum(((tl.program_id(0) // 15876) % 128) - 127, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) * (1.0 * (1.0 / 1016064.0)))) * (1.0 / tl.sqrt(((tl.load(in11_ptr + (tl.maximum(((tl.program_id(0) // 15876) % 128) - tl.maximum(((tl.program_id(0) // 15876) % 128) - 127, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) * (1.0 * (1.0 / 1016064.0))) + (1.0 * (1.0 / 100000.0)))))) * tl.load(in3_ptr + (((tl.program_id(0) // 15876) % 128) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)) + tl.load(in4_ptr + (((tl.program_id(0) // 15876) % 128) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t052_s7(out, ins):
    grid = (130056192,)
    t052_s7_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8], ins[9], ins[10], ins[11])
    return out


def t052(out, ins):
    _dead = torch.empty(1, device=ins[0].device, dtype=torch.float32)
    _b = [x.reshape(-1) for x in ins] + [_dead] * 8
    _b[5] = torch.empty(130056192, device=ins[0].device, dtype=torch.float32)
    t052_s0(_b[5], _b[:5])
    _b[6] = torch.empty(130056192, device=ins[0].device, dtype=torch.float32)
    t052_s1(_b[6], _b[:6])
    _b[7] = torch.empty(130056192, device=ins[0].device, dtype=torch.float32)
    t052_s2(_b[7], _b[:7])
    _b[5] = _dead
    _b[6] = _dead
    _b[8] = torch.empty(32768, device=ins[0].device, dtype=torch.float32)
    t052_s3(_b[8], _b[:8])
    _b[9] = torch.empty(128, device=ins[0].device, dtype=torch.float32)
    t052_s4(_b[9], _b[:9])
    _b[8] = _dead
    _b[10] = torch.empty(32768, device=ins[0].device, dtype=torch.float32)
    t052_s5(_b[10], _b[:10])
    _b[11] = torch.empty(128, device=ins[0].device, dtype=torch.float32)
    t052_s6(_b[11], _b[:11])
    _b[10] = _dead
    _b[12] = out.reshape(-1)
    t052_s7(_b[12], _b[:12])
    _b[7] = _dead
    _b[9] = _dead
    _b[11] = _dead
    return out
