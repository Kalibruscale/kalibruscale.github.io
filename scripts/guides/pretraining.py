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
    quick="compute",
    topic="Scaling laws",
    hook="Your overnight run has ten hours left. A colleague brings a model twice the size. How much of the reading list survives the swap?",
    summary="Trade model size against tokens, budget real GPU clusters, find the 4-epoch repetition cliff, unpack dense vs. MoE parameter anatomy, and model low-precision effective parameters.",
    lead="Pretraining looks opaque until you put it on a ledger. Five quantitative constraints govern almost every decision from a weekend 124M run to a trillion-parameter MoE: 6 FLOPs per active weight per token, cluster utilization and failure rates on silicon, diminishing returns past four passes over a corpus, how sparse routing separates stored knowledge from per-token compute, and how FP8 or FP4 bit-widths trade numerical fidelity for effective parameter count.",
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
        explain="Holds total compute fixed at 1.2 × 10²⁰ FLOPs using C ≈ 6ND. Omits quadratic attention and activation recomputation.",
        stats=[
            ("C ≈ 6ND", "2N forward + 4N backward FLOPs per active parameter per token", ""),
            ("15.6T tok", "Llama 3 pretraining corpus — 1,950× overtrained at 8B scale", "mint"),
            ("419 stops", "unexpected interruptions in 54 days on 16K H100s (78% hardware)", "amber"),
        ],
    ),
    hero=dict(
        toc="Frontier budget",
        aria="Blueprint breakdown of training FLOPs, GPU-hours, and wall-clock time across published open pretraining runs",
        title="What does a real pretraining run actually cost?",
        intro="Pick a published open model scale, choose the silicon and precision, then slide realistic cluster MFU. Watch how 6ND turns into GPU-hours, wall-clock days, and cloud dollars.",
        legend=[
            ("#38bdf8", "Forward pass (2ND)"),
            ("#42dfa9", "Backward pass (4ND)"),
            ("#f5a65b", "Hardware utilization gap"),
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
        assumptions="Uses dense peak TFLOPs (no 2:4 sparsity), C ≈ 6 N<sub>active</sub> D, and an illustrative $2.50/H100-hr ($4.50/B200-hr) cloud rate. Excludes R&amp;D ablations, data curation, and checkpoint restart downtime. Compare DeepSeek-V3's published 2,664K H800-hr pretraining + 119K context extension + 5K post-training run (2.788M H800-hrs total, $5.576M at $2/hr).",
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
            fig_size="t",
            primary_aid="2203.15556",
            prose=[
                "<p>Every dense matrix multiply <code>y = xW</code> performs two floating-point operations per weight: one multiply and one add. Each training token triggers roughly <b>2N FLOPs</b> in the forward pass and <b>4N FLOPs</b> in the backward pass—2N for activation gradients and 2N for weight gradients. Multiply by <code>D</code> training tokens and you get the accounting identity behind every modern run: <b>C ≈ 6 N<sub>active</sub> D</b>. At fixed compute, doubling active parameters leaves half as many tokens—and quarters the ratio of tokens read per parameter.</p>",
                "<p>In 2020, <a href=\"#ref-2001.08361\">Kaplan et al.</a> established power-law loss scaling across more than seven orders of magnitude, concluding that compute-optimal runs should grow model size much faster than dataset size and stop well before convergence. Two years later, <a href=\"#ref-2203.15556\">Hoffmann et al. (Chinchilla)</a> trained over <b>400 language models</b> from 70M to 16B+ parameters on 5B to 500B tokens while matching learning-rate decay horizons to each token budget. They proved parameters and tokens should scale in equal proportion near <b>20 tokens per parameter</b>: Chinchilla (70B on 1.4T tokens, ~5.88 × 10<sup>23</sup> FLOPs) matched Gopher's compute with 4× more data and reached <b>67.5% MMLU</b>, beating 280B Gopher by more than 7 percentage points.</p>",
                "<p>Almost no deployed open model stops at 20:1 anymore. <a href=\"#ref-2401.00448\">Sardana et al. (Beyond Chinchilla-Optimal)</a> incorporated serving demand directly into the scaling objective and validated <b>47 models</b> out to <b>10,000 tokens per parameter</b>, showing loss keeps falling far past Chinchilla. Training is paid once, whereas dense inference costs roughly <code>2 N</code> FLOPs and <code>2 N</code> HBM weight bytes per generated token (in BF16) across billions of queries. An 8B model costs <b>8.75× less per decode token</b> than a 70B model; under a typical 4× serving-vs-training MFU gap, spending 22% more upfront FLOPs to overtrain 8B on 15T tokens pays back after roughly <b>266 million 1k-token queries</b>.</p>",
                "<p>Published 2024–2026 runs trace that economic shift explicitly. <a href=\"#ref-2407.21783\">Llama 3</a> trained across <b>15.6T tokens</b>—<b>38.5×</b> tokens/param at 405B (~3.8 × 10<sup>25</sup> FLOPs) but <b>1,950×</b> at 8B (97× Chinchilla). <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> pushed a dense small model to <b>~11T tokens</b> (<b>6,470×</b> tokens/param, or <b>323× Chinchilla</b>) using multi-stage FineMath and Stack-Edu mixtures. <a href=\"#ref-2505.09388\">Qwen3</a> scaled pretraining to <b>36T tokens</b> across 119 languages (<b>1,636×</b> per active weight on Qwen3-235B-A22B), while <a href=\"#ref-2501.00656\">OLMo 2</a> and <a href=\"#ref-2512.13961\">Olmo 3</a> released full open lifecycles (5.9T pretraining + 100B Dolmino mid-training on 7B and 32B dense models) so outsiders can audit every intermediate checkpoint.</p>",
                "<p>Extreme overtraining is not a free lunch. <a href=\"#ref-2401.00448\">Sardana et al.</a> found that scaling fits calibrated only near 20:1 overestimate token returns at 1,000×–10,000×, and <a href=\"#ref-2411.04330\">Kumar et al.</a> later showed that pushing <code>D / N</code> too high packs denser information into each weight and makes post-training quantization degradation measurably worse. Deciding where to stop on the iso-FLOP curve therefore couples training budget, lifetime query volume, and deployment bit-width.</p>",
                "<p>That is also where <b>compute multipliers</b> enter the picture—algorithmic and systems advances that hit the same validation loss with fewer FLOPs or fewer chips. Auditing 200+ language model evaluations from 2012 to 2023, <a href=\"#ref-2403.05812\">Epoch AI (Ho et al., 2024)</a> found that the physical compute required for fixed perplexity halved roughly every <b>8 months</b> (95% CI: 5–14 months, ~3× effective compute per year), even while raw compute scaling still supplied the larger overall share. Across this library, DCLM filtering, fine-grained MoE, Muon/SOAP optimizers, SuperBPE, and FlashAttention each push that curve—yet <b>never multiply paper headlines together in a spreadsheet</b>. Gains overlap sub-additively, shift each other's optimal learning rates, and require a controlled <b>2×2 ablation</b> on untouched held-out text to prove they actually stack.</p>",
            ],
            formula="C ≈ 6 · N<sub>active</sub> · D   &nbsp;&nbsp;·&nbsp;&nbsp;   Tokens per parameter = D ÷ N<sub>active</sub>",
            aside=(
                "Derivation: where the extra FLOPs hide at long context",
                [
                    "The <code>6ND</code> approximation counts only dense linear projections (QKV, output, and MLP). Self-attention adds roughly <code>12 · L · d · S · D</code> FLOPs over sequence length <code>S</code> (half that with causal masking, though unmasked matmul tiles still execute). On an 8B model (<code>L = 32, d = 4,096</code>), <code>6N</code> is <code>48 × 10<sup>9</sup></code> FLOPs/token; at <code>S = 4,096</code> attention adds <code>~6.4 × 10<sup>9</sup></code> (~13%), whereas at <code>S = 128,000</code> during context extension attention reaches <code>~201 × 10<sup>9</sup></code> FLOPs/token—more than 4× the dense MLPs.",
                    "Full activation checkpointing recomputes the forward pass during backpropagation, adding <code>+2ND</code> and raising total compute from <code>6ND</code> to <code>8ND</code> (+33%). Selective activation recomputation drops only memory-heavy attention/dropout intermediates, keeping compute overhead closer to 10–15% while cutting activation VRAM roughly 5×.",
                ],
            ),
            sidebar=(
                "Published overtraining multiples (D ÷ N_active)",
                [
                    ("Chinchilla 70B (2022)", "1.4T tokens → <b>20×</b> (1× compute-optimal baseline; 67.5% MMLU)."),
                    ("Llama 3 405B (2024)", "15.6T tokens → <b>38.5×</b> (~3.8×10²⁵ FLOPs, dense BF16)."),
                    ("DeepSeek-V3 (2024)", "37B active / 671B total, 14.8T tok → <b>400×</b> (FP8 MoE)."),
                    ("Olmo 3 32B / 7B (2025)", "5.9T + 100B mid-train → <b>188× / 857×</b> (fully open lifecycle)."),
                    ("Qwen3-235B-A22B (2025)", "22B active, 36T tokens across 119 langs → <b>1,636×</b>."),
                    ("Llama 3 8B (2024)", "15.6T tokens → <b>1,950×</b> (97.5× Chinchilla)."),
                    ("SmolLM2 1.7B (2025)", "11T tokens → <b>6,470×</b> (323× Chinchilla)."),
                ],
            ),
            debate=dict(
                title="Where researchers disagree: Chinchilla compute-optimality vs. extreme overtraining",
                summary="Should open labs allocate marginal FLOPs to larger parameter counts near 20:1, or push compact models past 1,000×–6,000× tokens per parameter?",
                positions=[
                    (
                        "Train closer to Chinchilla / larger capacity",
                        "Compute-optimal allocation (<a href=\"#ref-2203.15556\">Chinchilla</a>) extracts the lowest validation loss per training FLOP, avoids diminishing token returns past 1,000× noted by <a href=\"#ref-2401.00448\">Sardana et al.</a>, and avoids the severe post-training quantization cliff that <a href=\"#ref-2411.04330\">Kumar et al.</a> measured on heavily overtrained weights.",
                        ["2203.15556", "2411.04330"],
                    ),
                    (
                        "Overtrain small active models for inference",
                        "When serving demand exceeds ~1B requests (<a href=\"#ref-2401.00448\">Sardana et al.</a>), lifecycle cost is dominated by decode VRAM and bandwidth. Pushing compact models to 11T–36T tokens (<a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>) or distilling from a larger teacher cuts serving cost by an order of magnitude forever.",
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
            limits="Holds C = 6ND using total dense parameters as a proxy and omits quadratic attention and recomputation. <b>Check:</b> at 1B parameters and 1.2×10²⁰ FLOPs, tokens = 20B (20 tok/param). Click 'Double the model' to watch tokens halve to 10B (5 tok/param).",
        ),
        dict(
            key="deadline",
            toc="Clusters & MFU",
            kicker="Turning silicon into wall-clock time",
            title="Will renting more GPUs actually cut the bill?",
            jump_label="Model cluster scaling and bill",
            tool_title="Cluster Speedup vs. GPU-Hour Bill",
            aria="Chart comparing wall-clock hours and total GPU-hour cost against GPU count and scaling efficiency",
            fig_size="t",
            primary_aid="2407.21783",
            prose=[
                "<p>Datasheets quote peak dense tensor-core TFLOPs—<b>989 TF/s</b> in BF16 on an NVIDIA H100 SXM (1,979 TF/s in FP8) and <b>2,250 TF/s</b> on a B200 SXM (4,500 TF/s in FP8)—but your invoice pays for sustained FLOPs. The ratio is <b>Model FLOPs Utilization (MFU)</b>. Because an H100 must execute <b>295 FLOPs per byte</b> read from HBM3 just to saturate its math units, communication waits, pipeline bubbles, and unfused norms routinely pull real-world cluster MFU down to <b>35%–55%</b>.</p>",
                "<p>Scaling out across more GPUs buys wall-clock speed, not free compute. At 100% scaling efficiency, multiplying GPU count by <code>G</code> divides elapsed hours by <code>G</code> while holding billed GPU-hours—and total cloud spend—strictly constant. At efficiency <code>e &lt; 1</code>, however, elapsed time stretches to <code>T<sub>1</sub> / (G · e)</code> and billed GPU-hours inflate by <code>1 / e</code>. Dropping efficiency to <b>80%</b> on an 8-GPU node trims wall-clock time from 83.33 hours to 13.02 hours, yet adds an immediate <b>25% surcharge</b> to the bill ($260.42 vs. $208.33).</p>",
                "<p>Keeping efficiency high at hundreds or thousands of GPUs requires layering memory sharding with overlap-heavy parallelism. <a href=\"#ref-1910.02054\">ZeRO</a> eliminated redundant optimizer, gradient, and parameter replicas across data-parallel ranks, demonstrating super-linear scaling past <b>100B parameters on 400 GPUs</b> at 15 PFLOPs (an 8× jump in model size and 10× gain in throughput over prior baselines). <a href=\"#ref-2104.04473\">Megatron-LM</a> composed 3D parallelism—intra-node tensor parallelism over NVLink, interleaved pipeline parallelism across nodes, and data parallelism—sustaining <b>502 PFLOP/s across 3,072 GPUs (52% of theoretical peak)</b> on a 1T-parameter model. PyTorch-native <a href=\"#ref-2410.06511\">TorchTitan</a> stacks composable 1D/2D/3D parallelism with Float8 and SymmetricMemory on Llama 3.1, measuring <b>+65.08%</b> speedup on 128 H100s (8B), <b>+12.59%</b> on 256 H100s (70B), and <b>+30%</b> on 512 H100s (405B) over tuned baselines.</p>",
                "<p>Once clusters pass ten thousand accelerators, hardware failure overtakes kernel tuning as the primary operational loop. During a <b>54-day snapshot</b> of pretraining <a href=\"#ref-2407.21783\">Llama 3 405B on 16,384 H100s</a>, Meta recorded <b>419 unexpected interruptions</b>—<b>7.8 per day</b>, or one roughly every three hours—with <b>78%</b> caused by confirmed or suspected hardware faults (GPUs, HBM3, NVLink, NICs, and hosts). Automated fault isolation and rapid checkpoint recovery were mandatory just to preserve <b>&gt;90% effective training time</b>. By contrast, <a href=\"#ref-2412.19437\">DeepSeek-V3</a> ran on <b>2,048 H800s</b> with FP8 and DualPipe communication-computation overlap, completing 14.8T tokens in <b>2,664K GPU-hours</b> of pretraining + <b>119K</b> for context extension + <b>5K</b> for post-training (<b>2.788M H800-hrs</b> total, <b>$5.576M</b> at $2/hr) with zero irrecoverable loss spikes or rollbacks.</p>",
                "<p>Even the assumption that all accelerators must live behind one InfiniBand fabric is now contested. <a href=\"#ref-2311.08105\">DiLoCo</a> replaces per-step gradient all-reduce with hundreds of local AdamW inner steps synchronized via outer Nesterov momentum, matching fully synchronous training across <b>8 worker islands while communicating 500× less</b> and tolerating nodes joining or dropping mid-run.</p>",
            ],
            formula="Hours = Work ÷ (400 TF/s × GPUs × Efficiency × 3,600)   &nbsp;·&nbsp;   Bill = GPUs × Hours × $2.50",
            aside=(
                "Derivation: why 80% scaling efficiency adds 25% to the invoice",
                [
                    "Let <code>T<sub>1</sub> = Work ÷ (R<sub>1</sub> × 3,600)</code> be the single-GPU runtime at sustained rate <code>R<sub>1</sub></code>. For <code>120 × 10<sup>18</sup></code> FLOPs at <code>400 TF/s</code>, <code>T<sub>1</sub> = 83.333 hours</code> ($208.33 at $2.50/hr).",
                    "On <code>G</code> GPUs with scaling efficiency <code>e ∈ (0, 1]</code>, aggregate throughput is <code>G · e · R<sub>1</sub></code>, so wall-clock duration is <code>T<sub>G</sub> = T<sub>1</sub> / (G · e)</code>. Billed GPU-hours equal <code>G × T<sub>G</sub> = T<sub>1</sub> / e</code>—independent of <code>G</code>, but strictly proportional to <code>1 / e</code>. At <code>e = 0.80</code>, <code>1 / 0.80 = 1.25</code> (+25% cost); at congested <code>e = 0.60</code>, <code>1 / 0.60 = 1.667</code> (+66.7% cost).",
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
                summary="Must frontier pretraining live inside a single tightly coupled NVLink/InfiniBand fabric, or can infrequent-sync optimizers stitch together smaller regional clusters?",
                positions=[
                    (
                        "Tightly coupled synchronous fabrics",
                        "Exact synchronous step semantics with 3D parallelism (<a href=\"#ref-2104.04473\">Megatron-LM</a>, <a href=\"#ref-2410.06511\">TorchTitan</a>) and fine-grained communication overlap (<a href=\"#ref-2412.19437\">DeepSeek-V3</a>) remain the only proven path to 405B–1T+ frontier runs (<a href=\"#ref-2407.21783\">Llama 3</a>) without convergence lag.",
                        ["2104.04473", "2410.06511", "2407.21783", "2412.19437"],
                    ),
                    (
                        "Low-communication federated islands",
                        "Single-site power caps and 7.8/day hardware faults push scaling toward multi-site islands. <a href=\"#ref-2311.08105\">DiLoCo</a> cuts inter-island traffic <b>500×</b> while matching synchronous C4 loss and absorbing elastic node failures without halting the global step.",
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
            limits="Fixes work at 120×10¹⁸ FLOPs, single-GPU sustained rate at 400 TF/s, and illustrative rental at $2.50/GPU-hr. <b>Check:</b> 1 GPU takes 83.33 h ($208.33); 8 GPUs at 80% finish in 13.02 h ($260.42), still missing the 10-hour deadline.",
        ),
        dict(
            key="repeat",
            toc="The 4-epoch cliff",
            kicker="Data-constrained scaling",
            title="When does rereading your corpus stop paying off?",
            jump_label="Plot multi-epoch token decay",
            tool_title="Multi-Epoch Effective Token Decay",
            aria="Curve plotting processed training tokens versus Muennighoff effective unique tokens showing diminishing returns past 4 epochs",
            fig_size="t",
            primary_aid="2305.16264",
            prose=[
                "<p>Raw web crawls look vast until you filter them. <a href=\"#ref-2402.00159\">Dolma</a> opened a <b>3T-token</b> multi-domain English corpus and curation toolkit; <a href=\"#ref-2406.17557\">FineWeb</a> distilled 96 Common Crawl snapshots down to <b>15T tokens</b> and carved out <b>1.3T tokens</b> of educational text in <b>FineWeb-Edu</b>; <a href=\"#ref-2406.11794\">DataComp-LM (DCLM)</a> started from <b>240T raw Common Crawl tokens</b> and used model-based filtering to build DCLM-Baseline, letting a 7B model hit <b>64% 5-shot MMLU in 2.6T tokens</b> (+6.6 points over MAP-Neo at 40% less compute, and matching Llama 3 8B's 66% at <b>6.6× less compute</b>). <a href=\"#ref-2505.05427\">Ultra-FineWeb</a> tightens fastText verification further to roughly <b>1T English + 120B Chinese tokens</b>.</p>",
                "<p>Aggressive filtering creates an immediate horizon problem: discarding 90% of Common Crawl leaves too few unique tokens for a 15T–36T run. <a href=\"#ref-2412.02595\">Nemotron-CC</a> tackled this trade-off with classifier ensembling, lighter heuristic pruning, and synthetic rephrasing—yielding <b>6.3T tokens</b> with <b>4× more unique real tokens than DCLM</b>. On a 1T-token 8B run its high-quality slice beat DCLM by <b>+5.6 MMLU</b>, and feeding 7.2T Nemotron-CC tokens into a 15T-token 8B run beat Llama 3.1 8B by <b>+5 on MMLU</b> and <b>+3.1 on ARC-Challenge</b>.</p>",
                "<p>Whenever compute outpaces fresh text, teams must repeat epochs. A second pass burns the exact same GPU-hours as the first, so how much signal survives? <a href=\"#ref-2305.16264\">Muennighoff et al.</a> ran <b>400 data-constrained experiments</b> up to 9B parameters and 900B tokens and found a crisp empirical law: repeating deduplicated text up to <b>~4 epochs</b> matches fresh tokens with negligible loss penalty, after which additional passes decay exponentially toward an asymptote <code>U · (1 + R<sub>D</sub>*)</code> with <code>R<sub>D</sub>* ≈ 15</code>.</p>",
                "<p>Recent 2025–2026 scaling studies show that standard hyperparameters leave substantial signal trapped in limited data. <a href=\"#ref-2509.14786\">Kim et al. (Pre-training under infinite compute)</a> proved that naive multi-epoch scaling overfits, whereas raising weight decay <b>30× above standard practice</b> plus ensembling independent runs reaches a 200M-token loss asymptote using <b>5.17× less data</b>—and distilling into an 8× smaller student retains <b>83%</b> of the ensemble gain (reaching <b>17.5× data efficiency</b> on math mid-training). Complementing that, <a href=\"#ref-2605.01640\">Lovelace et al. (Prescriptive Scaling Laws for Data Constrained Training)</a> isolated repetition overfitting in a single additive penalty term and showed strong weight decay (<code>λ = 1.0</code>) cuts that overfitting coefficient by <b>~70%</b>—while proving that past a critical threshold, extra compute buys more loss reduction in model capacity than in additional epochs.</p>",
                "<p>Synthetic text is the obvious escape hatch, but only if grounded. <a href=\"#ref-2305.17493\">Shumailov et al.</a> proved that training recursively on uncurated model outputs induces <b>Model Collapse</b>, irreversibly erasing the tails of the true distribution. Yet <a href=\"#ref-2412.08905\">Phi-4 (14B)</a> wove curated synthetic data throughout pretraining and surpassed its GPT-4 teacher on STEM reasoning, and modern open runs (<a href=\"#ref-2501.00656\">OLMo 2</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) reserve synthetic textbooks, math, and code for late-stage annealing while learning rate decays to zero.</p>",
            ],
            formula="Passes = D ÷ U   &nbsp;·&nbsp;   D<sub>eff</sub> = U + U · R<sub>D</sub>* · (1 − e<sup>−(Passes − 1) / R<sub>D</sub>*</sup>)",
            aside=(
                "Derivation: marginal value of epoch k under Muennighoff decay",
                [
                    "Differentiating <code>D<sub>eff</sub>(E) = U · [1 + R<sub>D</sub>* · (1 − e<sup>−(E−1)/R<sub>D</sub>*</sup>)]</code> with respect to epoch count <code>E ≥ 1</code> gives the marginal effective-token yield per additional pass: <code>dD<sub>eff</sub>/dE = U · e<sup>−(E−1)/R<sub>D</sub>*</sup></code>.",
                    "At Muennighoff's web-text fit (<code>R<sub>D</sub>* = 15</code>), epoch 1 delivers <b>100%</b> fresh value, epoch 4 delivers <code>e<sup>−3/15</sup> = 81.9%</code>, epoch 8 delivers <code>62.7%</code>, and epoch 20 delivers just <code>28.2%</code>. Under a conservative looser-dedup regime (<code>R<sub>D</sub>* = 4</code>), epoch 4 drops to <code>47.2%</code> and epoch 8 to <code>17.4%</code>—explaining why rephrasing, strong weight decay (<code>λ = 1.0</code>), or larger models beat blind repetition.",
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
                summary="Can synthetic generation break the human-text ceiling indefinitely, or does model-generated data inevitably erode tail knowledge?",
                positions=[
                    (
                        "Recursive collapse risk is fundamental",
                        "<a href=\"#ref-2305.17493\">Shumailov et al.</a> proved mathematically and empirically across VAEs, GMMs, and LLMs that recursive training on generated data causes irreversible tail erasure—making genuine human web traces irreplaceable as synthetic text floods the internet.",
                        ["2305.17493"],
                    ),
                    (
                        "Grounded & rephrased synthetic data beats raw web",
                        "<a href=\"#ref-2412.08905\">Phi-4</a> (14B) integrated synthetic pretraining data to surpass its GPT-4 teacher on STEM QA, and <a href=\"#ref-2412.02595\">Nemotron-CC</a> used synthetic rephrasing over real Common Crawl documents to beat Llama 3.1 8B at 15T scale—arguing collapse only strikes ungrounded, closed-loop replacement.",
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
            limits="Counts exposures on a fixed corpus size and plots Muennighoff et al.'s saturating effective-token model (R<sub>D</sub>* = 15 vs. conservative 4). Actual generalization always requires held-out validation loss. <b>Check:</b> at 5B unique tokens and 20B total tokens, passes = 4.0; halving U to 2.5B pushes passes to 8.0.",
        ),
        dict(
            key="anatomy",
            toc="Dense vs. MoE",
            kicker="Anatomy of a parameter",
            title="Where do the weights actually live inside a Transformer?",
            jump_label="Inspect parameter anatomy and MoE sparsity",
            tool_title="Transformer Parameter & Sparsity Breakdown",
            aria="Stacked breakdown of embedding, attention, and MLP weights plus active versus total parameters for dense and MoE models",
            fig_size="t",
            primary_aid="2412.19437",
            prose=[
                "<p>Open the hood of a modern dense decoder-only Transformer (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>: RMSNorm + RoPE + GQA + SwiGLU) and count where the parameters actually sit. Each layer of hidden width <code>d</code>, GQA sharing ratio <code>g = n<sub>q</sub> / n<sub>kv</sub></code>, and SwiGLU width <code>d<sub>ff</sub> = (8/3)d</code> allocates <code>2 d<sup>2</sup> (1 + 1/g)</code> weights to attention and <code>3 d · d<sub>ff</sub> = 8 d<sup>2</sup></code> weights to the MLP. At standard GQA-4 (<code>g = 4</code>), attention takes <b>2.5 d<sup>2</sup> (23.8%)</b> and the MLP takes <b>8.0 d<sup>2</sup> (76.2%)</b>—about <b>10.5 d<sup>2</sup></b> per layer, down from 12 d<sup>2</sup> in classic MHA.</p>",
                "<p>Outside the repeated blocks sits the vocabulary table: <code>V · d</code> weights when input and output embeddings are tied, or <code>2 · V · d</code> when untied. That single matrix changes character dramatically with scale. In a <b>124M nano model</b> (<code>L = 12, d = 768, V = 50,304</code> tied), embeddings eat <b>38.6M parameters (31.1%)</b> of the entire network. In <b>Llama 3 8B</b> (<code>V = 128k</code> untied), embeddings still consume <b>1.05B (~13%)</b>; by <b>Llama 3 70B</b> (<code>L = 80, d = 8,192</code>), embeddings shrink to <b>2.1B (3%)</b> while Transformer layers hold 97%.</p>",
                "<p><b>Mixture-of-Experts (MoE)</b> breaks the rigid one-to-one tie between stored knowledge and per-token FLOPs by replacing each dense MLP with dozens or hundreds of routed expert MLPs, only a few of which fire on any token. <a href=\"#ref-2402.07871\">Krajewski, Ludziejewski et al. (Scaling Laws for Fine-Grained MoE)</a> formalized <b>granularity</b>—splitting experts finer than a standard dense FFN—and proved that matching expert size to a dense FFN is suboptimal at almost every compute budget. Fine-grained MoE models consistently outperform dense Transformers, and the efficiency gap <b>widens as model size and compute grow</b>.</p>",
                "<p>Frontier open-weight models rode that law aggressively. <a href=\"#ref-2412.19437\">DeepSeek-V3</a> packs <b>671B total parameters</b> across 256 fine-grained routed experts plus 1 shared expert per layer, activating just <b>37B parameters per token (5.5%, 18× sparsity)</b> while adding auxiliary-loss-free load balancing and Multi-Token Prediction. <a href=\"#ref-2507.20534\">Kimi K2</a> pushed sparsity to <b>1,000B total / 32B active (3.2%, 31× sparsity)</b> across 15.5T tokens with <b>MuonClip (QK-clip)</b> and zero loss spikes. <a href=\"#ref-2505.09388\">Qwen3-235B-A22B</a> activates <b>22B of 235B parameters (9.4%)</b>, bringing MoE sparsity into mid-tier serving budgets.</p>",
                "<p>Sparsity is not free in memory. Because <code>C ≈ 6 N<sub>active</sub> D</code> shrinks with active weights while HBM capacity scales with <code>N<sub>total</sub></code>, a 671B–1,000B MoE still occupies <b>1.34–2.0 TB in BF16</b> for weights alone before optimizer states or KV caches. That memory pressure—and the all-to-all expert dispatch overhead across GPUs—is precisely why frontier MoE runs pair extreme sparsity with <b>native FP8 weights</b> (Part 5).</p>",
            ],
            formula="N<sub>layer</sub> ≈ 2 d²(1 + 1/g) + 3 d · d<sub>ff</sub>   &nbsp;·&nbsp;   N<sub>active</sub> = N<sub>emb</sub> + L · (N<sub>attn</sub> + N<sub>mlp,active</sub>)",
            aside=(
                "Derivation: why SwiGLU uses d_ff ≈ (8/3)d instead of 4d",
                [
                    "Classic ReLU/GELU Transformers used two MLP projections of shapes <code>d × 4d</code> and <code>4d × d</code>, totaling <code>8 d²</code> weights per layer.",
                    "SwiGLU introduces a third gating projection (<code>W<sub>gate</sub>, W<sub>up</sub>, W<sub>down</sub></code>). Setting <code>d<sub>ff</sub> = (8/3) d</code> (rounded to a hardware-friendly multiple of 128 or 256) keeps total MLP parameters and FLOPs identical to classic MLPs because <code>3 × d × (8/3) d = 8 d²</code>. Under MoE sparsity factor <code>S</code>, total layer MLP weights become <code>S · 8 d²</code> while active FLOPs stay fixed at <code>8 d²</code>.",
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
                summary="When does the pretraining FLOP advantage of MoE outweigh its multi-node VRAM footprint and routing complexity?",
                positions=[
                    (
                        "Fine-grained MoE wins at scale",
                        "<a href=\"#ref-2402.07871\">Krajewski et al.</a> proved the efficiency advantage of fine-grained MoE widens with compute, validated by <a href=\"#ref-2412.19437\">DeepSeek-V3</a> ($5.58M for 671B/37B) and <a href=\"#ref-2507.20534\">Kimi K2</a> (1T/32B) hitting frontier quality at a fraction of dense FLOPs.",
                        ["2402.07871", "2412.19437", "2507.20534"],
                    ),
                    (
                        "Dense models still dominate memory-bound & edge serving",
                        "For single-GPU, laptop, and small-batch deployments, total weight memory sets hardware cost. Overtrained dense checkpoints (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) avoid all-to-all communication, load-balancing failure modes, and multi-node HBM requirements.",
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
            limits="Models a GQA-4 SwiGLU decoder with d<sub>ff</sub> = 8/3 d and V = 128k untied (50k tied when d ≤ 1,024). Sparsity multiplies routed MLP weights while keeping active compute fixed. <b>Check:</b> at d=4,096, L=32, 1× dense, active = total ≈ 6.69B; switch to 18× MoE (d=7,168, L=60) to see active = 34.21B while total weights leap to 453.5B.",
        ),
        dict(
            key="precision",
            toc="Precision scaling",
            kicker="Precision scaling & low-bit pretraining",
            title="When does a bigger low-bit model beat a smaller BF16 one?",
            jump_label="Explore precision-aware effective parameters",
            tool_title="Precision-Aware Effective Parameter Curve",
            aria="Chart plotting effective parameter count against bit-width from 4-bit to 16-bit at matched bit-compute budget, with BF16, FP8, and NVFP4 operating points",
            fig_size="t",
            primary_aid="2411.04330",
            prose=[
                "<p>Standard scaling laws treat every parameter as an exact real number. Real silicon bills you by the bit. On an NVIDIA H100 SXM, dropping matrix-multiply operands from <b>BF16 (16-bit)</b> to <b>FP8 (8-bit)</b> doubles dense peak throughput from <b>989 to 1,979 TFLOPs/s</b> and halves weight bytes; on Blackwell B200, peak dense throughput jumps from <b>2,250 TF/s (BF16)</b> to <b>4,500 TF/s (FP8)</b> and roughly <b>9,000 TF/s (FP4)</b>. The question is how much representational capacity each dropped bit costs.</p>",
                "<p><a href=\"#ref-2411.04330\">Kumar et al. (Scaling Laws for Precision)</a> answered that systematically across <b>465+ pretraining runs</b> (validated up to 1.7B parameters and 26B tokens). They showed that training in lower precision <code>P</code> acts as a smooth discount on a network's <b>effective parameter count</b>: <code>N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)</code>. Because bit-weighted compute scales linearly with <code>P</code> while <code>N<sub>eff</sub></code> saturates rapidly above 6–8 bits, halving bit-width from 16-bit BF16 to 8-bit FP8 lets you <b>double parameter count at the exact same bit-FLOP budget</b>—preserving ~98% fidelity per weight for nearly <b>2× the effective capacity</b>.</p>",
                "<p>That same unified law exposed a hidden cliff for aggressive overtraining. <a href=\"#ref-2411.04330\">Kumar et al.</a> found that post-training quantization degradation grows monotonically with tokens per parameter (<code>D / N</code>): as a fixed-size model absorbs trillions of tokens, its weights become denser and less tolerant of rounding noise, eventually reaching a critical data budget where <b>more pretraining tokens make the quantized model worse</b>. Long-horizon low-bit training has its own traps: <a href=\"#ref-2409.12517\">Fishman et al.</a> trained 7B FP8 models out to <b>2 trillion tokens</b> (20× longer than prior studies) and caught late-onset divergence caused by SwiGLU weight alignment amplifying activation outliers—solved with <b>Smooth-SwiGLU</b> to preserve BF16 accuracy at <b>~34% higher throughput</b>.</p>",
                "<p>Production FP8 proved out at frontier scale in <a href=\"#ref-2412.19437\">DeepSeek-V3</a>. Rather than quantizing whole tensors coarsely, DeepSeek-V3 applied fine-grained block scaling (<code>1×128</code> tiles for activations and <code>128×128</code> blocks for weights) paired with high-precision FP32 accumulation and BF16 master states, training <b>671B total parameters across 14.8T tokens</b> in <b>2.664M H800-hours</b> ($5.33M pretraining) without a single irrecoverable loss spike.</p>",
                "<p>Pushing all the way to 4-bit pretraining narrows the margin further. <a href=\"#ref-2505.19115\">Chmiel et al. (FP4 All the Way)</a> demonstrated the first fully quantized <b>FP4</b> pretraining of a <b>7B model up to 200B tokens</b> on 256 Gaudi2 accelerators using <b>NVFP4</b>—blocks of 16 E2M1 elements sharing an E4M3 scale factor—with round-to-nearest in the forward pass and <b>stochastic rounding</b> in backward and update passes. Crucially, they derived an exact failure threshold: quantized training degrades once the <b>gradient norm falls below √3 times the quantization noise</b>, explaining why FP4 runs often switch back to higher precision during late learning-rate annealing.</p>",
            ],
            formula="N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)   &nbsp;·&nbsp;   C<sub>BF16-eq</sub> = 6 · N · D · (P ÷ 16)",
            aside=(
                "Derivation: why FP8 beats BF16 at matched bit-compute (and when FP4 breaks)",
                [
                    "Hold bit-weighted training compute <code>C<sub>bit</sub> ∝ N · D · P</code> fixed (with illustrative <code>γ = 2.0</code> bits in Kumar et al.'s effective-parameter law). Starting from an <b>8B BF16</b> model (<code>P = 16</code>, <code>D = 1.0T</code>), <code>N<sub>eff</sub> = 8 × (1 − e<sup>−8</sup>) = 7.997B</code> and <code>C<sub>BF16-eq</sub> = 4.80 × 10<sup>22</sup></code> FLOPs.",
                    "Cutting precision to <b>FP8</b> (<code>P = 8</code>) frees 2× the bit-budget, allowing <b>16B parameters</b> on the same <code>1.0T</code> tokens and same <code>16.0 GB</code> weight memory: <code>N<sub>eff</sub> = 16 × (1 − e<sup>−4</sup>) = 15.707B</code>—a <b>1.96× jump</b> in effective parameters while halving <code>D / N</code> from 125× to 62.5×. Cutting further to <b>FP4</b> (<code>P = 4</code>) allows 32B parameters (<code>N<sub>eff</sub> = 27.67B</code>, 86.5% retention/weight), but only if fine-grained block scaling (NVFP4) and stochastic rounding keep gradient norms above the <code>√3 × quantization noise</code> floor identified by Chmiel et al.",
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
                summary="Does NVFP4 microscaling make 4-bit pretraining a universal drop-in for Blackwell clusters, or do overtraining density and late-annealing gradient noise keep FP8/BF16 indispensable?",
                positions=[
                    (
                        "FP4 + microscaling is the next training standard",
                        "<a href=\"#ref-2505.19115\">Chmiel et al.</a> matched BF16 on a 7B/200B-token run using NVFP4 (block-16 E2M1 + E4M3 scale) and stochastic rounding, unlocking 2× hardware math over FP8 and 4× over BF16 on Blackwell silicon.",
                        ["2505.19115"],
                    ),
                    (
                        "FP8/BF16 hybrids remain safer at 10T+ overtraining",
                        "<a href=\"#ref-2411.04330\">Kumar et al.</a> showed precision loss escalates sharply at high <code>D / N</code>, <a href=\"#ref-2409.12517\">Fishman et al.</a> showed instabilities can stay hidden until trillions of tokens, and even <a href=\"#ref-2505.19115\">Chmiel et al.</a>'s <code>√3</code> gradient-noise floor warns that late-stage low-LR annealing still demands higher precision.",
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
            limits="Uses the Kumar et al. (2024) effective-parameter form N<sub>eff</sub> = N · (1 − e<sup>−P/γ</sup>) with illustrative sensitivity constant γ = 2.0 bits, linear bit-compute scaling C<sub>BF16-eq</sub> = 6 N D · (P/16), and weight memory N · (P/8). Ignores FP32 master weights, microscaling scale-factor metadata (~0.5 bit/elem in NVFP4), and optimizer-state precision. <b>Check:</b> default 8B × 1.0T in BF16 (16-bit) gives N<sub>eff</sub> = 8.00B (7.997B) at 4.80×10²² BF16-eq FLOPs; click 'FP8 @ same bit-FLOPs (16B)' to hold bit-compute and weight GB fixed while lifting N<sub>eff</sub> to 15.71B (+96.4%).",
        ),
    ],
    debates=[
        dict(
            title="Chinchilla compute-optimality vs. inference-optimal overtraining",
            question="Should a fixed compute budget train a larger model near 20 tokens/parameter, or overtrain a compact model 100×–300× past Chinchilla?",
            sides=[
                (
                    "Compute-optimal capacity",
                    "Minimizes validation loss per pretraining FLOP (<a href=\"#ref-2203.15556\">Chinchilla</a>), avoids diminishing token returns at extreme ratios (<a href=\"#ref-2401.00448\">Sardana et al.</a>), and preserves headroom against post-training quantization loss (<a href=\"#ref-2411.04330\">Kumar et al.</a>).",
                    ["2203.15556", "2411.04330"],
                ),
                (
                    "Overtraining for deployment economics",
                    "Serving dominates lifecycle spend past ~1B queries (<a href=\"#ref-2401.00448\">Sardana et al.</a>); compact overtrained models like <a href=\"#ref-2407.21783\">Llama 3 8B</a> (1,950×), <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> (6,470×), and <a href=\"#ref-2505.09388\">Qwen3</a> (36T) cut inference FLOPs and VRAM by an order of magnitude.",
                    ["2401.00448", "2407.21783", "2502.02737", "2505.09388"],
                ),
            ],
        ),
        dict(
            title="Synthetic data scaling vs. Model Collapse",
            question="Can synthetic text generation extend pretraining past the public human web, or does recursive self-training destroy distribution tails?",
            sides=[
                (
                    "Tail collapse under recursion",
                    "<a href=\"#ref-2305.17493\">Shumailov et al.</a> showed that feeding uncurated model generations back into training irreversibly erases low-probability tails—threatening future web crawls as synthetic text proliferates.",
                    ["2305.17493"],
                ),
                (
                    "Curated & rephrased synthetic gains",
                    "<a href=\"#ref-2412.08905\">Phi-4</a> surpassed its GPT-4 teacher on STEM benchmarks via synthetic pretraining curricula, and <a href=\"#ref-2412.02595\">Nemotron-CC</a> used synthetic rephrasing of real crawl documents to expand usable horizons 4× past DCLM.",
                    ["2412.08905", "2412.02595"],
                ),
            ],
        ),
        dict(
            title="Native FP4/sub-8-bit pretraining vs. FP8/BF16 stability",
            question="Can 4-bit floating-point training scale cleanly to 10T+ tokens, or do outlier amplification and gradient-noise floors keep FP8/BF16 mandatory?",
            sides=[
                (
                    "Fully quantized FP4 scaling",
                    "<a href=\"#ref-2505.19115\">FP4 All the Way</a> trained a 7B model to 200B tokens at BF16 parity using NVFP4 block-16 scaling and stochastic rounding, matching <a href=\"#ref-2411.04330\">Kumar et al.</a>'s prediction that bigger low-bit models win on compute.",
                    ["2505.19115", "2411.04330"],
                ),
                (
                    "Long-horizon stability favors FP8/BF16",
                    "<a href=\"#ref-2409.12517\">Fishman et al.</a> uncovered SwiGLU outlier instabilities only after trillions of FP8 tokens; <a href=\"#ref-2411.04330\">Kumar et al.</a> proved quantization hurts more at high <code>D/N</code>; <a href=\"#ref-2412.19437\">DeepSeek-V3</a> still kept master states and accumulations in high precision.",
                    ["2409.12517", "2411.04330", "2412.19437"],
                ),
            ],
        ),
        dict(
            title="Fully open pretraining recipes vs. weights-only & gated releases",
            question="How much of a pretraining stack—raw data, filtering code, intermediate checkpoints, and ablations—must be public for scaling science to remain reproducible?",
            sides=[
                (
                    "Full-lifecycle open science",
                    "Projects like <a href=\"#ref-2402.00159\">Dolma</a>, <a href=\"#ref-2406.17557\">FineWeb</a>, <a href=\"#ref-2406.11794\">DCLM</a>, <a href=\"#ref-2501.00656\">OLMo 2</a>, and <a href=\"#ref-2512.13961\">Olmo 3</a> release data, filtering code, and thousands of checkpoints—making controlled data-mixing and scaling-law ablations verifiable by independent labs.",
                    ["2402.00159", "2406.17557", "2406.11794", "2501.00656", "2512.13961"],
                ),
                (
                    "Weights-only frontier releases",
                    "Frontier open-weight teams (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2412.19437\">DeepSeek-V3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2507.20534\">Kimi K2</a>) publish architecture and systems reports plus downloadable weights, while withholding proprietary corpora and curation pipelines for legal and competitive reasons.",
                    ["2407.21783", "2412.19437", "2505.09388", "2507.20534"],
                ),
            ],
        ),
    ],
    takeaway="One FLOP ledger links every pretraining trade-off: active parameters versus tokens (6ND), GPU count versus scaling-efficiency tax (1/e), corpus size versus multi-epoch decay past four passes, stored experts versus active compute in MoE, and bit-width versus effective parameter count in FP8 and FP4. Because training is paid once while serving runs across billions of queries, modern open labs overtrain compact dense or ultra-sparse MoE architectures in low precision, aggressively filter and rephrase web data, and verify every recipe change on untouched held-out text at matched compute.",
    quiz=[
        (
            "A 1B model gets 20B tokens. At the same 6ND compute, what does a 4B model get?",
            ["5B tokens", "10B tokens", "80B tokens"],
            0,
            "Four times the active parameters leave one quarter of the tokens under C ≈ 6ND (5B tokens, or 1.25 tokens/param).",
        ),
        (
            "Eight GPUs finish a job in 13.02 hours at 80% scaling efficiency (vs. 83.33 hours on 1 GPU). How much more total GPU-time did you pay for?",
            ["0% (same GPU-hours)", "20% more GPU-hours", "25% more GPU-hours"],
            2,
            "Billed GPU-hours scale as 1 / e. At 80% efficiency, 1 / 0.80 = 1.25 (104.17 vs. 83.33 GPU-hours, a 25% surcharge).",
        ),
        (
            "You run five passes over 4B deduplicated tokens (20B processed). How much unique text did the model see?",
            ["20B unique tokens", "4B unique tokens", "16B unique tokens"],
            1,
            "The GPUs processed 20B token positions, but repetition leaves the underlying 4B unique tokens unchanged—and pass 5 sits past the ~4-epoch near-lossless knee.",
        ),
        (
            "DeepSeek-V3 holds 671B total parameters and activates 37B per token across 14.8T tokens. Which parameter count enters C ≈ 6ND?",
            ["671B total parameters", "37B active parameters", "The average (354B)"],
            1,
            "Per-token FLOPs scale with active parameters (6 × 37B × 14.8T ≈ 3.3 × 10²⁴ FLOPs), whereas HBM weight capacity scales with all 671B stored parameters.",
        ),
        (
            "Under Kumar et al.'s effective-parameter law (γ = 2.0), switching from 8B in BF16 (16-bit) to 16B in FP8 (8-bit) at the same bit-compute budget changes N_eff from 8.00B to roughly what?",
            ["8.00B (precision loss cancels the 2× size)", "15.71B (~1.96× effective capacity)", "31.4B (~4× effective capacity)"],
            1,
            "At P = 8 bits, 1 − e^(−8/2) = 98.17% retention per weight. Doubling N from 8B to 16B at the same bit-FLOPs lifts N_eff to 16 × 0.9817 = 15.71B.",
        ),
    ],
    timeline=[
        ("2019–21", "ZeRO & 3D Megatron-LM (1910.02054, 2104.04473)", "Eliminated optimizer-state redundancy and composed tensor, interleaved pipeline, and data parallelism to sustain 52% peak on 3,072 GPUs for a 1T model."),
        ("2020", "Kaplan Scaling Laws (2001.08361)", "Established power-law loss scaling over 7+ orders of magnitude and 6ND FLOP accounting, initially favoring larger models stopped before convergence."),
        ("2022", "Chinchilla (2203.15556)", "Trained 400+ models with matched decay schedules to prove compute-optimal scaling grows parameters and tokens equally (~20 tokens/param; 67.5% MMLU at 70B)."),
        ("2023", "Data-Constrained, Model Collapse & DiLoCo (2305.16264, 2305.17493, 2311.08105)", "Bound lossless data reuse near ~4 epochs, formalized recursive Model Collapse on uncurated synthetic text, and demonstrated 500× lower communication across islands."),
        ("2024", "Inference-Optimal Scaling, Open Corpora & Fine-Grained MoE (2401.00448, 2402.07871, 2406.11794, 2406.17557, 2407.21783)", "Formalized overtraining for serving, scaled FineWeb (15T) and DCLM (6.6× compute efficiency), proved fine-grained MoE wins widen with scale, and logged 419 interruptions across 16K H100s on Llama 3 405B."),
        ("2024–25", "Precision Scaling, FP8 Frontier MoE & Extreme Overtraining (2411.04330, 2412.19437, 2502.02737, 2505.09388, 2505.19115, 2507.20534)", "Kumar et al. unified precision scaling laws; DeepSeek-V3 trained 671B/37B in FP8 for $5.58M; SmolLM2 hit 6,470×; Qwen3 reached 36T tokens; NVFP4 trained 7B to 200B; Kimi K2 scaled 1T/32B with zero spikes."),
        ("2025–26", "Infinite-Compute Regularization, Olmo 3 & Prescriptive Laws (2509.14786, 2512.13961, 2605.01640)", "30× weight decay + ensembling cut data needs 5.17×; Olmo 3 opened full pretrain-to-RL lifecycles; prescriptive data-constrained laws showed strong weight decay cuts repetition overfitting ~70%."),
    ],
    open_questions=[
        ("Where does the overtraining vs. quantization cliff land at 100B+ scale?", "Kumar et al. proved low-bit degradation grows with D/N up to 1.7B models; mapping the exact critical token horizon for 70B dense and 671B MoE checkpoints remains open."),
        ("How far can grounded synthetic rewrites push the 4-epoch wall?", "Nemotron-CC and Phi-4 avoid Shumailov-style collapse via real-web rephrasing and STEM synthesis, yet measuring when synthetic diversity saturates across open-ended domains lacks a crisp law."),
        ("What is the practical MoE sparsity floor?", "Active parameter shares fell from 25% (Mixtral) to 5.5% (DeepSeek-V3) to 3.2% (Kimi K2); all-to-all dispatch latency and multi-node HBM capacity will dictate whether 1% active MoEs are viable."),
        ("Can low-communication island training match synchronous frontier runs?", "DiLoCo cuts inter-island traffic 500× on 8 workers; proving zero quality gap on 32B–671B MoEs across multi-trillion tokens is an active systems frontier."),
        ("Does strong regularization generalize from 200M-token regimes to 15T corpora?", "30× weight decay and λ=1.0 cut repetition overfitting ~70% in data-constrained studies (2509.14786, 2605.01640); verifying the same asymptote gains at trillion-token scale is still ahead."),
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
    check="Recalculated all 5 interactive lab models—6ND iso-FLOP trade-off, 80% cluster scaling surcharge (1/e), Muennighoff multi-epoch decay (R_D*=15 vs 4), SwiGLU/GQA dense vs. 18× MoE parameter anatomy, and Kumar et al. precision-aware effective parameters (γ=2.0) at matched bit-FLOPs—against independent Python checks, and verified all 28 arXiv IDs against papers.json. Cloud GPU rates are illustrative.",
    revisions=[
        ("2026-12-23", "Expanded to 5 deep Parts (adding Part 5: Precision Scaling & Low-Bit Pretraining with Kumar et al., DeepSeek-V3 FP8, and NVFP4), 5 prose paragraphs per Part, per-part and guide-level scientific debates, 5 quick estimates, and 28 verified arXiv citations."),
        ("2026-12-22", "Upgraded to full interactive field guide with opening micro-lab, frontier budget blueprint, 4 responsive SVG labs (adding Dense vs. MoE parameter anatomy), derivations, timeline, open questions, and 18 arXiv citations."),
        ("2026-12-22", "Initial interactive launch: held compute work fixed in the budget experiment and removed the earlier calculator's 4.5× default combined multiplier."),
    ],
)
