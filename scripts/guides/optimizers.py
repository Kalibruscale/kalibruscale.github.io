"""Guide 2: Optimizers by the Numbers."""

guide = dict(
    slug="optimizers",
    title="Optimizers",
    quick="optimizer",
    topic="Training dynamics",
    hook="The model file is 2 GB. Your GPU has 12 GB free. Why can the first update still run out of memory?",
    summary="Unpack the 16-byte AdamW memory slab and watch Newton-Schulz overhead shrink with batch size. Time the wall-clock race, compare WSD with Cosine and Schedule-Free, and trace trillion-token logit and FP8 cliffs.",
    lead="A checkpoint stores one BF16 weight per parameter, while mixed-precision AdamW also keeps an FP32 master copy, a gradient, and two moment buffers. Optimizer state alone takes 75% of static VRAM. Matrix optimizers like Muon and SOAP reshape that ledger across memory budgets, 100M-token batch scaling, convergence speed, and trillion-token stability.",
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
        explain="Decimal GB for 1B weights: FP32 weights, gradients, and first and second moments on AdamW parameters. Excludes activations and allocator overhead.",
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
        title="Where do the 16 bytes per parameter go?",
        intro="Compare static training memory across five optimizers and three model scales. Drop the second moment with Muon, switch to Lion's sign update, or pack moments into FP8. Watch how many 80 GB GPUs you need before storing a single activation.",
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
                    ("soap", "SOAP (16+ B/p*)"),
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
        assumptions="Decimal GB (10⁹ B). Mixed precision stores 2 B BF16 weights, 2 B BF16 grads, 4 B FP32 master weights, and moments. Muon Hybrid puts 90% of weights in 2D matrices (12 B/p) and 10% in embeddings or norms on AdamW (16 B/p). *SOAP maintains shape-dependent Kronecker preconditioner and eigenbasis matrices (L, Q_L, R, Q_R) on top of Adam's 16 B/p; the simulator shows an illustrative 17 B/p large-layer/blocked reference, while unblocked two-sided layers can exceed 20 B/p. Activations and workspaces still need extra headroom.",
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
                "<p>A billion 16-bit weights take <b>2.0 GB on disk</b>, leaving what looks like 10 GB of headroom on a 12 GB GPU until <code>optimizer.step()</code> runs. Mixed-precision <b>AdamW</b> (<a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter, 2017</a>) cannot update BF16 weights in place: with only 7 mantissa bits (unit roundoff <code>2⁻⁸ ≈ 3.9 × 10⁻³</code>), small updates vanish into rounding. The trainer therefore keeps 2 B for BF16 weights, 2 B for BF16 gradients, and 4 B for FP32 master weights, plus 4 B each for <code>m</code> and <code>v</code>. Together those buffers take <b>16 bytes per parameter</b>—16.0 GB of static state on a 1B model.</p>",
                "<p>Training weights in AdamW is like shipping a 2 kg engine bolted to 14 kg of crates, spare parts, and running logs. All 16 kg must fit on the same truck (GPU HBM) before you load a single batch of cargo (activations). Three FP32 optimizer buffers—master weights, <code>m</code>, and <code>v</code>—account for <b>12 of those 16 bytes (75%)</b>. On a 70B dense model, static AdamW state alone reaches <b>1,120 GB</b>. Staying below 80% memory utilization takes at least <b>18× 80 GB GPUs</b> before activations, KV buffers, or communication workspaces. Every byte trimmed from optimizer state buys fewer FSDP shards, larger microbatches, or less activation checkpointing.</p>",
                "<p>Recent optimizers shrink that 16-byte footprint by dropping or replacing the second moment. <b>Lion</b> (<a href=\"#ref-2302.06675\">Chen et al., 2023</a>) removes <code>v</code> by applying the sign of blended momentum, cutting static state to <b>12 B/param</b>. <b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) replaces per-weight variance scaling on 2D matrices with spectral orthogonalization, deleting <code>v</code> on linear layers and saving <b>4 bytes per Muon weight</b>. Moving 70%–90% of weights to Muon cuts state to <b>12.4–13.2 B/param</b>. On a 70B model at 90% coverage, static memory drops from 1,120 GB to <b>868 GB</b>, freeing 4× 80 GB GPUs. <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>) reduces memory further with norm-constrained LMO updates that keep one half-precision copy of weights and gradients.</p>",
                "<p>Other recipes spend extra RAM for faster convergence, or pack optimizer state into 8-bit floats. <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) runs Adam inside Shampoo's rotated eigenbasis, maintaining Adam's 16 B/param state plus shape-dependent left and right Kronecker preconditioners and eigenbases (<code>L, Q<sub>L</sub>, R, Q<sub>R</sub></code>). Rather than a fixed byte-per-parameter constant, SOAP's extra memory depends on layer dimensions, block/preconditioner size, and one-sided vs. two-sided settings (often ~17–20+ B/param on large blocked layers, and higher on small or square unblocked layers). <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) keeps a second, slow gradient EMA at <b>20 B/param</b>, trading 25% more RAM for far fewer tokens to target loss. In the low-precision direction, <b>FP8-LM</b> (<a href=\"#ref-2310.18313\">Peng et al., 2023</a>) quantized gradients, moments, and collectives on GPT-175B. That cut real H100 memory by <b>39%</b> and ran <b>75% faster</b> than BF16 Megatron-LM. <a href=\"#ref-2409.12517\">Fishman et al. (2024)</a> also quantized both Adam moments to FP8 (<b>~10 B/param</b>) across 2-trillion-token runs.</p>",
                "<p>Production hybrid recipes keep embeddings, the output head, and 1D RMSNorm gains on AdamW because those tensors act as lookup tables or elementwise scales rather than 2D linear maps. On an 8B Llama-style model with about 87% of parameters on Muon, static buffers still take <b>12.52 GB per billion weights</b>. That overflows a 12 GB card until you shard across GPUs with ZeRO/FSDP or quantize the remaining moments.</p>",
            ],
            formula="Static GB (1B FP32 state) = 4 (weights) + 4 (grads) + 4 (m) + 4 × (1 − Muon share)",
            aside=(
                "Derivation: why BF16 mixed precision still equals 16 B/param—and why L2 ≠ weight decay",
                [
                    "Pure FP32 AdamW stores four 4-byte tensors per parameter—weights, gradients, <code>m</code>, and <code>v</code>—for <b>16 B/param</b>. BF16 mixed precision halves forward weights and gradients to 2 B each, yet still requires a 4 B FP32 master copy so updates near <code>η ≈ 10⁻⁴</code> survive BF16 rounding. The total stays <code>2 + 2 + 4 + 4 + 4 = 16 B/param</code>: BF16 doubles Tensor Core throughput and halves activation RAM, while static state falls only if you quantize <code>m, v</code> or drop <code>v</code>.",
                    "Why use <b>AdamW</b> instead of L2-regularized Adam? <a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter (2017)</a> showed that adding <code>(λ/2)‖w‖²</code> to the loss injects <code>λw</code> into the gradient <em>before</em> Adam divides by <code>√v + ε</code>. Large-gradient weights then receive weaker decay, and the optimal <code>λ</code> shifts with learning rate <code>η</code>. Decoupled weight decay runs <code>w ← (1 − ηλ)w − η m̂ / (√v̂ + ε)</code> so every parameter shrinks at the same rate regardless of gradient magnitude.",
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
                        "<b>16+ B (shape-dependent)</b> — Adam's 16 B/p plus Kronecker preconditioners &amp; eigenbases (<code>L, Q_L, R, Q_R</code>), scaling with layer shape and blocking.",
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
                ("Weights using Muon", 0, 100, 1, 0, "%", 70),
            ],
            presets=[
                ("Move 70% to Muon", [70]),
                ("All AdamW (0% Muon)", [0]),
                ("Typical 8B hybrid (87%)", [87]),
                ("Idealized 100% bound", [100]),
            ],
            limits="Decimal GB for 1B weights in FP32 state, matching the BF16+FP32 master total. Excludes activations, scratch buffers, and fragmentation. <b>Check:</b> at 0% Muon, static RAM is 16.0 GB (+4.0 GB past 12 GB). Click 'Move 70% to Muon' to drop 2.8 GB to 13.2 GB.",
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
                "<p>AdamW treats a <code>4,096 × 4,096</code> attention weight as 16.78 million independent scalars, rescaling each entry by <code>1 / √v<sub>ij</sub></code>. <b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>; <a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) treats the same tensor as a <b>linear operator</b>. Given Nesterov momentum <code>M = U Σ Vᵀ</code>, it replaces <code>M</code> with the nearest semi-orthogonal factor <code>U Vᵀ</code>, pushing nonzero singular values toward 1 so weak feature directions survive alongside dominant modes. Because an exact FP32 SVD every step would stall training, Muon runs <b>five quintic Newton-Schulz steps</b> on BF16 Tensor Cores instead.</p>",
                "<p>Matrix orthogonalization acts like a fixed machining setup cost, so <b>batch amortization</b> hides the work at scale. Calibrating a lathe once to cut 4 parts eats the whole morning, while calibrating once to cut 4,000 parts disappears into rounding error (<code>4m / B<sub>tok</sub> = 0.41%</code>). Passing <code>B<sub>tok</sub></code> tokens through an <code>m × n</code> weight (<code>m ≤ n</code>) takes <code>6 · B<sub>tok</sub> · m · n</code> forward and backward FLOPs, whereas Newton-Schulz runs <b>once per step</b> regardless of batch size. Five iterations cost about <code>5 × (4 m² n + 2 m³)</code> FLOPs. Dividing optimizer cost by layer compute cancels the larger width <code>n</code>, leaving a FLOP ratio of <code>(3.33 + 1.67 m/n) · (m / B<sub>tok</sub>)</code>—right around <b><code>4m / B<sub>tok</sub></code></b> for SwiGLU layers where <code>n ≈ 3m</code>.</p>",
                "<p>Plug in an 8B hidden width (<code>m = 4,096</code>): at a 16K-token batch (<code>2¹⁴</code>), <code>4m / B<sub>tok</sub> = 100%</code>, so orthogonalization matches the full forward and backward pass. Raising the batch to 1M tokens (<code>2²⁰</code>) cuts that share to <b>1.56%</b>. At a <b>4M-token batch</b> (<code>4 × 10⁶</code>), five Newton-Schulz steps add just <b>0.41% extra FLOPs</b> (<code>0.39%</code> at <code>2²² = 4,194,304</code> tokens). Large batches also remain data-efficient: <a href=\"#ref-2505.02222\">Essential AI (2025)</a> showed up to 4B scale that Muon holds sample efficiency well past AdamW's critical batch size. NVIDIA's study (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) extended that result, showing QR-stabilized SOAP and Muon preserve quality at <b>100M-token batches</b> where AdamW degrades.</p>",
                "<p>Low FLOP counts do not guarantee fast steps on multi-node clusters. PyTorch FSDP and ZeRO slice parameters flat across ranks, whereas Muon couples every row and column of a 2D matrix. <a href=\"#ref-2606.27153\">Chen et al. (2026, DMuon)</a> showed that naive gather-then-replicate Muon can spend <b>over 2× the forward and backward pass</b> on communication and duplicated math. Their drop-in DMuon implementation removes that redundant work, speeding up optimizer steps by <b>6.85×–163.00×</b> and end-to-end training steps by <b>1.48×–3.01×</b>.</p>",
                "<p><b>DMuon-2</b> (<a href=\"#ref-2611.07084\">Liu et al., 2026</a>) assigns each 2D matrix to one compute-balanced owner rank across FSDP/HSDP. Keeping a single global copy of gradients and state lets it overlap sparse collectives across the two-level network as matrices finish. Across <b>256 H100 GPUs</b> on dense LLMs and VLA models, DMuon-2 achieves <b>2.1× the median throughput</b> of gather-then-replicate Muon. It reaches <b>1.05× the median throughput of PyTorch FSDP2 with AdamW</b>, removing the distributed step-time tax. On the update itself, <b>MeqMuon</b> (<a href=\"#ref-2609.35701\">Shi et al., 2026</a>) equilibrates row and column scales before orthogonalization, tightening convergence without restoring AdamW's second moment.</p>",
            ],
            formula="Updates = 2²⁴ ÷ 2<sup>b</sup>   &nbsp;·&nbsp;   NS5 FLOPs / Fwd+Bwd ≈ 4 · m ÷ B<sub>tok</sub>",
            aside=(
                "Derivation: counting every FLOP in quintic BF16 Newton-Schulz",
                [
                    "First normalize momentum <code>X₀ = M / ‖M‖<sub>F</sub></code> so singular values lie in <code>(0, 1]</code>, then run five iterations of <code>A = X<sub>k</sub> X<sub>k</sub>ᵀ</code> and <code>X<sub>k+1</sub> = a X<sub>k</sub> + (b A + c A²) X<sub>k</sub></code> with tuned constants <code>(a, b, c) = (3.4445, −4.7750, 2.0315)</code>. Each step runs three GEMMs on an <code>m × n</code> matrix (<code>m ≤ n</code>): <code>X Xᵀ</code> (<code>2 m² n</code>), <code>A²</code> (<code>2 m³</code>), and <code>(bA + cA²) X</code> (<code>2 m² n</code>). Together those GEMMs cost <code>4 m² n + 2 m³</code> FLOPs per iteration, or <code>20 m² n + 10 m³</code> over five steps.",
                    "Dividing by forward+backward cost <code>6 B<sub>tok</sub> m n</code> gives <code>(3.33 + 1.67 m/n) · (m / B<sub>tok</sub>)</code>. For a Llama-3-8B SwiGLU matrix (<code>4,096 × 14,336</code>, <code>m/n = 0.286</code>), the exact factor is <code>3.81 m / B<sub>tok</sub></code>, or <b>0.390%</b> at 4M tokens. For a square <code>4,096 × 4,096</code> attention matrix it is <code>5.00 m / B<sub>tok</sub></code> (<b>0.512%</b>), or <code>4.17 m / B<sub>tok</sub></code> using symmetry of <code>X Xᵀ</code>. Thus <code>4m / B<sub>tok</sub></code> tracks model FLOPs well, while cluster communication—solved by DMuon and DMuon-2—sets real step time.",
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
                        "<b>0.41% / 0.39%</b> — near-zero cost on BF16 Tensor Cores.",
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
            limits="Models 16,777,216 tokens (2²⁴) with a 20 ms/update fixed overhead and the 4m / B<sub>tok</sub> FLOP ratio. <b>Check:</b> at exponent 14 (16,384 tok), 1,024 updates take 20.48 s and NS5 hits 100.0%. Click '8× larger batch' (exponent 17) to cut updates to 128 (2.56 s) and NS5 to 12.50%.",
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
                "<p>Hardware benchmarks focus on tokens per second, yet what ships is a checkpoint at a target validation loss. Comparing optimizers by step count alone is like bragging about a car that crosses town in fewer turns while driving half as fast. Only total wall-clock seconds (<code>steps × ms/step</code>) to the same validation loss count. An optimizer taking <b>120 ms per step</b> instead of <b>100 ms</b> (+20% slower) still wins if it hits target loss under <code>100,000 / 120 = 833.3 steps</code>, a 16.7% token reduction. That break-even hyperbola separates real wall-clock speedups from optimizers that only look faster on step-count plots.</p>",
                "<p>Four empirical results anchor this trade-off. First, <b>Moonlight</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) scaled Muon by adding decoupled weight decay and matching AdamW's update RMS via <code>0.2 · √max(m, n)</code>. Along compute-optimal scaling laws, RMS-matched Muon reached roughly <b>2× compute efficiency</b> over tuned AdamW, validated by training the 3B-active / 16B-total Moonlight MoE on <b>5.7 trillion tokens</b>. On the chart here, 550 steps at 115 ms/step finishes in <b>63.3 s</b> against the 100.0 s baseline.</p>",
                "<p>Second, <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) showed that half-power Shampoo reduces to Adafactor inside Shampoo's eigenbasis. SOAP instead tracks Adam's second moment in that rotated basis, amortizing eigendecompositions with one preconditioner-frequency knob. On 360M and 660M models at large batches, SOAP cut iterations by <b>over 40%</b> and wall-clock time by <b>over 35%</b> versus AdamW, beating Shampoo by ~20% on both. NVIDIA (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) later removed large-batch SOAP spikes with <b>per-step QR orthogonalization</b>. Both SOAP and Muon then beat RMS-matched AdamW across multi-billion models on trillions of tokens.</p>",
                "<p>Third, pure first-order momentum remains competitive: <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) blends fast and slow gradient EMAs so older gradients stay useful over <b>tens of thousands of steps</b>. A <b>1.3B AdEMAMix LLM on 101B tokens</b> matched an <b>AdamW model on 197B tokens</b> (AdamW needed <b>+95% more tokens</b>) while forgetting less. Fourth, <b>G-Scion</b> (<a href=\"#ref-2610.17285\">Naganuma et al., 2026</a>) and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) showed where fixed per-layer rules fall short. Measuring directional curvature via Hessian-vector products matched the true descent order in <b>7 of 7</b> controlled tests. On GPT-2, it beat fixed Scion validation loss by moving the output layer from spectral warmup to sign updates.</p>",
                "<p>One discipline keeps optimizer comparisons honest: <b>never pair a published token speedup with an unmeasured step time.</b> Tune both baseline and candidate on the same data mix, sequence length, and batch size using update-RMS matching or separate learning-rate sweeps. Then compare total GPU-hours to matched held-out loss, counting every failed run.</p>",
            ],
            formula="Elapsed seconds = Steps to target loss × (ms per step ÷ 1,000)   &nbsp;·&nbsp;   Break-even steps = 100,000 ÷ ms/step",
            aside=(
                "Derivation: how update-RMS matching puts Muon, SOAP, and AdamW on one LR scale",
                [
                    "For an <code>m × n</code> matrix, a semi-orthogonal polar factor <code>O = U Vᵀ</code> has Frobenius norm <code>‖O‖<sub>F</sub> = √min(m, n)</code> and entry RMS <code>RMS(O) = ‖O‖<sub>F</sub> / √(mn) = 1 / √max(m, n)</code>. As width grows or aspect ratios shift (such as <code>4,096 × 4,096</code> attention vs. <code>4,096 × 14,336</code> MLP), raw Muon shrinks update RMS by <code>1 / √max(m, n)</code>, whereas AdamW keeps entrywise update RMS near <code>0.2–0.4</code> at any shape.",
                    "Scaling Muon's update by <b><code>0.2 · √max(m, n)</code></b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) cancels that shape dependence and holds update RMS near 0.2. <a href=\"#ref-2607.20548\">Khona et al. (2026)</a> applied the same RMS matching across AdamW, Muon, and SOAP so one tuned learning-rate schedule transfers across all three without giving any method a hidden step-size edge.",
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
                        "1.3B on <b>101B tokens</b> matches AdamW on <b>197B tokens</b> (AdamW needs +95% more) at +4 B/param RAM.",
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
            limits="Compares against a 1,000-step × 100 ms/step baseline (100.0 s). Timings are synthetic; measure real time to matched held-out loss with tuned LRs. <b>Check:</b> 900 steps × 120 ms = 108.0 s (baseline wins). Click 'Stop after 800 steps' for 96.0 s (candidate wins; break-even is 833.3 steps).",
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
                "<p>Classic <b>Cosine decay</b> carries a costly constraint: you have to fix the final token budget <code>D</code> before step 1. Under a 5% linear warmup and cosine decay, the learning rate drops to <b>22.7%</b> of peak at <b>70%</b> progress and <b>6.0%</b> at 85%. Stopping early leaves loss above a properly decayed run, whereas adding better data late in training hits a near-zero learning rate where re-warming risks destabilizing weight norms.</p>",
                "<p>Cosine decay cools the kiln on a fixed timer—if you want to fire more clay later, you have to reheat from scratch. <b>Warmup-Stable-Decay (WSD)</b> holds the kiln at steady working heat so you can branch off and temper different data mixes whenever new tokens arrive. Introduced by <b>MiniCPM</b> (<a href=\"#ref-2404.06395\">Hu et al., 2024</a>) and scaled in <i>Scaling Laws Beyond Fixed Training Durations</i> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>), WSD decouples training length from cooldown. After a brief warmup, training holds a flat <b>stable plateau</b> at 100% of peak LR for 80–90% of the run. A <b>10–20% cooldown</b> then decays LR to zero while upsampling curated math, code, and long-context data. Because every plateau checkpoint stays at full peak LR, a lab can keep extending the trunk or branch five annealing mixes at 10% the cost of five runs. Hägele et al. also showed that <b>stochastic weight averaging</b> on the plateau yields free validation gains.</p>",
                "<p><b>Schedule-Free optimization</b> (<a href=\"#ref-2405.15682\">Defazio et al., 2024</a>) removes explicit schedules altogether by combining scheduling with iterate averaging, requiring no stopping step <code>T</code> and zero extra hyperparameters beyond momentum. Schedule-Free AdamW won the <b>MLCommons 2024 AlgoPerf</b> Self-Tuning track. Most frontier pretraining stacks still prefer WSD because the cooldown phase doubles as a curriculum shift from broad web text to concentrated code and reasoning data.</p>",
                "<p>Even with a reusable schedule, grid-searching peak learning rate <code>η<sub>max</sub></code> at 70B scale is prohibitively expensive. <b>Maximal Update Parametrization (μP)</b> (<a href=\"#ref-2203.03466\">Yang et al., 2022</a>) scales initialization variances and per-layer learning rates with model width so feature updates stay <code>Θ(1)</code>, enabling zero-shot <b>μTransfer</b> across scales. Tuning a <b>13M</b> proxy beat published <b>350M BERT-large</b>, and tuning a <b>40M</b> proxy beat published <b>6.7B GPT-3</b> at just <b>7% of total pretraining cost</b>.</p>",
                "<p>Matrix optimizers preserve and tighten this width transfer. <a href=\"#ref-2505.02222\">Essential AI (2025)</a> combined Muon with μP and a telescoping correction for residual transfer drift up to 4B scale. <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>) and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) formulate updates as layer-wise norm-constrained LMOs whose analytical stepsizes match tuned values across widths out of the box.</p>",
            ],
            formula="WSD cooldown: η(τ) = η<sub>max</sub> · (1 − √τ)   vs. linear   η<sub>max</sub> · (1 − τ)   for τ ∈ [0, 1]",
            aside=(
                "Derivation: why 1 − √τ cooldown lingers at low LR—and the 70% branch-point check",
                [
                    "Over decay progress <code>τ ∈ [0, 1]</code>, linear decay <code>1 − τ</code> has a mean LR of <code>∫₀¹ (1 − τ) dτ = 0.500</code>. Square-root cooldown <code>1 − √τ</code> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>) falls to <b>50.0%</b> of peak LR just one-quarter into cooldown (<code>τ = 0.25</code>), with a lower mean LR of <code>∫₀¹ (1 − √τ) dτ = 1/3 ≈ 0.333</code>. Spending more steps in the low-LR tail lets weights settle into sharper annealing basins.",
                    "With a 5% linear warmup, Cosine follows <code>0.5 × (1 + cos(π · (p − 5) / 95))</code>. At <code>p = 70%</code>, <code>(70 − 5)/95 = 0.6842</code>, placing Cosine at <b>22.7%</b> of peak LR (<code>20.6%</code> without warmup). By <code>p = 85%</code>, Cosine has fallen to <b>6.0%</b> while a WSD run with a 10–15% cooldown still holds at <b>100.0%</b>, ready for an extension or annealing branch.",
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
            limits="Plots normalized LR η / η<sub>max</sub> over 0–100% progress with a 5% linear warmup. Compares remaining LR at your branch point for Cosine versus WSD. <b>Check:</b> at 70% progress, Cosine is down to 22.7% while WSD stays at 100.0%. Click '15% cooldown from 85%' and Cosine hits 6.0% while WSD enters cooldown at 100.0%.",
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
                "<p>The most costly pretraining failures surface around step 200,000, long after early sanity checks pass and millions of dollars of compute are sunk. <a href=\"#ref-2309.14322\">Wortsman et al. (2023)</a> studied two recurring frontier crashes: runaway <b>attention logit growth</b> and <b>output logit drift</b> away from log-probabilities. Both can be reproduced on small proxy runs by raising the learning rate, where activation and gradient norm scaling give early warning before the loss spikes.</p>",
                "<p>Matrix optimizers heighten attention-logit risk because orthogonal updates push every singular direction with equal magnitude. As query and key matrices <code>W<sub>Q</sub>, W<sub>K</sub></code> align, pre-softmax logits <code>S = Q Kᵀ / √d<sub>k</sub></code> can surge past 100–300, collapsing softmax entropy into a one-hot spike and exploding backward gradients. <b>Kimi K2</b> (<a href=\"#ref-2507.20534\">Kimi Team, 2025</a>) solved this with <b>MuonClip</b> and its <b>QK-Clip</b> guardrail. QK-Clip works like a pressure-relief valve on a boiler. It stays closed under normal load (<code>S<sub>max</sub> ≤ τ</code>) and bleeds pressure only from the specific attention head whose logits push past <code>τ = 100</code>. When triggered, it rescales both <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> by <code>√(τ / S<sub>max</sub>)</code>. Because <code>Q Kᵀ</code> is bilinear in those two matrices, peak logits clamp at <code>τ</code> while other heads stay untouched. With that valve in place, Kimi K2 trained its <b>1T-total / 32B-active MoE across 15.5 trillion tokens with zero loss spikes</b>.</p>",
                "<p>A second delayed failure mode appears in low-precision math. In <i>Scaling FP8 Training to Trillion-Token LLMs</i> (<a href=\"#ref-2409.12517\">Fishman et al., 2024</a>), FP8 runs scaled to <b>2 trillion tokens</b>—a <b>20× jump</b> past ~100B-token tests. FP8 tracked BF16 past 100B tokens before diverging near one trillion. The cause was <b>SwiGLU weight alignment</b>: over long horizons, gating and up-projection vectors <code>w<sub>gate</sub>, w<sub>up</sub></code> grow collinear. That turns <code>SiLU(x · w<sub>gate</sub>) ⊙ (x · w<sub>up</sub>)</code> into a quadratic outlier amplifier <code>∝ (x · w)²</code> hitting FP8 E4M3's ceiling (<b>448</b>). Adding <b>Smooth-SwiGLU</b> eliminated those late spikes while preserving layer behavior. Their 7B FP8 model (with FP8 Adam moments) matched BF16 across 256 Intel Gaudi2 chips at <b>~34% higher throughput</b>.</p>",
                "<p>At 4 bits, a third limit emerges where quantization noise meets shrinking late-run gradients. Building on <b>Microscaling (MX)</b> shared-scale blocks (<a href=\"#ref-2310.10537\">Rouhani et al., 2023</a>), <i>FP4 All the Way</i> (<a href=\"#ref-2505.19115\">Chmiel et al., 2025</a>) trained a 7B model on <b>200B tokens</b> to BF16 accuracy. Their <b>NVFP4</b> recipe pairs blocks of 16 E2M1 floats with a shared E4M3 scale, using round-to-nearest in the forward pass and stochastic rounding backward. They also proved a sharp noise floor: once gradient norms fall below <b><code>√3 ≈ 1.732×</code> the quantization noise</b>, 4-bit updates stall and late cooldown steps need higher-precision headroom.</p>",
                "<p>Long-horizon norm drift also determines whether weights keep making progress late in training. <b>MuonGS</b> (<a href=\"#ref-2610.37647\">Glentis, Li &amp; Hong, 2026</a>) tracks the <b>accumulated effective learning rate</b> <code>C<sub>T</sub> = Σ<sub>t&lt;T</sub> η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub></code>. In vanilla Muon, unconstrained weight norms grow as <code>O(t)</code>, capping <code>C<sub>T</sub> = O(log T)</code> and starving late-stage updates. Rather than hard-pinning norms, MuonGS applies Gram-Schmidt projection to remove the radial component of each Muon step, keeping weight norm at <code>‖W<sub>t</sub>‖<sub>F</sub> = O(√t)</code> and <code>C<sub>T</sub> = Ω(√T)</code>. Across 160M–1.2B dense models and a 1B MoE, that beat fixed-norm MuonH perplexity with <b>over 10% estimated speedup</b> in 1.2B overtraining.</p>",
            ],
            formula="γ = min(1, τ ÷ S<sub>max</sub>)   &nbsp;·&nbsp;   W<sub>Q</sub>, W<sub>K</sub> ← W<sub>Q</sub>, W<sub>K</sub> · √γ   &nbsp;·&nbsp;   C<sub>T</sub> = Σ η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub>",
            aside=(
                "Derivation: QK-Clip bilinearity, SwiGLU quadratic outliers, and MuonGS's √t norm bound",
                [
                    "<b>1. QK-Clip bilinearity (<a href=\"#ref-2507.20534\">Kimi K2, 2025</a>):</b> Head logits follow <code>S = (X W<sub>Q</sub>)(X W<sub>K</sub>)ᵀ / √d<sub>k</sub></code>. Scaling both <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> by <code>√γ</code> (where <code>γ = τ / S<sub>max</sub> &lt; 1</code>) multiplies every logit by <code>(√γ)² = γ</code>, pulling the peak down to <code>τ</code>. At a spike of <code>S<sub>max</sub> = 400</code> with <code>τ = 100</code>, <code>γ = 0.25</code> halves both matrices (<code>√0.25 = 0.500</code>) in one step. Headroom below FP8 E4M3's ceiling (<code>448</code>) jumps from <code>1.12×</code> back to <code>4.48×</code>.",
                    "<b>2. MuonGS Pythagorean norm control (<a href=\"#ref-2610.37647\">Glentis et al., 2026</a>):</b> Removing the radial component of update <code>U<sub>t</sub></code> yields <code>U<sub>t</sub><sup>⊥</sup> = U<sub>t</sub> − (⟨U<sub>t</sub>, W<sub>t</sub>⟩ / ‖W<sub>t</sub>‖<sub>F</sub>²) W<sub>t</sub></code>. Because <code>U<sub>t</sub><sup>⊥</sup></code> is orthogonal to <code>W<sub>t</sub></code>, Pythagoras gives <code>‖W<sub>t+1</sub>‖<sub>F</sub>² = ‖W<sub>t</sub>‖<sub>F</sub>² + η² ‖U<sub>t</sub><sup>⊥</sup>‖<sub>F</sub>²</code>, bounding <code>‖W<sub>t</sub>‖<sub>F</sub> = O(√t)</code> instead of <code>O(t)</code>. After 100,000 steps at <code>η = 0.01</code> from unit norm, unconstrained radial drift can hit <code>1,001</code>. Gram-Schmidt orthogonal updates stop at <code>√(1 + 10) = 3.32</code>, keeping <code>C<sub>T</sub> = Ω(√T)</code> alive deep into overtraining.",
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
                        "Final logits drift from log-probs at high LR → auxiliary z-loss (<code>~1e-4</code>) caught on small high-LR proxies.",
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
            limits="Computes Kimi K2 QK-Clip factor γ = min(1, τ / S<sub>max</sub>), weight scale √γ, and FP8 E4M3 ceiling (448) headroom. <b>Check:</b> at S<sub>max</sub> = 180 and τ = 100, γ = 0.5556 so W<sub>Q</sub> and W<sub>K</sub> scale by 0.7454 (−25.5%), clamping logits to 100.0. Click 'Severe logit spike (360)' for √γ = 0.5270 (−47.3%, pre-clip E4M3 headroom 1.24×).",
        ),
    ],
    takeaway="An optimizer choice balances four systems constraints: static VRAM, cluster communication, token efficiency, and late-run stability. Muon drops the second moment and reclaims 4 bytes per 2D weight. Batches of 1M–4M+ tokens cut five Newton-Schulz steps below 1% extra FLOPs, while DMuon-2 removes the FSDP communication tax. WSD plateaus and μP let labs iterate on data without restarting runs. QK-Clip, Smooth-SwiGLU, and radial norm control keep trillion-token runs alive long after 100B-token proxies looked safe.",
    debates=[
        dict(
            title="Muon & SOAP vs. Tuned AdamW at Extreme Overtraining",
            question="Does the ~2× compute-optimal edge of matrix optimizers survive 500×–1,000× overtraining?",
            sides=[
                (
                    "Matrix optimizers expand the frontier",
                    "Moonlight (2502.16982) reports ~2× compute efficiency at compute-optimal scale. Essential AI (2505.02222) and NVIDIA (2607.20548) show Muon and QR-SOAP beat RMS-matched AdamW across multi-billion models up to 100M-token batches. SOAP (2409.11321) cuts steps &gt;40% and wall-clock time &gt;35%, while DMuon-2 (2611.07084) reaches 1.05× the median throughput of FSDP2 AdamW on 256 H100s.",
                    ["2502.16982", "2505.02222", "2409.11321", "2607.20548", "2611.07084"],
                ),
                (
                    "Overtraining dynamics & multi-EMA adaptive rivals",
                    "Vanilla Muon hits logarithmic effective-LR decay C_T = O(log T) on long runs without norm control. MuonGS (2610.37647) fixes this and beats fixed-norm MuonH by &gt;10% in 1.2B overtraining. AdEMAMix (2409.03137) halves AdamW token budgets (101B vs. 197B at 1.3B scale) without matrix kernels, whereas SOAP adds Kronecker state.",
                    ["2610.37647", "2409.03137", "1711.05101"],
                ),
            ],
            verdict="At compute-optimal ratios and huge batches, DMuon-2 and QR-SOAP lead on both compute and wall-clock time. Past 500× overtraining on small dense models, norm-controlled Muon (MuonGS, MeqMuon) vs. multi-EMA AdamW stays an open race.",
        ),
        dict(
            title="Warmup-Stable-Decay (WSD) vs. Schedule-Free Optimization",
            question="Should pretraining keep an annealing cooldown or drop LR schedules for good?",
            sides=[
                (
                    "WSD plateaus + curated annealing cooldowns",
                    "MiniCPM (2404.06395) and Hägele et al. (2405.18392) show a flat plateau plus a 10–20% cooldown matches cosine decay. Any plateau checkpoint can extend further or branch multiple math and code annealing mixes from one shared trunk at ~10% cost.",
                    ["2404.06395", "2405.18392"],
                ),
                (
                    "Schedule-Free iterate averaging",
                    "Defazio et al. (2405.15682) drop horizon-bound schedules and cooldown passes by unifying scheduling with iterate averaging. The method adds zero extra hyperparameters and won the MLCommons 2024 AlgoPerf Self-Tuning track.",
                    ["2405.15682"],
                ),
            ],
            verdict="Schedule-Free works well on fixed data mixes where you want anytime checkpoints with no schedule tuning. Frontier pretraining teams still pick WSD because cooldown pairs with a late-stage data-quality jump.",
        ),
        dict(
            title="Uniform 2D Spectral Updates vs. Measured Per-Layer Geometry",
            question="Is 'Muon on 2D hidden weights, AdamW on embeddings/1D' enough, or should we measure geometry per layer?",
            sides=[
                (
                    "Uniform 2D spectral rule + simple fallback",
                    "Moonlight (2502.16982), Scion (2502.07529), Gluon (2505.13416), and Kimi K2 (2507.20534) show a fixed 2D-Muon / 1D-AdamW split is easy to configure. It transfers hyperparameters across widths via RMS matching or LMO norms, and scales to 1T MoEs.",
                    ["2502.16982", "2502.07529", "2505.13416", "2507.20534"],
                ),
                (
                    "Dynamic curvature-aware routing & equilibration",
                    "G-Scion (2610.17285) shows static heuristics pick the wrong sign-vs.-spectral rule when input rank shifts. Its directional quadratic score matched measured descent in 7/7 tests and beat fixed Scion on GPT-2 by switching the output layer to sign. MeqMuon (2609.35701) also fixes row/column imbalance via two-sided equilibration.",
                    ["2610.17285", "2609.35701"],
                ),
            ],
            verdict="A static 2D-spectral / 1D-AdamW split stays the default because it needs no Hessian-vector probes. G-Scion and MeqMuon point the way for heterogeneous MoE routers and multimodal models.",
        ),
        dict(
            title="FP8 & NVFP4 Quantized Training vs. Multi-Trillion BF16 Reliability",
            question="How far can pretraining cut bit-width before late outliers or noise erase the speedup?",
            sides=[
                (
                    "Fine-grained FP8 & block-16 NVFP4 deliver major speedups",
                    "FP8-LM (2310.18313) cut GPT-175B memory 39% and ran 75% faster than BF16 Megatron-LM. Fishman et al. (2409.12517) matched BF16 on 2T tokens at ~34% higher throughput with FP8 moments. MX formats (2310.10537) and FP4 All the Way (2505.19115) matched BF16 on 7B / 200B-token runs with block-16 NVFP4.",
                    ["2310.18313", "2409.12517", "2310.10537", "2505.19115"],
                ),
                (
                    "Delayed SwiGLU outliers and the √3 gradient noise barrier",
                    "Short 100B-token runs hide late crashes. Fishman et al. (2409.12517) saw FP8 diverge near 1T tokens from SwiGLU alignment until Smooth-SwiGLU fixed it. Chmiel et al. (2505.19115) proved quantized updates stall once gradient norms fall below √3 times quantization noise.",
                    ["2409.12517", "2505.19115", "2309.14322"],
                ),
            ],
            verdict="Block-scaled FP8 with Smooth-SwiGLU is proven past 2T tokens. NVFP4 works well early on, yet still needs high-precision cooldown guardrails near the √3 noise floor.",
        ),
    ],
    quiz=[
        (
            "Moving 70% of a 1B model's weights from BF16 AdamW (16 B/param) to Muon frees how much static VRAM?",
            ["2.8 GB (dropping total static state to 13.2 GB)", "4.0 GB (dropping total static state to 12.0 GB)", "7.0 GB (dropping total static state to 9.0 GB)"],
            0,
            "Only the 700 million Muon-managed 2D weights drop the 4-byte FP32 second moment v. That saves 0.70 × 4.0 GB = 2.8 GB, leaving 13.2 GB static state.",
        ),
        (
            "At hidden width m = 4,096 and a 4,000,000-token batch, what is the approximate 4m / B_tok FLOP ratio of five Newton-Schulz iterations?",
            ["~4.1% of forward+backward FLOPs", "~0.41% of forward+backward FLOPs", "~12.5% of forward+backward FLOPs"],
            1,
            "4 × 4,096 / 4,000,000 = 0.004096, or 0.41% extra FLOPs (0.39% at binary 2²² = 4,194,304 tokens). Newton-Schulz runs once per step, not once per token.",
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
            "At p = 70%, Cosine drops to 0.5 × (1 + cos(π × 65 / 95)) = 22.7% of peak LR. WSD holds 100.0% until its 10% cooldown starts at p = 90%.",
        ),
        (
            "Under Kimi K2's QK-Clip with threshold τ = 100, if a head's maximum attention logit spikes to S_max = 400, by what factor are W_Q and W_K each rescaled?",
            ["0.25× each (quartering both weight matrices)", "0.50× each (halving both weight matrices so QKᵀ scales by 0.25×)", "0.75× each (trimming 25% off each weight matrix)"],
            1,
            "Attention logits QKᵀ are bilinear in W_Q and W_K. Scaling each matrix by √(τ / S_max) = √(100 / 400) = 0.50 cuts the peak logit from 400 to 400 × 0.50² = 100.",
        ),
    ],
    timeline=[
        (
            "2017",
            "AdamW (1711.05101)",
            "Proved L2 regularization breaks under adaptive scaling, establishing decoupled weight decay as the decade-long Transformer default.",
        ),
        (
            "2022",
            "μP / Tensor Programs V (2203.03466)",
            "Showed zero-shot hyperparameter transfer from 13M to 350M BERT-large and 40M to 6.7B GPT-3 at 7% of pretraining cost.",
        ),
        (
            "2023",
            "Lion, Stability Proxies, MX Formats & FP8-LM (2302.06675, 2309.14322, 2310.10537, 2310.18313)",
            "Sign momentum cut state to 12 B/param while small high-LR proxies reproduced frontier logit crashes. MX blocks enabled sub-8-bit training, and FP8-LM cut GPT-175B memory 39% at 75% higher speed.",
        ),
        (
            "2024",
            "WSD, Schedule-Free, AdEMAMix, SOAP & 2T-Token FP8 (2404.06395, 2405.15682, 2405.18392, 2409.03137, 2409.11321, 2409.12517)",
            "WSD split horizon from cooldown, and Schedule-Free won AlgoPerf. AdEMAMix saved ~2× tokens with dual EMAs. SOAP cut large-batch wall-clock &gt;35%, and Smooth-SwiGLU took FP8 to 2T tokens.",
        ),
        (
            "2025",
            "Scion, Moonlight Muon, Gluon, NVFP4 & Kimi K2 (2502.07529, 2502.16982, 2505.02222, 2505.13416, 2505.19115, 2507.20534)",
            "RMS-matched Muon hit ~2× compute efficiency on Moonlight (5.7T tok). MuonClip trained 1T Kimi K2 across 15.5T tokens with zero spikes. NVFP4 matched BF16 to 200B tokens and proved the √3 noise floor.",
        ),
        (
            "2026",
            "DMuon, 100M-Token Batches, MeqMuon, G-Scion, MuonGS & DMuon-2 (2606.27153, 2607.20548, 2609.35701, 2610.17285, 2610.37647, 2611.07084)",
            "Matrix-owner sharding hit 1.05× FSDP2 AdamW throughput on 256 H100s. QR-SOAP and Muon scaled to 100M-token batches. G-Scion, MeqMuon, and MuonGS refined per-layer geometry and overtraining norm control.",
        ),
    ],
    open_questions=[
        (
            "Can optimizer state drop below 8 B/param without losing stability?",
            "Pairing Muon's single momentum buffer with 8-bit or block-4-bit quantization would bring static state near ~6–8 B/param, halving cluster VRAM if stochastic rounding clears the √3 noise floor (2505.19115).",
        ),
        (
            "How far past 10T tokens does NVFP4 survive?",
            "FP4 All the Way (2505.19115) matched BF16 on 7B / 200B-token runs, yet FP8's SwiGLU alignment crash (2409.12517) stayed hidden until ~1T tokens, leaving multi-trillion NVFP4 stability untested.",
        ),
        (
            "Do curvature-measured routers pay for themselves at 100B+ scale?",
            "G-Scion (2610.17285) beat fixed layer rules on 31M GPT-2 and ViT-B/16 using dynamic sign-vs.-spectral routing. Amortizing Hessian-vector probes across distributed MoE clusters is still untested.",
        ),
        (
            "Which norm control wins at 1,000× overtraining?",
            "MuonGS (2610.37647) beat fixed-norm MuonH by &gt;10% on 1.2B overtraining by keeping C_T = Ω(√T). Head-to-head ladders against AdEMAMix (2409.03137) and MeqMuon (2609.35701) at 10T+ tokens are still needed.",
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
    check="Recounted BF16/FP32 static buffers, 4m / B_tok and quintic Newton-Schulz FLOP ratios, wall-clock break-even steps, Cosine (5% warmup) vs. WSD 1 − √τ cooldowns, Kimi K2 QK-Clip √(τ / S_max) against FP8 E4M3's 448 ceiling, and MuonGS O(√t) norm bounds in Python. Verified all 24 arXiv citations against papers.json.",
    revisions=[
        (
            "2026-12-23",
            "Qualified SOAP's memory footprint as shape-dependent (Adam's 16 B/p plus Kronecker preconditioners and eigenbases L, Q_L, R, Q_R) rather than a fixed 16–18 B/param figure.",
        ),
        (
            "2026-12-23",
            "Expanded to 5 Parts (adding Stability & Spectral Control for QK-Clip, trillion-token FP8 SwiGLU alignment, NVFP4 √3 noise floor, and MuonGS norm control), 4 debates, 5 practice estimates, and 24 verified arXiv citations. Fixed the 70% Cosine warmup-adjusted LR check from 20.6% to 22.7%, fixed debate card rendering format, and tightened prose for readability.",
        ),
        (
            "2026-12-22",
            "Upgraded to a full interactive field guide with an opening micro-lab, 5-optimizer memory blueprint, 4 SVG labs (adding Newton-Schulz amortization & WSD vs. Cosine schedules), derivations, timeline, open questions, and 18 arXiv citations.",
        ),
        (
            "2026-12-22",
            "Initial launch: separated static buffer savings from time-to-validation-loss and started optimizer tests with matched token budgets.",
        ),
    ],
)
