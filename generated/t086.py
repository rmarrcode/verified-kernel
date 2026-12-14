import torch
import triton
import triton.language as tl


@triton.jit
def _mul_combine(a, b):
    return a * b


@triton.jit
def t086_s0_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 8):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), (tl.load(in0_ptr + ((((tl.program_id(0) // 8192) * 8192) + ((_lv0 * 1024) + tl.arange(0, 1024))) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), other=0.0) * tl.load(in1_ptr + ((((tl.program_id(0) % 8192) * 8192) + ((_lv0 * 1024) + tl.arange(0, 1024))) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 8192) & True), other=0.0)), 0.0))
    _v = (((1.0 * (1.0 / 2.0)) * ((tl.sum(_acc0, axis=0) + tl.load(in2_ptr + ((tl.program_id(0) % 8192)))) / (10.0 * (1.0 / 1.0)))) * ((1.0 * (1.0 / 1.0)) + tl.erf((((tl.sum(_acc0, axis=0) + tl.load(in2_ptr + ((tl.program_id(0) % 8192)))) / (10.0 * (1.0 / 1.0))) * (1.0 / tl.sqrt((2.0 * (1.0 / 1.0))))))))
    tl.store(out_ptr + tl.program_id(0), _v)


def t086_s0(out, ins):
    grid = (8388608,)
    t086_s0_kernel[grid](out, ins[0], ins[1], ins[2])
    return out


def t086(out, ins):
    _dead = torch.empty(1, device=ins[0].device, dtype=torch.float32)
    _b = [x.reshape(-1) for x in ins] + [_dead] * 1
    _b[3] = out.reshape(-1)
    t086_s0(_b[3], _b[:3])
    return out
