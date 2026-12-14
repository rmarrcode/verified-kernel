import torch
import triton
import triton.language as tl


@triton.jit
def _mul_combine(a, b):
    return a * b


@triton.jit
def t075_s0_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 8):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), (tl.load(in0_ptr + ((((tl.program_id(0) // 8192) * 8192) + ((_lv0 * 1024) + tl.arange(0, 1024))) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), other=0.0) * tl.load(in1_ptr + ((((tl.program_id(0) % 8192) * 8192) + ((_lv0 * 1024) + tl.arange(0, 1024))) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), other=0.0)), 0.0))
    _v = (tl.sum(_acc0, axis=0) + tl.load(in2_ptr + ((tl.program_id(0) % 8192))))
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s0(out, ins):
    grid = (8388608,)
    t075_s0_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5])
    return out


@triton.jit
def t075_s1_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr):
    _acc0 = tl.zeros([16], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), tl.load(in6_ptr + (tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - 8388607, 0), 0) + 0 * tl.arange(0, 16)), mask=((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), other=0.0), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s1(out, ins):
    grid = (524288,)
    t075_s1_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6])
    return out


@triton.jit
def t075_s2_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr):
    _acc0 = tl.zeros([16], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), ((tl.load(in6_ptr + (tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - 8388607, 0), 0) + 0 * tl.arange(0, 16)), mask=((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), other=0.0) - (tl.load(in7_ptr + (tl.program_id(0) + 0 * tl.arange(0, 16)), mask=((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), other=0.0) * (1.0 * (1.0 / 16.0)))) * (tl.load(in6_ptr + (tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - tl.maximum(((((tl.program_id(0) // 512) * 8192) + ((tl.program_id(0) % 512) * 16)) + ((_lv0 * 16) + tl.arange(0, 16))) - 8388607, 0), 0) + 0 * tl.arange(0, 16)), mask=((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), other=0.0) - (tl.load(in7_ptr + (tl.program_id(0) + 0 * tl.arange(0, 16)), mask=((((_lv0 * 16) + tl.arange(0, 16)) < 16) & True), other=0.0) * (1.0 * (1.0 / 16.0))))), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s2(out, ins):
    grid = (524288,)
    t075_s2_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7])
    return out


@triton.jit
def t075_s3_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), ((((tl.load(in6_ptr + (tl.program_id(0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) - (tl.load(in7_ptr + (tl.maximum((((tl.program_id(0) // 8192) * 512) + ((tl.program_id(0) % 8192) // 16)) - tl.maximum((((tl.program_id(0) // 8192) * 512) + ((tl.program_id(0) % 8192) // 16)) - 524287, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) * (1.0 * (1.0 / 16.0)))) * (1.0 / tl.sqrt(((tl.load(in8_ptr + (tl.maximum((((tl.program_id(0) // 8192) * 512) + ((tl.program_id(0) % 8192) // 16)) - tl.maximum((((tl.program_id(0) // 8192) * 512) + ((tl.program_id(0) % 8192) // 16)) - 524287, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) * (1.0 * (1.0 / 16.0))) + (1.0 * (1.0 / 100000.0)))))) * tl.load(in3_ptr + ((tl.program_id(0) % 8192) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)) + tl.load(in4_ptr + ((tl.program_id(0) % 8192) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s3(out, ins):
    grid = (8388608,)
    t075_s3_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8])
    return out


@triton.jit
def t075_s4_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr, in9_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (((0.0 * (1.0 / 1.0)) - tl.load(in9_ptr + (((tl.program_id(0) * 8192) + 0)))))
    for _lv0 in range(0, 8):
        _acc0 = tl.maximum(_acc0, ((0.0 * (1.0 / 1.0)) - tl.load(in9_ptr + (((tl.program_id(0) * 8192) + tl.maximum(((_lv0 * 1024) + tl.arange(0, 1024)) - tl.maximum(((_lv0 * 1024) + tl.arange(0, 1024)) - 8191, 0), 0))))))
    _v = ((0.0 * (1.0 / 1.0)) - tl.max(_acc0, axis=0))
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s4(out, ins):
    grid = (1024,)
    t075_s4_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8], ins[9])
    return out


@triton.jit
def t075_s5_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr, in8_ptr, in9_ptr, in10_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), (tl.load(in10_ptr + ((tl.program_id(0) % 1024) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) + tl.load(in5_ptr + (((tl.program_id(0) // 1024) % 8192) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t075_s5(out, ins):
    grid = (8388608,)
    t075_s5_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7], ins[8], ins[9], ins[10])
    return out


def t075(out, ins):
    _dead = torch.empty(1, device=ins[0].device, dtype=torch.float32)
    _b = [x.reshape(-1) for x in ins] + [_dead] * 6
    _b[6] = torch.empty(8388608, device=ins[0].device, dtype=torch.float32)
    t075_s0(_b[6], _b[:6])
    _b[7] = torch.empty(524288, device=ins[0].device, dtype=torch.float32)
    t075_s1(_b[7], _b[:7])
    _b[8] = torch.empty(524288, device=ins[0].device, dtype=torch.float32)
    t075_s2(_b[8], _b[:8])
    _b[9] = torch.empty(8388608, device=ins[0].device, dtype=torch.float32)
    t075_s3(_b[9], _b[:9])
    _b[6] = _dead
    _b[7] = _dead
    _b[8] = _dead
    _b[10] = torch.empty(1024, device=ins[0].device, dtype=torch.float32)
    t075_s4(_b[10], _b[:10])
    _b[9] = _dead
    _b[11] = out.reshape(-1)
    t075_s5(_b[11], _b[:11])
    _b[10] = _dead
    return out
