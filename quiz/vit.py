"""Part B: build a Vision Transformer (ViT, Dosovitskiy et al. 2020) from scratch.

Fill in every `raise NotImplementedError`. Check yourself with
    pytest quiz/test_vit.py -v                     (all of Part B)
    pytest quiz/test_vit.py -v -k B6               (one question)

Allowed: tensor indexing/reshape/view/permute/transpose, matmul/einsum, exp,
sum/mean/var/amax, masked_fill, torch.cat, F.gelu, nn.Module, nn.Parameter,
nn.Linear, nn.ModuleList, nn.Sequential, nn.init.*.
Not allowed (test_B0 checks): softmax ops, F.layer_norm, nn.LayerNorm,
F.scaled_dot_product_attention, nn.MultiheadAttention, nn.Transformer*,
F.unfold, conv ops, timm.

Shapes: images (N, C, H, W); token sequences (N, L, D).
"""
import math

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------- B1
def patchify(x, p):
    """Cut images into non-overlapping p x p patches and flatten each one.

    x: (N, C, H, W), H and W divisible by p -> (N, (H/p)*(W/p), C*p*p).
    Patches are in row-major order (left to right, then top to bottom), and
    each patch is flattened in (C, p, p) order, the same as
    F.unfold(x, p, stride=p).transpose(1, 2).
    Hint: one view, one permute, one reshape.
    """
    raise NotImplementedError


# ---------------------------------------------------------------- B2
class PatchEmbed(nn.Module):
    """patchify, then a linear projection to `dim`.

    Attributes: self.proj = nn.Linear(in_ch * p * p, dim), self.num_patches.
    (Question to think about: why is this the same as a conv with
    kernel_size = stride = p? Test B2 checks that it is.)
    """

    def __init__(self, img_size, patch_size, in_ch, dim):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- B3
def layer_norm(x, gamma, beta, eps=1e-5):
    """Normalise over the last dimension (biased variance), then scale and shift."""
    raise NotImplementedError


class LayerNorm(nn.Module):
    """Parameters self.weight (ones) and self.bias (zeros), shape (dim,)."""

    def __init__(self, dim, eps=1e-5):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- B4
def softmax(x, dim=-1):
    """Numerically stable softmax: must not overflow for inputs like 1000."""
    raise NotImplementedError


# ---------------------------------------------------------------- B5
def scaled_dot_product_attention(q, k, v, mask=None):
    """softmax(q @ k^T / sqrt(d)) @ v, using your softmax.

    q: (..., Lq, d), k: (..., Lk, d), v: (..., Lk, dv).
    mask: optional bool tensor broadcastable to (..., Lq, Lk);
          True means "may attend", False means "blocked" (weight exactly 0).
    Returns (out, attn): out (..., Lq, dv), attn (..., Lq, Lk).
    """
    raise NotImplementedError


# ---------------------------------------------------------------- B6
class MultiHeadSelfAttention(nn.Module):
    """Multi-head self-attention.

    Layers:
        self.qkv  = nn.Linear(dim, 3 * dim)   output splits as [q | k | v]
        self.proj = nn.Linear(dim, dim)
    Each of q, k, v is split into num_heads heads of size dim // num_heads
    (head h gets features h*hd : (h+1)*hd). Attend within each head, put the
    heads back together, then apply proj.
    Test B6 loads your weights into nn.MultiheadAttention and compares outputs.
    """

    def __init__(self, dim, num_heads):
        super().__init__()
        raise NotImplementedError

    def forward(self, x, mask=None):
        raise NotImplementedError


# ---------------------------------------------------------------- B7
class MLP(nn.Module):
    """fc1 (dim -> hidden), GELU, fc2 (hidden -> dim). Name them fc1 and fc2."""

    def __init__(self, dim, hidden):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- B8
class Block(nn.Module):
    """Pre-norm transformer encoder layer (the ViT one):

        x = x + attn(norm1(x))
        x = x + mlp(norm2(x))

    Layers: norm1, attn (MultiHeadSelfAttention), norm2, mlp (MLP with
    hidden = int(dim * mlp_ratio)).
    """

    def __init__(self, dim, num_heads, mlp_ratio=4.0):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


# ---------------------------------------------------------------- B9
class ViT(nn.Module):
    """The whole Vision Transformer.

        tokens = patch_embed(x)                       (N, P, dim)
        prepend a learned [CLS] token                 (N, P+1, dim)
        add a learned position embedding              (1, P+1, dim)
        run through `depth` Blocks
        final LayerNorm, take the [CLS] token, linear head -> num_classes

    Attributes: patch_embed, cls_token (1, 1, dim), pos_embed (1, P+1, dim),
    blocks (nn.ModuleList), norm, head.
    Initialise pos_embed with small random values (e.g. std 0.02), not zeros.
    """

    def __init__(self, img_size=32, patch_size=4, in_ch=3, num_classes=10,
                 dim=64, depth=4, num_heads=4, mlp_ratio=4.0):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError

