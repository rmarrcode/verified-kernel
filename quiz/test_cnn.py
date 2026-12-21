"""Tests for Part A (CNNs). Run: pytest quiz/test_cnn.py -v"""
import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from _impl import cnn
from _banned import assert_no_banned_calls

torch.manual_seed(0)
D = torch.float64


def close(a, b, tol=1e-8):
    torch.testing.assert_close(a, b, rtol=tol, atol=tol)


def test_A0_no_shortcuts():
    assert_no_banned_calls(cnn)


# ---------------------------------------------------------------- A1
@pytest.mark.parametrize("size,k,s,p,d", [
    (32, 3, 1, 1, 1), (32, 3, 2, 1, 1), (7, 7, 1, 0, 1), (224, 7, 2, 3, 1),
    (10, 3, 1, 0, 2), (5, 2, 2, 0, 1), (6, 4, 3, 1, 1),
])
def test_A1_conv_output_size(size, k, s, p, d):
    x = torch.zeros(1, 1, size, size)
    w = torch.zeros(1, 1, k, k)
    expected = F.conv2d(x, w, stride=s, padding=p, dilation=d).shape[-1]
    assert cnn.conv_output_size(size, k, s, p, d) == expected


# ---------------------------------------------------------------- A2
@pytest.mark.parametrize("stride,padding", [(1, 0), (1, 1), (2, 1), (3, 2)])
def test_A2_conv2d_naive(stride, padding):
    x = torch.randn(2, 3, 9, 8, dtype=D)
    w = torch.randn(4, 3, 3, 3, dtype=D)
    b = torch.randn(4, dtype=D)
    close(cnn.conv2d_naive(x, w, b, stride, padding),
          F.conv2d(x, w, b, stride, padding))
    close(cnn.conv2d_naive(x, w, None, stride, padding),
          F.conv2d(x, w, None, stride, padding))


def test_A2_conv2d_naive_nonsquare_kernel():
    x = torch.randn(1, 2, 6, 7, dtype=D)
    w = torch.randn(3, 2, 2, 4, dtype=D)
    close(cnn.conv2d_naive(x, w), F.conv2d(x, w))


# ---------------------------------------------------------------- A3
@pytest.mark.parametrize("kh,kw,stride,padding", [
    (3, 3, 1, 0), (3, 3, 1, 1), (2, 4, 2, 1), (1, 1, 1, 0), (5, 5, 3, 2),
])
def test_A3_im2col_matches_unfold(kh, kw, stride, padding):
    x = torch.randn(2, 3, 10, 11, dtype=D)
    close(cnn.im2col(x, kh, kw, stride, padding),
          F.unfold(x, (kh, kw), stride=stride, padding=padding))


# ---------------------------------------------------------------- A4
@pytest.mark.parametrize("stride,padding", [(1, 0), (1, 1), (2, 1), (2, 3)])
def test_A4_conv2d(stride, padding):
    x = torch.randn(2, 4, 12, 10, dtype=D)
    w = torch.randn(6, 4, 3, 5, dtype=D)
    b = torch.randn(6, dtype=D)
    close(cnn.conv2d(x, w, b, stride, padding),
          F.conv2d(x, w, b, stride, padding))


