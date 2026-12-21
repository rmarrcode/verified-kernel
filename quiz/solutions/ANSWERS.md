# Answers to the short-answer questions

1. **64·64·9 = 36,864** for the full conv. Depthwise: 64·9 = 576, plus
   pointwise 64·64 = 4,096, total **4,672**, about 8x fewer. This is the
   MobileNet trick, and it's what `groups=C` in `conv2d` is for.

2. The BatchNorm right after it subtracts the per-channel mean, which cancels
   any constant bias, and then adds its own learned shift (`beta`). A conv
   bias would be wasted parameters.

3. In training it normalises with the current batch's statistics, which makes
   each output depend on the other images in the batch. In eval it uses the
   running averages, so outputs are deterministic and don't depend on the
   batch. With batch size 1 in training mode the statistics come from one
   image: for a 1x1 feature map the variance is 0 and every output collapses
   to `beta`. Even with bigger maps, predictions are noisy and the running
   stats get corrupted.

4. Two 3x3 layers see **5x5**; three see **7x7**. Each stride-1 layer adds
   k−1 = 2. Stacking 3x3s gives the same receptive field as one big kernel
   with fewer weights and more nonlinearities (the VGG argument).

5. With kernel = stride = p the conv windows don't overlap, and each output
   pixel is a dot product of the weights with one flattened p×p×C patch. That
   is exactly a `Linear` applied to each patch. The conv weight is just
   `proj.weight.view(dim, C, p, p)`.

6. If q and k have independent unit-variance entries, q·k has variance d. For
   large d the scores get large, softmax saturates towards one-hot, and the
   gradients vanish. Dividing by √d brings the variance back to 1.

7. Self-attention, LayerNorm and the MLP all treat tokens as a set: permuting
   the input tokens just permutes the output tokens, and the [CLS] token's
   output doesn't change at all. Only the position embedding tells the model
   where a patch came from. A CNN's kernels see local neighbourhoods in a
   fixed spatial arrangement, so position is built into the operation.

8. 224/16 = 14, so 196 tokens. 224/8 = 28, so 784 tokens. That's 4x the
   tokens, so the attention matrix costs **16x** more. (The linear layers only
   cost 4x more.)

9. In pre-norm the residual path `x → x + f(...)` is a clean identity from
   input to output, so gradients reach early layers unchanged and deep stacks
   train without careful learning-rate warm-up. Post-norm puts a LayerNorm on
   the main path after every layer, which makes deep models unstable early in
   training. The cost of pre-norm is a final LayerNorm (`ViT.norm`), because
   the residual stream is never normalised otherwise.

10. Locality (each unit looks at a small neighbourhood), weight sharing and
    translation equivariance (the same filter everywhere), and a built-in
    hierarchy of scales through pooling and striding. A ViT has to learn all
    of this from data. Its attention is global from layer 1 and the patch
    order comes only from a learned embedding. With enough data, being this
    flexible pays off; with little data, the CNN's assumptions win. Hybrids
    like RT-DETR's encoder use CNN layers for the multi-scale features and
    attention only on the coarsest map.

