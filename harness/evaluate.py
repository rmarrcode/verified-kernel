"""Correctness evaluation, using KernelBench's own criterion.

KernelBench declares a kernel correct when, over several trials with fresh random
inputs, `torch.allclose(reference, ours, atol=1e-2, rtol=1e-2)` holds and the
shapes match (see `src/kernelbench/eval.py`). The same criterion is applied here
so the numbers are comparable.

Two kinds of run are reported separately and never conflated:

  `full`    -- the task at its declared shape.
  `reduced` -- the task with its leading dimension shrunk to fit in GPU memory.
               34 of the 100 L1 tasks need 18-24GB for inputs plus both outputs
               and cannot be run at full size on a 12GB card at all. For those,
               note that the correctness *theorem* is generic in the shape, so it
               already covers the full size; the reduced run is what exercises
               the untrusted part -- the renderer and the modelled `tl.*`
               semantics -- not the algorithm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

import os

import torch

TOL = 1e-2
TRIALS = 5


@dataclass
class Result:
    ok: bool
    mode: str                  # "full" | "reduced" | "skipped"
    detail: str = ""
    max_diff: Optional[float] = None
    scale: int = 1             # leading-dim divisor used


def budget_bytes(frac: float = 0.60) -> int:
    free, _ = torch.cuda.mem_get_info()
    # The reference module allocates temporaries of its own (a GELU or a sigmoid
    # materialises one or more full-size intermediates), and those are invisible
    # to the static estimate. A conservative fraction is cheaper than discovering
    # the shortfall as an OOM midway through a run.
    return int(free * frac)


def _bytes_for(inputs: List[Any], out: torch.Tensor) -> int:
    tot = out.numel() * 4 * 2          # reference + ours
    for t in inputs:
        if isinstance(t, torch.Tensor):
            tot += t.numel() * 4
    return tot


def plan(task, model, inputs) -> Tuple[str, int]:
    """Decide whether the task can run at full size, and if not by what integer
    factor its leading dimension must shrink."""
    with torch.no_grad():
        out = model(*inputs)
    need = _bytes_for(list(inputs), out)
    have = budget_bytes()
    if need <= have:
        return "full", 1
    scale = 1
    while need // scale > have and scale < 1 << 20:
        scale *= 2
    return "reduced", scale


def shrink(inputs: List[Any], scale: int) -> List[Any]:
    """Shrink the leading dimension to fit the task in memory.

    Which tensors may shrink is not a free choice: shrinking *every* input breaks
    an operator with a shape constraint between its inputs -- a contraction whose
    operands are `(M, K)` and `(K, N)` stops type-checking if both leading
    dimensions move. So only the first is shrunk (the batch or row axis), which is
    shape-legal for every family here: a contraction's `M`, a convolution's `N`.

    The exception is when every tensor has the same rank *and* the same leading
    dimension, which is what a shared batch axis looks like: then they all shrink
    together. A task taking an activation and a residual to add to it has one batch
    and two different channel counts, so matching on the whole shape is too strict --
    shrinking only the first leaves the two unbroadcastable.

    Matching on the leading dimension alone is too loose, though, and the rank is
    what rules the bad case out: a hinge loss takes predictions `(N, D)` and targets
    `(N,)` with `D == N`, where the targets broadcast against the *last* axis of the
    predictions, not the first. Shrinking both then breaks the multiply.

    The reduced task is then *re-lowered* from scratch, because a reducing
    family's index maps are derived from the shapes. Reusing the full-size spec at
    a reduced size would verify one kernel and run a different one.
    """
    if scale == 1:
        return list(inputs)
    tensors = [t for t in inputs if isinstance(t, torch.Tensor)]
    ranked = [t for t in tensors if t.dim() >= 1]
    same = (len({(t.dim(), t.shape[0]) for t in ranked}) <= 1)
    out, first = [], True
    for t in inputs:
        if isinstance(t, torch.Tensor) and t.dim() >= 1 and (same or first):
            n = max(1, t.shape[0] // scale)
            out.append(t[:n].contiguous())
            first = False
        else:
            out.append(t)
            if isinstance(t, torch.Tensor):
                first = False
    return out


CHUNK = 1 << 24          # 16M elements = 64MB per comparison temporary


def close_chunked(ref: torch.Tensor, got: torch.Tensor, tol: float = TOL):
    """`allclose` over a bounded working set.

    `torch.allclose` on a billion-element tensor materialises full-size
    temporaries for `|a-b|` and `atol + rtol*|b|`, which on these task sizes costs
    more memory than the tensors being compared. Chunking keeps the extra
    allocation at 64MB and does not change the criterion: the whole tensor is
    within tolerance exactly when every chunk is.
    """
    r, g = ref.reshape(-1), got.reshape(-1)
    worst = 0.0
    for i in range(0, r.numel(), CHUNK):
        a, b = r[i:i + CHUNK], g[i:i + CHUNK]
        if not torch.allclose(a, b, atol=tol, rtol=tol):
            d = (a - b).abs().max().item()
            return False, d
        worst = max(worst, (a - b).abs().max().item())
    return True, worst


#: KernelBench's tolerance for float32 since v0.2 (`get_tolerance_for_precision`,
#: after torchbench). `TOL` above is v0/v0.1's, which this harness checks; both
#: verdicts come out of one run through `need_tol`.
TOL_V02 = 1e-4


def need_tol(ref: torch.Tensor, got: torch.Tensor) -> float:
    """The smallest `t` at which `allclose(ref, got, atol=t, rtol=t)` holds.

    `allclose` tests `|ref - got| <= atol + rtol * |got|`, so with both equal to
    `t` that is `t >= |ref - got| / (1 + |got|)` everywhere. Recording the maximum
    lets one run answer the question at any tolerance. A NaN or infinity on either
    side fails `allclose` at every tolerance, so it gives `inf`. Chunked, like
    `close_chunked`, to bound the temporaries.
    """
    r, g = ref.reshape(-1), got.reshape(-1)
    worst = 0.0
    for i in range(0, r.numel(), CHUNK):
        a, b = r[i:i + CHUNK].double(), g[i:i + CHUNK].double()
        nf = ~(torch.isfinite(a) & torch.isfinite(b))
        if nf.any():
            # `allclose` accepts an infinity only where both sides hold the same one.
            if torch.isnan(a).any() or torch.isnan(b).any() or \
                    not torch.equal(a[nf], b[nf]):
                return float("inf")
            a, b = a[~nf], b[~nf]
        if a.numel():
            worst = max(worst, ((a - b).abs() / (1 + b.abs())).max().item())
    return worst


#: With `VK_FP32_REF=1`, the reference runs at full float32 instead of PyTorch's
#: default TF32 for convolutions and matrix products. TF32 keeps 10 mantissa bits,
#: so on a deep network the reference is the less accurate of the two things being
#: compared and the difference measured is mostly its own. KernelBench does not do
#: this, so it is off by default and reported as a separate column.
FP32_REF = os.environ.get("VK_FP32_REF", "") == "1"


#: With `VK_F64_TRUTH=1`, trial 0 also runs a float64 copy of the reference and
#: reports how far each side is from it -- for telling a kernel defect from a
#: reference that is itself the less accurate side. Diagnostic only; the verdict
#: is unchanged.
F64_TRUTH = os.environ.get("VK_F64_TRUTH", "") == "1"


def _f64_report(ref_model, inputs, ref, got) -> str:
    import copy
    m = copy.deepcopy(ref_model).double()
    xs = [x.double() if isinstance(x, torch.Tensor) and x.is_floating_point() else x
          for x in inputs]
    truth = m(*xs)
    del m
    err = lambda t: (t.double() - truth).abs().max().item()
    # `need_tol(truth, x)`: the tolerance at which x would pass if the truth were
    # the reference. Relative where the values are large, so it reads sensibly on
    # outputs of 1e22.
    return (f"vs-f64: ref={err(ref):.3e} ours={err(got):.3e} "
            f"need(ref)={need_tol(truth, ref.double()):.3e} "
            f"need(ours)={need_tol(truth, got.double()):.3e}")


def check(ref_model, new_model, make_inputs, trials: int = TRIALS) -> Result:
    """Run the KernelBench correctness criterion."""
    if FP32_REF:
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cuda.matmul.allow_tf32 = False
    need = 0.0
    with torch.no_grad():
        for trial in range(trials):
            torch.manual_seed(1234 + trial)
            inputs = make_inputs()
            ref = ref_model(*inputs)
            got = new_model(*inputs)
            if ref.shape != got.shape:
                return Result(False, "n/a",
                              f"shape mismatch: expected {tuple(ref.shape)}, "
                              f"got {tuple(got.shape)}")
            close = torch.allclose(ref, got, atol=TOL, rtol=TOL)
            need = max(need, need_tol(ref, got))
            if F64_TRUTH and trial == 0:
                print("F64 " + _f64_report(ref_model, inputs, ref, got), flush=True)
            if not close:
                # Only now is it worth materialising the difference.
                d = (ref - got).abs().max().item()
                del ref, got, inputs
                torch.cuda.empty_cache()
                return Result(False, "n/a",
                              f"value mismatch on trial {trial}: max |diff| = {d:.3e} "
                              f"need={need:.3e}",
                              max_diff=d)
            del ref, got, inputs
            torch.cuda.empty_cache()
    return Result(True, "n/a", detail=f"need={need:.3e}", max_diff=None)
