"""Guide 2: Optimizers by the Numbers."""

guide = dict(
    slug="optimizers",
    title="Optimizers",
    quick="optimizer",
    topic="Training dynamics",
    hook="The model file is 2 GB. Your GPU has 12 GB free. Why can the very first update still run out of memory?",
    summary="Unpack the 16-byte AdamW memory slab, watch Newton-Schulz overhead shrink with batch size, time the wall-clock race, compare WSD against Cosine and Schedule-Free, and diagnose trillion-token logit and FP8 cliffs.",
    lead="A checkpoint stores one BF16 number per weight. During training, AdamW keeps an FP32 master copy, a gradient, and two running moment buffers—so optimizer state eats 75% of static VRAM. Now matrix optimizers like Muon and SOAP are reshaping memory, 100M-token batch scaling, convergence speed, and trillion-token stability.",
    index_facts=[
        ("16 B/param", "static BF16 AdamW training state"),
        ("0.41%", "Newton-Schulz FLOPs at 4M decimal batch"),
        ("15.5T tok", "Kimi K2 (1T MoE) trained with MuonClip, zero spikes"),
    ],
    index_cta="Unpack the 16-byte memory wall",
    starter_anchor="buffers",
    starter_label="Optimizers: AdamW vs. Muon memory",
    opening=dict(
        label="Unpacking a 1B model on a 12 GB GPU",
        choices=[
            "Inference only (BF16)",
            "AdamW training (0% Muon)",
            "Hybrid Muon (70% 2D)",
        ],
        m1="Static VRAM",
        m2="Free for activations",
        explain="Decimal GB for 1B weights: FP32 weights + gradients + first moment + second moment on AdamW-managed parameters. Excludes activations and allocator overhead.",
        stats=[
            (
                "75%",
                "share of static BF16 AdamW VRAM consumed by FP32 master weights + m + v",
                "",
            ),
            (
                "~2×",
                "compute efficiency reported for RMS-matched Muon vs. AdamW in Moonlight scaling",
                "mint",
            ),
            (
                "100M tok",
                "batch size where QR-stabilized SOAP and Muon hold quality while AdamW degrades",
                "amber",
            ),
        ],
    ),
    hero=dict(
        toc="Memory ledger",
        aria="Blueprint byte-by-byte memory slab comparison across AdamW, Lion, Muon hybrid, SOAP, and FP8 AdamW optimizers",
        title="Where do the 16 bytes per parameter actually go?",
        intro="Compare how five optimizers allocate static training memory across model scales. Drop the second moment with Muon, replace adaptive variance with Lion's sign update, or quantize moments to FP8 and watch how many 80 GB GPUs you need before storing a single activation.",
        legend=[
            ("#38bdf8", "BF16 weights + grads (4 B)"),
            ("#b4a0ff", "FP32 master copy (4 B)"),
            ("#42dfa9", "1st moment m"),
            ("#f5a65b", "2nd moment v / preconditioner"),
        ],
        groups=[
            (
                "opt",
                "Optimizer recipe",
                [
                    ("adamw", "AdamW (16 B/p)"),
                    ("muon", "Muon Hybrid (~12.4 B/p)"),
                    ("lion", "Lion (12 B/p)"),
                    ("soap", "SOAP (~17 B/p)"),
                    ("fp8", "FP8 Moments (~10 B/p)"),
                ],
            ),
            (
                "size",
                "Model size",
                [
                    ("1", "1B params"),
                    ("8", "8B params"),
                    ("70", "70B params"),
                ],
            ),
        ],
        slider=("FSDP / ZeRO-3 GPU count", 1, 64, 1, 8, " GPUs"),
        assumptions="Decimal GB (10⁹ B). Standard mixed-precision stores 2 B BF16 weights + 2 B BF16 grads + 4 B FP32 master + optimizer moments. Muon Hybrid assumes 90% of parameters are 2D hidden matrices (12 B/p) and 10% are embeddings/1D norms on AdamW (16 B/p). Activations and workspaces still require extra headroom.",
    ),
    parts=[
        dict(
            key="buffers",
            toc="Memory slab",
            kicker="Static training VRAM",
            title="What else has to fit beside your model weights?",
            jump_label="Inspect the 16-byte buffer stack",
            tool_title="1B Parameter Static Buffer Stack",
            aria="Stacked horizontal memory ledger comparing weights, gradients, first moment, and second moment against a 12 GB GPU ceiling",
            fig_size="t",
            primary_aid="1711.05101",
            prose=[
                "<p>A billion 16-bit weights occupy exactly <b>2.0 GB on disk</b>. On a 12 GB GPU, that leaves 10 GB of apparent headroom—right up until you execute the first backward pass and call <code>optimizer.step()</code>. Standard BF16 mixed-precision <b>AdamW</b> (<a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter, 2017</a>) cannot update BF16 weights directly without losing small steps to rounding, because BF16 carries only 7 mantissa bits (unit roundoff <code>2⁻⁸ ≈ 3.9 × 10⁻³</code>). So the runtime allocates 2 B/param for BF16 weights, 2 B/param for BF16 gradients, 4 B/param for an FP32 master copy, 4 B/param for the exponential moving average of gradients <code>m</code>, and 4 B/param for the uncentered second moment <code>v</code>: <b>16 bytes per parameter</b>, or 16.0 GB before a single activation tensor exists.</p>",
                "<p>Notice the ratio hidden inside that slab: the optimizer's three FP32 tensors (master weights, <code>m</code>, and <code>v</code>) consume <b>12 of the 16 bytes (75%)</b> of static training VRAM. On a 70B dense model, AdamW's static state alone totals <b>1,120 GB</b>—requiring at least <b>18× 80 GB GPUs</b> just to stay under 80% memory occupancy before activations, KV workspaces, or communication buffers. Every byte shaved from optimizer state therefore translates directly into fewer FSDP shards, larger microbatches, or less activation checkpointing.</p>",
                "<p>Modern optimizers attack that 16-byte wall from three directions. <b>Lion</b> (<a href=\"#ref-2302.06675\">Chen et al., 2023</a>) drops <code>v</code> entirely by taking the elementwise sign of interpolated momentum (<b>12 B/param</b>), while <b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) replaces per-coordinate second-moment scaling on 2D hidden matrices with spectral orthogonalization of momentum, deleting <code>v</code> on every 2D linear layer (<b>4 bytes saved per Muon weight</b>). Moving 70%–90% of a model's parameters onto Muon trims static state from 16.0 B/param down to <b>12.4–13.2 B/param</b> (cutting a 70B model from 1,120 GB to <b>868 GB</b> at 90% coverage, saving 4× 80 GB GPUs). <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>) pushes further still, demonstrating norm-constrained LMO training with only one copy of weights and gradients storable in half precision.</p>",
                "<p>Other algorithms spend <em>more</em> state to buy faster convergence, or compress the state into 8-bit floats. <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) runs Adam inside Shampoo's rotated eigenbasis, adding left and right Kronecker preconditioners <code>L, R</code> for roughly <b>16–18 B/param</b>. <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) keeps a second, slow-decaying gradient EMA alongside the fast EMA (<b>20 B/param</b>), trading 25% more static RAM for a dramatic drop in tokens to target loss. Conversely, <b>FP8-LM</b> (<a href=\"#ref-2310.18313\">Peng et al., 2023</a>) compressed gradients, moments, and collectives on GPT-175B to cut real H100 memory by <b>39%</b> and speed training up <b>75%</b> over BF16 Megatron-LM, while <a href=\"#ref-2409.12517\">Fishman et al. (2024)</a> quantized both Adam moments to FP8 (<b>~10 B/param</b>) across 2-trillion-token runs.</p>",
                "<p>In production hybrid recipes, embeddings, the unembedding head, and 1D RMSNorm gains stay on AdamW because those tensors are lookup tables or vectors rather than square linear operators. Even at 87% Muon coverage (typical of an 8B Llama-style Transformer), static buffers occupy <b>12.52 GB per billion weights</b>—still overflowing a 12 GB card until you shard state across ranks with ZeRO/FSDP or quantize the remaining moments.</p>",
            ],
            formula="Static GB (1B FP32 state) = 4 (weights) + 4 (grads) + 4 (m) + 4 × (1 − Muon share)",
            aside=(
                "Derivation: why BF16 mixed precision still equals 16 B/param—and why L2 ≠ weight decay",
                [
                    "In pure FP32 training, AdamW allocates four 4-byte tensors per weight: parameters (4 B), gradients (4 B), first moment <code>m</code> (4 B), and second moment <code>v</code> (4 B) = <b>16 B/param</b>. In BF16 mixed precision, the forward/backward tensors shrink to 2 B weights + 2 B gradients, yet you must add a 4 B FP32 master copy so updates of magnitude <code>η ≈ 10⁻⁴</code> do not vanish inside BF16's coarse mantissa: <code>2 + 2 + 4 + 4 + 4 = 16 B/param</code>. BF16 doubles Tensor Core throughput and halves activation memory, but leaves AdamW's static slab untouched unless you quantize <code>m, v</code> or drop <code>v</code>.",
                    "Why <b>AdamW</b> instead of L2-regularized Adam? <a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter (2017)</a> showed that adding <code>(λ/2)‖w‖²</code> to the loss injects <code>λw</code> into the gradient <em>before</em> Adam divides by <code>√v + ε</code>, so large-gradient coordinates get weakly decayed and optimal <code>λ</code> shifts with learning rate <code>η</code>. Decoupling the shrink step as <code>w ← (1 − ηλ)w − η m̂ / (√v̂ + ε)</code> restores uniform proportional decay independent of gradient scale.",
                ],
            ),
            sidebar=(
                "Static training bytes per parameter (BF16 mixed precision)",
                [
                    (
                        "AdamW (1711.05101)",
                        "<b>16.0 B</b> — 4 B W+G + 4 B FP32 master + 4 B m + 4 B v (75% optimizer share).",
                    ),
                    (
                        "Muon Hybrid (2502.16982)",
                        "<b>~12.4 B</b> — drops FP32 v on 90% 2D hidden matrices; saves 252 GB on a 70B model.",
                    ),
                    (
                        "Lion (2302.06675)",
                        "<b>12.0 B</b> — single momentum buffer with elementwise sign update; no v.",
                    ),
                    (
                        "SOAP (2409.11321)",
                        "<b>~16–18 B</b> — adds Kronecker L/R eigenbasis preconditioners on top of Adam moments.",
                    ),
                    (
                        "AdEMAMix (2409.03137)",
                        "<b>20.0 B</b> — adds a slow-decaying second gradient EMA (+4 B/param for ~2× token efficiency).",
                    ),
                    (
                        "FP8 Moments (2310.18313, 2409.12517)",
                        "<b>~10.0 B</b> — 8-bit m and v; FP8-LM cut GPT-175B real memory 39% on H100.",
                    ),
                ],
            ),
            legend=[
                ("#38bdf8", "Weights (4 GB)"),
                ("#b4a0ff", "Gradients (4 GB)"),
                ("#42dfa9", "1st moment m (4 GB)"),
                ("#f5a65b", "2nd moment v (AdamW share)"),
                ("#f26d7d", "12 GB GPU wall"),
            ],
            fields=[
                ("Weights using Muon", 0, 100, 5, 0, "%", 70),
            ],
            presets=[
                ("Move 70% to Muon", [70]),
                ("All AdamW (0% Muon)", [0]),
                ("Typical 8B hybrid (87%)", [87]),
                ("Idealized 100% bound", [100]),
            ],
            limits="Decimal GB for 1B parameters using FP32 buffers (identical total to BF16+FP32 master). Excludes activations, temporary workspaces, and allocator fragmentation. <b>Check:</b> at 0% Muon, static = 16.0 GB (+4.0 GB over a 12 GB card); click 'Move 70% to Muon' to drop 2.8 GB to 13.2 GB.",
        ),
        dict(
            key="batch",
            toc="Newton-Schulz & batch",
            kicker="Amortizing matrix orthogonalization",
            title="Why does a bigger batch make Newton-Schulz almost free?",
            jump_label="Test batch amortization and NS5 FLOPs",
            tool_title="Update Overhead & Newton-Schulz Amortization",
            aria="Two-panel chart showing fixed-token update latency and Newton-Schulz FLOP overhead percentage versus batch size on a log scale",
            fig_size="xl",
            primary_aid="2505.02222",
            prose=[
                "<p>AdamW treats a <code>4,096 × 4,096</code> attention projection as 16.78 million unrelated scalar parameters, rescaling each entry independently by <code>1 / √v<sub>ij</sub></code>. <b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>; <a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) treats that tensor as a <b>linear operator</b>. Given the Nesterov momentum matrix <code>M = U Σ Vᵀ</code>, Muon replaces <code>M</code> with its nearest semi-orthogonal polar factor <code>U Vᵀ</code>—clamping every nonzero singular value toward 1 so weak-but-informative feature directions are not drowned out by a handful of dominant singular modes. Because an exact FP32 SVD every step would stall training, Muon approximates <code>U Vᵀ</code> with <b>five iterations of a quintic Newton-Schulz polynomial</b> running directly on BF16 Tensor Cores.</p>",
                "<p>At first glance, putting matrix-matrix multiplications inside an optimizer sounds expensive. The reason it barely registers at frontier scale is <b>amortization across batch tokens</b>. Passing a batch of <code>B<sub>tok</sub></code> tokens through an <code>m × n</code> weight matrix (<code>m ≤ n</code>) costs <code>6 · B<sub>tok</sub> · m · n</code> FLOPs across forward and backward passes. Newton-Schulz, by contrast, runs <b>once per optimizer step</b> regardless of batch size, costing roughly <code>5 × (4 m² n + 2 m³)</code> FLOPs. Divide the two and the matrix width <code>n</code> cancels: the relative FLOP ratio is <code>(3.33 + 1.67 m/n) · (m / B<sub>tok</sub>)</code>, which sits right at <b><code>4m / B<sub>tok</sub></code></b> for typical SwiGLU matrices (<code>n ≈ 3m</code>).</p>",
                "<p>Plug in an 8B Transformer hidden width (<code>m = 4,096</code>): at a tiny 16K-token batch (<code>2¹⁴</code>), <code>4m / B<sub>tok</sub> = 100%</code>—orthogonalization rivals the entire forward and backward pass. Raise the batch to 1M tokens (<code>2²⁰</code>) and the ratio plunges to <b>1.56%</b>. At a frontier <b>4M-token batch</b> (<code>4 × 10⁶</code>), five Newton-Schulz steps add only <b>0.41% extra FLOPs</b> (<code>0.39%</code> at binary <code>2²² = 4,194,304</code> tokens). Better still, <a href=\"#ref-2505.02222\">Essential AI (2025)</a> demonstrated up to 4B parameters that Muon preserves data efficiency far past AdamW's critical batch size, and NVIDIA's unified study (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) showed both QR-stabilized SOAP and Muon sustain training quality at <b>batch sizes up to 100M tokens</b> where AdamW degrades.</p>",
                "<p>Low FLOP counts do not automatically guarantee low wall-clock overhead on distributed clusters. PyTorch FSDP and ZeRO shard weight tensors flat across ranks, whereas Muon couples every row and column of a 2D matrix. As <a href=\"#ref-2606.27153\">Chen et al. (2026, DMuon)</a> measured, naive gather-then-replicate Muon implementations can incur <b>more than 2× the cost of forward and backward passes</b> in optimizer communication and redundant compute. DMuon fixes this as a drop-in module, delivering <b>6.85×–163.00× faster optimizer steps</b> and <b>1.48×–3.01× faster end-to-end steps</b>.</p>",
                "<p><b>DMuon-2</b> (<a href=\"#ref-2611.07084\">Liu et al., 2026</a>) goes further by assigning each 2D matrix a unique compute-balanced owner rank across FSDP/HSDP, keeping one global copy of gradients and optimizer state and routing sparse variable-length collectives along the two-level cluster network as matrices finish. Across <b>256 H100 GPUs</b> on dense LLMs and VLA models, DMuon-2 hits <b>2.1× the median throughput</b> of gather-then-replicate Muon and <b>1.05× the median throughput of PyTorch FSDP2 with AdamW</b>—erasing the distributed step-time penalty entirely. Meanwhile, <b>MeqMuon</b> (<a href=\"#ref-2609.35701\">Shi et al., 2026</a>) shows that balancing both row and column magnitudes before orthogonalization further sharpens convergence without restoring AdamW's second moment.</p>",
            ],
            formula="Updates = 2²⁴ ÷ 2<sup>b</sup>   &nbsp;·&nbsp;   NS5 FLOPs / Fwd+Bwd ≈ 4 · m ÷ B<sub>tok</sub>",
            aside=(
                "Derivation: counting every FLOP in quintic BF16 Newton-Schulz",
                [
                    "Normalize momentum <code>X₀ = M / ‖M‖<sub>F</sub></code> so all singular values lie in <code>(0, 1]</code>, then iterate five times: <code>A = X<sub>k</sub> X<sub>k</sub>ᵀ</code>, <code>X<sub>k+1</sub> = a X<sub>k</sub> + (b A + c A²) X<sub>k</sub></code> with tuned quintic coefficients <code>(a, b, c) = (3.4445, −4.7750, 2.0315)</code>. Each iteration runs three GEMMs for an <code>m × n</code> matrix (<code>m ≤ n</code>): <code>X Xᵀ</code> (<code>2 m² n</code> FLOPs), <code>A²</code> (<code>2 m³</code> FLOPs), and <code>(bA + cA²) X</code> (<code>2 m² n</code> FLOPs), totaling <code>4 m² n + 2 m³</code> FLOPs per step and <code>20 m² n + 10 m³</code> across five steps.",
                    "Dividing by forward+backward cost <code>6 B<sub>tok</sub> m n</code> yields <code>(3.33 + 1.67 m/n) · (m / B<sub>tok</sub>)</code>. For a Llama-3-8B SwiGLU matrix (<code>4,096 × 14,336</code>, <code>m/n = 0.286</code>), the exact coefficient is <code>3.81 m / B<sub>tok</sub></code> (<b>0.390%</b> at 4M tokens); for a square <code>4,096 × 4,096</code> attention matrix it is <code>5.00 m / B<sub>tok</sub></code> (<b>0.512%</b>), or <code>4.17 m / B<sub>tok</sub></code> if exploiting symmetry of <code>X Xᵀ</code>. Thus <code>4m / B<sub>tok</sub></code> tracks whole-model overhead closely while communication topology—solved by DMuon and DMuon-2—decides real wall-clock latency.",
                ],
            ),
            sidebar=(
                "Newton-Schulz FLOP ratio (4m / B_tok) at hidden width m = 4,096",
                [
                    (
                        "Tiny batch (16,384 tok, 2¹⁴)",
                        "<b>100.0%</b> — optimizer matmuls match full fwd+bwd FLOPs; 1,024 updates per 2²⁴ tokens.",
                    ),
                    (
                        "Small batch (131,072 tok, 2¹⁷)",
                        "<b>12.50%</b> — 8× fewer updates (128); noticeable without matrix-owner sharding.",
                    ),
                    (
                        "Standard 1M batch (2²⁰)",
                        "<b>1.56%</b> — 16 updates per 2²⁴ tokens; minor FLOP budget.",
                    ),
                    (
                        "Frontier 4M batch (4×10⁶ / 2²²)",
                        "<b>0.41% / 0.39%</b> — effectively free on BF16 Tensor Cores.",
                    ),
                    (
                        "Mega-batch (100M tok, 2607.20548)",
                        "<b>0.016%</b> — SOAP &amp; Muon remain stable where AdamW's critical batch ceiling breaks.",
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "Update time (s per 16.8M tok)"),
                ("#38bdf8", "NS5 FLOP overhead % (curve)"),
                ("#f5a65b", "1% overhead line"),
            ],
            fields=[
                ("Batch exponent (2^b tokens)", 12, 22, 1, 14, "", 17),
                ("Hidden width (m)", 768, 8192, 256, 4096, "", 4096),
            ],
            presets=[
                ("8× larger batch (2¹⁷)", [17, 4096]),
                ("Small batch (2¹⁴ = 16K)", [14, 4096]),
                ("1M token batch (2²⁰)", [20, 4096]),
                ("4M frontier batch (2²²)", [22, 4096]),
            ],
            limits="Models 16,777,216 tokens (2²⁴) with illustrative 20 ms/update fixed overhead alongside the 4m / B<sub>tok</sub> Newton-Schulz FLOP ratio. <b>Check:</b> at exponent 14 (16,384 tok), 1,024 updates take 20.48 s and NS5 = 100.0%; click '8× larger batch' (exponent 17) to drop updates to 128 (2.56 s) and NS5 to 12.50%.",
        ),
        dict(
            key="race",
            toc="Wall-clock race",
            kicker="Convergence vs. step latency",
            title="Can an optimizer with a slower step finish the run first?",
            jump_label="Plot the wall-clock crossover",
            tool_title="Time-to-Target-Loss Crossover",
            aria="Two-dimensional crossover chart plotting steps to target loss versus milliseconds per step with baseline break-even hyperbola",
            fig_size="t",
            primary_aid="2502.16982",
            prose=[
                "<p>Hardware benchmarks obsess over tokens per second, yet nobody deploys tokens per second—you deploy a checkpoint that reached a target validation loss. An optimizer that takes <b>120 ms per step</b> instead of <b>100 ms</b> (+20% slower per step) still finishes ahead of the baseline whenever it hits the same held-out loss in fewer than <code>100,000 / 120 = 833.3 steps</code> (a 16.7% token reduction). That hyperbolic boundary separates genuine end-to-end speedups from slow steps that only look good on step-count plots.</p>",
                "<p>Four published results anchor where modern optimizers actually land on this plane. First, <b>Moonlight</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) solved small-scale Muon's failure to scale by adding decoupled weight decay and matching per-parameter update RMS to AdamW via <code>0.2 · √max(m, n)</code>. Across compute-optimal scaling laws, RMS-matched Muon achieved roughly <b>2× compute efficiency</b> over tuned AdamW, culminating in the 3B-active / 16B-total Moonlight MoE trained on <b>5.7 trillion tokens</b>. At 550 steps × 115 ms in our synthetic crossover chart, a ~1.8× token gain with 15% step overhead finishes in <b>63.3 s</b> versus 100.0 s.</p>",
                "<p>Second, <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) demonstrated that Shampoo (1/2 power) equals running Adafactor inside Shampoo's preconditioner eigenbasis; by keeping Adam's running second moment continuously updated in that rotated basis, SOAP amortizes expensive eigendecompositions with only one extra hyperparameter (preconditioning frequency). On 360M and 660M language models in the large-batch regime, SOAP cut iteration counts by <b>over 40%</b> and wall-clock time by <b>over 35%</b> versus AdamW (~20% better than Shampoo on both metrics). NVIDIA's follow-up (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) eliminated large-batch SOAP spikes via <b>per-step QR orthogonalization</b> and confirmed both SOAP and Muon beat update-RMS-matched AdamW across multi-billion models on trillions of tokens.</p>",
                "<p>Third, pure first-order momentum still has room to move: <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) showed that combining a fast and slow gradient EMA lets old gradients remain useful for <b>tens of thousands of steps</b>—so a <b>1.3B AdEMAMix LLM trained on 101B tokens</b> matched an <b>AdamW model trained on 197B tokens</b> (AdamW needed <b>+95% more tokens</b>) while slowing model forgetting. Fourth, <b>G-Scion</b> (<a href=\"#ref-2610.17285\">Naganuma et al., 2026</a>) and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) revealed that fixed layer-type heuristics leave loss on the table: measuring directional curvature via Hessian-vector products matched true same-iterate descent ordering in <b>7 out of 7</b> controlled settings and improved GPT-2 validation loss over fixed Scion by dynamically switching the output layer from spectral warmup to sign.</p>",
                "<p>The discipline rule for reading any optimizer claim is simple: <b>never multiply a published token speedup by an unmeasured step time</b>. Both the baseline and candidate must be tuned independently on the exact same data mixture, sequence length, and batch size—with update-RMS matching or separate LR sweeps—and judged by total GPU-hours to an identical held-out loss, including every failed or diverged run.</p>",
            ],
            formula="Elapsed seconds = Steps to target loss × (ms per step ÷ 1,000)   &nbsp;·&nbsp;   Break-even steps = 100,000 ÷ ms/step",
            aside=(
                "Derivation: why update-RMS matching unlocked Muon & SOAP comparisons",
                [
                    "For an <code>m × n</code> matrix, a semi-orthogonal polar factor <code>O = U Vᵀ</code> has Frobenius norm <code>‖O‖<sub>F</sub> = √min(m, n)</code> and therefore root-mean-square entry magnitude <code>RMS(O) = ‖O‖<sub>F</sub> / √(mn) = 1 / √max(m, n)</code>. As model width grows or matrix aspect ratios vary (e.g., <code>4,096 × 4,096</code> attention vs. <code>4,096 × 14,336</code> MLP), raw Muon shrinks update RMS by <code>1 / √max(m, n)</code>, whereas AdamW naturally produces entrywise update RMS near <code>0.2–0.4</code> regardless of shape.",
                    "Multiplying Muon's orthogonalized update by <b><code>0.2 · √max(m, n)</code></b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) cancels the shape dependence and locks Muon's update RMS onto AdamW's scale (~0.2). <a href=\"#ref-2607.20548\">Khona et al. (2026)</a> generalized this exact update-RMS matching across AdamW, Muon, and SOAP so a single tuned learning-rate schedule transfers cleanly without giving any optimizer an accidental step-size advantage.",
                ],
            ),
            sidebar=(
                "Published step-efficiency vs. wall-clock trade-offs",
                [
                    (
                        "AdamW baseline (1711.05101)",
                        "1.0× steps, fastest elementwise kernel (reference 1,000 steps × 100 ms = 100 s).",
                    ),
                    (
                        "Moonlight Muon (2502.16982)",
                        "<b>~2× compute efficiency</b> at compute-optimal scale; 3B/16B MoE trained on 5.7T tokens.",
                    ),
                    (
                        "SOAP (2409.11321, 2607.20548)",
                        "<b>&gt;40% fewer iterations</b> and <b>&gt;35% faster wall-clock</b> vs. AdamW (360M–660M); QR-stabilized to 100M batch.",
                    ),
                    (
                        "AdEMAMix (2409.03137)",
                        "1.3B on <b>101B tokens</b> matches AdamW on <b>197B tokens</b> (+95% tokens saved) at +4 B/param RAM.",
                    ),
                    (
                        "DMuon / DMuon-2 (2606.27153, 2611.07084)",
                        "<b>6.85×–163×</b> faster optimizer step; <b>1.05×</b> median throughput vs. FSDP2 AdamW on 256 H100s.",
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "Candidate wins region (< 100 s)"),
                ("#f26d7d", "Baseline wins region (> 100 s)"),
                ("#38bdf8", "100 s break-even curve"),
                ("#f5a65b", "Your candidate run"),
            ],
            fields=[
                ("Steps to target loss", 500, 1100, 10, 900, "", 800),
                ("Milliseconds per step", 80, 180, 5, 120, " ms", 120),
            ],
            presets=[
                ("Stop after 800 steps", [800, 120]),
                ("Slow & steady (900 × 120ms)", [900, 120]),
                ("Moonlight-like (550 × 115ms)", [550, 115]),
                ("DMuon-2 parity (750 × 105ms)", [750, 105]),
            ],
            limits="Compares against an illustrative 1,000-step × 100 ms/step baseline (100.0 s). Timings are synthetic; measure wall-clock time to identical held-out loss with separately tuned learning rates. <b>Check:</b> at 900 steps × 120 ms = 108.0 s (baseline wins); click 'Stop after 800 steps' for 96.0 s (candidate wins; exact break-even is 833.3 steps).",
        ),
        dict(
            key="schedules",
            toc="WSD & μP transfer",
            kicker="Schedules & hyperparameter transfer",
            title="Why did open labs abandon classic Cosine decay for WSD?",
            jump_label="Compare Cosine vs. WSD learning-rate curves",
            tool_title="Cosine vs. Warmup-Stable-Decay (WSD)",
            aria="Learning rate schedule comparison plotting classic Cosine decay against Warmup-Stable-Decay with mid-training annealing branch",
            fig_size="t",
            primary_aid="2405.18392",
            prose=[
                "<p>Classic <b>Cosine decay</b> carries an expensive operational flaw: you must commit to your exact final token budget <code>D</code> before step 1. With a 5% linear warmup followed by cosine decay over the remaining 95%, by the time you reach <b>70%</b> of the run the learning rate has already fallen to <b>22.7%</b> of peak (and to <b>6.0%</b> by 85%). If you stop early, loss lags an optimally decayed run; if a better dataset arrives mid-training, your LR is already near zero and re-warming risks destabilizing weight norms.</p>",
                "<p><b>Warmup-Stable-Decay (WSD)</b>—introduced in <b>MiniCPM</b> (<a href=\"#ref-2404.06395\">Hu et al., 2024</a>) and systematically scaled in <i>Scaling Laws Beyond Fixed Training Durations</i> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>)—decouples training length from cooldown. After a brief warmup, the optimizer holds a flat <b>stable plateau</b> at 100% of peak LR for 80–90% of training, followed by a steep <b>10–20% cooldown</b> where LR decays to zero while the data loader upsamples curated math, code, and long-context documents. Because any checkpoint on the plateau sits at full peak LR, a lab can branch five candidate annealing recipes from a single shared trunk at 10% of the cost of five full runs—or keep extending the trunk indefinitely. Hägele et al. also showed that <b>stochastic weight averaging</b> along the plateau delivers free validation gains without extra training FLOPs.</p>",
                "<p>Can you ditch schedules altogether? <b>Schedule-Free optimization</b> (<a href=\"#ref-2405.15682\">Defazio et al., 2024</a>) unifies learning-rate scheduling and iterate averaging without specifying a stopping step <code>T</code> and without adding extra hyperparameters over momentum—winning the <b>MLCommons 2024 AlgoPerf</b> Self-Tuning track with Schedule-Free AdamW. Yet frontier pretraining pipelines largely retain WSD because explicit annealing is not just an optimization trick: it is the exact phase where curriculum quality jumps from broad web text to concentrated reasoning and code corpora.</p>",
                "<p>Even with a reusable schedule, picking the peak learning rate <code>η<sub>max</sub></code> at 70B scale by grid search is financially impossible. <b>Maximal Update Parametrization (μP)</b> (<a href=\"#ref-2203.03466\">Yang et al., 2022</a>) fixes the width-scaling of initialization variances and per-layer learning rates so feature updates stay <code>Θ(1)</code> as width grows. That enables zero-shot <b>μTransfer</b>: tuning on a <b>13M-parameter</b> proxy outperformed published <b>350M BERT-large</b>, and tuning on a <b>40M-parameter</b> proxy outperformed published <b>6.7B GPT-3</b> at just <b>7% of total pretraining cost</b>.</p>",
                "<p>Matrix optimizers inherit and sharpen this transfer property. <a href=\"#ref-2505.02222\">Essential AI (2025)</a> paired Muon with μP via a simple telescoping correction for residual transfer errors up to 4B parameters, while <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>) and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) derived layer-wise norm-constrained LMOs whose generalized-smoothness stepsizes match tuned empirical values directly across model widths.</p>",
            ],
            formula="WSD cooldown: η(τ) = η<sub>max</sub> · (1 − √τ)   vs. linear   η<sub>max</sub> · (1 − τ)   for τ ∈ [0, 1]",
            aside=(
                "Derivation: why 1 − √τ cooldown lingers at low LR—and the 70% branch-point check",
                [
                    "Compare two cooldown shapes over normalized decay progress <code>τ ∈ [0, 1]</code>: linear decay <code>1 − τ</code> has mean learning rate <code>∫₀¹ (1 − τ) dτ = 0.500</code>, whereas square-root cooldown <code>1 − √τ</code> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>) drops to <b>50.0%</b> of peak LR just one-quarter into cooldown (<code>τ = 0.25</code>) and has mean learning rate <code>∫₀¹ (1 − √τ) dτ = 1/3 ≈ 0.333</code>. Spending more gradient steps in the low-LR tail lets weights settle cleanly into sharp high-quality annealing basins.",
                    "Check the branch-point math with a 5% linear warmup: Cosine follows <code>0.5 × (1 + cos(π · (p − 5) / 95))</code>. At <code>p = 70%</code>, <code>(70 − 5)/95 = 0.6842</code>, so Cosine is already down to <b>22.7%</b> of peak LR (<code>20.6%</code> with zero warmup). At <code>p = 85%</code>, Cosine has collapsed to <b>6.0%</b>, while a WSD run with a 10–15% cooldown still sits at <b>100.0%</b>, ready for an arbitrary extension or annealing branch.",
                ],
            ),
            sidebar=(
                "Modern schedule & hyperparameter transfer recipes",
                [
                    (
                        "MiniCPM / WSD (2404.06395)",
                        "1.2B &amp; 2.4B models matching 7B–13B peers via flat plateau + high-quality annealing decay.",
                    ),
                    (
                        "WSD Scaling (2405.18392)",
                        "Constant LR + 1 − √τ cooldowns + stochastic weight averaging; reusable scaling-law trunks.",
                    ),
                    (
                        "Schedule-Free (2405.15682)",
                        "Zero stopping-horizon T and zero extra HPs; won MLCommons 2024 AlgoPerf Self-Tuning track.",
                    ),
                    (
                        "μP / μTransfer (2203.03466)",
                        "40M proxy → 6.7B GPT-3 zero-shot transfer at 7% of pretraining cost; 13M → 350M BERT-large.",
                    ),
                    (
                        "Scion &amp; Gluon (2502.07529, 2505.13416)",
                        "Layer-wise LMO norms yield built-in width transfer whose theoretical stepsizes match practice.",
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "WSD (1 − √t cooldown)"),
                ("#38bdf8", "Classic Cosine (fixed horizon)"),
                ("#f5a65b", "Annealing / high-quality phase"),
            ],
            fields=[
                ("Cooldown share of run", 5, 30, 5, 10, "%", 15),
                ("Extension branch point", 40, 90, 5, 70, "%", 85),
            ],
            presets=[
                ("15% cooldown from 85%", [15, 85]),
                ("Classic MiniCPM (10% decay)", [10, 70]),
                ("Early branch check (50%)", [10, 50]),
                ("Long annealing (25%)", [25, 75]),
            ],
            limits="Plots normalized learning rate η / η<sub>max</sub> over progress 0–100% with 5% linear warmup. Compares LR remaining at your chosen branch point under Cosine vs. WSD's reusable plateau. <b>Check:</b> at 70% progress (default), Cosine has already decayed to 22.7% of peak LR while WSD sits at 100.0%; click '15% cooldown from 85%' and Cosine sits at 6.0% while WSD enters cooldown cleanly at 100.0%.",
        ),
        dict(
            key="stability",
            toc="Stability & FP8",
            kicker="QK-Clip, spectral norms & trillion-token FP8",
            title="Why can a run look clean for 100B tokens and explode at one trillion?",
            jump_label="Test QK-Clip rescaling and FP8 outlier headroom",
            tool_title="Attention Logit QK-Clip & FP8 Outlier Monitor",
            aria="Chart plotting pre-clip versus post-clip attention logits against the QK-Clip threshold tau and FP8 E4M3 ceiling 448, with required W_Q and W_K rescaling factor sqrt(tau / S_max)",
            fig_size="t",
            primary_aid="2507.20534",
            prose=[
                "<p>The nastiest bugs in LLM pretraining do not fail on step 500—they fail on step 200,000 after millions of dollars of compute. <a href=\"#ref-2309.14322\">Wortsman et al. (2023)</a> showed that two notorious frontier instabilities—unbounded <b>attention logit growth</b> and <b>output logit divergence</b> from log-probabilities—are not mysteries unique to 100B+ parameters: you can reproduce both cheaply in tiny proxy models simply by pushing the learning rate high, and you can often predict a coming crash ahead of time by watching how activation and gradient norms scale before loss spikes.</p>",
                "<p>Matrix optimizers amplify the attention-logit hazard specifically because orthogonalized updates give every singular direction equal step magnitude. As query and key projections <code>W<sub>Q</sub>, W<sub>K</sub></code> align across layers, pre-softmax attention logits <code>S = Q Kᵀ / √d<sub>k</sub></code> can rocket past 100–300, collapsing softmax entropy into a one-hot spike and blowing up backward gradients. In <b>Kimi K2</b> (<a href=\"#ref-2507.20534\">Kimi Team, 2025</a>), the authors fixed this with <b>MuonClip</b>: every step tracks the maximum attention logit <code>S<sub>max</sub></code> per head, and whenever <code>S<sub>max</sub> &gt; τ</code>, symmetrically rescales both weight matrices by <code>√(τ / S<sub>max</sub>)</code>. Because <code>Q Kᵀ</code> is bilinear in <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code>, the product scales by <code>(√(τ / S<sub>max</sub>))² = τ / S<sub>max</sub></code>—clamping logits cleanly at <code>τ</code> while remaining completely dormant whenever <code>S<sub>max</sub> ≤ τ</code>. That single spectral guardrail trained Kimi K2's <b>1T-total / 32B-active MoE across 15.5 trillion tokens with zero loss spikes</b>.</p>",
                "<p>A second delayed cliff lurks inside low-precision arithmetic. In <i>Scaling FP8 Training to Trillion-Token LLMs</i> (<a href=\"#ref-2409.12517\">Fishman et al., 2024</a>)—the first FP8 run pushed to <b>2 trillion tokens</b>, a <b>20× jump</b> over earlier ~100B tests—FP8 matched BF16 cleanly past 100B tokens before suddenly diverging near the trillion-token mark. The authors traced the crash analytically and empirically to <b>SwiGLU weight alignment</b>: over prolonged training, the gating and up-projection weight vectors <code>w<sub>gate</sub>, w<sub>up</sub></code> gradually become collinear, turning <code>SiLU(x · w<sub>gate</sub>) ⊙ (x · w<sub>up</sub>)</code> into a quadratic outlier amplifier <code>∝ (x · w)²</code> that slams into FP8 E4M3's finite ceiling (<b>448</b>). Adding <b>Smooth-SwiGLU</b> eliminated the late-run spikes without changing function behavior, letting a 7B FP8 model (including FP8 Adam moments) match BF16 across 256 Intel Gaudi2 chips at <b>~34% higher throughput</b>.</p>",
                "<p>Push precision down to 4 bits and a third boundary appears: quantization noise versus shrinking late-run gradients. Building on <b>Microscaling (MX)</b> block formats (<a href=\"#ref-2310.10537\">Rouhani et al., 2023</a>), <i>FP4 All the Way</i> (<a href=\"#ref-2505.19115\">Chmiel et al., 2025</a>) trained a 7B model on <b>200B tokens</b> using predominantly <b>NVFP4</b> (blocks of 16 E2M1 floats sharing an E4M3 scale, with round-to-nearest forward and stochastic rounding backward/update) to match BF16 downstream accuracy. Crucially, they proved a hard signal-to-noise threshold: once the true gradient norm falls below <b><code>√3 ≈ 1.732×</code> the quantization noise</b>, 4-bit updates lose effectiveness—explaining why late-cooldown steps require precision headroom.</p>",
                "<p>Finally, stability over long horizons also governs how fast weights can keep moving. <b>MuonGS</b> (<a href=\"#ref-2610.37647\">Glentis, Li &amp; Hong, 2026</a>) analyzed the <b>accumulated effective learning rate</b> <code>C<sub>T</sub> = Σ<sub>t&lt;T</sub> η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub></code> and proved that unconstrained vanilla Muon lets weight norms drift linearly so <code>C<sub>T</sub> = O(log T)</code>, starving late-run progress. Rather than rigidly pinning weight norms, MuonGS uses Gram-Schmidt projection to strip the radial component from each Muon update so <code>‖W<sub>t</sub>‖<sub>F</sub> = O(√t)</code> and <code>C<sub>T</sub> = Ω(√T)</code>—delivering lower perplexity than MuonH on 160M–1.2B dense and 1B MoE runs, with <b>over 10% estimated speedup</b> in the 1.2B overtraining regime.</p>",
            ],
            formula="γ = min(1, τ ÷ S<sub>max</sub>)   &nbsp;·&nbsp;   W<sub>Q</sub>, W<sub>K</sub> ← W<sub>Q</sub>, W<sub>K</sub> · √γ   &nbsp;·&nbsp;   C<sub>T</sub> = Σ η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub>",
            aside=(
                "Derivation: QK-Clip bilinearity, SwiGLU quadratic outliers, and MuonGS's √t norm bound",
                [
                    "<b>1. QK-Clip bilinearity (<a href=\"#ref-2507.20534\">Kimi K2, 2025</a>):</b> For head logits <code>S = (X W<sub>Q</sub>)(X W<sub>K</sub>)ᵀ / √d<sub>k</sub></code>, multiplying both <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> by <code>√γ</code> where <code>γ = τ / S<sub>max</sub> &lt; 1</code> multiplies every logit by <code>(√γ)(√γ) = γ</code>, sending the peak logit directly from <code>S<sub>max</sub></code> to <code>S<sub>max</sub> · (τ / S<sub>max</sub>) = τ</code>. For example, a spike to <code>S<sub>max</sub> = 400</code> with threshold <code>τ = 100</code> applies <code>γ = 0.25</code>, halving both <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> (<code>√0.25 = 0.500</code>) in one step and lifting headroom below FP8 E4M3's max normal value (<code>448</code>) from <code>1.12×</code> back to <code>4.48×</code>.",
                    "<b>2. MuonGS Pythagorean norm control (<a href=\"#ref-2610.37647\">Glentis et al., 2026</a>):</b> Projecting out the radial component of update <code>U<sub>t</sub></code> gives <code>U<sub>t</sub><sup>⊥</sup> = U<sub>t</sub> − (⟨U<sub>t</sub>, W<sub>t</sub>⟩ / ‖W<sub>t</sub>‖<sub>F</sub>²) W<sub>t</sub></code>, which is strictly orthogonal to <code>W<sub>t</sub></code>. By the Pythagorean theorem, <code>‖W<sub>t+1</sub>‖<sub>F</sub>² = ‖W<sub>t</sub>‖<sub>F</sub>² + η² ‖U<sub>t</sub><sup>⊥</sup>‖<sub>F</sub>²</code>. Summing over <code>t</code> steps gives <code>‖W<sub>t</sub>‖<sub>F</sub> = O(√t)</code> instead of <code>O(t)</code>—after 100,000 steps at <code>η = 0.01</code> and unit norm, worst-case radial drift reaches <code>1,001</code> whereas orthogonal Gram-Schmidt drift stays at <code>√(1 + 10) = 3.32</code>, keeping effective LR accumulation <code>C<sub>T</sub> = Ω(√T)</code> alive deep into overtraining.",
                ],
            ),
            sidebar=(
                "Five failure modes of trillion-token pretraining—and their exact fixes",
                [
                    (
                        "Attention logit explosion (2309.14322, 2507.20534)",
                        "<code>S<sub>max</sub> &gt; τ</code> collapses softmax → QK-Norm or MuonClip rescaling <code>√(τ / S<sub>max</sub>)</code> (15.5T tok, 0 spikes).",
                    ),
                    (
                        "Output logit drift (2309.14322)",
                        "Final logits separate from log-probs at high LR → auxiliary z-loss (<code>~1e-4</code>) caught cheaply in small high-LR proxies.",
                    ),
                    (
                        "Delayed FP8 SwiGLU spikes (2409.12517)",
                        "<code>W<sub>gate</sub>, W<sub>up</sub></code> align near ~1T tokens, pushing activations toward E4M3's 448 ceiling → Smooth-SwiGLU (+34% speed at 2T tok).",
                    ),
                    (
                        "FP4 gradient noise floor (2505.19115, 2310.10537)",
                        "NVFP4 (block-16 E2M1 + E4M3 scale) stalls when <code>‖g‖ &lt; √3 · σ<sub>q</sub></code> → stochastic rounding + late-run precision headroom.",
                    ),
                    (
                        "Muon effective-LR starvation (2610.37647)",
                        "Unconstrained norm growth caps <code>C<sub>T</sub> = O(log T)</code> → MuonGS radial projection guarantees <code>‖W<sub>t</sub>‖<sub>F</sub> = O(√t)</code> (&gt;10% speedup at 1.2B).",
                    ),
                ],
            ),
            legend=[
                ("#f26d7d", "Pre-clip max logit S_max"),
                ("#42dfa9", "Post-clip logit min(S_max, τ)"),
                ("#f5a65b", "QK-Clip threshold τ"),
                ("#b4a0ff", "FP8 E4M3 max finite ceiling (448)"),
            ],
            fields=[
                ("Max attention logit (S_max)", 20, 400, 10, 180, "", 360),
                ("QK-Clip threshold (τ)", 40, 200, 10, 100, "", 100),
            ],
            presets=[
                ("Severe logit spike (360)", [360, 100]),
                ("Moderate spike (180, τ=100)", [180, 100]),
                ("Healthy head (70, dormant)", [70, 100]),
                ("Near E4M3 ceiling (400 → 0.5×)", [400, 100]),
            ],
            limits="Computes exact Kimi K2 QK-Clip factor γ = min(1, τ / S<sub>max</sub>), symmetric W<sub>Q</sub>/W<sub>K</sub> weight multiplier √γ, and headroom against the FP8 E4M3 finite ceiling (448). <b>Check:</b> at default S<sub>max</sub> = 180 and τ = 100, γ = 0.5556 so W<sub>Q</sub> and W<sub>K</sub> scale by √γ = 0.7454 (−25.5%), clamping logits to 100.0; click 'Severe logit spike (360)' for √γ = 0.5270 (−47.3% weight scaling, pre-clip E4M3 headroom only 1.24×).",
        ),
    ],
    takeaway="An optimizer choice is a four-way systems equation linking static VRAM, distributed communication, token efficiency, and late-run numerical stability. Dropping the second moment with Muon reclaims 4 bytes per 2D weight; batches of 1M–4M+ tokens amortize five Newton-Schulz iterations below 1% extra FLOPs while DMuon-2 removes the FSDP communication tax; WSD plateaus plus μP let labs iterate on data without restarting from scratch; and QK-Clip, Smooth-SwiGLU, and radial norm control keep trillion-token runs alive long after 100B-token proxies looked safe.",
    debates=[
        dict(
            title="Muon & SOAP vs. Tuned AdamW at Extreme Overtraining",
            question="Does the ~2× compute-optimal advantage of matrix optimizers survive 500×–1,000× overtraining?",
            side_a=dict(
                label="Matrix optimizers expand the frontier",
                position="Moonlight (2502.16982) reports ~2× compute efficiency at compute-optimal scale; Essential AI (2505.02222) and NVIDIA (2607.20548) show Muon and QR-stabilized SOAP beat RMS-matched AdamW across multi-billion models and hold quality up to 100M-token batches; SOAP (2409.11321) cuts iterations >40% and wall-clock >35%; and DMuon-2 (2611.07084) reaches 1.05× median throughput of FSDP2 AdamW on 256 H100s.",
                citations=["2502.16982", "2505.02222", "2409.11321", "2607.20548", "2611.07084"],
            ),
            side_b=dict(
                label="Overtraining dynamics & multi-EMA adaptive rivals",
                position="Vanilla Muon suffers logarithmic effective-LR decay C_T = O(log T) on very long horizons unless paired with weight-norm control like MuonGS (2610.37647), which itself shows >10% gains over fixed-norm MuonH in 1.2B overtraining. Meanwhile, multi-EMA Adam variants like AdEMAMix (2409.03137) slash AdamW token budgets nearly in half (101B vs. 197B tokens at 1.3B scale) without matrix-orthogonalization kernels, and SOAP requires extra Kronecker preconditioner state.",
                citations=["2610.37647", "2409.03137", "1711.05101"],
            ),
            verdict="At compute-optimal ratios and large batch sizes, DMuon-2 and QR-stabilized SOAP hold a clear compute-and-wall-clock lead; deep into 500×+ overtraining on small dense models, norm-controlled Muon variants (MuonGS, MeqMuon) vs. multi-EMA AdamW remain an active empirical race.",
        ),
        dict(
            title="Warmup-Stable-Decay (WSD) vs. Schedule-Free Optimization",
            question="Should pretraining keep an explicit annealing cooldown phase or remove LR schedules completely?",
            side_a=dict(
                label="WSD plateaus + curated annealing cooldowns",
                position="MiniCPM (2404.06395) and Hägele et al. (2405.18392) prove a flat plateau plus a 10–20% (1 − √τ or linear) cooldown matches fixed-horizon cosine, enables infinite continuation, and lets labs branch multiple high-quality math/code annealing mixes from one shared checkpoint at ~10% cost.",
                citations=["2404.06395", "2405.18392"],
            ),
            side_b=dict(
                label="Schedule-Free iterate averaging",
                position="Defazio et al. (2405.15682) eliminate horizon-dependent schedules and separate cooldown passes altogether by unifying scheduling with iterate averaging, adding zero extra hyperparameters and winning the MLCommons 2024 AlgoPerf Self-Tuning track.",
                citations=["2405.15682"],
            ),
            verdict="Schedule-Free is hard to beat on stationary data mixtures where you want anytime-stoppable checkpoints with zero schedule tuning; frontier pretraining teams still favor WSD because the explicit cooldown pairs naturally with a late-stage data-quality curriculum jump.",
        ),
        dict(
            title="Uniform 2D Spectral Updates vs. Measured Per-Layer Geometry",
            question="Is the fixed rule 'Muon on 2D hidden weights, AdamW on embeddings/1D' close enough, or should geometry be measured per layer?",
            side_a=dict(
                label="Uniform 2D spectral rule + simple fallback",
                position="Moonlight (2502.16982), Scion (2502.07529), Gluon (2505.13416), and Kimi K2 (2507.20534) demonstrate that a static 2D-Muon / 1D-AdamW split is trivial to configure, transfers hyperparameters across width via RMS matching or LMO norms, and already scales cleanly to 1T-parameter MoEs.",
                citations=["2502.16982", "2502.07529", "2505.13416", "2507.20534"],
            ),
            side_b=dict(
                label="Dynamic curvature-aware routing & equilibration",
                position="G-Scion (2610.17285) shows curvature-free heuristics pick the wrong sign-vs.-spectral geometry when input rank shifts, whereas a directional quadratic score matches measured descent in 7/7 aggregate settings and beats fixed Scion by switching the GPT-2 output layer from spectral warmup to sign. MeqMuon (2609.35701) likewise shows matrices have heterogeneous row/column imbalances that benefit from automatic two-sided equilibration.",
                citations=["2610.17285", "2609.35701"],
            ),
            verdict="Static 2D-spectral / 1D-AdamW splits remain the pragmatic production default because they require zero Hessian-vector probes, while G-Scion and MeqMuon map the path for heterogeneous MoE routers and multimodal backbones.",
        ),
        dict(
            title="FP8 & NVFP4 Quantized Training vs. Multi-Trillion BF16 Reliability",
            question="How aggressively can pretraining shrink bit-width before late-run outliers or quantization noise erase the throughput gain?",
            side_a=dict(
                label="Fine-grained FP8 & block-16 NVFP4 unlock major speedups",
                position="FP8-LM (2310.18313) cut GPT-175B memory 39% and ran 75% faster than BF16 Megatron-LM; Fishman et al. (2409.12517) matched BF16 on 2T tokens at ~34% higher throughput with FP8 weights, activations, and Adam moments; MX formats (2310.10537) and FP4 All the Way (2505.19115) matched BF16 on 7B / 200B-token runs using block-16 NVFP4 with stochastic rounding.",
                citations=["2310.18313", "2409.12517", "2310.10537", "2505.19115"],
            ),
            side_b=dict(
                label="Delayed SwiGLU outliers and the √3 gradient noise barrier",
                position="Short 100B-token tests hide catastrophic failures: Fishman et al. (2409.12517) caught FP8 diverging near 1T tokens from SwiGLU weight alignment until Smooth-SwiGLU was introduced, and Chmiel et al. (2505.19115) proved quantized updates lose effectiveness once gradient norms drop below √3 times quantization noise.",
                citations=["2409.12517", "2505.19115", "2309.14322"],
            ),
            verdict="Block-scaled FP8 with outlier-safe activations (Smooth-SwiGLU) is now proven past 2T tokens, whereas NVFP4 training is viable early in training but still demands high-precision late-cooldown guardrails once gradients approach the √3 noise floor.",
        ),
    ],
    quiz=[
        (
            "Moving 70% of a 1B model's weights from BF16 AdamW (16 B/param) to Muon frees how much static VRAM?",
            ["2.8 GB (dropping total static state to 13.2 GB)", "4.0 GB (dropping total static state to 12.0 GB)", "7.0 GB (dropping total static state to 9.0 GB)"],
            0,
            "Only the 700 million Muon-managed 2D weights drop the 4-byte FP32 second moment v: 0.70 × 4.0 GB = 2.8 GB saved, leaving 13.2 GB static state.",
        ),
        (
            "At hidden width m = 4,096 and a 4,000,000-token batch, what is the approximate 4m / B_tok FLOP ratio of five Newton-Schulz iterations?",
            ["~4.1% of forward+backward FLOPs", "~0.41% of forward+backward FLOPs", "~12.5% of forward+backward FLOPs"],
            1,
            "4 × 4,096 / 4,000,000 = 0.004096, or 0.41% extra FLOPs (0.39% at binary 2²² = 4,194,304 tokens) because Newton-Schulz runs once per step rather than once per token.",
        ),
        (
            "Against a 1,000-step × 100 ms/step baseline (100 s), which candidate taking 120 ms/step finishes first?",
            ["900 steps (108.0 s)", "850 steps (102.0 s)", "830 steps (99.6 s)"],
            2,
            "830 × 0.12 s = 99.6 s. The exact break-even point at 120 ms/step is 100,000 / 120 = 833.3 steps.",
        ),
        (
            "With a 5% linear warmup and a 10% WSD cooldown, how much peak LR remains at 70% of training under Cosine vs. WSD?",
            ["Cosine: 22.7% · WSD: 100.0%", "Cosine: 50.0% · WSD: 50.0%", "Cosine: 70.0% · WSD: 30.0%"],
            0,
            "At p = 70%, Cosine has fallen to 0.5 × (1 + cos(π × 65 / 95)) = 22.7% of peak LR, while WSD stays at 100.0% until its final 10% cooldown begins at p = 90%.",
        ),
        (
            "Under Kimi K2's QK-Clip with threshold τ = 100, if a head's maximum attention logit spikes to S_max = 400, by what factor are W_Q and W_K each rescaled?",
            ["0.25× each (quartering both weight matrices)", "0.50× each (halving both weight matrices so QKᵀ scales by 0.25×)", "0.75× each (trimming 25% off each weight matrix)"],
            1,
            "Because attention logits QKᵀ are bilinear in W_Q and W_K, each matrix is multiplied by √(τ / S_max) = √(100 / 400) = 0.50, reducing the peak logit from 400 to 400 × 0.50² = 100.",
        ),
    ],
    timeline=[
        (
            "2017",
            "AdamW (1711.05101)",
            "Proved L2 regularization is not weight decay under adaptive scaling; decoupled weight decay became the decade-long Transformer default.",
        ),
        (
            "2022",
            "μP / Tensor Programs V (2203.03466)",
            "Demonstrated zero-shot hyperparameter transfer from 13M → 350M BERT-large and 40M → 6.7B GPT-3 at 7% of pretraining cost.",
        ),
        (
            "2023",
            "Lion, Stability Proxies, MX Formats & FP8-LM (2302.06675, 2309.14322, 2310.10537, 2310.18313)",
            "Sign momentum cut state to 12 B/param; small high-LR proxies reproduced frontier logit crashes; MX block scaling enabled sub-8-bit LM training; FP8-LM cut GPT-175B memory 39% and boosted speed 75%.",
        ),
        (
            "2024",
            "WSD, Schedule-Free, AdEMAMix, SOAP & 2T-Token FP8 (2404.06395, 2405.15682, 2405.18392, 2409.03137, 2409.11321, 2409.12517)",
            "WSD decoupled horizon from cooldown; Schedule-Free won AlgoPerf; AdEMAMix saved ~2× tokens with dual EMAs; SOAP cut large-batch wall-clock >35%; Smooth-SwiGLU pushed FP8 to 2T tokens.",
        ),
        (
            "2025",
            "Scion, Moonlight Muon, Gluon, NVFP4 & Kimi K2 (2502.07529, 2502.16982, 2505.02222, 2505.13416, 2505.19115, 2507.20534)",
            "RMS-matched Muon hit ~2× compute efficiency on Moonlight (5.7T tok); MuonClip trained 1T-parameter Kimi K2 across 15.5T tokens with zero spikes; NVFP4 matched BF16 to 200B tokens and quantified the √3 noise floor.",
        ),
        (
            "2026",
            "DMuon, 100M-Token Batches, MeqMuon, G-Scion, MuonGS & DMuon-2 (2606.27153, 2607.20548, 2609.35701, 2610.17285, 2610.37647, 2611.07084)",
            "Matrix-owner sharding reached 1.05× FSDP2 AdamW throughput on 256 H100s; QR-SOAP and Muon scaled cleanly to 100M-token batches; G-Scion, MeqMuon, and MuonGS refined per-layer geometry and overtraining norm control.",
        ),
    ],
    open_questions=[
        (
            "Can optimizer state drop below 8 B/param without losing stability?",
            "Combining Muon's single momentum buffer with 8-bit or block-scaled 4-bit moment quantization promises ~6–8 B/param static state—cutting cluster VRAM in half if stochastic rounding clears the √3 noise barrier (2505.19115).",
        ),
        (
            "How far past 10T tokens does NVFP4 survive?",
            "FP4 All the Way (2505.19115) matched BF16 on 7B / 200B-token runs, yet FP8's SwiGLU alignment failure (2409.12517) stayed invisible until ~1T tokens. Multi-trillion NVFP4 stability remains an open frontier.",
        ),
        (
            "Do curvature-measured routers pay for themselves at 100B+ scale?",
            "G-Scion (2610.17285) proved dynamic sign-vs.-spectral routing beats fixed layer heuristics on 31M GPT-2 and ViT-B/16; amortizing Hessian-vector probes across distributed MoE clusters is still unexplored.",
        ),
        (
            "Which norm control wins at 1,000× overtraining?",
            "MuonGS (2610.37647) beat fixed-norm MuonH by >10% on 1.2B overtraining by keeping C_T = Ω(√T), but systematic head-to-head ladders against AdEMAMix (2409.03137) and MeqMuon (2609.35701) at 10T+ tokens are still needed.",
        ),
    ],
    sources=[
        "1711.05101",
        "2203.03466",
        "2302.06675",
        "2309.14322",
        "2310.10537",
        "2310.18313",
        "2404.06395",
        "2405.15682",
        "2405.18392",
        "2409.03137",
        "2409.11321",
        "2409.12517",
        "2502.07529",
        "2502.16982",
        "2505.02222",
        "2505.13416",
        "2505.19115",
        "2507.20534",
        "2606.27153",
        "2607.20548",
        "2609.35701",
        "2610.17285",
        "2610.37647",
        "2611.07084",
    ],
    verified_date="2026-12-23",
    check="Recounted BF16/FP32 static buffers, 4m / B_tok and exact quintic Newton-Schulz FLOP ratios, wall-clock break-even steps, Cosine (with 5% warmup) vs. WSD 1 − √τ cooldown values, Kimi K2 QK-Clip √(τ / S_max) rescaling against the FP8 E4M3 448 ceiling, and MuonGS O(√t) norm bounds in Python. Verified all 24 arXiv citations against papers.json.",
    revisions=[
        (
            "2026-12-23",
            "Expanded to 5 deep Parts (adding Part 5: Stability & Spectral Control covering QK-Clip, trillion-token FP8 SwiGLU alignment, NVFP4 √3 noise threshold, and MuonGS norm control), 4–5 narrative paragraphs per Part, 4 structured scientific debates, 5 practice estimates, 24 verified arXiv citations, and corrected the 70% Cosine warmup-adjusted LR check from 20.6% to 22.7%.",
        ),
        (
            "2026-12-22",
            "Upgraded to full interactive field guide with opening micro-lab, 5-optimizer memory blueprint, 4 responsive SVG labs (adding Newton-Schulz amortization & WSD vs. Cosine schedules), derivations, timeline, open questions, and 18 arXiv citations.",
        ),
        (
            "2026-12-22",
            "Initial interactive launch: separated static buffer savings from time-to-validation-loss and started optimizer comparisons with equal token budgets.",
        ),
    ],
)
