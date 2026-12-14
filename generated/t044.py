import torch
import triton
import triton.language as tl


@triton.jit
def _mul_combine(a, b):
    return a * b


@triton.jit
def t044_s0_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr):
    _acc0 = tl.zeros([512], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 2):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 512) + tl.arange(0, 512)) < 576) & ((((((((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3) <= (((tl.program_id(0) // 256) % 256) + 1)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) // 2) < 128)) & ((((_lv0 * 512) + tl.arange(0, 512)) % 3) <= ((tl.program_id(0) % 256) + 1))) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) // 2) < 128))), (tl.load(in0_ptr + ((((((((tl.program_id(0) // 8388608) * 64) + (((((tl.program_id(0) // 65536) % 128) // 128) * 64) + (((_lv0 * 512) + tl.arange(0, 512)) // 9))) * 128) + (tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) // 2)) * 128) + (tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) // 2)) + 0 * tl.arange(0, 512)), mask=((((_lv0 * 512) + tl.arange(0, 512)) < 576) & ((((((((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3) <= (((tl.program_id(0) // 256) % 256) + 1)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) // 2) < 128)) & ((((_lv0 * 512) + tl.arange(0, 512)) % 3) <= ((tl.program_id(0) % 256) + 1))) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) // 2) < 128))), other=0.0) * tl.load(in1_ptr + ((((((((((((tl.program_id(0) // 65536) % 128) // 128) * 64) + (((_lv0 * 512) + tl.arange(0, 512)) // 9)) * 128) + (((tl.program_id(0) // 65536) % 128) % 128)) * 3) + ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3)) * 3) + (((_lv0 * 512) + tl.arange(0, 512)) % 3)) + 0 * tl.arange(0, 512)), mask=((((_lv0 * 512) + tl.arange(0, 512)) < 576) & ((((((((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3) <= (((tl.program_id(0) // 256) % 256) + 1)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 256) % 256) + 1) - ((((_lv0 * 512) + tl.arange(0, 512)) // 3) % 3), 0) // 2) < 128)) & ((((_lv0 * 512) + tl.arange(0, 512)) % 3) <= ((tl.program_id(0) % 256) + 1))) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 256) + 1) - (((_lv0 * 512) + tl.arange(0, 512)) % 3), 0) // 2) < 128))), other=0.0)), 0.0))
    _v = ((tl.sum(_acc0, axis=0) + tl.load(in2_ptr + (((tl.program_id(0) // 65536) % 128)))) * (1.0 * (1.0 / 2.0)))
    tl.store(out_ptr + tl.program_id(0), _v)


def t044_s0(out, ins):
    grid = (134217728,)
    t044_s0_kernel[grid](out, ins[0], ins[1], ins[2])
    return out


@triton.jit
def t044_s1_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 64):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 65536) & True), tl.load(in3_ptr + (((tl.program_id(0) * 65536) + ((_lv0 * 1024) + tl.arange(0, 1024))) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 65536) & True), other=0.0), 0.0))
    _v = (tl.sum(_acc0, axis=0) * (1.0 * (1.0 / 65536.0)))
    tl.store(out_ptr + tl.program_id(0), _v)


def t044_s1(out, ins):
    grid = (2048,)
    t044_s1_kernel[grid](out, ins[0], ins[1], ins[2], ins[3])
    return out


@triton.jit
def t044_s2_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), tl.load(in4_ptr + (tl.maximum((tl.program_id(0) + ((_lv0 * 1) + tl.arange(0, 1))) - tl.maximum((tl.program_id(0) + ((_lv0 * 1) + tl.arange(0, 1))) - 2047, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0), 0.0))
    _v = (tl.sum(_acc0, axis=0) * (1.0 * (1.0 / 1.0)))
    tl.store(out_ptr + tl.program_id(0), _v)


def t044_s2(out, ins):
    grid = (2048,)
    t044_s2_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4])
    return out


def t044(out, ins):
    _dead = torch.empty(1, device=ins[0].device, dtype=torch.float32)
    _b = [x.reshape(-1) for x in ins] + [_dead] * 3
    _b[3] = torch.empty(134217728, device=ins[0].device, dtype=torch.float32)
    t044_s0(_b[3], _b[:3])
    _b[4] = torch.empty(2048, device=ins[0].device, dtype=torch.float32)
    t044_s1(_b[4], _b[:4])
    _b[3] = _dead
    _b[5] = out.reshape(-1)
    t044_s2(_b[5], _b[:5])
    _b[4] = _dead
    return out
