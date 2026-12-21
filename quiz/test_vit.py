"""Tests for Part B (Vision Transformer). Run: pytest quiz/test_vit.py -v"""
import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from _impl import vit
from _banned import assert_no_banned_calls

torch.manual_seed(0)
D = torch.float64


def close(a, b, tol=1e-8):
    torch.testing.assert_close(a, b, rtol=tol, atol=tol)


def test_B0_no_shortcuts():
    assert_no_banned_calls(vit)


# ---------------------------------------------------------------- B1
@pytest.mark.parametrize("C,H,W,p", [(3, 8, 8, 4), (1, 6, 9, 3), (2, 4, 4, 1)])
def test_B1_patchify(C, H, W, p):
    x = torch.randn(2, C, H, W, dtype=D)
    out = vit.patchify(x, p)
    assert out.shape == (2, (H // p) * (W // p), C * p * p)
    # Same order as F.unfold with kernel = stride = p: patches row-major,
    # and each patch flattened as (C, p, p).
    close(out, F.unfold(x, p, stride=p).transpose(1, 2))


def test_B1_patchify_first_patch_is_top_left():
    x = torch.arange(16.).view(1, 1, 4, 4)
    close(vit.patchify(x, 2)[0, 0], torch.tensor([0., 1., 4., 5.]))
    close(vit.patchify(x, 2)[0, 1], torch.tensor([2., 3., 6., 7.]))


# ---------------------------------------------------------------- B2
def test_B2_patch_embed_equals_strided_conv():
    pe = vit.PatchEmbed(img_size=8, patch_size=4, in_ch=3, dim=16).double()
    assert pe.num_patches == 4
    assert isinstance(pe.proj, nn.Linear)
    x = torch.randn(2, 3, 8, 8, dtype=D)
    w = pe.proj.weight.view(16, 3, 4, 4)
    ref = F.conv2d(x, w, pe.proj.bias, stride=4).flatten(2).transpose(1, 2)
    close(pe(x), ref)


# ---------------------------------------------------------------- B3
def test_B3_layer_norm_function():
    x = torch.randn(2, 5, 12, dtype=D) * 4 + 3
    g, b = torch.randn(12, dtype=D), torch.randn(12, dtype=D)
    close(vit.layer_norm(x, g, b), F.layer_norm(x, (12,), g, b))


def test_B3_layer_norm_module():
    m = vit.LayerNorm(12).double()
    assert {n for n, _ in m.named_parameters()} == {"weight", "bias"}
    with torch.no_grad():
        m.weight.normal_(); m.bias.normal_()
    x = torch.randn(3, 12, dtype=D)
    close(m(x), F.layer_norm(x, (12,), m.weight, m.bias))


# ---------------------------------------------------------------- B4
def test_B4_softmax():
    x = torch.randn(3, 4, 7, dtype=D)
    for dim in (-1, 0, 1):
        close(vit.softmax(x, dim), torch.softmax(x, dim))


def test_B4_softmax_is_numerically_stable():
    x = torch.tensor([[1000., 1001., 1002.], [-1000., -1000., -1000.]])
    out = vit.softmax(x, -1)
    assert torch.isfinite(out).all(), "subtract the max before exp()"
    close(out, torch.softmax(x, -1), 1e-6)


# ---------------------------------------------------------------- B5
def test_B5_attention():
    q = torch.randn(2, 3, 5, 8, dtype=D)
    k = torch.randn(2, 3, 6, 8, dtype=D)
    v = torch.randn(2, 3, 6, 4, dtype=D)
    out, attn = vit.scaled_dot_product_attention(q, k, v)
    assert attn.shape == (2, 3, 5, 6)
    close(attn.sum(-1), torch.ones(2, 3, 5, dtype=D))
    close(out, F.scaled_dot_product_attention(q, k, v))


def test_B5_attention_mask():
    q = torch.randn(2, 4, 8, dtype=D)
    k = torch.randn(2, 4, 8, dtype=D)
    v = torch.randn(2, 4, 8, dtype=D)
    causal = torch.ones(4, 4, dtype=torch.bool).tril()  # True = may attend
    out, attn = vit.scaled_dot_product_attention(q, k, v, causal)
    assert (attn[:, ~causal] == 0).all()
    close(out, F.scaled_dot_product_attention(q, k, v, attn_mask=causal))


# ---------------------------------------------------------------- B6
def _torch_mha(m, dim, heads):
    ref = nn.MultiheadAttention(dim, heads, batch_first=True).double()
    with torch.no_grad():
        ref.in_proj_weight.copy_(m.qkv.weight)
        ref.in_proj_bias.copy_(m.qkv.bias)
        ref.out_proj.weight.copy_(m.proj.weight)
        ref.out_proj.bias.copy_(m.proj.bias)
    return ref


@pytest.mark.parametrize("dim,heads", [(16, 1), (16, 4), (24, 3)])
def test_B6_multi_head_self_attention(dim, heads):
    m = vit.MultiHeadSelfAttention(dim, heads).double()
    assert m.qkv.weight.shape == (3 * dim, dim)
    assert m.proj.weight.shape == (dim, dim)
    ref = _torch_mha(m, dim, heads)
    x = torch.randn(2, 7, dim, dtype=D)
    close(m(x), ref(x, x, x, need_weights=False)[0])


# ---------------------------------------------------------------- B7
def test_B7_mlp():
    m = vit.MLP(8, 32).double()
    x = torch.randn(2, 5, 8, dtype=D)
    close(m(x), m.fc2(F.gelu(m.fc1(x))))


# ---------------------------------------------------------------- B8
def test_B8_block_is_pre_norm_transformer_layer():
    dim, heads = 16, 4
    blk = vit.Block(dim, heads, mlp_ratio=2.0).double()
    assert blk.mlp.fc1.out_features == 32
    with torch.no_grad():
        for n in (blk.norm1, blk.norm2):
            n.weight.normal_(); n.bias.normal_()
    mha = _torch_mha(blk.attn, dim, heads)
    x = torch.randn(2, 6, dim, dtype=D)

    def ln(t, n):
        return F.layer_norm(t, (dim,), n.weight, n.bias)

    h = ln(x, blk.norm1)
    ref = x + mha(h, h, h, need_weights=False)[0]
    ref = ref + blk.mlp.fc2(F.gelu(blk.mlp.fc1(ln(ref, blk.norm2))))
    close(blk(x), ref)


# ---------------------------------------------------------------- B9
def _small_vit(**kw):
    cfg = dict(img_size=8, patch_size=2, in_ch=3, num_classes=5, dim=32,
               depth=2, num_heads=4)
    cfg.update(kw)
    return vit.ViT(**cfg)


def test_B9_vit_shapes_and_params():
    m = _small_vit()
    assert m.cls_token.shape == (1, 1, 32)
    assert m.pos_embed.shape == (1, 16 + 1, 32)  # one slot for [CLS]
    assert len(m.blocks) == 2
    assert m(torch.randn(3, 3, 8, 8)).shape == (3, 5)


def test_B9_vit_uses_cls_and_pos_embed():
    m = _small_vit()
    m(torch.randn(2, 3, 8, 8)).sum().backward()
    assert m.cls_token.grad is not None and m.cls_token.grad.abs().sum() > 0
    assert m.pos_embed.grad is not None and m.pos_embed.grad.abs().sum() > 0


def _shuffle_patches(x, p, perm):
    """Rearrange the p x p patches of image batch x in order `perm`."""
    N, C, H, W = x.shape
    gh, gw = H // p, W // p
    t = x.view(N, C, gh, p, gw, p).permute(0, 2, 4, 1, 3, 5).reshape(N, gh * gw, C, p, p)
    t = t[:, perm].view(N, gh, gw, C, p, p).permute(0, 3, 1, 4, 2, 5)
    return t.reshape(N, C, H, W)


def test_B9_position_embedding_is_what_breaks_permutation_invariance():
    torch.manual_seed(1)
    m = _small_vit().double().eval()
    x = torch.randn(2, 3, 8, 8, dtype=D)
    xs = _shuffle_patches(x, 2, torch.randperm(16))
    # With learned positions, shuffling patches changes the prediction ...
    assert not torch.allclose(m(x), m(xs), atol=1e-6)
    # ... without them, a transformer can't tell patch order apart.
    with torch.no_grad():
        m.pos_embed.zero_()
    close(m(x), m(xs), 1e-8)


def test_B9_vit_can_overfit():
    torch.manual_seed(0)
    m = _small_vit(num_classes=4)
    x = torch.randn(16, 3, 8, 8)
    y = torch.randint(0, 4, (16,))
    opt = torch.optim.Adam(m.parameters(), lr=3e-3)
    for _ in range(150):
        opt.zero_grad()
        F.cross_entropy(m(x), y).backward()
        opt.step()
    acc = (m(x).argmax(-1) == y).float().mean().item()
    assert acc == 1.0, f"train accuracy {acc:.2f}; the ViT should memorise 16 images"

