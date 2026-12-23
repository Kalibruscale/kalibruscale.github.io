"""Guide 1: Pretraining by the Numbers.

Upgraded 5-part interactive field guide covering:
  1. budget    — 6ND iso-FLOP allocation, Chinchilla 20:1 vs. inference-optimal overtraining
  2. deadline  — Cluster MFU, scaling-efficiency invoice inflation, mega-cluster failures & DiLoCo
  3. repeat    — Corpus filtering yields, Muennighoff multi-epoch decay & data-constrained scaling
  4. anatomy   — Dense SwiGLU + GQA weight budgets vs. fine-grained MoE sparsity
  5. precision — Precision-aware effective parameters (Kumar et al. 2411.04330), FP8 & NVFP4 training

Lab numerical anchors (default -> primary .try preset):
  - budget:    [N=1B, C=1.2e20]      -> 20.0B tokens (20.0/p)   | try [2, 1.2]       -> 10.0B tokens (5.0/p)
  - deadline:  [gpus=1, eff=100%]    -> 83.3333 h ($208.33)     | try [8, 80]        -> 13.0208 h ($260.42, +25%)
  - repeat:    [U=5B, D=20B]         -> 4.00 passes (18.60B eff)| try [2.5, 20]      -> 8.00 passes (16.48B eff)
  - anatomy:   [d=4096, L=32, s=1]   -> 6.6878B active/total    | try [7168, 60, 18] -> 34.2082B active / 453.47B total
  - precision: [N=8B, D=1.0T, P=16]  -> 7.9973B eff (4.80e22)   | try [16, 1.0, 8]   -> 15.7069B eff (4.80e22 BF16-eq)
"""

guide = dict(
    slug="pretraining",
    title="Pretraining",
    h1_html="Pretraining: <span>Scaling &amp; Capacity</span>",
    quick="compute",
    topic="Scaling laws",
    hook="Double a model's parameter count on a fixed overnight compute budget, and it reads half as many tokens—and one-quarter as many tokens per weight. Why does loss follow a smooth power law across orders of magnitude, and when does a smaller model beat a bigger one?",
    summary="Build geometric and analytical intuition for LLM scaling laws: why 6ND counts every matrix multiply, how Chinchilla's loss contours set the 20:1 ridge, why 80% cluster efficiency adds 25% to the bill, how multi-epoch repetition decays, and how MoE sparsity and FP8 bit anatomy trade memory for capacity.",
    lead="Pretraining looks mysterious until you unpack five clean mathematical relationships. Every matrix multiplication costs 2 FLOPs per weight forward and 4 backward (C ≈ 6ND). Loss falls as a sum of power laws in model size N and tokens D—creating smooth curved contours on a log-log plane whose optimal balance sits right at the tangent ridge. Add synchronization wait times (1/e), exponential repetition decay, sparse MoE routing, and floating-point bit layouts, and you can reason about any run from first principles.",
    index_facts=[
        ("6 ND", "training FLOPs per dense run"),
        ("6,470×", "SmolLM2 1.7B tokens per param"),
        ("2.788M hrs", "DeepSeek-V3 full FP8 H800 run"),
    ],
    index_cta="Compare Chinchilla, overtraining & FP8 scaling",
    starter_anchor="budget",
    starter_label="Pretraining: 6ND vs. overtraining",
    opening=dict(
        label="Fixed compute budget · 120 × 10¹⁸ FLOPs",
        choices=["1B model (20B tok)", "2B model (2× size)", "4B model (4× size)"],
        m1="Tokens read",
        m2="Tokens / param",
        explain="Holds compute fixed at 1.2 × 10²⁰ FLOPs via C ≈ 6ND, omitting long-context attention and activation recomputation.",
        stats=[
            ("C ≈ 6ND", "2N forward + 4N backward FLOPs per active parameter per token", ""),
            ("15.6T tok", "Llama 3 pretraining corpus — 1,950× overtrained at 8B scale", "mint"),
            ("419 stops", "unexpected interruptions in 54 days on 16K H100s (78% hardware)", "amber"),
        ],
    ),
    hero=dict(
        toc="Loss contours & budget",
        aria="Interactive Chinchilla loss contour map L(N,D) with iso-compute diagonals, Chinchilla 20:1 tangent ridge, and live GPU-hour and cost breakdown across published runs",
        title="How scaling laws trade model size against data",
        intro="Plot validation loss L(N, D) = E + A/N^α + B/D^β on a log-log plane and curves of equal loss form smooth contours. A fixed compute budget 6ND = C is a straight diagonal line—so the lowest possible loss hits right where that diagonal is tangent to a contour (Chinchilla 20:1). Pick a real model to see why deployed open LLMs deliberately slide up-left past that tangent.",
        legend=[
            ("#b4a0ff", "Equal-loss contours L(N, D)"),
            ("#42dfa9", "Chinchilla 20:1 tangent ridge"),
            ("#38bdf8", "Fixed-compute diagonal 6ND = C"),
            ("#f5a65b", "Selected run & MFU"),
        ],
        groups=[
            (
                "run",
                "Reference run (active params × tokens)",
                [
                    ("chinchilla1b", "Chinchilla 1B × 20B"),
                    ("smollm2", "SmolLM2 1.7B × 11T"),
                    ("llama8b", "Llama 3 8B × 15.6T"),
                    ("dsv3", "DeepSeek-V3 37B/671B × 14.8T"),
                ],
            ),
            (
                "gpu",
                "Accelerator & precision",
                [
                    ("h100_bf16", "H100 BF16 (989 TF)"),
                    ("h100_fp8", "H100 FP8 (1,979 TF)"),
                    ("b200_bf16", "B200 BF16 (2,250 TF)"),
                    ("b200_fp8", "B200 FP8 (4,500 TF)"),
                ],
            ),
            (
                "cluster",
                "Cluster size",
                [
                    ("8", "8 GPUs (1 node)"),
                    ("64", "64 GPUs"),
                    ("512", "512 GPUs"),
                    ("2048", "2,048 GPUs"),
                ],
            ),
        ],
        slider=("Sustained MFU", 20, 65, 5, 45, "%"),
        assumptions="Uses dense peak TFLOPs (no 2:4 sparsity), C ≈ 6 N<sub>active</sub> D, and illustrative cloud rates of $2.50/H100-hr and $4.50/B200-hr, excluding R&amp;D ablations, data curation, and restart downtime. For comparison, DeepSeek-V3's published H800 run took 2,664K pretraining hours, 119K context-extension hours, and 5K post-training hours—2.788M H800-hours total, or $5.576M at $2/hr.",
    ),
    parts=[
        dict(
            key="budget",
            toc="6ND & overtraining",
            kicker="Compute allocation",
            title="How much can a bigger model read on the same budget?",
            jump_label="Explore the 6ND iso-FLOP curve",
            tool_title="Iso-FLOP & Overtraining Curve",
            aria="Log-log chart of parameters versus training tokens with iso-FLOP diagonal, Chinchilla 20:1 line, and published open models",
            fig_size="dual",
            primary_aid="2203.15556",
            prose=[
                "<p>Start with the simplest arithmetic in deep learning: multiplying an input vector by a weight matrix, <code>y = xW</code>. Each weight participates in one multiply and one addition—<b>2 floating-point operations (FLOPs)</b> in the forward pass. During backpropagation (the chain rule from calculus), each weight participates in two more matrix multiplies: <b>2 FLOPs</b> to pass error gradients backward to the previous layer (<code>dX = dY Wᵀ</code>) and <b>2 FLOPs</b> to compute its own update gradient (<code>dW = Xᵀ dY</code>). Multiply <code>2 + 2 + 2 = 6</code> by active parameters <code>N<sub>active</sub></code> and training tokens <code>D</code>, and you get pretraining's conservation law: <b><code>C ≈ 6 N<sub>active</sub> D</code></b>. Hold compute <code>C</code> fixed and double <code>N</code>: tokens <code>D</code> must cut in half, so tokens per weight <code>D / N</code> falls to one quarter.</p>",
                "<p>In 2020, <a href=\"#ref-2001.08361\">Kaplan et al.</a> tracked power-law loss across seven orders of magnitude and argued that optimal runs should scale parameters faster than data, stopping short of convergence. Two years later, <a href=\"#ref-2203.15556\">Hoffmann et al. (Chinchilla)</a> trained over <b>400 models</b> (70M to 16B+ parameters on 5B to 500B tokens) with each learning-rate decay matched to its token horizon. Their fit showed parameters and tokens should scale in tandem near <b>20 tokens per parameter</b>. Using Gopher's ~5.88 × 10<sup>23</sup> FLOP budget on 4× more data (1.4T tokens), 70B Chinchilla reached <b>67.5% MMLU</b>—over 7 points ahead of 280B Gopher.</p>",
                "<p>Almost no deployed open model stops at 20:1 today. <a href=\"#ref-2401.00448\">Sardana et al. (Beyond Chinchilla-Optimal)</a> folded inference volume into the scaling math, training <b>47 models</b> out to <b>10,000 tokens per parameter</b> and confirming that loss keeps falling well past the Chinchilla ratio. Training a smaller model far past Chinchilla works like paying more upfront to build a fuel-efficient engine you plan to drive a billion miles. You pay a higher build cost once for a lower fuel bill on every inference trip. Dense serving spends roughly <code>2 N</code> FLOPs and <code>2 N</code> bytes of BF16 weight bandwidth per generated token across billions of requests. That makes an 8B model <b>8.75× cheaper per decode token</b> than a 70B model. Because serving MFU typically trails training MFU by around 4×, spending 22% more upfront FLOPs to train an 8B model on 15T tokens breaks even in about <b>266 million 1k-token queries</b>.</p>",
                "<p>Open releases from 2024 to 2026 illustrate how far overtraining has moved. <a href=\"#ref-2407.21783\">Llama 3</a> trained on <b>15.6T tokens</b>, landing at <b>38.5×</b> tokens per parameter on 405B (~3.8 × 10<sup>25</sup> FLOPs) but <b>1,950×</b> on 8B (97.5× Chinchilla). <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> pushed a small dense checkpoint to <b>~11T tokens</b>—<b>6,470×</b> tokens per parameter, or <b>323× Chinchilla</b>—using staged FineMath and Stack-Edu mixtures. <a href=\"#ref-2505.09388\">Qwen3</a> expanded the corpus to <b>36T tokens</b> across 119 languages, reaching <b>1,636×</b> per active parameter on Qwen3-235B-A22B. On the open-science side, <a href=\"#ref-2501.00656\">OLMo 2</a> and <a href=\"#ref-2512.13961\">Olmo 3</a> released their data, filtering code, and intermediate checkpoints. Olmo 3 ran 5.9T pretraining tokens plus 100B Dolmino mid-training tokens on 7B and 32B dense models, letting outside teams audit every stage.</p>",
                "<p>Pushing <code>D / N</code> into the thousands carries two penalties. First, <a href=\"#ref-2401.00448\">Sardana et al.</a> found that power-law fits calibrated near 20:1 overpredict token gains at 1,000×–10,000×. Second, <a href=\"#ref-2411.04330\">Kumar et al.</a> showed that high <code>D / N</code> packs more information into each weight, making post-training quantization hurt much more. Picking your operating point on the iso-FLOP curve ties training budget, lifetime query volume, and serving precision into one decision.</p>",
                "<p>Algorithmic <b>compute multipliers</b> shift the entire iso-FLOP curve by hitting the same loss with fewer FLOPs or fewer chips. Auditing 200+ runs from 2012 to 2023, <a href=\"#ref-2403.05812\">Epoch AI (Ho et al., 2024)</a> found that compute for fixed perplexity halved about every <b>8 months</b> (95% CI: 5–14 months, or ~3× effective compute per year). Raw hardware scaling still drove the larger overall share. Earlier architectural and kernel gains like FlashAttention—and post-2023 public methods such as DCLM filtering, fine-grained MoE, Muon/SOAP, and SuperBPE—illustrate the algorithmic side, but <b>never multiply paper speedups in a spreadsheet</b>. Independent gains overlap and shift optimal learning rates, so confirm any stack with a <b>2×2 ablation</b> on untouched held-out text.</p>",
            ],
            formula="C ≈ 6 · N<sub>active</sub> · D   &nbsp;&nbsp;·&nbsp;&nbsp;   Tokens per parameter = D ÷ N<sub>active</sub>",
            aside=(
                "Derivation: where the extra FLOPs hide at long context",
                [
                    "The <code>6ND</code> approximation counts only dense linear layers (QKV, output, and MLP). Self-attention adds about <code>12 · L · d · S · D</code> FLOPs over sequence length <code>S</code> (causal masking halves useful work, though unmasked tiles still run). On an 8B model (<code>L = 32, d = 4,096</code>), <code>6N</code> is <code>48 × 10<sup>9</sup></code> FLOPs/token: attention adds <code>~6.4 × 10<sup>9</sup></code> (~13%) at <code>S = 4,096</code>, then jumps to <code>~201 × 10<sup>9</sup></code> FLOPs/token at <code>S = 128,000</code>—more than 4× the dense MLPs.",
                    "Full activation checkpointing reruns the forward pass during backpropagation, adding <code>+2ND</code> and lifting total compute from <code>6ND</code> to <code>8ND</code> (+33%). Selective recomputation discards only large attention and dropout buffers, keeping compute overhead near 10–15% while cutting activation VRAM about 5×.",
                ],
            ),
            sidebar=(
                "Published overtraining multiples (D ÷ N_active)",
                [
                    ("Chinchilla 70B (2022)", "1.4T tokens → <b>20×</b> (1× compute-optimal baseline; 67.5% MMLU)."),
                    ("Llama 3 405B (2024)", "15.6T tokens → <b>38.5×</b> (~3.8×10²⁵ FLOPs, dense BF16)."),
                    ("DeepSeek-V3 (2024)", "37B active / 671B total, 14.8T tok → <b>400×</b> (FP8 MoE)."),
                    ("Olmo 3 32B / 7B (2025)", "5.9T + 100B mid-train → <b>188× / 857×</b> (open full lifecycle)."),
                    ("Qwen3-235B-A22B (2025)", "22B active, 36T tokens across 119 langs → <b>1,636×</b>."),
                    ("Llama 3 8B (2024)", "15.6T tokens → <b>1,950×</b> (97.5× Chinchilla)."),
                    ("SmolLM2 1.7B (2025)", "11T tokens → <b>6,470×</b> (323× Chinchilla)."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Chinchilla compute-optimality vs. extreme overtraining",
                summary="Should open labs put extra FLOPs into bigger models near 20:1, or train small models past 1,000×–6,000× tokens per weight?",
                positions=[
                    (
                        "Train closer to Chinchilla / larger capacity",
                        "<a href=\"#ref-2203.15556\">Chinchilla</a> achieves the lowest loss per training FLOP, avoiding both the fading token returns past 1,000× documented by <a href=\"#ref-2401.00448\">Sardana et al.</a> and the post-training quantization cliff <a href=\"#ref-2411.04330\">Kumar et al.</a> found on heavily overtrained weights.",
                        ["2203.15556", "2411.04330"],
                    ),
                    (
                        "Overtrain small active models for inference",
                        "Past ~1B requests (<a href=\"#ref-2401.00448\">Sardana et al.</a>), decode VRAM and memory bandwidth dominate total spend. Overtraining smaller active models on 11T–36T tokens (<a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>) or distilling from a larger teacher cuts serving costs by roughly 10× over the model's lifetime.",
                        ["2401.00448", "2502.02737", "2505.09388"],
                    ),
                ],
            ),
            legend=[
                ("#38bdf8", "Your 120-EF iso-FLOP line"),
                ("#42dfa9", "Chinchilla 20:1 frontier"),
                ("#f5a65b", "Published models"),
                ("#b4a0ff", "Your chosen plan"),
            ],
            fields=[
                ("Parameters (N)", 0.25, 4, 0.25, 1, "B", 2),
                ("Compute budget (×10²⁰ FLOPs)", 0.3, 6.0, 0.3, 1.2, "", 1.2),
            ],
            presets=[
                ("Double the model (2B)", [2, 1.2]),
                ("Chinchilla 1B (20B tok)", [1, 1.2]),
                ("Overtrain 0.5B (5× budget)", [0.5, 6.0]),
                ("Undertrain 4B (5B tok)", [4, 1.2]),
            ],
            limits="Holds C = 6ND using dense parameter count and omits long-context attention and activation recomputation. <b>Check:</b> at 1B parameters and 1.2×10²⁰ FLOPs, tokens equal 20B (20 tok/param); click 'Double the model' to see tokens drop to 10B (5 tok/param).",
        ),
        dict(
            key="deadline",
            toc="Clusters & MFU",
            kicker="Turning silicon into wall-clock time",
            title="Will renting more GPUs cut the bill?",
            jump_label="Model cluster scaling and bill",
            tool_title="Cluster Speedup vs. GPU-Hour Bill",
            aria="Chart comparing wall-clock hours and total GPU-hour cost against GPU count and scaling efficiency",
            fig_size="dual",
            primary_aid="2407.21783",
            prose=[
                "<p>Hardware spec sheets quote peak dense tensor-core throughput. An NVIDIA H100 SXM hits <b>989 TF/s</b> in BF16 and <b>1,979 TF/s</b> in FP8, while a B200 SXM hits <b>2,250 TF/s</b> in BF16 and <b>4,500 TF/s</b> in FP8. Your cloud bill, however, pays for sustained useful throughput, measured as <b>Model FLOPs Utilization (MFU)</b>. Keeping an H100's tensor cores fed takes about <b>295 FLOPs per byte</b> read from HBM3. Network stalls, pipeline bubbles, and unfused norms pull real cluster MFU down to <b>35%–55%</b>.</p>",
                "<p>Adding GPUs compresses wall-clock time at the cost of synchronization overhead. Synchronous data-parallel steps behave like a rowing shell: every oar pulls together. At the catch (<code>AllReduce</code>), the whole boat waits for the slowest rower—or a single straggling GPU. Under ideal 100% scaling efficiency, <code>G</code> GPUs divide elapsed hours by <code>G</code> while billed GPU-hours stay flat. At real efficiency <code>e &lt; 1</code>, elapsed time stretches to <code>T<sub>1</sub> / (G · e)</code> and billed GPU-hours grow by <code>1 / e</code>. Running 8 GPUs at <b>80%</b> efficiency cuts wall time from 83.33 hours to 13.02 hours, while adding a <b>25% surcharge</b> to the invoice ($260.42 vs. $208.33).</p>",
                "<p>Sustaining high MFU across thousands of GPUs requires memory sharding and compute-communication overlap. <a href=\"#ref-1910.02054\">ZeRO</a> removed duplicate optimizer states, gradients, and weights across data-parallel ranks, scaling past <b>100B parameters on 400 GPUs</b> at 15 PFLOPs (8× larger models, 10× higher throughput). <a href=\"#ref-2104.04473\">Megatron-LM</a> combined tensor, interleaved pipeline, and data parallelism to hold <b>502 PFLOP/s across 3,072 GPUs (52% of peak)</b> on a 1T model. PyTorch-native <a href=\"#ref-2410.06511\">TorchTitan</a> stacks 1D/2D/3D parallelism with Float8 and SymmetricMemory on Llama 3.1. Compared with tuned baselines, it gained <b>+65.08%</b> on 128 H100s (8B), <b>+12.59%</b> on 256 H100s (70B), and <b>+30%</b> on 512 H100s (405B).</p>",
                "<p>Above ten thousand chips, hardware failures become routine operations. Over <b>54 days</b> training <a href=\"#ref-2407.21783\">Llama 3 405B on 16,384 H100s</a>, Meta logged <b>419 unexpected stops</b>—<b>7.8 per day</b>, or one every three hours. Faulty GPUs, HBM3, NVLink, NICs, and hosts caused <b>78%</b> of them, yet automated fault isolation and fast checkpoint recovery kept effective uptime <b>above 90%</b>. On <b>2,048 H800s</b> with FP8 and DualPipe overlap, <a href=\"#ref-2412.19437\">DeepSeek-V3</a> read 14.8T tokens in <b>2,664K pretraining hours</b>, adding <b>119K</b> for context extension and <b>5K</b> for post-training. The full run totaled <b>2.788M H800-hours</b> (<b>$5.576M</b> at $2/hr) with zero rollbacks.</p>",
                "<p>A growing line of work also challenges the need for a single high-bandwidth fabric. <a href=\"#ref-2311.08105\">DiLoCo</a> replaces per-step gradient all-reduce with hundreds of local AdamW updates synced via outer Nesterov momentum. It matches synchronous runs across <b>8 worker islands with 500× less communication</b>, and individual nodes can join or drop mid-run without stalling training.</p>",
            ],
            formula="Hours = Work ÷ (400 TF/s × GPUs × Efficiency × 3,600)   &nbsp;·&nbsp;   Bill = GPUs × Hours × $2.50",
            aside=(
                "Derivation: why 80% scaling efficiency adds 25% to the invoice",
                [
                    "Let <code>T<sub>1</sub> = Work ÷ (R<sub>1</sub> × 3,600)</code> be the single-GPU runtime at sustained rate <code>R<sub>1</sub></code>; for <code>120 × 10<sup>18</sup></code> FLOPs at <code>400 TF/s</code>, <code>T<sub>1</sub> = 83.333 hours</code>, costing $208.33 at $2.50/hr.",
                    "Across <code>G</code> GPUs at efficiency <code>e ∈ (0, 1]</code>, aggregate throughput is <code>G · e · R<sub>1</sub></code>, so wall time drops to <code>T<sub>G</sub> = T<sub>1</sub> / (G · e)</code> while billed GPU-hours equal <code>G × T<sub>G</sub> = T<sub>1</sub> / e</code>. Notice that <code>G</code> cancels out, leaving a pure <code>1 / e</code> cost multiplier: <code>e = 0.80</code> adds 25% (<code>1 / 0.80 = 1.25</code>), and congested <code>e = 0.60</code> adds 66.7% (<code>1 / 0.60 = 1.667</code>).",
                ],
            ),
            sidebar=(
                "Real cluster efficiency, cost & failure benchmarks",
                [
                    ("Megatron-LM 1T (2021)", "502 PF/s on 3,072 GPUs (<b>52% peak</b>) via interleaved 3D parallelism."),
                    ("Llama 3 405B (16K H100s)", "<b>419</b> unexpected stops in 54 days (<b>78%</b> hardware); &gt;90% effective uptime."),
                    ("DeepSeek-V3 (2,048 H800s)", "<b>2,664K</b> pretrain + <b>119K</b> ctx ext + <b>5K</b> post-train = <b>2.788M hrs ($5.58M)</b>."),
                    ("TorchTitan 3D (2024)", "+65.1% (128 GPU 8B), +12.6% (256 GPU 70B), +30% (512 GPU 405B)."),
                    ("DiLoCo (2023)", "Matches synchronous training across 8 islands with <b>500× less communication</b>."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Monolithic synchronous mega-clusters vs. decentralized low-communication islands",
                summary="Must frontier runs live inside one NVLink/InfiniBand fabric, or can infrequent-sync optimizers link smaller regional clusters?",
                positions=[
                    (
                        "Close-coupled synchronous fabrics",
                        "Exact synchronous updates with 3D parallelism (<a href=\"#ref-2104.04473\">Megatron-LM</a>, <a href=\"#ref-2410.06511\">TorchTitan</a>) and communication overlap (<a href=\"#ref-2412.19437\">DeepSeek-V3</a>) remain the only proven recipe for 405B–1T+ runs (<a href=\"#ref-2407.21783\">Llama 3</a>) without convergence drag.",
                        ["2104.04473", "2410.06511", "2407.21783", "2412.19437"],
                    ),
                    (
                        "Low-communication federated islands",
                        "Datacenter power caps and 7.8/day hardware faults push teams toward multi-site clusters. <a href=\"#ref-2311.08105\">DiLoCo</a> cuts inter-island traffic by <b>500×</b>, matches synchronous C4 loss, and absorbs node dropouts without halting the step.",
                        ["2311.08105"],
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "Wall-clock hours (left axis)"),
                ("#f5a65b", "Invoice $ (right axis)"),
                ("#f26d7d", "10-hour deadline"),
            ],
            fields=[
                ("GPU count", 1, 16, 1, 1, "", 8),
                ("Scaling efficiency", 50, 100, 5, 100, "%", 80),
            ],
            presets=[
                ("Rent 8 GPUs @ 80%", [8, 80]),
                ("1 GPU baseline", [1, 100]),
                ("8 GPUs ideal (100%)", [8, 100]),
                ("16 GPUs congested (60%)", [16, 60]),
            ],
            limits="Fixes work at 120×10¹⁸ FLOPs, single-GPU throughput at 400 TF/s, and rental at $2.50/GPU-hr. <b>Check:</b> 1 GPU takes 83.33 h ($208.33), while eight GPUs at 80% efficiency take 13.02 h ($260.42)—still missing a 10-hour deadline.",
        ),
        dict(
            key="repeat",
            toc="The 4-epoch cliff",
            kicker="Data-constrained scaling",
            title="When does rereading your corpus stop paying off?",
            jump_label="Plot multi-epoch token decay",
            tool_title="Multi-Epoch Effective Token Decay",
            aria="Curve plotting processed training tokens versus Muennighoff effective unique tokens showing diminishing returns past 4 epochs",
            fig_size="dual",
            primary_aid="2305.16264",
            prose=[
                "<p>Raw web crawls look bottomless until deduplication and quality filters cut them down to size. <a href=\"#ref-2402.00159\">Dolma</a> released a <b>3T-token</b> open English corpus and curation toolkit. <a href=\"#ref-2406.17557\">FineWeb</a> distilled 96 Common Crawl dumps into <b>15T tokens</b> and extracted a <b>1.3T-token</b> educational slice in <b>FineWeb-Edu</b>. Starting from <b>240T raw Common Crawl tokens</b>, <a href=\"#ref-2406.11794\">DataComp-LM (DCLM)</a> used model-based filters to build DCLM-Baseline. On 2.6T of those tokens, a 7B model reached <b>64% 5-shot MMLU</b>—beating MAP-Neo by 6.6 points at 40% less compute and nearing Llama 3 8B's 66% at <b>6.6× less compute</b>. <a href=\"#ref-2505.05427\">Ultra-FineWeb</a> tightens fastText verification even further, keeping about <b>1T English and 120B Chinese tokens</b>.</p>",
                "<p>Aggressive filtering quickly runs into a supply wall: discarding 90% of Common Crawl leaves too few unique tokens for a 15T–36T run. <a href=\"#ref-2412.02595\">Nemotron-CC</a> addressed that bottleneck using classifier ensembles, lighter heuristic pruning, and synthetic rephrasing to retain <b>6.3T tokens</b>—including <b>4× more unique real tokens than DCLM</b>. On a 1T-token 8B run, its top slice beat DCLM by <b>+5.6 MMLU</b>. Mixing 7.2T Nemotron-CC tokens into a 15T-token 8B run beat Llama 3.1 8B by <b>+5 on MMLU</b> and <b>+3.1 on ARC-Challenge</b>.</p>",
                "<p>When compute outpaces fresh web text, teams repeat epochs—paying the same GPU-hours on pass two as on pass one. Across <b>400 data-constrained experiments</b> scaling up to 9B parameters and 900B tokens, <a href=\"#ref-2305.16264\">Muennighoff et al.</a> found that repeating clean text up to roughly <b>4 epochs</b> imposes almost no loss penalty relative to fresh data. Beyond four passes, marginal value decays exponentially toward an asymptote of <code>U · (1 + R<sub>D</sub>*)</code>, where <code>R<sub>D</sub>* ≈ 15</code> on deduplicated web text. Rereading the same four textbooks a hundred times lets you memorize the page numbers without learning new physics. Past four passes, extra epochs keep cutting training loss while held-out loss flattens out.</p>",
                "<p>Work from 2025–2026 shows that standard hyperparameters leave substantial signal on the table when data is scarce. <a href=\"#ref-2509.14786\">Kim et al. (Pre-training under infinite compute)</a> found that raising weight decay <b>30× above standard practice</b> and ensembling independent runs hits the 200M-token loss floor with <b>5.17× less data</b>. Distilling that ensemble into an 8× smaller student retains <b>83%</b> of the gain and reaches <b>17.5× data efficiency</b> on math mid-training. In parallel, <a href=\"#ref-2605.01640\">Lovelace et al. (Prescriptive Scaling Laws for Data Constrained Training)</a> isolated repetition overfitting in an additive loss term that strong weight decay (<code>λ = 1.0</code>) cuts by <b>~70%</b>. Past a critical threshold, their fit shows extra compute buys more progress in model capacity than in additional passes.</p>",
                "<p>Synthetic text can expand a constrained corpus, provided it stays anchored to real data or external verifiers. <a href=\"#ref-2305.17493\">Shumailov et al.</a> proved that training recursively on ungrounded model outputs induces <b>Model Collapse</b>, permanently erasing the tails of the underlying distribution. Curated synthesis behaves differently: <a href=\"#ref-2412.08905\">Phi-4 (14B)</a> incorporated structured synthetic curricula throughout pretraining and beat its GPT-4 teacher on STEM reasoning. Open recipes (<a href=\"#ref-2501.00656\">OLMo 2</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) similarly concentrate synthetic math, code, and textbook data in late-stage annealing.</p>",
            ],
            formula="Passes = D ÷ U   &nbsp;·&nbsp;   D<sub>eff</sub> = U + U · R<sub>D</sub>* · (1 − e<sup>−(Passes − 1) / R<sub>D</sub>*</sup>)",
            aside=(
                "Derivation: marginal value of epoch k under Muennighoff decay",
                [
                    "Differentiating <code>D<sub>eff</sub>(E) = U · [1 + R<sub>D</sub>* · (1 − e<sup>−(E−1)/R<sub>D</sub>*</sup>)]</code> with respect to epoch count <code>E ≥ 1</code> yields the marginal fresh-token value of each additional pass: <code>dD<sub>eff</sub>/dE = U · e<sup>−(E−1)/R<sub>D</sub>*</sup></code>.",
                    "At Muennighoff's web fit (<code>R<sub>D</sub>* = 15</code>), epoch 1 delivers <b>100%</b> fresh value, epoch 4 delivers <code>e<sup>−3/15</sup> = 81.9%</code>, epoch 8 drops to <code>62.7%</code>, and epoch 20 falls to <code>28.2%</code>. Under looser deduplication (<code>R<sub>D</sub>* = 4</code>), epoch 4 already drops to <code>47.2%</code> and epoch 8 to <code>17.4%</code>, which is why rephrasing, strong weight decay (<code>λ = 1.0</code>), or larger models outperform blind repetition.",
                ],
            ),
            sidebar=(
                "Open corpus filtering yields & data-constrained milestones",
                [
                    ("Dolma (2024)", "<b>3T tokens</b> open English multi-domain corpus + curation toolkit."),
                    ("FineWeb / -Edu (2024)", "96 CC crawls → <b>15T</b> FineWeb → <b>1.3T</b> high-signal FineWeb-Edu."),
                    ("DCLM (2024)", "<b>240T</b> raw CC → filtered baseline hitting <b>64% MMLU</b> in 2.6T (6.6× less compute than Llama 3 8B)."),
                    ("Nemotron-CC (2024)", "<b>6.3T tokens</b> (4× DCLM unique real tokens); 8B/15T beats Llama 3.1 8B (+5 MMLU)."),
                    ("Ultra-FineWeb (2025)", "FastText verification pipeline → <b>~1T</b> English + <b>120B</b> Chinese tokens."),
                    ("Infinite Compute / Prescriptive (2025–26)", "30× weight decay + ensembles cut data <b>5.17×</b>; <code>λ=1.0</code> cuts overfitting penalty <b>~70%</b>."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Synthetic data scaling vs. Model Collapse",
                summary="Can synthetic text break the human-data wall forever, or will generated text erode tail knowledge?",
                positions=[
                    (
                        "Loop collapse is a real floor",
                        "<a href=\"#ref-2305.17493\">Shumailov et al.</a> showed theoretically and empirically on VAEs, GMMs, and LLMs that recursive self-training permanently erases distribution tails, leaving human-authored web text irreplaceable as synthetic pages proliferate.",
                        ["2305.17493"],
                    ),
                    (
                        "Grounded & rephrased synthetic data beats raw web",
                        "<a href=\"#ref-2412.08905\">Phi-4</a> (14B) used curated synthetic curricula to outperform its GPT-4 teacher on STEM QA, while <a href=\"#ref-2412.02595\">Nemotron-CC</a> rephrased real crawl pages to beat Llama 3.1 8B at 15T scale. Collapse arises from ungrounded, closed-loop replacement.",
                        ["2412.08905", "2412.02595"],
                    ),
                ],
            ),
            legend=[
                ("#42dfa9", "Unique tokens (epoch 1)"),
                ("#38bdf8", "Effective tokens (R_D*=15)"),
                ("#f5a65b", "Conservative decay (R_D*=4)"),
                ("#f26d7d", "4-epoch knee"),
            ],
            fields=[
                ("Unique corpus (U)", 1, 20, 0.5, 5, "B", 2.5),
                ("Total training tokens (D)", 5, 60, 5, 20, "B", 20),
            ],
            presets=[
                ("Halve the library (2.5B)", [2.5, 20]),
                ("4-epoch cliff (5B × 20B)", [5, 20]),
                ("Fresh data (20B × 20B)", [20, 20]),
                ("Severe starvation (2B × 60B)", [2, 60]),
            ],
            limits="Counts passes over a fixed corpus and plots Muennighoff et al.'s decay curve (R<sub>D</sub>* = 15 vs. 4); actual generalization must still be verified on held-out loss. <b>Check:</b> 5B unique tokens across 20B processed equal 4.0 passes, and halving U to 2.5B pushes passes to 8.0.",
        ),
        dict(
            key="anatomy",
            toc="Dense vs. MoE",
            kicker="Anatomy of a parameter",
            title="Where do the weights live inside a Transformer?",
            jump_label="Inspect parameter anatomy and MoE sparsity",
            tool_title="Transformer Parameter & Sparsity Breakdown",
            aria="Stacked breakdown of embedding, attention, and MLP weights plus active versus total parameters for dense and MoE models",
            fig_size="dual",
            primary_aid="2412.19437",
            prose=[
                "<p>Open a modern dense decoder Transformer (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>: RMSNorm, RoPE, GQA, SwiGLU) and tally its weights. Each layer has hidden width <code>d</code>, GQA ratio <code>g = n<sub>q</sub> / n<sub>kv</sub></code>, and SwiGLU width <code>d<sub>ff</sub> = (8/3)d</code>, giving <code>2 d<sup>2</sup> (1 + 1/g)</code> weights in attention and <code>3 d · d<sub>ff</sub> = 8 d<sup>2</sup></code> in the MLP. Under GQA-4 (<code>g = 4</code>), attention takes <b>2.5 d<sup>2</sup> (23.8%)</b> and the MLP takes <b>8.0 d<sup>2</sup> (76.2%)</b>. Each layer therefore holds <b>10.5 d<sup>2</sup></b> weights instead of the 12 d<sup>2</sup> of classic multi-head attention.</p>",
                "<p>Outside the Transformer stack sits the token embedding table, holding <code>V · d</code> parameters when input and output projections are tied or <code>2 · V · d</code> when untied. Because the layer stack grows as <code>d<sup>2</sup></code> while embeddings grow linearly in <code>d</code>, the vocabulary share shrinks quickly with scale. Embeddings consume <b>38.6M parameters (31.1%)</b> in a <b>124M nano model</b> (<code>L = 12, d = 768, V = 50,304</code> tied) and <b>1.05B (~13%)</b> in <b>Llama 3 8B</b> (<code>V = 128k</code> untied). By <b>Llama 3 70B</b> (<code>L = 80, d = 8,192</code>), embeddings shrink to <b>2.1B (3%)</b>, leaving 97% of the weights inside the Transformer layers.</p>",
                "<p><b>Mixture-of-Experts (MoE)</b> decouples stored capacity from per-token FLOPs by replacing each dense MLP with dozens or hundreds of smaller routed experts, activating only a handful per token. <a href=\"#ref-2402.07871\">Krajewski, Ludziejewski et al. (Scaling Laws for Fine-Grained MoE)</a> formalized <b>granularity</b>—splitting experts narrower than a standard dense FFN—and showed that coarse experts matching dense FFN width lose across almost every compute budget. Fine-grained MoEs consistently outperform dense baselines, and their efficiency margin <b>widens as model size and compute grow</b>.</p>",
                "<p>Recent open frontier checkpoints pushed fine-grained sparsity aggressively. <a href=\"#ref-2412.19437\">DeepSeek-V3</a> holds <b>671B total parameters</b> across 256 routed experts plus 1 shared expert per layer, activating <b>37B per token (5.5%, 18× sparsity)</b> with auxiliary-loss-free load balancing and Multi-Token Prediction. <a href=\"#ref-2507.20534\">Kimi K2</a> went further to <b>1,000B total / 32B active (3.2%, 31× sparsity)</b> over 15.5T tokens, stabilizing training with <b>MuonClip (QK-clip)</b> and finishing with zero loss spikes. At a smaller footprint, <a href=\"#ref-2505.09388\">Qwen3-235B-A22B</a> activates <b>22B of 235B parameters (9.4%)</b> for mid-tier serving clusters.</p>",
                "<p>Sparsity saves FLOPs while keeping the full memory bill. A dense model invites every partner in the firm to every meeting. A fine-grained MoE routes each token to the two specialists it needs while still paying office rent (HBM) on all 256 desks. Training compute <code>C ≈ 6 N<sub>active</sub> D</code> scales with active parameters, whereas HBM footprint scales with <code>N<sub>total</sub></code>. A 671B–1,000B MoE still needs <b>1.34–2.0 TB in BF16</b> for weights alone before optimizer states or KV caches. Because all-to-all expert dispatch also taxes interconnect bandwidth across nodes, frontier MoE runs almost always pair high sparsity with <b>native FP8 weights</b> (Part 5).</p>",
            ],
            formula="N<sub>layer</sub> ≈ 2 d²(1 + 1/g) + 3 d · d<sub>ff</sub>   &nbsp;·&nbsp;   N<sub>active</sub> = N<sub>emb</sub> + L · (N<sub>attn</sub> + N<sub>mlp,active</sub>)",
            aside=(
                "Derivation: why SwiGLU uses d_ff ≈ (8/3)d instead of 4d",
                [
                    "Classic ReLU and GELU Transformers use two MLP matrices—<code>d × 4d</code> and <code>4d × d</code>—for <code>8 d²</code> weights per layer.",
                    "SwiGLU introduces a third gating matrix (<code>W<sub>gate</sub>, W<sub>up</sub>, W<sub>down</sub></code>), so setting <code>d<sub>ff</sub> = (8/3) d</code> (rounded to a multiple of 128 or 256) preserves the exact parameter and FLOP budget because <code>3 × d × (8/3) d = 8 d²</code>. Under MoE sparsity <code>S</code>, total MLP weights scale to <code>S · 8 d²</code> while active FLOPs remain fixed at <code>8 d²</code>.",
                ],
            ),
            sidebar=(
                "Concrete dense & MoE parameter budgets",
                [
                    ("Nano 124M", "L=12, d=768, V=50k tied → <b>31%</b> embeddings, 69% layers."),
                    ("SmolLM2 1.7B (2025)", "L=24, d=2,048, V=49k tied → <b>6%</b> embeddings, 94% layers."),
                    ("Llama 3 8B (2024)", "L=32, d=4,096, V=128k untied → <b>13%</b> embeddings, 87% layers."),
                    ("Llama 3 70B (2024)", "L=80, d=8,192, V=128k untied → <b>3%</b> embeddings, 97% layers."),
                    ("Qwen3-235B-A22B (2025)", "235B total / 22B active (<b>9.4%</b> active, 10.7× sparsity)."),
                    ("DeepSeek-V3 (2024)", "671B total / 37B active (<b>5.5%</b> active, 18× sparsity)."),
                    ("Kimi K2 (2025)", "1,000B total / 32B active (<b>3.2%</b> active, 31× sparsity)."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Dense models vs. ultra-sparse fine-grained MoE",
                summary="When do MoE training FLOP savings outweigh multi-node VRAM footprints and routing overhead?",
                positions=[
                    (
                        "Fine-grained MoE wins at scale",
                        "<a href=\"#ref-2402.07871\">Krajewski et al.</a> proved fine-grained MoE advantages widen with compute, and <a href=\"#ref-2412.19437\">DeepSeek-V3</a> ($5.58M for 671B/37B) alongside <a href=\"#ref-2507.20534\">Kimi K2</a> (1T/32B) reached frontier quality at a fraction of dense FLOPs.",
                        ["2402.07871", "2412.19437", "2507.20534"],
                    ),
                    (
                        "Dense models still dominate memory-bound & edge serving",
                        "On single GPUs, laptops, and small-batch endpoints, total weight memory dictates hardware cost. Dense checkpoints (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) avoid all-to-all dispatch latency, load-balancing failure modes, and multi-node HBM requirements.",
                        ["2407.21783", "2502.02737", "2512.13961"],
                    ),
                ],
            ),
            legend=[
                ("#b4a0ff", "Embeddings + LM head"),
                ("#38bdf8", "Attention (QKV + O)"),
                ("#42dfa9", "Active MLP / experts"),
                ("#2d3c52", "Inactive routed experts"),
            ],
            fields=[
                ("Hidden width (d)", 768, 8192, 256, 4096, "", 7168),
                ("Layers (L)", 12, 80, 4, 32, "", 60),
                ("Total experts / active (sparsity ×)", 1, 24, 1, 1, "×", 18),
            ],
            presets=[
                ("Frontier MoE (18× sparse)", [7168, 60, 18]),
                ("Nano 124M (d=768, L=12)", [768, 12, 1]),
                ("Llama 3 8B scale", [4096, 32, 1]),
                ("Llama 3 70B scale", [8192, 80, 1]),
            ],
            limits="Models a GQA-4 SwiGLU decoder (d<sub>ff</sub> = 8/3 d) with V = 128k untied (50k tied for d ≤ 1,024), scaling routed MLP weights at fixed active compute. <b>Check:</b> at d=4,096, L=32, 1× dense, active and total equal ~6.69B; switch to 18× MoE (d=7,168, L=60) for 34.21B active and 453.5B total.",
        ),
        dict(
            key="precision",
            toc="Precision scaling",
            kicker="Precision scaling & low-bit pretraining",
            title="When does a bigger low-bit model beat a smaller BF16 one?",
            jump_label="Explore precision-aware effective parameters",
            tool_title="Precision-Aware Effective Parameter Curve",
            aria="Chart plotting effective parameter count against bit-width from 4-bit to 16-bit at matched bit-compute budget, with BF16, FP8, and NVFP4 operating points",
            fig_size="dual",
            primary_aid="2411.04330",
            prose=[
                "<p>Standard scaling laws treat every parameter as an exact real number, whereas tensor cores bill you by the bit. On an NVIDIA H100 SXM, dropping from <b>BF16 (16-bit)</b> to <b>FP8 (8-bit)</b> doubles peak dense throughput from <b>989 to 1,979 TFLOPs/s</b> while halving weight memory. On Blackwell B200, peak dense throughput jumps from <b>2,250 TF/s (BF16)</b> to <b>4,500 TF/s (FP8)</b> and about <b>9,000 TF/s (FP4)</b>. That raises a concrete budget question: how much capacity does each dropped bit cost?</p>",
                "<p>Across <b>465+ training runs</b> up to 1.7B parameters and 26B tokens, <a href=\"#ref-2411.04330\">Kumar et al. (Scaling Laws for Precision)</a> showed that lower precision <code>P</code> acts as a smooth discount on <b>effective parameter count</b>: <code>N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)</code>. Bit-weighted compute scales linearly with <code>P</code>, whereas <code>N<sub>eff</sub></code> levels off past 6–8 bits. Moving from 16-bit BF16 to 8-bit FP8 lets you <b>double parameter count at the same bit-FLOP budget</b>, keeping ~98% fidelity per weight for nearly <b>2× the effective capacity</b>.</p>",
                "<p>The same fit exposes a limit on extreme overtraining: <a href=\"#ref-2411.04330\">Kumar et al.</a> found that post-training quantization loss grows with tokens per parameter (<code>D / N</code>). As a fixed model absorbs trillions of tokens, its weights pack in more information and tolerate less rounding noise. Past a critical token count, <b>more training data makes the quantized checkpoint worse</b>. Long low-bit runs also surface delayed instabilities that short ablations miss. Training 7B FP8 models to <b>2 trillion tokens</b> (20× longer than prior studies), <a href=\"#ref-2409.12517\">Fishman et al.</a> hit late-stage divergence from SwiGLU outlier alignment, then fixed it with <b>Smooth-SwiGLU</b> to match BF16 quality at <b>~34% higher throughput</b>.</p>",
                "<p><a href=\"#ref-2412.19437\">DeepSeek-V3</a> proved native FP8 scales to frontier MoE runs when quantization blocks stay small. Instead of single per-tensor scales, it paired <code>1×128</code> activation tiles and <code>128×128</code> weight blocks with FP32 accumulation and BF16 master states. That recipe trained <b>671B total parameters on 14.8T tokens</b> in <b>2.664M H800-hours</b> ($5.33M pretraining) with zero rollbacks.</p>",
                "<p>Pushing down to 4-bit training narrows the stability margin even more. <a href=\"#ref-2505.19115\">Chmiel et al. (FP4 All the Way)</a> trained a <b>7B model in FP4 to 200B tokens</b> on 256 Gaudi2 chips using <b>NVFP4</b>—blocks of 16 E2M1 values sharing an E4M3 scale. They paired round-to-nearest forward passes with <b>stochastic rounding</b> backward. Lowering bit-width is like trading a millimeter ruler for a coarse tape measure. It stays fast and accurate on big cuts, until fine updates fall smaller than the tick marks. Their analysis pins down that exact floor: training breaks once the <b>gradient norm drops below √3 times the quantization noise</b>. That is why FP4 runs often switch back to higher precision during late annealing.</p>",
            ],
            formula="N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)   &nbsp;·&nbsp;   C<sub>BF16-eq</sub> = 6 · N · D · (P ÷ 16)",
            aside=(
                "Derivation: why FP8 beats BF16 at matched bit-compute (and when FP4 breaks)",
                [
                    "Hold bit-compute <code>C<sub>bit</sub> ∝ N · D · P</code> fixed with an illustrative <code>γ = 2.0</code> bits in Kumar et al.'s fit, starting from an <b>8B BF16</b> model (<code>P = 16</code>, <code>D = 1.0T</code>), which gives <code>N<sub>eff</sub> = 8 × (1 − e<sup>−8</sup>) = 7.997B</code> and <code>C<sub>BF16-eq</sub> = 4.80 × 10<sup>22</sup></code> FLOPs.",
                    "Switching to <b>FP8</b> (<code>P = 8</code>) doubles your bit budget, letting you train <b>16B weights</b> on <code>1.0T</code> tokens in the same <code>16.0 GB</code> of weight memory. Effective capacity jumps to <code>N<sub>eff</sub> = 16 × (1 − e<sup>−4</sup>) = 15.707B</code>—a <b>1.96× gain</b>—while <code>D / N</code> halves from 125× to 62.5×. Dropping further to <b>FP4</b> (<code>P = 4</code>) fits 32B weights (<code>N<sub>eff</sub> = 27.67B</code>, 86.5% per weight), provided NVFP4 block scales and stochastic rounding keep gradient norms above Chmiel et al.'s <code>√3 × noise</code> floor.",
                ],
            ),
            sidebar=(
                "Low-precision pretraining milestones (2024–2025)",
                [
                    ("Kumar et al. (2024)", "465+ runs; <b>7–8 bit</b> training maximizes compute-optimal <code>N<sub>eff</sub></code>; PTQ worsens with <code>D/N</code>."),
                    ("FP8 @ 2T tokens (2024)", "7B FP8 to 2T tokens; <b>Smooth-SwiGLU</b> stops outlier divergence at <b>+34% throughput</b>."),
                    ("DeepSeek-V3 FP8 (2024)", "671B MoE × 14.8T tokens; blockwise FP8 + FP32 accum → <b>2.664M H800-hrs</b>, 0 rollbacks."),
                    ("FP4 All the Way (2025)", "7B NVFP4 (block-16 E2M1 + E4M3 scale) to 200B tok; breaks when <code>‖g‖ &lt; √3 · σ<sub>q</sub></code>."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Will native FP4 replace FP8 for multi-trillion-token pretraining?",
                summary="Will NVFP4 make 4-bit training standard on Blackwell, or do dense weights and late-stage noise keep FP8 and BF16 vital?",
                positions=[
                    (
                        "FP4 + microscaling is the next training standard",
                        "<a href=\"#ref-2505.19115\">Chmiel et al.</a> matched BF16 on a 7B/200B run using NVFP4 (block-16 E2M1 + E4M3 scale) and stochastic rounding, giving Blackwell 2× the peak throughput of FP8 and 4× that of BF16.",
                        ["2505.19115"],
                    ),
                    (
                        "FP8/BF16 hybrids remain safer at 10T+ overtraining",
                        "<a href=\"#ref-2411.04330\">Kumar et al.</a> showed that quantization loss climbs steeply at high <code>D / N</code>, and <a href=\"#ref-2409.12517\">Fishman et al.</a> found FP8 divergence can stay hidden for trillions of tokens. Even <a href=\"#ref-2505.19115\">Chmiel et al.</a>'s <code>√3</code> floor implies that late low-LR annealing still requires higher precision.",
                        ["2411.04330", "2409.12517", "2412.19437"],
                    ),
                ],
            ),
            legend=[
                ("#38bdf8", "Effective params N_eff(P) at fixed N"),
                ("#42dfa9", "Matched bit-FLOP curve (grow N as P drops)"),
                ("#f5a65b", "Your operating point"),
                ("#f26d7d", "High overtraining / FP4 risk zone"),
            ],
            fields=[
                ("Parameters (N)", 1, 70, 1, 8, "B", 16),
                ("Training tokens (D)", 0.1, 20, 0.1, 1.0, "T", 1.0),
                ("Bit-width (P)", 4, 16, 1, 16, " bit", 8),
            ],
            presets=[
                ("FP8 @ same bit-FLOPs (16B)", [16, 1.0, 8]),
                ("BF16 baseline (8B × 1T)", [8, 1.0, 16]),
                ("NVFP4 @ same bit-FLOPs (32B)", [32, 1.0, 4]),
                ("Overtrained 8B × 15T in FP4", [8, 15.0, 4]),
            ],
            limits="Uses Kumar et al.'s law N<sub>eff</sub> = N · (1 − e<sup>−P/γ</sup>) with γ = 2.0 bits, bit-compute C<sub>BF16-eq</sub> = 6 N D · (P/16), and weight memory N · (P/8). Omits FP32 master weights, NVFP4 scale metadata (~0.5 bit/elem), and optimizer states. <b>Check:</b> 8B × 1.0T in BF16 gives N<sub>eff</sub> = 8.00B (7.997B) at 4.80×10²² BF16-eq FLOPs. Click 'FP8 @ same bit-FLOPs (16B)' to hold compute and GB fixed while N<sub>eff</sub> rises to 15.71B (+96.4%).",
        ),
    ],
    debates=[
        dict(
            title="Chinchilla compute-optimality vs. inference-optimal overtraining",
            question="Should a fixed budget train a larger model near 20 tokens/weight, or overtrain a small model 100×–300× past Chinchilla?",
            sides=[
                (
                    "Compute-optimal capacity",
                    "Delivers the lowest loss per training FLOP (<a href=\"#ref-2203.15556\">Chinchilla</a>), while avoiding both the fading token returns at extreme ratios (<a href=\"#ref-2401.00448\">Sardana et al.</a>) and severe post-training quantization degradation (<a href=\"#ref-2411.04330\">Kumar et al.</a>).",
                    ["2203.15556", "2411.04330"],
                ),
                (
                    "Overtraining for deployment economics",
                    "Serving dominates lifetime spend past ~1B queries (<a href=\"#ref-2401.00448\">Sardana et al.</a>), so overtraining small checkpoints like <a href=\"#ref-2407.21783\">Llama 3 8B</a> (1,950×), <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> (6,470×), and <a href=\"#ref-2505.09388\">Qwen3</a> (36T) cuts decode FLOPs and VRAM by roughly 10×.",
                    ["2401.00448", "2407.21783", "2502.02737", "2505.09388"],
                ),
            ],
        ),
        dict(
            title="Synthetic data scaling vs. Model Collapse",
            question="Can synthetic text push training past the human web, or does self-training wipe out distribution tails?",
            sides=[
                (
                    "Tail collapse under recursion",
                    "<a href=\"#ref-2305.17493\">Shumailov et al.</a> showed that recursively training on raw model outputs permanently erases rare distribution tails, a risk that grows as generated text spreads across web crawls.",
                    ["2305.17493"],
                ),
                (
                    "Curated & rephrased synthetic gains",
                    "<a href=\"#ref-2412.08905\">Phi-4</a> beat its GPT-4 teacher on STEM benchmarks using curated synthetic curricula, and <a href=\"#ref-2412.02595\">Nemotron-CC</a> rephrased real crawl pages to stretch usable data 4× past DCLM.",
                    ["2412.08905", "2412.02595"],
                ),
            ],
        ),
        dict(
            title="Native FP4/sub-8-bit pretraining vs. FP8/BF16 stability",
            question="Can 4-bit training scale to 10T+ tokens, or do outlier spikes and gradient noise keep FP8 and BF16 mandatory?",
            sides=[
                (
                    "Quantized FP4 scaling",
                    "<a href=\"#ref-2505.19115\">FP4 All the Way</a> trained a 7B model to 200B tokens at BF16 parity using NVFP4 and stochastic rounding, matching <a href=\"#ref-2411.04330\">Kumar et al.</a>'s prediction that larger low-bit models win on bit-compute.",
                    ["2505.19115", "2411.04330"],
                ),
                (
                    "Long-horizon stability favors FP8/BF16",
                    "<a href=\"#ref-2409.12517\">Fishman et al.</a> caught SwiGLU outlier spikes only after trillions of FP8 tokens, and <a href=\"#ref-2411.04330\">Kumar et al.</a> showed low-bit loss worsens at high <code>D/N</code>; even <a href=\"#ref-2412.19437\">DeepSeek-V3</a> kept master weights and accumulations in high precision.",
                    ["2409.12517", "2411.04330", "2412.19437"],
                ),
            ],
        ),
        dict(
            title="Open pretraining recipes vs. weights-only releases",
            question="How much of the stack—raw data, filter code, checkpoints, and ablations—must stay public for scaling science to hold up?",
            sides=[
                (
                    "Full-lifecycle open science",
                    "<a href=\"#ref-2402.00159\">Dolma</a>, <a href=\"#ref-2406.17557\">FineWeb</a>, <a href=\"#ref-2406.11794\">DCLM</a>, <a href=\"#ref-2501.00656\">OLMo 2</a>, and <a href=\"#ref-2512.13961\">Olmo 3</a> publish corpora, filtering code, and thousands of intermediate checkpoints so outside labs can audit data mixes and scaling ablations.",
                    ["2402.00159", "2406.17557", "2406.11794", "2501.00656", "2512.13961"],
                ),
                (
                    "Weights-only frontier releases",
                    "Frontier open-weight releases (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2412.19437\">DeepSeek-V3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2507.20534\">Kimi K2</a>) publish weights and technical reports while keeping raw corpora and filtering pipelines private for legal and commercial reasons.",
                    ["2407.21783", "2412.19437", "2505.09388", "2507.20534"],
                ),
            ],
        ),
    ],
    takeaway="One compute ledger connects every pretraining trade-off: active parameters against tokens (6ND), GPU count against the scaling tax (1/e), and unique corpus size against multi-epoch decay past four passes. Architecture and numerics sit on the same sheet, trading stored MoE experts against active FLOPs and bit width against effective capacity in FP8 or FP4. Because training is paid once while serving runs across billions of queries, modern open labs overtrain compact dense or sparse MoE models in low precision. They stretch unique web text with filtering and rephrasing, then verify every change on untouched held-out data at matched compute.",
    quiz=[
        (
            "A 1B model gets 20B tokens. At the same 6ND compute, what does a 4B model get?",
            ["5B tokens", "10B tokens", "80B tokens"],
            0,
            "Four times the active parameters leave one quarter of the tokens under C ≈ 6ND: 5B tokens, or 1.25 tokens/param.",
        ),
        (
            "Eight GPUs finish in 13.02 hours at 80% scaling efficiency (vs. 83.33 hours on 1 GPU). How much more total GPU-time did you pay for?",
            ["0% (same GPU-hours)", "20% more GPU-hours", "25% more GPU-hours"],
            2,
            "Billed GPU-hours scale as 1 / e, so 80% efficiency gives 1 / 0.80 = 1.25 (104.17 vs. 83.33 GPU-hours, a 25% surcharge).",
        ),
        (
            "You run five passes over 4B deduplicated tokens (20B processed). How much unique text did the model see?",
            ["20B unique tokens", "4B unique tokens", "16B unique tokens"],
            1,
            "The GPUs process 20B token slots, but repeating the same corpus leaves the 4B unique tokens unchanged—and pass 5 sits past the ~4-epoch knee.",
        ),
        (
            "DeepSeek-V3 holds 671B total weights and activates 37B per token across 14.8T tokens. Which count enters C ≈ 6ND?",
            ["671B total parameters", "37B active parameters", "The average (354B)"],
            1,
            "Per-token FLOPs track active parameters (6 × 37B × 14.8T ≈ 3.3 × 10²⁴ FLOPs), whereas HBM weight memory must hold all 671B stored parameters.",
        ),
        (
            "Under Kumar et al.'s law (γ = 2.0), switching from 8B in BF16 to 16B in FP8 at the same bit-compute changes N_eff from 8.00B to what?",
            ["8.00B (precision loss cancels the 2× size)", "15.71B (~1.96× effective capacity)", "31.4B (~4× effective capacity)"],
            1,
            "At P = 8 bits, 1 − e^(−8/2) retains 98.17% capacity per weight, so doubling N to 16B at matched bit-FLOPs raises N_eff to 15.71B.",
        ),
    ],
    timeline=[
        ("2019–21", "ZeRO & 3D Megatron-LM (1910.02054, 2104.04473)", "Eliminated redundant optimizer states and combined tensor, interleaved pipeline, and data parallelism to sustain 52% of peak on 3,072 GPUs for a 1T-parameter model."),
        ("2020", "Kaplan Scaling Laws (2001.08361)", "Mapped power-law loss across 7+ orders of magnitude and popularized 6ND FLOP accounting, initially favoring larger models stopped short of convergence."),
        ("2022", "Chinchilla (2203.15556)", "Trained 400+ models with matched learning-rate decay schedules, showing compute-optimal runs scale parameters and tokens together near 20 tokens/param (67.5% MMLU at 70B)."),
        ("2023", "Data-Constrained, Model Collapse & DiLoCo (2305.16264, 2305.17493, 2311.08105)", "Identified the ~4-epoch reuse knee, proved Model Collapse under recursive synthetic loops, and showed DiLoCo cuts cross-island communication by 500×."),
        ("2024", "Inference-Optimal Scaling, Open Corpora & Fine-Grained MoE (2401.00448, 2402.07871, 2406.11794, 2406.17557, 2407.21783)", "Folded serving costs into scaling laws, released FineWeb (15T) and DCLM (6.6× efficiency), proved fine-grained MoE gains widen with scale, and logged 419 interruptions across 16K H100s on Llama 3."),
        ("2024–25", "Precision Scaling, FP8 Frontier MoE & Extreme Overtraining (2411.04330, 2412.19437, 2502.02737, 2505.09388, 2505.19115, 2507.20534)", "Unified precision scaling (Kumar et al.), trained 671B/37B DeepSeek-V3 in FP8 for $5.58M, pushed SmolLM2 to 6,470× and Qwen3 to 36T tokens, validated 7B/200B NVFP4, and ran 1T/32B Kimi K2 with zero spikes."),
        ("2025–26", "Infinite-Compute Regularization, Olmo 3 & Prescriptive Laws (2509.14786, 2512.13961, 2605.01640)", "Showed 30× weight decay plus ensembles cut data requirements by 5.17×, released Olmo 3's full pretrain-to-RL stack, and confirmed strong weight decay (λ=1.0) cuts repeat overfitting by ~70%."),
    ],
    open_questions=[
        ("Where does the overtraining vs. quantization cliff land at 100B+ scale?", "Kumar et al. measured quantization loss climbing with D/N up to 1.7B parameters, leaving the exact token cliff for 70B dense and 671B MoE models unmapped."),
        ("How far can grounded synthetic rewrites push the 4-epoch wall?", "Nemotron-CC and Phi-4 avoid Model Collapse through web rephrasing and grounded STEM synthesis, yet we still lack a predictive law for when synthetic diversity saturates."),
        ("What is the practical MoE sparsity floor?", "Active parameter shares dropped from 25% (Mixtral) to 5.5% (DeepSeek-V3) and 3.2% (Kimi K2); all-to-all dispatch latency and multi-node HBM capacity will decide whether 1% active MoEs are viable."),
        ("Can low-communication island training match synchronous frontier runs?", "DiLoCo cuts inter-island traffic by 500× across 8 workers, but matching synchronous loss on 32B–671B MoE models over trillions of tokens remains an open systems test."),
        ("Does strong regularization hold from 200M tokens to 15T corpora?", "Using 30× weight decay and λ=1.0 cut repetition overfitting by ~70% in data-limited studies (2509.14786, 2605.01640), though confirming those gains at trillion-token scale is still open."),
    ],
    sources=[
        "1910.02054",
        "2001.08361",
        "2104.04473",
        "2203.15556",
        "2305.16264",
        "2305.17493",
        "2311.08105",
        "2401.00448",
        "2402.00159",
        "2402.07871",
        "2403.05812",
        "2406.11794",
        "2406.17557",
        "2407.21783",
        "2409.12517",
        "2410.06511",
        "2411.04330",
        "2412.02595",
        "2412.08905",
        "2412.19437",
        "2501.00656",
        "2502.02737",
        "2505.05427",
        "2505.09388",
        "2505.19115",
        "2507.20534",
        "2509.14786",
        "2512.13961",
        "2605.01640",
    ],
    verified_date="2026-12-23",
    check="Verified all 5 lab models in Python—6ND iso-FLOP, 80% cluster tax (1/e), Muennighoff decay (R_D*=15 vs. 4), SwiGLU/GQA vs. 18× MoE weights, and Kumar et al. precision scaling (γ=2.0)—and confirmed all 29 arXiv IDs against papers.json. Cloud GPU rates are illustrative.",
    revisions=[
        ("2026-12-23", "Upgraded under /guides/pretraining/ with Chinchilla L(N,D) loss-contour geometry in the hero simulator, plain-English mathematical explanations for students, and dual-panel conceptual visuals (6ND matmul anatomy, synchronous AllReduce timeline, marginal epoch derivative, MoE block diagram, and floating-point bit layouts)."),
        ("2026-12-23", "Clarified the distinction between Epoch AI's 2012–2023 measurement window and post-2023 public efficiency methods in Part 1."),
        ("2026-12-23", "Expanded to 5 deep Parts (adding Part 5: Precision Scaling & Low-Bit Pretraining with Kumar et al., DeepSeek-V3 FP8, and NVFP4), 5–6 prose paragraphs per Part, per-part and guide-level scientific debates, 5 quick estimates, and 29 verified arXiv citations; tightened prose for readability."),
        ("2026-12-22", "Upgraded to full interactive field guide with opening micro-lab, frontier budget blueprint, 4 responsive SVG labs (adding Dense vs. MoE parameter anatomy), derivations, timeline, open questions, and 18 arXiv citations."),
        ("2026-12-22", "Initial interactive launch: held compute work fixed in the budget experiment and removed the earlier calculator's 4.5× default combined multiplier."),
    ],
)
