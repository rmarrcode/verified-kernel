"""Checks that your answers don't call the PyTorch op they're meant to replace.

It reads your source with `ast`, so names in comments and docstrings are fine,
and so is calling your own functions (`softmax(x)`, `Conv2d(...)`).
What gets flagged: `F.conv2d`, `x.softmax(-1)`, `torch.nn.LayerNorm`,
`from torch.nn.functional import unfold`, `import torchvision`, ...
"""
import ast
import inspect

BANNED = {
    # convolution and pooling
    "conv1d", "conv2d", "conv3d", "Conv1d", "Conv2d", "Conv3d",
    "conv_transpose2d", "ConvTranspose2d", "convolution",
    "unfold", "Unfold", "fold", "Fold",
    "max_pool2d", "MaxPool2d", "avg_pool2d", "AvgPool2d",
    "adaptive_avg_pool2d", "AdaptiveAvgPool2d",
    "adaptive_max_pool2d", "AdaptiveMaxPool2d",
    # normalisation
    "batch_norm", "BatchNorm1d", "BatchNorm2d", "layer_norm", "LayerNorm",
    "group_norm", "GroupNorm", "instance_norm",
    # attention and transformers
    "softmax", "Softmax", "log_softmax",
    "scaled_dot_product_attention", "MultiheadAttention",
    "multi_head_attention_forward", "TransformerEncoder",
    "TransformerEncoderLayer", "Transformer",
    # model zoos
    "torchvision", "timm", "transformers",
}


def _offenders(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in BANNED:
            if not (isinstance(node.value, ast.Name) and node.value.id == "self"):
                yield node.lineno, ast.unparse(node)
        elif isinstance(node, ast.ImportFrom):
            if set((node.module or "").split(".")) & BANNED:
                yield node.lineno, f"from {node.module} import ..."
            for alias in node.names:
                if alias.name in BANNED:
                    yield node.lineno, f"from {node.module} import {alias.name}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if set(alias.name.split(".")) & BANNED:
                    yield node.lineno, f"import {alias.name}"


def assert_no_banned_calls(module):
    bad = sorted(set(_offenders(ast.parse(inspect.getsource(module)))))
    assert not bad, (
        f"{module.__name__} uses ops you're meant to write yourself: "
        + "; ".join(f"line {ln}: {what}" for ln, what in bad))

