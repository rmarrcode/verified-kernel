"""Reference solutions for quiz/cnn.py. Don't read until you've tried."""
import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------- A1
def conv_output_size(size, kernel, stride=1, padding=0, dilation=1):
    return (size + 2 * padding - dilation * (kernel - 1) - 1) // stride + 1


# ---------------------------------------------------------------- A2
def conv2d_naive(x, weight, bias=None, stride=1, padding=0):
    N, C, H, W = x.shape
    O, _, KH, KW = weight.shape
    x = F.pad(x, (padding, padding, padding, padding))
    OH = conv_output_size(H, KH, stride, padding)
    OW = conv_output_size(W, KW, stride, padding)
    out = x.new_zeros(N, O, OH, OW)
    for i in range(OH):
        for j in range(OW):
            hs, ws = i * stride, j * stride
            patch = x[:, :, hs:hs + KH, ws:ws + KW]  # (N, C, KH, KW)
            out[:, :, i, j] = torch.einsum("nckl,ockl->no", patch, weight)
    if bias is not None:
        out = out + bias.view(1, O, 1, 1)
    return out


# ---------------------------------------------------------------- A3
def im2col(x, kh, kw, stride=1, padding=0):
    N, C, H, W = x.shape
    x = F.pad(x, (padding, padding, padding, padding))
    OH = conv_output_size(H, kh, stride, padding)
    OW = conv_output_size(W, kw, stride, padding)
    cols = []
    for di in range(kh):
        for dj in range(kw):
            sl = x[:, :, di:di + stride * (OH - 1) + 1:stride,
                         dj:dj + stride * (OW - 1) + 1:stride]  # (N, C, OH, OW)
            cols.append(sl)
    cols = torch.stack(cols, dim=2)  # (N, C, kh*kw, OH, OW)
    return cols.reshape(N, C * kh * kw, OH * OW)


# ---------------------------------------------------------------- A4
def conv2d(x, weight, bias=None, stride=1, padding=0, groups=1):
    N, C, H, W = x.shape
    O, Cg, KH, KW = weight.shape
    OH = conv_output_size(H, KH, stride, padding)
    OW = conv_output_size(W, KW, stride, padding)
    cols = im2col(x, KH, KW, stride, padding)          # (N, C*KH*KW, L)
    cols = cols.view(N, groups, Cg * KH * KW, OH * OW)  # channels are outermost
    w = weight.view(groups, O // groups, Cg * KH * KW)
    out = torch.einsum("gok,ngkl->ngol", w, cols).reshape(N, O, OH, OW)
    if bias is not None:
        out = out + bias.view(1, O, 1, 1)
    return out


# ---------------------------------------------------------------- A5
def max_pool2d(x, kernel, stride=None):
    stride = kernel if stride is None else stride
    N, C, H, W = x.shape
    OH = conv_output_size(H, kernel, stride)
    OW = conv_output_size(W, kernel, stride)
    cols = im2col(x, kernel, kernel, stride).view(N, C, kernel * kernel, OH * OW)
    return cols.amax(dim=2).view(N, C, OH, OW)


# ---------------------------------------------------------------- A6
def batch_norm2d(x, gamma, beta, running_mean, running_var,
                 training, momentum=0.1, eps=1e-5):
    if training:
        mean = x.mean(dim=(0, 2, 3))
        var = x.var(dim=(0, 2, 3), unbiased=False)
        n = x.numel() // x.shape[1]
        with torch.no_grad():
            running_mean.mul_(1 - momentum).add_(momentum * mean)
            running_var.mul_(1 - momentum).add_(momentum * var * n / (n - 1))
    else:
        mean, var = running_mean, running_var
    xhat = (x - mean.view(1, -1, 1, 1)) / torch.sqrt(var.view(1, -1, 1, 1) + eps)
    return gamma.view(1, -1, 1, 1) * xhat + beta.view(1, -1, 1, 1)


# ---------------------------------------------------------------- A7
class Conv2d(nn.Module):
    def __init__(self, in_ch, out_ch, kernel_size, stride=1, padding=0,
                 groups=1, bias=True):
        super().__init__()
        self.stride, self.padding, self.groups = stride, padding, groups
        self.weight = nn.Parameter(
            torch.empty(out_ch, in_ch // groups, kernel_size, kernel_size))
        nn.init.kaiming_normal_(self.weight, nonlinearity="relu")
        self.bias = nn.Parameter(torch.zeros(out_ch)) if bias else None

    def forward(self, x):
        return conv2d(x, self.weight, self.bias, self.stride, self.padding,
                      self.groups)


# ---------------------------------------------------------------- A8
class BatchNorm2d(nn.Module):
    def __init__(self, num_features, momentum=0.1, eps=1e-5):
        super().__init__()
        self.momentum, self.eps = momentum, eps
        self.weight = nn.Parameter(torch.ones(num_features))
        self.bias = nn.Parameter(torch.zeros(num_features))
        self.register_buffer("running_mean", torch.zeros(num_features))
        self.register_buffer("running_var", torch.ones(num_features))

    def forward(self, x):
        return batch_norm2d(x, self.weight, self.bias, self.running_mean,
                            self.running_var, self.training, self.momentum,
                            self.eps)


# ---------------------------------------------------------------- A9
class ResidualBlock(nn.Module):
    def __init__(self, in_ch, out_ch, stride=1):
        super().__init__()
        self.conv1 = Conv2d(in_ch, out_ch, 3, stride, 1, bias=False)
        self.bn1 = BatchNorm2d(out_ch)
        self.conv2 = Conv2d(out_ch, out_ch, 3, 1, 1, bias=False)
        self.bn2 = BatchNorm2d(out_ch)
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                Conv2d(in_ch, out_ch, 1, stride, 0, bias=False),
                BatchNorm2d(out_ch))
        else:
            self.shortcut = nn.Identity()

    def forward(self, x):
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        return F.relu(out + self.shortcut(x))


# ---------------------------------------------------------------- A10
class SmallResNet(nn.Module):
    def __init__(self, in_ch=3, num_classes=10, widths=(16, 32, 64)):
        super().__init__()
        self.stem = nn.Sequential(
            Conv2d(in_ch, widths[0], 3, 1, 1, bias=False),
            BatchNorm2d(widths[0]), nn.ReLU())
        blocks, prev = [], widths[0]
        for i, w in enumerate(widths):
            blocks.append(ResidualBlock(prev, w, stride=1 if i == 0 else 2))
            prev = w
        self.blocks = nn.Sequential(*blocks)
        self.head = nn.Linear(prev, num_classes)

    def forward(self, x):
        x = self.blocks(self.stem(x))
        return self.head(x.mean(dim=(2, 3)))

