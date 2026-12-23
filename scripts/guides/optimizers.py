"""Guide 2: Optimizers — Geometry, Conditioning, Spectral Updates & Scale."""

guide = dict(
    slug="optimizers",
    title="Optimizers",
    h1_html="Optimizers: <span>Geometry &amp; Scale</span>",
    quick="optimizer",
    topic="Geometry & memory",
    hook="Why does gradient descent zig-zag down a narrow loss valley, why does AdamW stumble when the valley is rotated, and how does orthogonalizing a weight matrix fix curvature across millions of parameters at once?",
    summary="Understand the geometry and systems math of modern LLM optimizers: ill-conditioned valleys, BF16 rounding floors, polar orthogonalization via quintic Newton-Schulz, update-RMS scaling, river-valley WSD schedules, and spectral stability.",
    lead="An optimizer is not just a memory budget—it is a geometric decision about how to turn a noisy gradient into a weight step. Look at the loss landscape as a curved valley and every modern design choice clicks into place: why AdamW needs 16 bytes per parameter, why Muon snaps singular values onto 1 via five polynomial steps, why WSD hides progress on a flat plateau until cooldown drops loss off a cliff, and why a single spiking attention logit can kill softmax gradients at one trillion tokens.",
    index_facts=[
        ("UVᵀ", "Muon snaps all singular values onto 1"),
        ("0.41%", "5-step Newton-Schulz FLOPs at 4M batch"),
        ("100M tok", "batch size where QR-SOAP & Muon hold"),
    ],
    index_cta="Explore optimizer geometry & memory",
    starter_anchor="batch",
    starter_label="Optimizers: Newton-Schulz singular-value collapse",
    opening=dict(
        label="Descending a rotated 30:1 loss valley (κ = 30, θ = 35°) · intuition vs. memory",
        choices=[
            "SGD (Unscaled gradient)",
            "AdamW (Diagonal scaling)",
            "Muon (Polar factor UVᵀ)",
        ],
        m1="Geometry",
        m2="Static VRAM",
        explain="Curvature mismatch (condition number κ = λ_max / λ_min) sets convergence speed. Diagonal preconditioners fix axis-aligned stretch; matrix preconditioners handle coupled directions across rows and columns.",
        stats=[
            ("2⁻⁸ = 0.0039", "BF16 rounding floor near |w|=1 — swallows naive η·g ≈ 10⁻⁴ steps without FP32 master weights", "amber"),
            ("4m / B_tok", "Newton-Schulz FLOP ratio: 100% at 16K tokens, dropping to 0.41% at a 4M-token batch", "mint"),
            ("√(τ / S_max)", "Kimi K2 QK-Clip bilinear rescale: 15.5T tokens on 1T MoE with zero loss spikes", ""),
        ],
    ),
    hero=dict(
        toc="Loss-valley geometry",
        aria="Interactive 2D rotated quadratic loss valley comparing live simulated optimization trajectories for SGD, AdamW, Muon, and SOAP alongside static VRAM cost",
        title="What an optimizer actually does to a loss valley",
        intro="A neural network's loss surface is never a round bowl—it is a narrow canyon whose steep walls can curve 50× sharper than its floor. The ratio of sharpest curvature to flattest curvature is the condition number κ = λ_max / λ_min (where λ are eigenvalues measuring how fast slope changes along each axis). Rotate the canyon from axis-aligned (0°) to coupled (45°) and drag κ to watch where diagonal AdamW shines, where rotation trips it up, and how spectral and eigenbasis methods cut straight to the minimum.",
        legend=[
            ("#7baaf0", "Active optimizer trajectory"),
            ("#53c99b", "Valley minimum (target)"),
            ("#f39c4b", "SGD reference bounce"),
            ("#b695f8", "Loss contours L(w)"),
        ],
        groups=[
            (
                "opt",
                "Optimizer geometry",
                [
                    ("adamw", "AdamW (Diagonal)"),
                    ("muon", "Muon (Polar UVᵀ)"),
                    ("soap", "SOAP (Eigenbasis)"),
                    ("sgd", "SGD (Unscaled)"),
                ],
            ),
            (
                "rot",
                "Valley rotation θ",
                [
                    ("0", "0° Axis-aligned"),
                    ("35", "35° Coupled"),
                    ("45", "45° Max coupling"),
                ],
            ),
        ],
        slider=("Condition number κ (λ_max / λ_min)", 5, 60, 5, 30, "×"),
        assumptions="Live 35-step numerical simulation on the 2D quadratic L(w) = ½ wᵀ R_θ diag(κ, 1) R_θᵀ w starting at w₀ = (1.0, 0.85) in valley coordinates. AdamW runs diagonal coordinate preconditioning; SOAP runs Adam inside the rotated eigenbasis R_θ; Muon applies spectral sign normalization along eigen-directions. Static VRAM figures compare BF16 mixed-precision 1B–70B training state (*SOAP adds shape-dependent Kronecker preconditioners & eigenbases L, Q_L, R, Q_R on top of Adam's 16 B/p).",
    ),
    parts=[
        dict(
            key="buffers",
            toc="Precision & state",
            kicker="Why optimizer state eats 75% of VRAM",
            title="Why can't you just subtract ηg from BF16 weights?",
            jump_label="Inspect the BF16 rounding trap & buffer stack",
            tool_title="BF16 Rounding Floor & Static Memory Ledger",
            aria="Two-panel visual showing the BF16 7-bit mantissa rounding dead zone around w=1.0 above a 1B-parameter static VRAM buffer breakdown",
            fig_size="dual",
            primary_aid="1711.05101",
            prose=[
                "<p>A billion 16-bit weights occupy just <b>2.0 GB on disk</b>, yet the moment you start training with mixed-precision <b>AdamW</b> (<a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter, 2017</a>), static VRAM jumps eightfold to <b>16.0 GB</b>. The reason is not engineering sloppiness—it is the geometry of floating-point numbers and per-coordinate curvature estimation.</p>",
                "<p>First, look at a <b>BF16 number line</b> near <code>|w| = 1.0</code>. BF16 keeps 8 exponent bits (same range as FP32) by cutting the mantissa down to <b>7 bits</b>. Adjacent representable numbers near 1.0 sit <code>ulp(1.0) = 2⁻⁷ ≈ 7.81 × 10⁻³</code> apart, so any update smaller than half a step (<code>2⁻⁸ ≈ 3.91 × 10⁻³</code>) rounds right back to <code>1.0</code>. At a typical learning rate <code>η = 3 × 10⁻⁴</code> and unit-scale Adam step (~0.2), the actual weight nudge is <code>6 × 10⁻⁵</code>—<b>65× smaller than BF16's rounding dead zone</b>. Subtract it directly from BF16 weights and the model stops learning. Trainers therefore keep a <b>4-byte FP32 master copy</b> (mantissa spacing <code>2⁻²³ ≈ 1.2 × 10⁻⁷</code>) alongside 2 B BF16 weights and 2 B BF16 gradients.</p>",
                "<p>Second, why does AdamW need two more FP32 buffers (<code>m</code> and <code>v</code>, 8 B/param)? Think of <code>m</code> as velocity that smooths noisy mini-batch directions, and <code>1 / √v</code> as a <b>diagonal preconditioner</b>: it estimates the curvature scale of each coordinate independently so steep dimensions take smaller steps and flat dimensions take larger ones. That turns a narrow axis-aligned canyon into a round bowl—at the cost of storing <b>12 bytes of optimizer state</b> per parameter (75% of the 16-byte static slab). On a 70B model, static AdamW state alone fills <b>1,120 GB</b> before a single activation allocates.</p>",
                "<p>Modern optimizers reshape that memory ledger by rethinking what curvature statistics you actually need. <b>Lion</b> (<a href=\"#ref-2302.06675\">Chen et al., 2023</a>) replaces variance scaling with the elementwise <code>sign</code> of blended momentum, dropping <code>v</code> to hit <b>12 B/param</b>. <b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) replaces per-entry variance scaling on 2D matrices with spectral orthogonalization, deleting <code>v</code> on hidden linear layers (saving 4 B per Muon weight; <b>12.4–13.2 B/param</b> across a 70%–90% hybrid split) while keeping embeddings and 1D norms on AdamW. <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>) pushes further with norm-constrained updates that avoid duplicate master state.</p>",
                "<p>Other designs trade extra memory for richer curvature—or compress moments into 8-bit floats. <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) rotates gradients into Shampoo's eigenbasis before running Adam, maintaining Adam's 16 B/param state plus shape-dependent left and right Kronecker preconditioners and eigenbases (<code>L, Q<sub>L</sub>, R, Q<sub>R</sub></code>)—so overhead varies with layer shape and blocking rather than sitting at one fixed byte count. <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) adds a slow-decaying second EMA (<b>20 B/param</b>) to remember gradient direction across tens of thousands of steps. Moving the other way, <b>FP8-LM</b> (<a href=\"#ref-2310.18313\">Peng et al., 2023</a>) cut GPT-175B H100 memory by <b>39%</b> at <b>75% higher speed</b>, and <a href=\"#ref-2409.12517\">Fishman et al. (2024)</a> quantized both Adam moments to FP8 (<b>~10 B/param</b>) across 2-trillion-token runs.</p>",
            ],
            formula="BF16 dead zone near |w|=1: |Δw| &lt; 2⁻⁸ ≈ 3.91×10⁻³   &nbsp;·&nbsp;   Static GB (1B) = 4(W) + 4(G) + 4(m) + 4(1 − Muon share)",
            aside=(
                "Analytical check: why L2 regularization breaks inside Adam, while decoupled weight decay works",
                [
                    "<b>Why BF16 + FP32 master still equals 16 B/param:</b> Pure FP32 AdamW stores <code>4 (W) + 4 (G) + 4 (m) + 4 (v) = 16 B/p</code>. Mixed precision shrinks forward weights and gradients to 2 B each, then adds a 4 B FP32 master copy: <code>2 + 2 + 4 + 4 + 4 = 16 B/p</code>. BF16 doubles Tensor Core throughput and halves activation RAM; static optimizer RAM only falls when you drop <code>v</code> (Muon/Lion) or quantize moments (FP8).",
                    "<b>Why L2 ≠ weight decay in adaptive optimizers (<a href=\"#ref-1711.05101\">Loshchilov &amp; Hutter, 2017</a>):</b> Adding <code>(λ/2)‖w‖²</code> to the loss injects <code>λw</code> into the gradient <em>before</em> Adam divides by <code>√v + ε</code>. Coordinates with large historical gradients then get divided by a huge <code>√v</code>—weakening regularization precisely on the largest weights and entangling optimal <code>λ</code> with learning rate <code>η</code>. Decoupled <b>AdamW</b> shrinks weights outside the preconditioner: <code>w ← (1 − ηλ)w − η m̂ / (√v̂ + ε)</code>, so every weight decays at the same geometric rate regardless of its gradient variance.",
                ],
            ),
            sidebar=(
                "Static training memory & curvature model (BF16 mixed precision)",
                [
                    (
                        "AdamW (1711.05101)",
                        "<b>16.0 B/p</b> — diagonal preconditioner (4 B W+G + 4 B master + 4 B m + 4 B v).",
                    ),
                    (
                        "Muon Hybrid (2502.16982)",
                        "<b>~12.4 B/p</b> — spectral polar update drops FP32 v on 90% 2D matrices; saves 252 GB on 70B.",
                    ),
                    (
                        "Lion (2302.06675)",
                        "<b>12.0 B/p</b> — elementwise sign momentum (ℓ∞ geometry); no second moment v.",
                    ),
                    (
                        "SOAP (2409.11321)",
                        "<b>16+ B/p (shape-dependent)</b> — Adam's 16 B/p plus Kronecker preconditioners &amp; eigenbases (<code>L, Q_L, R, Q_R</code>).",
                    ),
                    (
                        "AdEMAMix (2409.03137)",
                        "<b>20.0 B/p</b> — adds slow gradient EMA (+4 B/p) for ~2× token efficiency on 1.3B runs.",
                    ),
                    (
                        "FP8 Moments (2310.18313, 2409.12517)",
                        "<b>~10.0 B/p</b> — 8-bit m and v; FP8-LM cut GPT-175B real memory 39% on H100.",
                    ),
                ],
            ),
            legend=[
                ("#38bdf8", "Weights / BF16 grid ticks"),
                ("#b4a0ff", "Gradients (4 GB)"),
                ("#42dfa9", "1st moment m (4 GB)"),
                ("#f5a65b", "2nd moment v (AdamW share)"),
                ("#f26d7d", "BF16 dead zone / 12 GB wall"),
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
            limits="Top: exact IEEE/BF16 spacing ulp(1.0) = 2⁻⁷ = 7.81×10⁻³ (rounding threshold 3.91×10⁻³) vs. a typical 6×10⁻⁵ update. Bottom: decimal GB for 1B weights in FP32 state, excluding activations. <b>Check:</b> at 0% Muon, static RAM is 16.0 GB (+4.0 GB past 12 GB). Click 'Move 70% to Muon' to drop 2.8 GB to 13.2 GB.",
        ),
        dict(
            key="batch",
            toc="Polar factor & NS5",
            kicker="Linear operators, SVD & quintic Newton-Schulz",
            title="What does orthogonalizing a gradient matrix actually do to its singular values?",
            jump_label="Watch Newton-Schulz snap singular values onto 1",
            tool_title="Quintic Newton-Schulz Collapse & Batch Amortization",
            aria="Two-panel chart showing the iterated quintic Newton-Schulz polynomial mapping a heavy-tailed singular value spectrum onto 1.0 above the 4m/B_tok batch amortization curve",
            fig_size="dual",
            primary_aid="2505.02222",
            prose=[
                "<p>AdamW treats a <code>4,096 × 4,096</code> attention matrix as 16.78 million unrelated scalars, rescaling each entry individually by <code>1 / √v<sub>ij</sub></code>. Geometrically, however, a weight matrix <code>W ∈ ℝ<sup>m×n</sup></code> is a <b>linear operator</b>: its singular value decomposition <code>M = U Σ Vᵀ</code> decomposes momentum into orthogonal input directions <code>v<sub>i</sub></code>, orthogonal output directions <code>u<sub>i</sub></code>, and amplitudes <code>σ<sub>i</sub></code>. In Transformer training, gradient spectra are sharply heavy-tailed—a few dominant directions carry 10×–100× more energy than the rest, drowning out rare, subtle feature directions.</p>",
                "<p><b>Muon</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>; <a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) fixes that imbalance in one geometric move: replace momentum <code>M = U Σ Vᵀ</code> with its nearest semi-orthogonal matrix—the <b>polar factor</b> <code>UVᵀ = argmin<sub>OᵀO=I</sub> ‖O − M‖<sub>F</sub></code>. Every nonzero singular value <code>σ<sub>i</sub></code> snaps to <b>1</b>. Dominant modes stop monopolizing the step, and weak but informative directions get an equal voice without storing any second-moment matrix.</p>",
                "<p>Computing an exact FP32 SVD on every layer at every step would grind training to a halt. Here is the algebraic trick that makes Muon fast: for any matrix <code>X = U Σ Vᵀ</code>, the matrix product <code>(X Xᵀ) X</code> equals <code>U Σ³ Vᵀ</code>, and <code>(X Xᵀ)² X</code> equals <code>U Σ⁵ Vᵀ</code>. That means an odd matrix polynomial <code>p(X) = aX + b(XXᵀ)X + c(XXᵀ)²X</code> acts <b>independently on each singular value</b> <code>σ ↦ p(σ)</code> without ever forming <code>U</code> or <code>V</code>! Normalize <code>X₀ = M / ‖M‖<sub>F</sub></code> so all <code>σ<sub>i</sub> ∈ (0, 1]</code>, then apply five iterations with tuned quintic constants <code>(a, b, c) = (3.4445, −4.7750, 2.0315)</code>. Look at the top graph: even a tiny singular value at <code>σ = 0.05</code> gets catapulted straight onto the flat plateau near <code>1.0</code> in just five BF16 Tensor Core matmuls.</p>",
                "<p>Why doesn't running five matrix multiplies per layer slow training down? Because of <b>batch amortization</b>. Forward and backward passes scale with the global token batch <code>B<sub>tok</sub></code> (<code>6 B<sub>tok</sub> m n</code> FLOPs), whereas Newton-Schulz runs <b>once per optimizer step</b> (<code>≈ 20 m² n + 10 m³</code> FLOPs). Dividing optimizer FLOPs by layer FLOPs cancels the larger dimension <code>n</code>, leaving a ratio near <b><code>4m / B<sub>tok</sub></code></b>. At hidden width <code>m = 4,096</code>, Newton-Schulz matches the whole forward+backward pass at a tiny 16K-token batch (<b>100%</b>), falls to <b>1.56%</b> at 1M tokens, and disappears to <b>0.41%</b> at a 4M-token batch (<code>0.39%</code> at <code>2²²</code>). Even better, <a href=\"#ref-2505.02222\">Essential AI (2025)</a> and NVIDIA (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) showed Muon and QR-SOAP stay data-efficient up to <b>100M-token batches</b> where AdamW breaks down.</p>",
                "<p>On multi-node clusters, the real bottleneck shifts from FLOPs to communication. Standard FSDP slices matrices flat across ranks, whereas Newton-Schulz couples every row and column. <a href=\"#ref-2606.27153\">Chen et al. (2026, DMuon)</a> eliminated naive gather-and-duplicate overhead for <b>6.85×–163.00× faster optimizer steps</b> (1.48×–3.01× end-to-end). <b>DMuon-2</b> (<a href=\"#ref-2611.07084\">Liu et al., 2026</a>) assigns each 2D matrix a single compute-balanced owner rank, reaching <b>1.05× the median throughput of PyTorch FSDP2 AdamW</b> across 256 H100s—while <b>MeqMuon</b> (<a href=\"#ref-2609.35701\">Shi et al., 2026</a>) adds row/column equilibration before orthogonalization.</p>",
            ],
            formula="p(σ) = 3.4445σ − 4.7750σ³ + 2.0315σ⁵   (5× iterated → σ ≈ 1)   &nbsp;·&nbsp;   NS5 / Fwd+Bwd ≈ 4m ÷ B<sub>tok</sub>",
            aside=(
                "Derivation: why odd polynomials act on singular values—and the exact FLOP count",
                [
                    "<b>Singular-value invariance:</b> Write <code>X = U Σ Vᵀ</code> with <code>UᵀU = I</code> and <code>VᵀV = I</code>. Then <code>X Xᵀ = U Σ² Uᵀ</code>, so <code>(X Xᵀ)ᵏ X = U Σ²ᵏ⁺¹ Vᵀ</code>. Any odd polynomial <code>p(X)</code> preserves the exact singular vectors <code>U, V</code> while transforming every singular value by the scalar map <code>σ ↦ p(σ)</code>. Choosing <code>p'(0) = 3.4445</code> gives steep initial slope at tiny <code>σ</code> so even <code>σ = 0.05</code> climbs to <code>0.17 → 0.56 → 1.07 → 0.87 → 0.99</code> across iterations 1 to 5—trading exact convergence to 1.0 for ultra-fast BF16 rise.",
                    "<b>Exact FLOP ratio:</b> Each quintic step computes three GEMMs on an <code>m × n</code> matrix (<code>m ≤ n</code>): <code>A = X Xᵀ</code> (<code>2 m² n</code>), <code>A²</code> (<code>2 m³</code>), and <code>(bA + cA²) X</code> (<code>2 m² n</code>), totaling <code>20 m² n + 10 m³</code> over 5 steps. Dividing by forward+backward <code>6 B<sub>tok</sub> m n</code> gives <code>(3.33 + 1.67 m/n) · (m / B<sub>tok</sub>)</code>: <code>3.81 m / B<sub>tok</sub></code> on Llama-3-8B SwiGLU (<b>0.390%</b> at 4M tokens) and <code>5.00 m / B<sub>tok</sub></code> on square attention (<b>0.512%</b>), tracking <code>4m / B<sub>tok</sub></code> cleanly.",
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
                        "<b>0.016%</b> — QR-SOAP &amp; Muon remain stable where AdamW's critical batch ceiling breaks.",
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "5-step quintic map p₅(σ) → ~1.0"),
                ("#b4a0ff", "Step 1 & 2 intermediate curves"),
                ("#38bdf8", "NS5 FLOP overhead % (4m / B_tok)"),
                ("#f5a65b", "1% overhead threshold"),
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
            limits="Top: exact iterated quintic Newton-Schulz polynomial p(σ) = 3.4445σ − 4.7750σ³ + 2.0315σ⁵ on [0, 1]. Bottom: 16,777,216 tokens (2²⁴) with 20 ms/update fixed overhead and 4m / B<sub>tok</sub> FLOP ratio. <b>Check:</b> at exponent 14 (16,384 tok), 1,024 updates take 20.48 s and NS5 hits 100.0%. Click '8× larger batch' (exponent 17) to cut updates to 128 (2.56 s) and NS5 to 12.50%.",
        ),
        dict(
            key="race",
            toc="RMS scaling & race",
            kicker="Dimensional analysis & wall-clock break-even",
            title="Why does matching update RMS unlock 2× efficiency—and when does a slower step win?",
            jump_label="Plot RMS matching & the wall-clock crossover",
            tool_title="Wall-Clock Crossover & Rectangular RMS Scaling",
            aria="Two-panel chart plotting steps-to-target-loss versus step latency with iso-time contours above a comparison of raw Muon versus RMS-matched update magnitude across layer aspect ratios",
            fig_size="dual",
            primary_aid="2502.16982",
            prose=[
                "<p>Before comparing wall-clock speed, ask a subtler geometric question: <b>how big is a polar matrix step when layer shapes change?</b> A semi-orthogonal matrix <code>O = U Vᵀ ∈ ℝ<sup>m×n</sup></code> has <code>min(m, n)</code> singular values equal to 1, so its Frobenius norm is <code>‖O‖<sub>F</sub> = √min(m, n)</code>. Spread that norm across <code>m · n</code> entries and the root-mean-square magnitude of each entry is <code>RMS(O) = √min(m, n) / √(m n) = 1 / √max(m, n)</code>. On a square <code>4,096 × 4,096</code> attention weight, raw Muon gives entry RMS <code>0.0156</code>; on a rectangular <code>4,096 × 14,336</code> SwiGLU weight, it shrinks to <code>0.0084</code>—nearly 2× smaller, and 25×–40× smaller than AdamW's steady ~<code>0.2–0.4</code>!</p>",
                "<p><b>Moonlight</b> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) fixed that shape mismatch with one clean scaling factor: multiply each Muon update by <b><code>0.2 · √max(m, n)</code></b> so every matrix—square or rectangular, small or huge—lands at the same <b>0.20 update RMS</b> as AdamW. With decoupled weight decay and RMS matching in place, Muon reached roughly <b>2× compute efficiency</b> along compute-optimal scaling curves and trained the 3B-active / 16B-total Moonlight MoE across <b>5.7 trillion tokens</b>.</p>",
                "<p>Once learning rates are matched on one honest scale, the systems question reduces to a simple hyperbola: <b>total seconds = steps × (ms/step)</b>. Taking 120 ms per step instead of 100 ms (+20% slower kernel) still finishes first whenever convergence drops below <code>100,000 / 120 = 833.3 steps</code>—a 16.7% token reduction. Everything inside that green region below the 100 s iso-time curve is a genuine wall-clock win.</p>",
                "<p>Three additional empirical results fill in this crossover plane. <b>SOAP</b> (<a href=\"#ref-2409.11321\">Vyas et al., 2024</a>) showed that Shampoo's matrix preconditioner acts like Adafactor inside its own eigenbasis, and upgraded it by tracking full Adam moments in that rotated basis—cutting large-batch iterations by <b>over 40%</b> and wall-clock time by <b>over 35%</b> on 360M–660M models (~20% faster than Shampoo). NVIDIA (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>) stabilized SOAP at massive batches with per-step QR orthogonalization, confirming both QR-SOAP and Muon beat RMS-matched AdamW across multi-billion models. Meanwhile, <b>AdEMAMix</b> (<a href=\"#ref-2409.03137\">Pagliardini et al., 2024</a>) kept pure elementwise kernels and matched a 197B-token AdamW 1.3B model in <b>101B tokens</b> by adding a slow gradient EMA, while <b>G-Scion</b> (<a href=\"#ref-2610.17285\">Naganuma et al., 2026</a>) and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) showed that measuring directional Hessian curvature beats fixed per-layer heuristics in 7/7 tests.</p>",
                "<p>One experimental rule keeps optimizer races honest: <b>never combine a paper's token speedup with an unmeasured step time.</b> Match update RMS (or sweep learning rates independently) on the exact same data, sequence length, and batch size, then judge by GPU-hours to matched held-out loss.</p>",
            ],
            formula="RMS(UVᵀ) = 1 / √max(m, n)  →  × 0.2√max(m, n) = 0.20   &nbsp;·&nbsp;   Break-even steps = 100,000 ÷ ms/step",
            aside=(
                "Derivation: why ‖UVᵀ‖_F / √(mn) collapses to 1 / √max(m, n)",
                [
                    "Let <code>O = U Vᵀ ∈ ℝ<sup>m×n</sup></code> have rank <code>r = min(m, n)</code> with all nonzero singular values equal to <code>1</code>. Its squared Frobenius norm equals the sum of squared singular values: <code>‖O‖<sub>F</sub>² = Σ σ<sub>i</sub>² = min(m, n)</code>. Dividing by the number of entries <code>m · n = min(m, n) · max(m, n)</code> cancels <code>min(m, n)</code> immediately: <code>RMS(O) = √(min(m, n) / (m · n)) = 1 / √max(m, n)</code>.",
                    "Multiplying by <code>0.2 · √max(m, n)</code> (<a href=\"#ref-2502.16982\">Liu et al., 2025</a>) restores exact shape invariance: attention projections (<code>4,096 × 4,096</code>), SwiGLU MLPs (<code>4,096 × 14,336</code>), and wider layers all move by ~<code>0.2 η</code> per entry, matching AdamW's empirical update RMS so one LR schedule transfers cleanly across optimizers (<a href=\"#ref-2607.20548\">Khona et al., 2026</a>).",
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
                ("#42dfa9", "Candidate wins (< 100 s) / RMS-matched"),
                ("#f26d7d", "Baseline wins (> 100 s) / unscaled Muon"),
                ("#38bdf8", "100 s break-even hyperbola"),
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
            limits="Top: compares against a 1,000-step × 100 ms/step baseline (100.0 s); timings are synthetic. Bottom: exact 1/√max(m, n) vs. 0.20 RMS-matched update magnitude across layer shapes. <b>Check:</b> 900 steps × 120 ms = 108.0 s (baseline wins). Click 'Stop after 800 steps' for 96.0 s (candidate wins; break-even is 833.3 steps).",
        ),
        dict(
            key="schedules",
            toc="River valley & WSD",
            kicker="Loss-landscape dynamics & μP width transfer",
            title="Why does a flat learning rate hide progress—until cooldown drops loss off a cliff?",
            jump_label="See the river-valley trajectory & WSD curve",
            tool_title="River-Valley Descent & Cosine vs. WSD Schedule",
            aria="Two-panel chart showing a river-valley loss landscape trajectory bouncing across canyon walls during the WSD plateau and descending into the basin during cooldown above the Cosine vs WSD learning-rate curves",
            fig_size="dual",
            primary_aid="2405.18392",
            prose=[
                "<p>Watch a modern <b>Warmup-Stable-Decay (WSD)</b> loss curve for the first time and it looks broken: validation loss barely inches downward across a long flat plateau, then suddenly plunges off a cliff the moment the learning rate decays. Why didn't the model appear to be learning on the plateau—and why did it catch up to Cosine in the final 10% of steps?</p>",
                "<p>The cleanest geometric explanation is the <b>river-valley loss landscape</b>. Pretraining loss surfaces combine two very different curvatures: <b>steep canyon walls</b> (sharp high-curvature directions) and a <b>gently sloping riverbed</b> (flat low-curvature directions where genuine capability accumulates). During the high-LR WSD plateau, the optimizer bounces energetically from canyon wall to canyon wall—keeping raw loss elevated—while making fast, steady downstream progress along the riverbed. The instant cooldown lowers the learning rate, the wall-to-wall bounce collapses and the weights drop straight onto the riverbed, cashing in all the downstream distance traveled during the plateau.</p>",
                "<p>That geometry explains why labs abandoned horizon-locked <b>Cosine decay</b>. Under Cosine with a 5% linear warmup, learning rate is already down to <b>22.7%</b> of peak at <b>70%</b> progress and <b>6.0%</b> at 85%. You must guess the final token count before step 1: stop early and you haven't dropped into the riverbed yet; extend later and your LR is already dead. Introduced by <b>MiniCPM</b> (<a href=\"#ref-2404.06395\">Hu et al., 2024</a>) and analyzed in <i>Scaling Laws Beyond Fixed Training Durations</i> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>), WSD keeps every plateau checkpoint at <b>100% peak LR</b>—letting a team extend one shared trunk indefinitely or branch five math/code annealing mixes at 10% the cost of five runs. Hägele et al. also showed that <b>stochastic weight averaging</b> on the plateau averages out the wall-to-wall bounce for free validation gains.</p>",
                "<p><b>Schedule-Free optimization</b> (<a href=\"#ref-2405.15682\">Defazio et al., 2024</a>) takes that averaging intuition all the way: it maintains an averaged iterate directly so no explicit stopping horizon <code>T</code> is needed, winning the <b>MLCommons 2024 AlgoPerf</b> Self-Tuning track. Still, most frontier pretraining recipes keep WSD because the cooldown phase pairs naturally with a curriculum shift from broad web text to high-density code and math.</p>",
                "<p>The same analytical scaling logic solves learning-rate tuning across model sizes. Under standard initialization, widening a layer by <code>d</code> causes hidden-state updates <code>Δh = ΔW · x</code> to drift with width, breaking small-to-large hyperparameter transfer. <b>Maximal Update Parametrization (μP)</b> (<a href=\"#ref-2203.03466\">Yang et al., 2022</a>) scales initialization variances and per-layer learning rates (e.g., <code>η ∝ 1/d</code> on hidden AdamW layers) so feature updates stay <code>Θ(1)</code> at every width—transferring tuned hyperparameters zero-shot from a <b>40M proxy to 6.7B GPT-3 at 7% of pretraining cost</b>. Matrix optimizers like <a href=\"#ref-2505.02222\">Essential AI's Muon+μP (2025)</a>, <b>Scion</b> (<a href=\"#ref-2502.07529\">Pethick et al., 2025</a>), and <b>Gluon</b> (<a href=\"#ref-2505.13416\">Riabinin et al., 2025</a>) build that width invariance directly into the operator norm.</p>",
            ],
            formula="WSD cooldown: η(τ) = η<sub>max</sub> · (1 − √τ)   (mean ⅓ vs. ½ linear)   &nbsp;·&nbsp;   μP invariant: ‖Δh‖ = Θ(1) as d → ∞",
            aside=(
                "Derivation: why 1 − √τ lingers in the low-LR basin—and the 70% Cosine check",
                [
                    "<b>Integral comparison:</b> Over cooldown progress <code>τ ∈ [0, 1]</code>, linear decay <code>1 − τ</code> has average LR <code>∫₀¹ (1 − τ) dτ = 0.500</code>. Square-root cooldown <code>1 − √τ</code> (<a href=\"#ref-2405.18392\">Hägele et al., 2024</a>) drops to <b>50.0%</b> of peak LR just one-quarter into cooldown (<code>τ = 0.25</code>) and spends the remaining three-quarters at low LR, with average LR <code>∫₀¹ (1 − √τ) dτ = 1/3 ≈ 0.333</code>. Spending more steps gently damping canyon-wall oscillation lets weights settle cleanly into the riverbed.",
                    "<b>Cosine lock-in check:</b> With a 5% linear warmup, Cosine follows <code>0.5 × (1 + cos(π · (p − 5) / 95))</code>. At <code>p = 70%</code>, <code>(70 − 5)/95 = 0.6842</code>, dropping Cosine to <b>22.7%</b> of peak LR (<code>20.6%</code> without warmup). By <code>p = 85%</code>, Cosine has fallen to <b>6.0%</b> while a WSD trunk with a 10–15% cooldown still holds at <b>100.0%</b>.",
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
                ("#42dfa9", "WSD plateau (riverbed progress)"),
                ("#f5a65b", "WSD 1 − √τ cooldown (basin drop)"),
                ("#38bdf8", "Classic Cosine (fixed horizon)"),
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
            limits="Top: conceptual river-valley trajectory illustrating high-LR wall oscillation along a sloping riverbed followed by low-LR basin descent. Bottom: exact normalized LR η / η<sub>max</sub> with 5% linear warmup. <b>Check:</b> at 70% progress, Cosine is down to 22.7% while WSD stays at 100.0%. Click '15% cooldown from 85%' and Cosine hits 6.0% while WSD enters cooldown at 100.0%.",
        ),
        dict(
            key="stability",
            toc="Entropy collapse & QK-Clip",
            kicker="Softmax saturation, FP8 outliers & Pythagorean norm control",
            title="How does one attention logit collapse softmax gradients—and why does √(τ/S_max) cure it?",
            jump_label="Watch softmax entropy collapse & QK-Clip rescue",
            tool_title="Softmax Entropy Collapse, QK-Clip & Norm Control",
            aria="Two-panel chart showing an 8-token attention softmax distribution collapsing into a zero-entropy spike before QK-Clip versus staying healthy after QK-Clip, above the bilinear sqrt(tau/S_max) rescale and FP8 E4M3 448 ceiling",
            fig_size="dual",
            primary_aid="2507.20534",
            prose=[
                "<p>The most expensive pretraining failures wait until step 200,000, long after small sanity checks looked pristine. <a href=\"#ref-2309.14322\">Wortsman et al. (2023)</a> traced two recurring frontier crashes—<b>attention logit explosion</b> and <b>output logit drift</b>—and showed both can be triggered cheaply on small high-LR proxy runs before committing cluster compute.</p>",
                "<p>Why does a large pre-softmax attention logit <code>S<sub>max</sub> = max(qᵀ k / √d<sub>k</sub>)</code> break training? Look at the calculus of softmax. If one token's logit outruns the rest by 200, <code>exp(200)</code> swallows every other weight: the attention distribution collapses to a one-hot delta (<code>p → e<sub>i</sub></code>), Shannon entropy <code>H(p) → 0</code>, and the softmax Jacobian <code>diag(p) − p pᵀ</code> vanishes to zero—killing gradient flow while downstream activations rocket toward FP8 E4M3's maximum finite value (<b>448</b>). Because Muon equalizes singular values, <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> can align constructively and push <code>S<sub>max</sub></code> past 100–300.</p>",
                "<p><b>Kimi K2</b> (<a href=\"#ref-2507.20534\">Kimi Team, 2025</a>) fixed this surgically with <b>MuonClip</b> and <b>QK-Clip</b>. Because attention logits <code>S = (X W<sub>Q</sub>)(X W<sub>K</sub>)ᵀ / √d<sub>k</sub></code> are <b>bilinear</b> in <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code>, whenever a single head exceeds threshold <code>τ = 100</code>, rescaling both matrices by <code>√(τ / S<sub>max</sub>)</code> multiplies every logit in that head by <code>(√γ)² = γ = τ / S<sub>max</sub></code>. Healthy heads stay completely untouched, while spiking heads clamp cleanly at <code>τ</code>. That single algebraic valve carried Kimi K2's <b>1T-total / 32B-active MoE across 15.5 trillion tokens with zero loss spikes</b>.</p>",
                "<p>Two low-precision instabilities obey equally crisp math. In <i>Scaling FP8 Training to Trillion-Token LLMs</i> (<a href=\"#ref-2409.12517\">Fishman et al., 2024</a>), FP8 runs tracked BF16 cleanly past 100B tokens before diverging near <b>1T tokens</b> because SwiGLU's gate and up vectors slowly grew collinear, turning <code>SiLU(x · w<sub>gate</sub>) ⊙ (x · w<sub>up</sub>)</code> into a quadratic outlier amplifier <code>∝ (x · w)²</code> that smashed into E4M3's <b>448</b> ceiling; <b>Smooth-SwiGLU</b> removed the spikes across 2T tokens at <b>~34% higher throughput</b>. At 4 bits (<b>MX</b> <a href=\"#ref-2310.10537\">Rouhani et al., 2023</a>; <b>NVFP4</b> <a href=\"#ref-2505.19115\">Chmiel et al., 2025</a>), training matched BF16 across 7B / 200B tokens until late-run gradient norms dropped below <b><code>√3 ≈ 1.732×</code> the quantization noise</b>, where updates stall without higher-precision cooldown headroom.</p>",
                "<p>Finally, long-horizon geometry explains why vanilla Muon can lose steam in extreme overtraining. What moves a normalized layer's function is the <b>effective learning rate</b> <code>η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub></code>. If unconstrained weight norms grow linearly as <code>O(t)</code>, the accumulated effective learning rate <code>C<sub>T</sub> = Σ η<sub>t</sub> / ‖W<sub>t</sub>‖<sub>F</sub></code> grows only as <code>O(log T)</code>—starving late updates. <b>MuonGS</b> (<a href=\"#ref-2610.37647\">Glentis, Li &amp; Hong, 2026</a>) uses one line of Euclidean geometry: project out the radial component of each update so <code>U<sub>t</sub><sup>⊥</sup> ⊥ W<sub>t</sub></code>. By the Pythagorean theorem, <code>‖W<sub>t+1</sub>‖<sub>F</sub>² = ‖W<sub>t</sub>‖<sub>F</sub>² + η² ‖U<sub>t</sub><sup>⊥</sup>‖<sub>F</sub>²</code>, bounding norm growth to <b><code>O(√t)</code></b> and keeping <code>C<sub>T</sub> = Ω(√T)</code> alive deep into overtraining (<b>&gt;10% speedup</b> on 1.2B overtraining).</p>",
            ],
            formula="W<sub>Q</sub>, W<sub>K</sub> ← √(τ / S<sub>max</sub>)·W<sub>Q</sub>, W<sub>K</sub>  ⇒  QKᵀ → τ   &nbsp;·&nbsp;   U<sup>⊥</sup> ⊥ W  ⇒  ‖W<sub>t</sub>‖<sub>F</sub> = O(√t)",
            aside=(
                "Derivation: QK-Clip bilinearity, softmax Jacobian vanishing, and Pythagoras in MuonGS",
                [
                    "<b>1. Softmax Jacobian &amp; QK-Clip (<a href=\"#ref-2507.20534\">Kimi K2, 2025</a>):</b> For softmax probabilities <code>p<sub>i</sub> = exp(z<sub>i</sub>) / Σ exp(z<sub>j</sub>)</code>, the derivative is <code>∂p<sub>i</sub>/∂z<sub>j</sub> = p<sub>i</sub>(δ<sub>ij</sub> − p<sub>j</sub>)</code>. When one logit spikes far ahead of the rest, <code>p<sub>max</sub> → 1</code> and <code>p<sub>max</sub>(1 − p<sub>max</sub>) → 0</code>, freezing attention gradients. Scaling <code>W<sub>Q</sub></code> and <code>W<sub>K</sub></code> by <code>√γ</code> (with <code>γ = τ / S<sub>max</sub></code>) rescales every bilinear logit <code>(XW<sub>Q</sub>)(XW<sub>K</sub>)ᵀ / √d<sub>k</sub></code> by <code>(√γ)² = γ</code>. At <code>S<sub>max</sub> = 400, τ = 100</code>, both matrices halve (<code>√0.25 = 0.500</code>) and FP8 E4M3 headroom jumps from <code>1.12×</code> to <code>4.48×</code>.",
                    "<b>2. MuonGS Pythagorean bound (<a href=\"#ref-2610.37647\">Glentis et al., 2026</a>):</b> Subtracting the radial projection <code>U<sub>t</sub><sup>⊥</sup> = U<sub>t</sub> − (⟨U<sub>t</sub>, W<sub>t</sub>⟩ / ‖W<sub>t</sub>‖<sub>F</sub>²) W<sub>t</sub></code> ensures <code>⟨W<sub>t</sub>, U<sub>t</sub><sup>⊥</sup>⟩ = 0</code>. Pythagoras then guarantees <code>‖W<sub>t+1</sub>‖<sub>F</sub>² = ‖W<sub>t</sub>‖<sub>F</sub>² + η² ‖U<sub>t</sub><sup>⊥</sup>‖<sub>F</sub>²</code>. After 100,000 steps at <code>η = 0.01</code> from unit norm, radial drift can hit <code>1,001</code>, whereas orthogonal steps stay at <code>√(1 + 10) = 3.32</code>—preserving <code>C<sub>T</sub> = Ω(√T)</code>.",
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
                ("#f26d7d", "Pre-clip logit / collapsed softmax"),
                ("#42dfa9", "Post-clip logit / rescued softmax"),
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
            limits="Top: illustrative 8-token attention distribution (runner-up logits scaled proportionally to show sharpness & Shannon entropy collapse) before vs. after QK-Clip. Bottom: exact Kimi K2 QK-Clip factor γ = min(1, τ / S<sub>max</sub>), weight scale √γ, and FP8 E4M3 (448) headroom. <b>Check:</b> at S<sub>max</sub> = 180 and τ = 100, γ = 0.5556 so W<sub>Q</sub> and W<sub>K</sub> scale by 0.7454 (−25.5%), clamping logits to 100.0. Click 'Severe logit spike (360)' for √γ = 0.5270 (−47.3%, pre-clip E4M3 headroom 1.24×).",
        ),
    ],
    takeaway="Every modern optimizer decision starts in geometry and ends in systems arithmetic. BF16's 7-bit mantissa forces FP32 master weights, while diagonal curvature estimation (AdamW) claims 16 B/param and still struggles on coupled rotations. Treating hidden layers as linear operators—snapping singular values onto 1 via five quintic Newton-Schulz steps (Muon) or rotating into a Kronecker eigenbasis (SOAP)—solves curvature while batch amortization (4m / B_tok) hides the FLOPs. Pair that geometry with river-valley WSD plateaus, μP width invariance, and QK-Clip / MuonGS spectral guardrails to scale cleanly past trillions of tokens.",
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
                    "Vanilla Muon hits logarithmic effective-LR decay C_T = O(log T) on long runs without norm control. MuonGS (2610.37647) fixes this and beats fixed-norm MuonH by &gt;10% in 1.2B overtraining. AdEMAMix (2409.03137) halves AdamW token budgets (101B vs. 197B at 1.3B scale) without matrix kernels, whereas SOAP adds shape-dependent Kronecker state.",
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
            "Why does an odd matrix polynomial p(X) = aX + b(XXᵀ)X + c(XXᵀ)²X approximate the polar factor UVᵀ without running an SVD?",
            ["Because (XXᵀ)ᵏX = U Σ²ᵏ⁺¹ Vᵀ acts independently on each singular value σ while preserving U and V", "Because it zeroes out all rows whose L2 norm exceeds 1", "Because it replaces gradients with random orthogonal matrices"],
            0,
            "Writing X = U Σ Vᵀ gives (XXᵀ)ᵏX = U Σ²ᵏ⁺¹ Vᵀ, so five iterations of p(σ) = 3.4445σ − 4.7750σ³ + 2.0315σ⁵ map all nonzero singular values onto a tight band around 1 while leaving U and V intact.",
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
    check="Verified live 2D quadratic trajectory simulations, BF16 mantissa ulp(1.0) = 2⁻⁷ rounding bounds, iterated quintic Newton-Schulz singular-value dynamics, 4m / B_tok FLOP ratios, 1 / √max(m, n) polar RMS scaling, Cosine vs. WSD 1 − √τ integrals, softmax entropy collapse & Kimi K2 QK-Clip √(τ / S_max) bilinearity, and MuonGS O(√t) norm bounds. Verified all 24 arXiv citations against papers.json.",
    revisions=[
        (
            "2026-12-23",
            "Rebuilt as the conceptual + analytical pilot under /guides/optimizers/: added a live 2D rotated loss-valley hero simulator, BF16 number-line rounding visualizer, iterated quintic Newton-Schulz singular-value collapse plot, rectangular RMS-scaling comparison, river-valley WSD landscape diagram, and live softmax entropy-collapse visualizer.",
        ),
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
