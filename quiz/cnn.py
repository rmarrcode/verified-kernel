"""Part A: build a CNN from scratch.

Fill in every `raise NotImplementedError`. Check yourself with
    pytest quiz/test_cnn.py -v                     (all of Part A)
    pytest quiz/test_cnn.py -v -k A4               (one question)

Allowed: tensor indexing/slicing/reshape/permute, matmul/einsum, sum/mean/var/
amax, F.pad, F.relu, nn.Module, nn.Parameter, nn.Linear, nn.Sequential,
nn.Identity, nn.ReLU, nn.init.*.
Not allowed (test_A0 checks): F.conv2d, nn.Conv2d, F.unfold / Tensor.unfold,
pooling ops, F.batch_norm, nn.BatchNorm2d, torchvision.

Shapes: images are (N, C, H, W). Conv weights are (out_ch, in_ch // groups, KH, KW).
"""
import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------- A1 (warm-up)
def conv_output_size(size, kernel, stride=1, padding=0, dilation=1):
    """Spatial output size of a convolution along one axis (an int).

    Example: size=32, kernel=3, stride=2, padding=1 -> 16.
    """
    return ( ((padding * 2) + size) - kernel + 1) / stride



def _single_conv(x_slice, weight_slice):
    result = 0
    for i in len(x_slice):
        for j in len(x_slice[0]):
            result = x_slice[i][j] * weight_slice[i][j]
# ---------------------------------------------------------------- A2
def conv2d_naive(x, weight, bias=None, stride=1, padding=0):
    """2-D convolution (really cross-correlation, like PyTorch) with plain loops.

    x: (N, C, H, W), weight: (O, C, KH, KW), bias: (O,) or None.
    Returns (N, O, OH, OW). Loops over output positions are fine here;
    kernels may be non-square.
    """
    OH = conv_output_size(H, KH, stride, padding) 
    OW = conv_output_size(W, KW, stride, padding) 
    result = torch.zeros(N, O, OH, OW)
    O, C, KH, KW = weight.shape()
    for n in N:
        for c in C:
            for i in OH:
                for j in OW:
                result[n][c][i][j] = _single_conv(x[n][c][i:i+KH], weight[n][c][j][j:KW]) + bias
    return result    



# ---------------------------------------------------------------- A3
def im2col(x, kh, kw, stride=1, padding=0):
    """Gather every receptive field into a column.

    x: (N, C, H, W) -> (N, C*kh*kw, L), where L = OH*OW.
    Must match F.unfold exactly: the C*kh*kw axis is ordered channel-major
    (c, then kernel row, then kernel column), and L is row-major over output
    positions.
    Hint: you only need kh*kw strided slices, not a loop over L.
    """
    raise NotImplementedError


# ---------------------------------------------------------------- A4
def conv2d(x, weight, bias=None, stride=1, padding=0, groups=1):
    """Fast convolution: im2col followed by one matrix multiply.

    Same contract as F.conv2d (square stride/padding), including `groups`:
    input channels are split into `groups` equal chunks, and output chunk g
    only sees input chunk g. groups == C gives a depthwise conv.
    It must be differentiable (autograd will handle that if you use torch ops).
    """
    raise NotImplementedError


# ---------------------------------------------------------------- A5
def max_pool2d(x, kernel, stride=None):
    """Max pooling with no padding. stride defaults to kernel.

    x: (N, C, H, W) -> (N, C, OH, OW). Gradients should flow only to the
    winning element of each window (they will, if you build it from torch ops).
    """
    raise NotImplementedError


# ---------------------------------------------------------------- A6
def batch_norm2d(x, gamma, beta, running_mean, running_var,
                 training, momentum=0.1, eps=1e-5):
    """Batch norm over (N, H, W) for each channel.

    training=True: normalise with this batch's mean and (biased) variance, and
        update running_mean / running_var *in place*:
            running = (1 - momentum) * running + momentum * batch_stat
        PyTorch stores the *unbiased* variance in running_var.
    training=False: normalise with running_mean / running_var and leave them alone.
    gamma, beta, running_*: shape (C,). Returns a tensor shaped like x.
    """
    raise NotImplementedError


# ---------------------------------------------------------------- A7
class Conv2d(nn.Module):
    """A conv layer built on your `conv2d`.

    Attributes the tests look for:
        self.weight: nn.Parameter (out_ch, in_ch // groups, k, k)
        self.bias:   nn.Parameter (out_ch,), or None if bias=False
    Initialise weights from the fan-in (e.g. nn.init.kaiming_normal_), not zeros.
    """

    def __init__(self, in_ch, out_ch, kernel_size, stride=1, padding=0,
                 groups=1, bias=True):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- A8
class BatchNorm2d(nn.Module):
    """A batch-norm layer built on your `batch_norm2d`.

    Parameters: self.weight (ones), self.bias (zeros), shape (C,).
    Buffers (use register_buffer, so .to()/.state_dict() handle them):
        self.running_mean (zeros), self.running_var (ones).
    Use self.training to pick the mode.
    """

    def __init__(self, num_features, momentum=0.1, eps=1e-5):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- A9
class ResidualBlock(nn.Module):
    """ResNet "basic block":

        out = relu(bn1(conv1(x)))        conv1: 3x3, stride=stride, pad 1, no bias
        out = bn2(conv2(out))            conv2: 3x3, stride 1, pad 1, no bias
        out = relu(out + shortcut(x))

    shortcut is the identity when stride == 1 and in_ch == out_ch; otherwise
    it's a 1x1 conv (stride=stride, no bias) followed by a BatchNorm2d.
    Name the layers conv1, bn1, conv2, bn2, shortcut. Use your Conv2d / BatchNorm2d.
    """

    def __init__(self, in_ch, out_ch, stride=1):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- A10
class SmallResNet(nn.Module):
    """A tiny ResNet classifier.

        stem:   3x3 conv (in_ch -> widths[0], pad 1, no bias) + BN + ReLU
        blocks: one ResidualBlock per width; the first has stride 1,
                each later one has stride 2 (halving H and W)
        head:   global average pool over H, W, then nn.Linear -> num_classes

    It must work for any input H, W. Test A10 also trains it, so a bug that
    only hurts learning (wrong BN, missing ReLU, ...) will show up there.
    """

    def __init__(self, in_ch=3, num_classes=10, widths=(16, 32, 64)):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError

