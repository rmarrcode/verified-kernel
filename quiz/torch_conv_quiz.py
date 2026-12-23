"""
Quiz: using PyTorch's built-in ops on time series, images and volumes.

Standalone file. Nothing here is graded and there are no tests; fill in each
`raise NotImplementedError` and check your work however you like.
Unlike Part A/B, built-ins are the POINT here: use torch.nn / torch.nn.functional.

Layouts used throughout (PyTorch is channels-first):
    time series  (N, C, L)
    images       (N, C, H, W)
    volumes      (N, C, D, H, W)

Each question says what to return. "One call" means you should be able to do
it with a single conv/pool/interp call (plus reshapes / weight construction).
Short-answer questions are at the bottom.
"""

import math

import torch
import torch.nn as nn
import torch.nn.functional as F


# =============================================================================
# Part 0: warm-up — shapes and argument conventions
# =============================================================================

def q0_1_out_len(L, kernel, stride=1, padding=0, dilation=1):
    """Return the output length PyTorch's conv/pool uses along one axis.

    It is the same formula for conv1d/2d/3d and max/avg pool (ceil_mode=False).
    e.g. q0_1_out_len(10, 3, stride=2, padding=1, dilation=2) -> 4
    """

    raise NotImplementedError


def q0_2_pad_volume(x, d=(0, 0), h=(0, 0), w=(0, 0)):
    """x: (N, C, D, H, W). Pad depth by d=(front, back), height by h=(top, bottom),
    width by w=(left, right) using ONE F.pad call.

    Trap: F.pad's tuple lists the LAST dim first.
    """
    raise NotImplementedError


def q0_3_same_padding(kernel, dilation=1):
    """Return the symmetric padding that keeps length unchanged at stride 1
    for an ODD effective kernel. Then answer in a comment: why does
    `padding='same'` refuse to work with stride > 1?
    """
    raise NotImplementedError


# =============================================================================
# Part 1: time series  (N, C, L)
# =============================================================================

def q1_1_channels_last_conv(x, conv: nn.Conv1d):
    """x arrives as (N, L, C) — the layout RNNs / transformers / pandas give you.
    Apply `conv` and return the result in (N, L', C_out) layout.
    """
    # Conv1d wants (N, C, L): swap the last two axes in, swap them back out.
    # `conv(x)` directly would treat L as channels — it crashes if L != C_in,
    # and silently mixes time steps if L happens to equal C_in.
    return conv(x.transpose(1, 2)).transpose(1, 2)


def q1_2_causal_conv(x, weight, bias=None, dilation=1):
    """Causal dilated conv: output[t] may depend only on x[..., :t+1].
    x: (N, C_in, L), weight: (C_out, C_in, K). Output length must equal L.

    Use F.pad + F.conv1d. How much left padding, and why none on the right?
    """

    raise NotImplementedError


def q1_3_moving_average(x, window):
    """Per-channel moving average of x: (N, C, L) with ONE F.conv1d call.
    Output length L - window + 1. Channels must not mix.

    Hint: groups=C and a weight of shape (C, 1, window).
    Then do it again with F.avg_pool1d and convince yourself they match.
    """
    raise NotImplementedError


def q1_4_sliding_windows(x, size, step):
    """x: (N, C, L) -> (N, num_windows, C, size) of overlapping windows,
    no copy, no loop. Use Tensor.unfold (NOT F.unfold).
    """
    raise NotImplementedError


def q1_5_reflect_smooth(x, kernel_1d):
    """Smooth each channel of x: (N, C, L) with the same 1-D kernel (odd length K),
    keeping length L, using REFLECT padding instead of zeros so the ends
    aren't pulled toward 0. Which padding modes work with F.pad on 3-D input?
    """
    raise NotImplementedError


def q1_6_downsample_upsample(x, factor):
    """x: (N, C, L) with L divisible by `factor`.
    1. Downsample by averaging non-overlapping blocks of `factor` (one call).
    2. Upsample back to length L with linear interpolation (one call).
    Return (down, up). What does align_corners change here?
    """
    raise NotImplementedError


def q1_7_learned_upsampler(c_in, c_out, factor):
    """Return an nn.ConvTranspose1d that maps length L -> exactly L * factor
    for every L. Pick kernel_size / stride / padding (/ output_padding).
    """
    raise NotImplementedError


class Q1_8_TCN(nn.Module):
    """Temporal conv net: `n_layers` causal conv blocks with kernel K and
    dilation 1, 2, 4, ..., each followed by ReLU and a residual connection
    (1x1 conv on the skip path if channels change). Output (N, hidden, L).

    Then: write `receptive_field()` returning how many past steps the last
    output sees (including itself). Formula, not measurement.
    """

    def __init__(self, c_in, hidden, n_layers, kernel=3):
        super().__init__()

        self.conv1 = nn.Conv1d(c_in, c_in, kernel)
        
    def forward(self, x):
        raise NotImplementedError

    def receptive_field(self):
        raise NotImplementedError


def q1_9_global_pool_classifier(c_in, n_classes):
    """Return an nn.Sequential that classifies variable-length series
    (N, c_in, L) -> (N, n_classes) for ANY L >= 8. Use at least two conv
    layers and an adaptive pool. Why does nn.Flatten() + nn.Linear alone fail
    on variable L?
    """
    raise NotImplementedError


# =============================================================================
# Part 2: images  (N, C, H, W)
# =============================================================================

class Q2_ImageCNN(nn.Module):
    """Build this image classifier layer by layer.

    Input:  x of shape (N, 3, 64, 64)   (RGB images)
    Output:     shape (N, 10)           (class logits)

    Architecture (shape after each step, for N images):
        1. Conv2d 3 -> 16, kernel 3, padding 1, then BatchNorm2d, ReLU
                                                        -> (N, 16, 64, 64)
        2. MaxPool2d 2                                  -> (N, 16, 32, 32)

        3. Conv2d 16 -> 32, kernel 3, padding 1, then BatchNorm2d, ReLU
                                                        -> (N, 32, 32, 32)
        4. MaxPool2d 2                                  -> (N, 32, 16, 16)

        5. Conv2d 32 -> 64, kernel 3, stride 2, padding 1, then BatchNorm2d, ReLU
                                                        -> (N, 64, 8, 8)
        6. AdaptiveAvgPool2d(1), then flatten           -> (N, 64)
        7. Linear 64 -> 10                              -> (N, 10)

    Follow-ups (answer in comments):
        - Why does each conv use bias=False when it's followed by BatchNorm?
        - Total parameter count?
        - Does the model still work on (N, 3, 100, 100)? Why?
    """

    def __init__(self, in_channels=3, n_classes=10):
        super().__init__()
        self.l1 = nn.Conv2d(in_channels, 16, 3, 1, 1) 
        self.bn = nn.BatchNorm2d(16) 
        self.relu = nn.ReLU() 
        self.pool = nn.MaxPool2d(2) 

        self.l2 = nn.Conv2d(16, 32, 3, 1, 1)
        self.bn2 = nn.BatchNorm2d(32)
        self.l3 = nn.Conv2d(32, 64, 3, 2, 1)
        self.bn3 = nn.BatchNorm2d(64)

        self.a_pool = nn.AdaptiveAvgPool2d(1)
        
        self.l4 = nn.Linear(64, n_classes)

    def forward(self, x):
        x = self.l1(x) # (N, 16, 64, 64)
        x = self.bn(x) # (N, 16, 64, 64)
        x = self.relu(x) # (N, 16, 64, 64)
        x = self.pool(x) # (N, 16, 32, 32)
        
        x = self.l2(x) # (N, 32, 32, 32)
        x = self.bn2(x) # (N, 32, 32, 32)
        x = self.relu(x) # (N, 32, 32, 32)
        x = self.pool(x) # (N, 32, 16, 16)

        x = self.l3(x) # (N, 64, 8, 8)
        x = self.bn3(x)
        x = self.relu(x)
        x = self.a_pool(x).flatten(1)
        x = self.l4(x)
        return x





        







# =============================================================================
# Part 3: volumes  (N, C, D, H, W)  — CT/MRI, video as (N, C, T, H, W)
# =============================================================================

class Q3_VolumeCNN(nn.Module):
    """Build this 3-D classifier layer by layer.

    Input:  x of shape (N, 1, 32, 64, 64)   (one-channel scans, D x H x W)
    Output:     shape (N, 4)                (class logits)

    Architecture (shape after each step, for N volumes):
        1. Conv3d 1 -> 8, kernel 3, padding 1, then BatchNorm3d, ReLU
                                                        -> (N, 8, 32, 64, 64)
        2. MaxPool3d with kernel (1, 2, 2)   (pool H, W only, not D)
                                                        -> (N, 8, 32, 32, 32)
        3. Conv3d 8 -> 16, kernel 3, stride 2, padding 1, then BatchNorm3d, ReLU
                                                        -> (N, 16, 16, 16, 16)
        4. Conv3d 16 -> 32, kernel 3, stride 2, padding 1, then BatchNorm3d, ReLU
                                                        -> (N, 32, 8, 8, 8)
        5. AdaptiveAvgPool3d(1), then flatten           -> (N, 32)
        6. Linear 32 -> 4                               -> (N, 4)

    Follow-ups (answer in comments):
        - Why pool only H and W in step 2? (Hint: input is 32 x 64 x 64.)
        - Total parameter count? How does a 3x3x3 conv compare with a 3x3 one?
        - Activation memory of step 1's output for N=2 in float32?
    """

    def __init__(self, in_channels=1, n_classes=4):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# =============================================================================
# Part 4: cross-cutting
# =============================================================================

def q4_1_generic_conv(x, out_channels, kernel):
    """Write one function that builds the right ConvNd (1, 2 or 3) from x.ndim
    and applies it with 'same' padding. Return the output.
    """
    raise NotImplementedError


def q4_2_receptive_field(layers):
    """layers: list of (kernel, stride, dilation) along one axis, input first.
    Return the receptive field of one output unit.
    r = 1; jump = 1; for each layer: r += (k-1)*d*jump; jump *= s
    (Implement it, then check by backprop of one output unit onto an input.)
    """
    raise NotImplementedError


def q4_3_channels_last(model: nn.Module, x):
    """Convert model and x to torch.channels_last (2-D) / channels_last_3d (3-D)
    and run it. What changes in the tensor, and what doesn't (shape? strides?)?
    """
    raise NotImplementedError


# =============================================================================
# Short answer (write in comments)
# =============================================================================
#
# S1. Conv1d(64, 128, kernel_size=5) vs Conv2d(64, 128, 5) vs Conv3d(64, 128, 5):
#     parameter counts with bias?
#
# S2. Your series is (N, L, C) and you call nn.Conv1d(C, ...) on it directly.
#     When does this crash, and when does it silently run and produce garbage?
#
# S3. Why does F.conv1d with groups=C and weight (C, 1, K) not mix channels?
#     What shape would the weight be with groups=C and out_channels=2C?
#
# S4. ConvTranspose2d(k=3, s=2, p=1) on 7x7 gives 13x13. Why can't PyTorch
#     know you wanted 14x14, and what does output_padding fix?
#
# S5. For time series forecasting, what goes wrong if you use symmetric
#     padding='same' instead of causal padding? How would you detect it?
#
# S6. A CT scan is 512x512x300 voxels, 1 channel, float32. How big is one
#     activation map with 32 channels at full resolution? What are two
#     standard ways to make 3-D training fit in memory?
#
# S7. Treating video as (N, C, T, H, W) for Conv3d vs folding T into the batch
#     for Conv2d: what can each one learn that the other can't?
#
# S8. When is F.interpolate(..., mode='nearest') the ONLY correct choice?
#
# S9. BatchNorm3d with batch size 2 on volumes: what goes wrong, and what do
#     people use instead?
#
# S10. Dilated convs vs pooling for enlarging receptive field: one advantage
#      and one known artefact of dilation.

