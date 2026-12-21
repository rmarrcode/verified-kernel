# Quiz: implement a CNN and a ViT from scratch

You write the pieces of a ResNet-style CNN and a Vision Transformer in plain
PyTorch, without the built-in layers that would do the job for you. Every
answer is checked against PyTorch's own implementation, usually in float64 to
a tolerance of 1e-8.

| File | What you implement |
|---|---|
| `cnn.py` | **Part A**: output-size formula, naive conv, im2col, fast grouped conv, max-pool, batch norm, `Conv2d` / `BatchNorm2d` modules, residual block, small ResNet |
| `vit.py` | **Part B**: patchify, patch embedding, layer norm, stable softmax, attention with masks, multi-head self-attention, MLP, pre-norm block, full ViT |

Each `raise NotImplementedError` is one question. The docstrings give the
exact contract: shapes, attribute names, and ordering conventions.

## Running it

```bash
pip install torch pytest                # once
pytest quiz -v                          # everything
pytest quiz/test_cnn.py -v -k A4        # one question
pytest quiz -q | tail -1                # your score, e.g. "41 passed, 22 failed"
```

Run it from the repo root or from `quiz/`.

Rules (`test_A0` / `test_B0` enforce them by reading your source with `ast`):
no `F.conv2d`, `nn.Conv2d`, `unfold`, pooling ops, built-in norms, softmax,
`F.scaled_dot_product_attention`, `nn.MultiheadAttention`, `nn.Transformer*`,
torchvision or timm. `nn.Linear`, `F.pad`, `F.relu`, `F.gelu`, `einsum`,
indexing and reshapes are all fine. Each file's docstring lists what's allowed.

Do them in order: later questions build on earlier ones (`conv2d` uses
`im2col`, `Block` uses your `LayerNorm` and attention, and so on). The final
test in each part trains your model for a few seconds and checks it can
memorise 16 random images. That catches bugs the shape checks miss.

## Short-answer questions

Write your answers down before looking at `solutions/ANSWERS.md`.

1. A 3x3 conv with 64 in and 64 out channels has how many weights? A depthwise
   3x3 conv followed by a 1x1 pointwise conv (64 -> 64)?
2. Why do the convs in `ResidualBlock` have `bias=False`?
3. Why does batch norm behave differently in `train()` and `eval()`? What goes
   wrong if you evaluate a model with batch size 1 in training mode?
4. What's the receptive field of two stacked 3x3 convs (stride 1)? Three?
5. Why is `PatchEmbed` (patchify + `Linear`) the same as a conv with
   `kernel_size = stride = patch_size`?
6. Why divide attention scores by `sqrt(d)`?
7. Test B9 shows a ViT with zero position embeddings gives the same output when
   you shuffle the patches. Why? Why doesn't a CNN have this problem?
8. Self-attention costs grow with the square of the number of tokens. Going
   from 16x16 patches to 8x8 patches on a 224x224 image, how much more
   expensive does attention get?
9. Pre-norm (`x + f(norm(x))`) vs post-norm (`norm(x + f(x))`): why do most
   ViTs use pre-norm?
10. ViTs need far more data (or heavy augmentation) than CNNs to train well
    from scratch. What built-in assumptions does a CNN have that a ViT lacks?

## Checking the tests themselves

`QUIZ_SOLUTIONS=1 pytest quiz -q` runs the tests against the reference answers
in `solutions/`. They should all pass. Don't open `solutions/` until you've
tried.

