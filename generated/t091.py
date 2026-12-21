import torch
import triton
import triton.language as tl


@triton.jit
def _mul_combine(a, b):
    return a * b


@triton.jit
def t091_s0_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr):
    _acc0 = tl.zeros([1024], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1024) + tl.arange(0, 1024)) < 1024) & ((((((((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4) <= (((tl.program_id(0) // 129) % 129) + 1)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) // 2) < 64)) & ((((_lv0 * 1024) + tl.arange(0, 1024)) % 4) <= ((tl.program_id(0) % 129) + 1))) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) // 2) < 64))), (tl.load(in0_ptr + ((((((((tl.program_id(0) // 2130048) * 64) + (((((tl.program_id(0) // 16641) % 128) // 128) * 64) + (((_lv0 * 1024) + tl.arange(0, 1024)) // 16))) * 64) + (tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) // 2)) * 64) + (tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) // 2)) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 1024) & ((((((((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4) <= (((tl.program_id(0) // 129) % 129) + 1)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) // 2) < 64)) & ((((_lv0 * 1024) + tl.arange(0, 1024)) % 4) <= ((tl.program_id(0) % 129) + 1))) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) // 2) < 64))), other=0.0) * tl.load(in1_ptr + ((((((((((((tl.program_id(0) // 16641) % 128) // 128) * 64) + (((_lv0 * 1024) + tl.arange(0, 1024)) // 16)) * 128) + (((tl.program_id(0) // 16641) % 128) % 128)) * 4) + ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4)) * 4) + (((_lv0 * 1024) + tl.arange(0, 1024)) % 4)) + 0 * tl.arange(0, 1024)), mask=((((_lv0 * 1024) + tl.arange(0, 1024)) < 1024) & ((((((((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4) <= (((tl.program_id(0) // 129) % 129) + 1)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) % 2) == 0)) & ((tl.maximum((((tl.program_id(0) // 129) % 129) + 1) - ((((_lv0 * 1024) + tl.arange(0, 1024)) // 4) % 4), 0) // 2) < 64)) & ((((_lv0 * 1024) + tl.arange(0, 1024)) % 4) <= ((tl.program_id(0) % 129) + 1))) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) % 2) == 0)) & ((tl.maximum(((tl.program_id(0) % 129) + 1) - (((_lv0 * 1024) + tl.arange(0, 1024)) % 4), 0) // 2) < 64))), other=0.0)), 0.0))
    _v = (tl.sum(_acc0, axis=0) + tl.load(in2_ptr + (((tl.program_id(0) // 16641) % 128))))
    tl.store(out_ptr + tl.program_id(0), _v)


def t091_s0(out, ins):
    grid = (272646144,)
    t091_s0_kernel[grid](out, ins[0], ins[1], ins[2], ins[3])
    return out


@triton.jit
def t091_s1_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr):
    _acc0 = tl.zeros([128], dtype=tl.float32) + (tl.load(in4_ptr + ((((((tl.program_id(0) // 16641) * 128) + 0) * 16641) + (tl.program_id(0) % 16641)))))
    for _lv0 in range(0, 1):
        _acc0 = tl.maximum(_acc0, tl.load(in4_ptr + ((((((tl.program_id(0) // 16641) * 128) + tl.maximum(((_lv0 * 128) + tl.arange(0, 128)) - tl.maximum(((_lv0 * 128) + tl.arange(0, 128)) - 127, 0), 0)) * 16641) + (tl.program_id(0) % 16641)))))
    _v = tl.max(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t091_s1(out, ins):
    grid = (2130048,)
    t091_s1_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4])
    return out


@triton.jit
def t091_s2_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr):
    _acc0 = tl.zeros([128], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 128) + tl.arange(0, 128)) < 128) & True), tl.exp((tl.load(in4_ptr + ((((((tl.program_id(0) // 16641) * 128) + ((_lv0 * 128) + tl.arange(0, 128))) * 16641) + (tl.program_id(0) % 16641)) + 0 * tl.arange(0, 128)), mask=((((_lv0 * 128) + tl.arange(0, 128)) < 128) & True), other=0.0) - tl.load(in5_ptr + (tl.program_id(0) + 0 * tl.arange(0, 128)), mask=((((_lv0 * 128) + tl.arange(0, 128)) < 128) & True), other=0.0))), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t091_s2(out, ins):
    grid = (2130048,)
    t091_s2_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5])
    return out


@triton.jit
def t091_s3_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), (tl.exp((tl.load(in4_ptr + (tl.program_id(0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) - tl.load(in5_ptr + (tl.maximum((((tl.program_id(0) // (128 * 16641)) * 16641) + (tl.program_id(0) % 16641)) - tl.maximum((((tl.program_id(0) // (128 * 16641)) * 16641) + (tl.program_id(0) % 16641)) - 2130047, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0))) * (1.0 / tl.load(in6_ptr + (tl.maximum((((tl.program_id(0) // (128 * 16641)) * 16641) + (tl.program_id(0) % 16641)) - tl.maximum((((tl.program_id(0) // (128 * 16641)) * 16641) + (tl.program_id(0) % 16641)) - 2130047, 0), 0) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0))), 0.0))
    _v = tl.sum(_acc0, axis=0)
    tl.store(out_ptr + tl.program_id(0), _v)


def t091_s3(out, ins):
    grid = (272646144,)
    t091_s3_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6])
    return out


@triton.jit
def t091_s4_kernel(out_ptr, in0_ptr, in1_ptr, in2_ptr, in3_ptr, in4_ptr, in5_ptr, in6_ptr, in7_ptr):
    _acc0 = tl.zeros([1], dtype=tl.float32) + (0.0)
    for _lv0 in range(0, 1):
        _acc0 = (_acc0 + tl.where(((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), (tl.load(in7_ptr + ((((((((tl.program_id(0) // 2130048) * 128) + ((tl.program_id(0) // 16641) % 128)) * 129) + ((tl.program_id(0) // 129) % 129)) * 129) + (tl.program_id(0) % 129)) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0) + tl.load(in3_ptr + (((tl.program_id(0) // 16641) % 128) + 0 * tl.arange(0, 1)), mask=((((_lv0 * 1) + tl.arange(0, 1)) < 1) & True), other=0.0)), 0.0))
    _v = (1.0 / ((1.0 * (1.0 / 1.0)) + tl.exp(((0.0 * (1.0 / 1.0)) - (tl.sum(_acc0, axis=0) * (2.0 * (1.0 / 1.0)))))))
    tl.store(out_ptr + tl.program_id(0), _v)


def t091_s4(out, ins):
    grid = (272646144,)
    t091_s4_kernel[grid](out, ins[0], ins[1], ins[2], ins[3], ins[4], ins[5], ins[6], ins[7])
    return out


def t091(out, ins):
    _dead = torch.empty(1, device=ins[0].device, dtype=torch.float32)
    _b = [x.reshape(-1) for x in ins] + [_dead] * 5
    _b[4] = torch.empty(272646144, device=ins[0].device, dtype=torch.float32)
    t091_s0(_b[4], _b[:4])
    _b[5] = torch.empty(2130048, device=ins[0].device, dtype=torch.float32)
    t091_s1(_b[5], _b[:5])
    _b[6] = torch.empty(2130048, device=ins[0].device, dtype=torch.float32)
    t091_s2(_b[6], _b[:6])
    _b[7] = torch.empty(272646144, device=ins[0].device, dtype=torch.float32)
    t091_s3(_b[7], _b[:7])
    _b[4] = _dead
    _b[5] = _dead
    _b[6] = _dead
    _b[8] = out.reshape(-1)
    t091_s4(_b[8], _b[:8])
    _b[7] = _dead
    return out