@pytest.mark.parametrize("groups", [2, 4])
def test_A4_conv2d_groups(groups):
    x = torch.randn(2, 4, 8, 8, dtype=D)
    w = torch.randn(8, 4 // groups, 3, 3, dtype=D)
    close(cnn.conv2d(x, w, None, 1, 1, groups),
          F.conv2d(x, w, None, 1, 1, groups=groups))


def test_A4_conv2d_depthwise():
    x = torch.randn(2, 6, 8, 8, dtype=D)
    w = torch.randn(6, 1, 3, 3, dtype=D)
    close(cnn.conv2d(x, w, None, 2, 1, groups=6),
          F.conv2d(x, w, None, 2, 1, groups=6))


def test_A4_conv2d_gradients():
    x = torch.randn(2, 3, 7, 7, dtype=D, requires_grad=True)
    w = torch.randn(4, 3, 3, 3, dtype=D, requires_grad=True)
    b = torch.randn(4, dtype=D, requires_grad=True)
    assert torch.autograd.gradcheck(
        lambda x, w, b: cnn.conv2d(x, w, b, 2, 1), (x, w, b))


# ---------------------------------------------------------------- A5
@pytest.mark.parametrize("k,s", [(2, None), (3, 2), (3, 1), (2, 1)])
def test_A5_max_pool2d(k, s):
    x = torch.randn(2, 3, 9, 8, dtype=D)
    close(cnn.max_pool2d(x, k, s), F.max_pool2d(x, k, s))


def test_A5_max_pool2d_gradient_goes_to_max():
    x = torch.randn(1, 1, 4, 4, dtype=D, requires_grad=True)
    cnn.max_pool2d(x, 2).sum().backward()
    ref = x.detach().clone().requires_grad_(True)
    F.max_pool2d(ref, 2).sum().backward()
    close(x.grad, ref.grad)


def test_A5_max_pool2d_negative_inputs():
    # A zero-initialised accumulator would get this wrong.
    x = -torch.rand(1, 2, 4, 4, dtype=D) - 1
    close(cnn.max_pool2d(x, 2), F.max_pool2d(x, 2))


# ---------------------------------------------------------------- A6
def _bn_inputs(C=5):
    x = torch.randn(4, C, 6, 7, dtype=D) * 3 + 2
    g = torch.randn(C, dtype=D)
    b = torch.randn(C, dtype=D)
    rm = torch.randn(C, dtype=D)
    rv = torch.rand(C, dtype=D) + 0.5
    return x, g, b, rm, rv


def test_A6_batch_norm_train_output_and_running_stats():
    x, g, b, rm, rv = _bn_inputs()
    rm2, rv2 = rm.clone(), rv.clone()
    out = cnn.batch_norm2d(x, g, b, rm, rv, True, 0.1, 1e-5)
    ref = F.batch_norm(x, rm2, rv2, g, b, True, 0.1, 1e-5)
    close(out, ref)
    close(rm, rm2)  # running stats must be updated in place
    close(rv, rv2)  # hint: running_var uses the *unbiased* variance


def test_A6_batch_norm_eval_uses_running_stats():
    x, g, b, rm, rv = _bn_inputs()
    rm0, rv0 = rm.clone(), rv.clone()
    out = cnn.batch_norm2d(x, g, b, rm, rv, False, 0.1, 1e-5)
    close(out, F.batch_norm(x, rm0, rv0, g, b, False, 0.1, 1e-5))
    close(rm, rm0)  # eval mode must not touch running stats
    close(rv, rv0)


# ---------------------------------------------------------------- A7
def test_A7_conv2d_module():
    m = cnn.Conv2d(4, 8, 3, stride=2, padding=1, groups=2)
    assert m.weight.shape == (8, 2, 3, 3)
    assert m.bias.shape == (8,)
    assert isinstance(m.weight, nn.Parameter)
    x = torch.randn(2, 4, 9, 9)
    close(m(x), F.conv2d(x, m.weight, m.bias, 2, 1, groups=2), 1e-5)
    nb = cnn.Conv2d(3, 5, 1, bias=False)
    assert nb.bias is None
    assert sum(p.numel() for p in nb.parameters()) == 15


def test_A7_conv2d_module_init_is_not_zero_or_huge():
    m = cnn.Conv2d(64, 64, 3, padding=1)
    std = m.weight.std().item()
    assert 0.01 < std < 0.2, f"weight std {std:.4f}: use a fan-in based init"


# ---------------------------------------------------------------- A8
def test_A8_batchnorm_module():
    m = cnn.BatchNorm2d(5).double()
    ref = nn.BatchNorm2d(5).double()
    names = {n for n, _ in m.named_parameters()}
    assert names == {"weight", "bias"}
    bufs = {n for n, _ in m.named_buffers()}
    assert {"running_mean", "running_var"} <= bufs, "use register_buffer"
    for _ in range(3):
        x = torch.randn(4, 5, 3, 3, dtype=D) * 2 + 1
        close(m(x), ref(x))
    close(m.running_mean, ref.running_mean)
    close(m.running_var, ref.running_var)
    m.eval(); ref.eval()
    x = torch.randn(4, 5, 3, 3, dtype=D)
    close(m(x), ref(x))


# ---------------------------------------------------------------- A9
def _nparams(m):
    return sum(p.numel() for p in m.parameters())


def test_A9_residual_block_identity_shortcut():
    blk = cnn.ResidualBlock(16, 16, stride=1)
    x = torch.randn(2, 16, 8, 8)
    assert blk(x).shape == (2, 16, 8, 8)
    # conv1 + bn1 + conv2 + bn2, convs without bias, no shortcut params
    assert _nparams(blk) == 16 * 16 * 9 * 2 + 4 * 16
    assert (blk(x) >= 0).all(), "block should end with a ReLU"


def test_A9_residual_block_projection_shortcut():
    blk = cnn.ResidualBlock(16, 32, stride=2)
    x = torch.randn(2, 16, 8, 8)
    assert blk(x).shape == (2, 32, 4, 4)
    main = 16 * 32 * 9 + 32 * 32 * 9 + 4 * 32
    shortcut = 16 * 32 + 2 * 32  # 1x1 conv (no bias) + BN
    assert _nparams(blk) == main + shortcut


def test_A9_residual_block_is_residual():
    # If the main branch outputs zero, the block should become relu(x).
    blk = cnn.ResidualBlock(8, 8)
    with torch.no_grad():
        blk.bn2.weight.zero_()
        blk.bn2.bias.zero_()
    x = torch.randn(2, 8, 5, 5)
    close(blk(x), F.relu(x), 1e-6)


# ---------------------------------------------------------------- A10
def test_A10_small_resnet_shapes():
    net = cnn.SmallResNet(in_ch=3, num_classes=7, widths=(8, 16, 32))
    assert net(torch.randn(2, 3, 16, 16)).shape == (2, 7)
    assert net(torch.randn(1, 3, 20, 12)).shape == (1, 7)  # any input size


def test_A10_small_resnet_can_overfit():
    torch.manual_seed(0)
    net = cnn.SmallResNet(in_ch=3, num_classes=4, widths=(8, 16))
    x = torch.randn(16, 3, 12, 12)
    y = torch.randint(0, 4, (16,))
    opt = torch.optim.Adam(net.parameters(), lr=1e-2)
    for _ in range(80):
        opt.zero_grad()
        F.cross_entropy(net(x), y).backward()
        opt.step()
    net.eval()
    acc = (net(x).argmax(-1) == y).float().mean().item()
    assert acc == 1.0, f"train accuracy {acc:.2f}; the net should memorise 16 images"

