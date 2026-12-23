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
    summary="Trade model size against tokens, budget real GPU clusters, find the 4-epoch cliff, unpack dense vs. MoE weights, and model low-bit scaling.",
    lead="Pretraining looks opaque until you put it on a ledger. Five numbers govern every run, from a weekend 124M test to a trillion-weight MoE. You pay 6 FLOPs per active weight per token. Real clusters lose speed to idle math units and chip faults. Repeating text fades past four passes. Sparse routing splits stored weights from per-token FLOPs. Low-bit math trades bit width for more effective weights.",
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
        explain="Holds compute fixed at 1.2 × 10²⁰ FLOPs via C ≈ 6ND. Omits long-context attention and activation recomputation.",
        stats=[
            ("C ≈ 6ND", "2N forward + 4N backward FLOPs per active parameter per token", ""),
            ("15.6T tok", "Llama 3 pretraining corpus — 1,950× overtrained at 8B scale", "mint"),
            ("419 stops", "unexpected interruptions in 54 days on 16K H100s (78% hardware)", "amber"),
        ],
    ),
    hero=dict(
        toc="Frontier budget",
        aria="Blueprint breakdown of training FLOPs, GPU-hours, and wall-clock time across published open pretraining runs",
        title="What does a real pretraining run cost?",
        intro="Pick a published open model scale, choose your chips and precision, and set realistic cluster MFU. Watch 6ND turn into GPU-hours, wall-clock days, and cloud dollars.",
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
        assumptions="Uses dense peak TFLOPs (no 2:4 sparsity) and C ≈ 6 N<sub>active</sub> D. Assumes illustrative cloud rates of $2.50/H100-hr and $4.50/B200-hr. Excludes R&amp;D ablations, data curation, and restart downtime. Compare DeepSeek-V3's published H800 run: 2,664K pretrain hours, 119K context-extension hours, and 5K post-train hours. That totals 2.788M H800-hrs, or $5.576M at $2/hr.",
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
                "<p>Every dense matrix product <code>y = xW</code> performs two ops per weight: one multiplication and one addition. Each token costs about <b>2N FLOPs</b> in the forward pass and <b>4N FLOPs</b> in the backward pass. Half of that backward work builds activation gradients, and half builds weight gradients. Scale by <code>D</code> training tokens to get the core ledger identity: <b>C ≈ 6 N<sub>active</sub> D</b>. At fixed compute, doubling active weights cuts your token count in half. That also cuts tokens per weight to one quarter.</p>",
                "<p>In 2020, <a href=\"#ref-2001.08361\">Kaplan et al.</a> tracked power-law loss across seven orders of magnitude. They argued that optimal runs should grow model size much faster than token count and stop short of full convergence. Two years later, <a href=\"#ref-2203.15556\">Hoffmann et al. (Chinchilla)</a> trained over <b>400 models</b> from 70M to 16B+ weights on 5B to 500B tokens. They matched each learning-rate decay schedule to its token budget. Parameters and tokens should grow in lockstep near <b>20 tokens per weight</b>. Chinchilla (70B on 1.4T tokens, ~5.88 × 10<sup>23</sup> FLOPs) matched Gopher's compute with 4× more data. It hit <b>67.5% MMLU</b>, beating 280B Gopher by over 7 points.</p>",
                "<p>Almost no deployed open model stops at 20:1 today. <a href=\"#ref-2401.00448\">Sardana et al. (Beyond Chinchilla-Optimal)</a> added serving demand into the scaling math. They tested <b>47 models</b> out to <b>10,000 tokens per weight</b> and saw loss keep falling. You pay for training once. Dense serving costs about <code>2 N</code> FLOPs and <code>2 N</code> HBM weight bytes per output token (in BF16) across billions of queries. An 8B model costs <b>8.75× less per decode token</b> than a 70B model. Serving MFU often trails training MFU by 4×. Under that gap, spending 22% more upfront FLOPs to train 8B on 15T tokens pays back in about <b>266 million 1k-token queries</b>.</p>",
                "<p>Open runs from 2024 to 2026 show this shift in action. <a href=\"#ref-2407.21783\">Llama 3</a> trained on <b>15.6T tokens</b>: <b>38.5×</b> tokens/weight at 405B (~3.8 × 10<sup>25</sup> FLOPs), but <b>1,950×</b> at 8B (97.5× Chinchilla). <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> pushed a small dense model to <b>~11T tokens</b>—<b>6,470×</b> tokens/weight, or <b>323× Chinchilla</b>—using staged FineMath and Stack-Edu mixes. <a href=\"#ref-2505.09388\">Qwen3</a> scaled to <b>36T tokens</b> across 119 languages, hitting <b>1,636×</b> per active weight on Qwen3-235B-A22B. Meanwhile, <a href=\"#ref-2501.00656\">OLMo 2</a> and <a href=\"#ref-2512.13961\">Olmo 3</a> opened the full lifecycle—data, code, and intermediate checkpoints. Olmo 3 ran 5.9T pretraining tokens plus 100B Dolmino mid-training tokens on 7B and 32B dense models so outsiders can audit every step.</p>",
                "<p>Heavy overtraining carries real costs. <a href=\"#ref-2401.00448\">Sardana et al.</a> found that fits made near 20:1 overstate token gains at 1,000×–10,000×. <a href=\"#ref-2411.04330\">Kumar et al.</a> then showed why: high <code>D / N</code> packs more bits into each weight. That makes post-training quantization hurt more. Picking your spot on the iso-FLOP curve ties training budget, lifetime query volume, and target bit width together.</p>",
                "<p>This is also where <b>compute multipliers</b> matter. Better data, models, and kernels hit the same loss with fewer FLOPs or fewer chips. <a href=\"#ref-2403.05812\">Epoch AI (Ho et al., 2024)</a> audited 200+ runs from 2012 to 2023. Compute for fixed perplexity halved about every <b>8 months</b> (95% CI: 5–14 months, ~3× effective compute per year). Raw compute growth still drove the larger overall share. Across this library, DCLM filtering, fine-grained MoE, Muon/SOAP, SuperBPE, and FlashAttention each shift that curve. Yet <b>never stack paper headlines in a spreadsheet</b>. Gains overlap, shift optimal learning rates, and fail to compose on paper. Prove they stack with a <b>2×2 ablation</b> on untouched held-out text.</p>",
            ],
            formula="C ≈ 6 · N<sub>active</sub> · D   &nbsp;&nbsp;·&nbsp;&nbsp;   Tokens per parameter = D ÷ N<sub>active</sub>",
            aside=(
                "Derivation: where the extra FLOPs hide at long context",
                [
                    "The <code>6ND</code> rule counts only dense linear layers (QKV, output, and MLP). Self-attention adds about <code>12 · L · d · S · D</code> FLOPs over sequence length <code>S</code>. Causal masking cuts real work in half, though unmasked matmul tiles still run. On an 8B model (<code>L = 32, d = 4,096</code>), <code>6N</code> is <code>48 × 10<sup>9</sup></code> FLOPs/token. At <code>S = 4,096</code>, attention adds <code>~6.4 × 10<sup>9</sup></code> (~13%). At <code>S = 128,000</code>, attention hits <code>~201 × 10<sup>9</sup></code> FLOPs/token—over 4× the dense MLPs.",
                    "Full activation checkpointing reruns the forward pass during backprop. That adds <code>+2ND</code>, lifting total compute from <code>6ND</code> to <code>8ND</code> (+33%). Selective recomputation drops only large attention and dropout buffers. Compute overhead stays near 10–15% while activation VRAM drops about 5×.",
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
                        "<a href=\"#ref-2203.15556\">Chinchilla</a> gets the lowest loss per training FLOP. It avoids the fading token gains past 1,000× seen by <a href=\"#ref-2401.00448\">Sardana et al.</a> It also avoids the harsh quantization cliff <a href=\"#ref-2411.04330\">Kumar et al.</a> found on overtrained weights.",
                        ["2203.15556", "2411.04330"],
                    ),
                    (
                        "Overtrain small active models for inference",
                        "Past ~1B requests (<a href=\"#ref-2401.00448\">Sardana et al.</a>), decode VRAM and bandwidth drive total cost. Training small models on 11T–36T tokens (<a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>) or distilling from a teacher slashes serving bills by 10× forever.",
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
            limits="Holds C = 6ND using dense parameter count. Omits long-context attention and activation recomputation. <b>Check:</b> at 1B parameters and 1.2×10²⁰ FLOPs, tokens equal 20B (20 tok/param). Click 'Double the model' to watch tokens drop to 10B (5 tok/param).",
        ),
        dict(
            key="deadline",
            toc="Clusters & MFU",
            kicker="Turning silicon into wall-clock time",
            title="Will renting more GPUs cut the bill?",
            jump_label="Model cluster scaling and bill",
            tool_title="Cluster Speedup vs. GPU-Hour Bill",
            aria="Chart comparing wall-clock hours and total GPU-hour cost against GPU count and scaling efficiency",
            fig_size="t",
            primary_aid="2407.21783",
            prose=[
                "<p>Spec sheets quote peak dense tensor-core rates. An NVIDIA H100 SXM hits <b>989 TF/s</b> in BF16 and <b>1,979 TF/s</b> in FP8. A B200 SXM hits <b>2,250 TF/s</b> in BF16 and <b>4,500 TF/s</b> in FP8. Your invoice, however, pays for sustained math. That ratio is <b>Model FLOPs Utilization (MFU)</b>. An H100 needs <b>295 FLOPs per byte</b> read from HBM3 just to keep its math units busy. Network waits, pipeline bubbles, and unfused norms often pull real cluster MFU down to <b>35%–55%</b>.</p>",
                "<p>Renting more GPUs buys wall-clock speed, not free compute. At 100% scaling efficiency, running on <code>G</code> GPUs cuts elapsed hours by <code>G</code>. Billed GPU-hours and total spend stay flat. At efficiency <code>e &lt; 1</code>, elapsed time stretches to <code>T<sub>1</sub> / (G · e)</code>, and billed GPU-hours rise by <code>1 / e</code>. Dropping efficiency to <b>80%</b> on 8 GPUs trims wall time from 83.33 hours to 13.02 hours. Yet it adds a <b>25% tax</b> to the invoice ($260.42 vs. $208.33).</p>",
                "<p>High efficiency across thousands of GPUs demands memory sharding and smart overlap. <a href=\"#ref-1910.02054\">ZeRO</a> removed duplicate optimizer states, gradients, and weights across data-parallel ranks. It scaled past <b>100B weights on 400 GPUs</b> at 15 PFLOPs—an 8× jump in model size and 10× jump in throughput. <a href=\"#ref-2104.04473\">Megatron-LM</a> combined tensor, interleaved pipeline, and data parallelism. It held <b>502 PFLOP/s across 3,072 GPUs (52% of peak)</b> on a 1T model. PyTorch-native <a href=\"#ref-2410.06511\">TorchTitan</a> stacks 1D/2D/3D parallelism with Float8 and SymmetricMemory on Llama 3.1. Over tuned baselines, it gained <b>+65.08%</b> on 128 H100s (8B), <b>+12.59%</b> on 256 H100s (70B), and <b>+30%</b> on 512 H100s (405B).</p>",
                "<p>Past ten thousand chips, hardware faults become the main daily loop. Meta tracked <a href=\"#ref-2407.21783\">Llama 3 405B on 16,384 H100s</a> for <b>54 days</b>. The cluster logged <b>419 unexpected stops</b>—<b>7.8 per day</b>, or one every three hours. Hardware faults (GPUs, HBM3, NVLink, NICs, hosts) caused <b>78%</b> of those stops. Auto-isolation and fast checkpoint recovery kept effective training time <b>above 90%</b>. By contrast, <a href=\"#ref-2412.19437\">DeepSeek-V3</a> ran on <b>2,048 H800s</b> with FP8 and DualPipe overlap. It read 14.8T tokens in <b>2,664K pretrain GPU-hours</b>, plus <b>119K</b> for context extension and <b>5K</b> for post-training. That totaled <b>2.788M H800-hrs</b> (<b>$5.576M</b> at $2/hr) with zero rollbacks.</p>",
                "<p>Even the single-fabric assumption is now under fire. <a href=\"#ref-2311.08105\">DiLoCo</a> replaces per-step gradient all-reduce with hundreds of local AdamW steps, synced by outer Nesterov momentum. It matches synchronous runs across <b>8 worker islands with 500× less traffic</b>. Nodes can even join or drop mid-run without halting training.</p>",
            ],
            formula="Hours = Work ÷ (400 TF/s × GPUs × Efficiency × 3,600)   &nbsp;·&nbsp;   Bill = GPUs × Hours × $2.50",
            aside=(
                "Derivation: why 80% scaling efficiency adds 25% to the invoice",
                [
                    "Let <code>T<sub>1</sub> = Work ÷ (R<sub>1</sub> × 3,600)</code> be single-GPU time at sustained rate <code>R<sub>1</sub></code>. For <code>120 × 10<sup>18</sup></code> FLOPs at <code>400 TF/s</code>, <code>T<sub>1</sub> = 83.333 hours</code>. At $2.50/hr, that costs $208.33.",
                    "On <code>G</code> GPUs with efficiency <code>e ∈ (0, 1]</code>, total speed is <code>G · e · R<sub>1</sub></code>. Wall time drops to <code>T<sub>G</sub> = T<sub>1</sub> / (G · e)</code>. Billed GPU-hours equal <code>G × T<sub>G</sub> = T<sub>1</sub> / e</code>. The count <code>G</code> cancels out, leaving a pure <code>1 / e</code> cost multiplier. At <code>e = 0.80</code>, <code>1 / 0.80 = 1.25</code> (+25% cost). At congested <code>e = 0.60</code>, <code>1 / 0.60 = 1.667</code> (+66.7% cost).",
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
                        "Exact synchronous steps with 3D parallelism (<a href=\"#ref-2104.04473\">Megatron-LM</a>, <a href=\"#ref-2410.06511\">TorchTitan</a>) and overlap (<a href=\"#ref-2412.19437\">DeepSeek-V3</a>) remain the sole proven path to 405B–1T+ runs (<a href=\"#ref-2407.21783\">Llama 3</a>) without convergence lag.",
                        ["2104.04473", "2410.06511", "2407.21783", "2412.19437"],
                    ),
                    (
                        "Low-communication federated islands",
                        "Power caps and 7.8/day chip faults push teams toward multi-site islands. <a href=\"#ref-2311.08105\">DiLoCo</a> cuts inter-island traffic <b>500×</b>, matches synchronous C4 loss, and absorbs node drops without pausing the step.",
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
            limits="Fixes work at 120×10¹⁸ FLOPs, single-GPU rate at 400 TF/s, and rental at $2.50/GPU-hr. <b>Check:</b> 1 GPU takes 83.33 h ($208.33). Eight GPUs at 80% take 13.02 h ($260.42), still missing the 10-hour deadline.",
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
                "<p>Raw web crawls look vast until you clean them. <a href=\"#ref-2402.00159\">Dolma</a> opened a <b>3T-token</b> English corpus and curation toolkit. <a href=\"#ref-2406.17557\">FineWeb</a> distilled 96 Common Crawl dumps into <b>15T tokens</b>, then carved out <b>1.3T tokens</b> for <b>FineWeb-Edu</b>. <a href=\"#ref-2406.11794\">DataComp-LM (DCLM)</a> started from <b>240T raw Common Crawl tokens</b> and used model filters to build DCLM-Baseline. A 7B model hit <b>64% 5-shot MMLU in 2.6T tokens</b>, beating MAP-Neo by 6.6 points at 40% less compute. That also matches Llama 3 8B's 66% at <b>6.6× less compute</b>. <a href=\"#ref-2505.05427\">Ultra-FineWeb</a> tightens fastText verification to about <b>1T English + 120B Chinese tokens</b>.</p>",
                "<p>Strict filtering creates a token shortage. Cutting 90% of Common Crawl leaves too few unique tokens for a 15T–36T run. <a href=\"#ref-2412.02595\">Nemotron-CC</a> fixed this with classifier ensembles, lighter rule pruning, and synthetic rephrasing. It kept <b>6.3T tokens</b> with <b>4× more unique real tokens than DCLM</b>. On a 1T-token 8B run, its top slice beat DCLM by <b>+5.6 MMLU</b>. Feeding 7.2T Nemotron-CC tokens into a 15T-token 8B run beat Llama 3.1 8B by <b>+5 on MMLU</b> and <b>+3.1 on ARC-Challenge</b>.</p>",
                "<p>When compute outpaces fresh text, teams repeat epochs. A second pass burns the exact same GPU-hours as the first. How much signal survives? <a href=\"#ref-2305.16264\">Muennighoff et al.</a> ran <b>400 data-constrained experiments</b> up to 9B weights and 900B tokens. Repeating clean text up to <b>~4 epochs</b> matches fresh text with tiny loss penalty. Past four passes, each new pass decays fast toward a ceiling of <code>U · (1 + R<sub>D</sub>*)</code> with <code>R<sub>D</sub>* ≈ 15</code>.</p>",
                "<p>Recent 2025–2026 studies show standard defaults waste signal on small corpora. <a href=\"#ref-2509.14786\">Kim et al. (Pre-training under infinite compute)</a> showed that plain multi-epoch runs overfit. Raising weight decay <b>30× above standard practice</b> and ensembling separate runs hits the 200M-token loss floor with <b>5.17× less data</b>. Distilling into an 8× smaller student keeps <b>83%</b> of that gain, hitting <b>17.5× data efficiency</b> on math mid-training. <a href=\"#ref-2605.01640\">Lovelace et al. (Prescriptive Scaling Laws for Data Constrained Training)</a> isolated repetition overfitting in one additive term. Strong weight decay (<code>λ = 1.0</code>) cuts that penalty by <b>~70%</b>. Past a critical threshold, extra compute buys more gain in model size than in extra epochs.</p>",
                "<p>Synthetic text offers a way out, but only when grounded. <a href=\"#ref-2305.17493\">Shumailov et al.</a> proved that training in a loop on raw model outputs causes <b>Model Collapse</b>. It erases the tails of the real distribution for good. Yet <a href=\"#ref-2412.08905\">Phi-4 (14B)</a> wove curated synthetic data through pretraining and beat its GPT-4 teacher on STEM reasoning. Open runs (<a href=\"#ref-2501.00656\">OLMo 2</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) save synthetic math, code, and textbooks for late-stage annealing.</p>",
            ],
            formula="Passes = D ÷ U   &nbsp;·&nbsp;   D<sub>eff</sub> = U + U · R<sub>D</sub>* · (1 − e<sup>−(Passes − 1) / R<sub>D</sub>*</sup>)",
            aside=(
                "Derivation: marginal value of epoch k under Muennighoff decay",
                [
                    "Take the derivative of <code>D<sub>eff</sub>(E) = U · [1 + R<sub>D</sub>* · (1 − e<sup>−(E−1)/R<sub>D</sub>*</sup>)]</code> with respect to epoch count <code>E ≥ 1</code>. That gives the fresh-token value of each new pass: <code>dD<sub>eff</sub>/dE = U · e<sup>−(E−1)/R<sub>D</sub>*</sup></code>.",
                    "At Muennighoff's web fit (<code>R<sub>D</sub>* = 15</code>), epoch 1 yields <b>100%</b> fresh value. Epoch 4 yields <code>e<sup>−3/15</sup> = 81.9%</code>, epoch 8 yields <code>62.7%</code>, and epoch 20 yields <code>28.2%</code>. Under looser dedup (<code>R<sub>D</sub>* = 4</code>), epoch 4 falls to <code>47.2%</code> and epoch 8 to <code>17.4%</code>. That is why rephrasing, strong weight decay (<code>λ = 1.0</code>), or larger models beat blind repeats.",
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
                        "<a href=\"#ref-2305.17493\">Shumailov et al.</a> showed in theory and tests on VAEs, GMMs, and LLMs that recursive self-training erases distribution tails for good. Genuine human web text stays irreplaceable as synthetic text spreads online.",
                        ["2305.17493"],
                    ),
                    (
                        "Grounded & rephrased synthetic data beats raw web",
                        "<a href=\"#ref-2412.08905\">Phi-4</a> (14B) used curated synthetic data to beat its GPT-4 teacher on STEM QA. <a href=\"#ref-2412.02595\">Nemotron-CC</a> rephrased real crawl text to beat Llama 3.1 8B at 15T scale. Collapse strikes ungrounded, closed-loop replacement.",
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
            limits="Counts passes on a fixed corpus and plots Muennighoff et al.'s decay curve (R<sub>D</sub>* = 15 vs. 4). Real generalization always requires held-out loss. <b>Check:</b> at 5B unique and 20B total tokens, passes equal 4.0. Halving U to 2.5B pushes passes to 8.0.",
        ),
        dict(
            key="anatomy",
            toc="Dense vs. MoE",
            kicker="Anatomy of a parameter",
            title="Where do the weights live inside a Transformer?",
            jump_label="Inspect parameter anatomy and MoE sparsity",
            tool_title="Transformer Parameter & Sparsity Breakdown",
            aria="Stacked breakdown of embedding, attention, and MLP weights plus active versus total parameters for dense and MoE models",
            fig_size="t",
            primary_aid="2412.19437",
            prose=[
                "<p>Open a modern dense decoder Transformer (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>: RMSNorm, RoPE, GQA, SwiGLU) and count its weights. Each layer has hidden width <code>d</code>, GQA ratio <code>g = n<sub>q</sub> / n<sub>kv</sub></code>, and SwiGLU width <code>d<sub>ff</sub> = (8/3)d</code>. Attention holds <code>2 d<sup>2</sup> (1 + 1/g)</code> weights, and the MLP holds <code>3 d · d<sub>ff</sub> = 8 d<sup>2</sup></code> weights. At GQA-4 (<code>g = 4</code>), attention takes <b>2.5 d<sup>2</sup> (23.8%)</b> and the MLP takes <b>8.0 d<sup>2</sup> (76.2%)</b>. Each layer totals <b>10.5 d<sup>2</sup></b> weights, down from 12 d<sup>2</sup> in classic MHA.</p>",
                "<p>Outside those layers sits the token lookup table. It holds <code>V · d</code> weights when input and output tables are tied, or <code>2 · V · d</code> when untied. Its share shifts fast with scale. In a <b>124M nano model</b> (<code>L = 12, d = 768, V = 50,304</code> tied), embeddings take <b>38.6M weights (31.1%)</b>. In <b>Llama 3 8B</b> (<code>V = 128k</code> untied), embeddings still take <b>1.05B (~13%)</b>. By <b>Llama 3 70B</b> (<code>L = 80, d = 8,192</code>), embeddings drop to <b>2.1B (3%)</b>, leaving 97% in the layers.</p>",
                "<p><b>Mixture-of-Experts (MoE)</b> breaks the 1-to-1 link between stored knowledge and per-token FLOPs. It replaces each dense MLP with dozens or hundreds of routed expert MLPs. Only a few fire on each token. <a href=\"#ref-2402.07871\">Krajewski, Ludziejewski et al. (Scaling Laws for Fine-Grained MoE)</a> defined <b>granularity</b>—splitting experts smaller than a dense FFN. Matching expert size to a dense FFN loses at almost every compute budget. Fine-grained MoEs beat dense models, and their lead <b>grows wider with model size and compute</b>.</p>",
                "<p>Frontier open models rode that law hard. <a href=\"#ref-2412.19437\">DeepSeek-V3</a> packs <b>671B total weights</b> across 256 routed experts plus 1 shared expert per layer. It activates just <b>37B weights per token (5.5%, 18× sparsity)</b>, using aux-loss-free load balancing and Multi-Token Prediction. <a href=\"#ref-2507.20534\">Kimi K2</a> pushed sparsity to <b>1,000B total / 32B active (3.2%, 31× sparsity)</b> across 15.5T tokens. It used <b>MuonClip (QK-clip)</b> and finished with zero loss spikes. <a href=\"#ref-2505.09388\">Qwen3-235B-A22B</a> activates <b>22B of 235B weights (9.4%)</b>, bringing MoE speed into mid-tier serving budgets.</p>",
                "<p>Sparsity is not free in memory. Compute <code>C ≈ 6 N<sub>active</sub> D</code> tracks active weights, while HBM tracks <code>N<sub>total</sub></code>. A 671B–1,000B MoE still needs <b>1.34–2.0 TB in BF16</b> for weights alone, before optimizer states or KV caches. All-to-all expert routing across GPUs adds more strain. That memory pressure is why frontier MoE runs pair high sparsity with <b>native FP8 weights</b> (Part 5).</p>",
            ],
            formula="N<sub>layer</sub> ≈ 2 d²(1 + 1/g) + 3 d · d<sub>ff</sub>   &nbsp;·&nbsp;   N<sub>active</sub> = N<sub>emb</sub> + L · (N<sub>attn</sub> + N<sub>mlp,active</sub>)",
            aside=(
                "Derivation: why SwiGLU uses d_ff ≈ (8/3)d instead of 4d",
                [
                    "Classic ReLU and GELU Transformers use two MLP matrices: <code>d × 4d</code> and <code>4d × d</code>. Together they hold <code>8 d²</code> weights per layer.",
                    "SwiGLU adds a third gating matrix (<code>W<sub>gate</sub>, W<sub>up</sub>, W<sub>down</sub></code>). Setting <code>d<sub>ff</sub> = (8/3) d</code> (rounded to a multiple of 128 or 256) matches the old parameter and FLOP count because <code>3 × d × (8/3) d = 8 d²</code>. Under MoE sparsity <code>S</code>, total MLP weights grow to <code>S · 8 d²</code> while active FLOPs stay fixed at <code>8 d²</code>.",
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
                        "<a href=\"#ref-2402.07871\">Krajewski et al.</a> proved fine-grained MoE gains widen with compute. <a href=\"#ref-2412.19437\">DeepSeek-V3</a> ($5.58M for 671B/37B) and <a href=\"#ref-2507.20534\">Kimi K2</a> (1T/32B) hit frontier quality at a fraction of dense FLOPs.",
                        ["2402.07871", "2412.19437", "2507.20534"],
                    ),
                    (
                        "Dense models still dominate memory-bound & edge serving",
                        "On single GPUs, laptops, and small batches, total weight memory sets hardware cost. Dense checkpoints (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2502.02737\">SmolLM2</a>, <a href=\"#ref-2512.13961\">Olmo 3</a>) skip all-to-all dispatch, load-balancing bugs, and multi-node HBM.",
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
            limits="Models a GQA-4 SwiGLU decoder (d<sub>ff</sub> = 8/3 d). Uses V = 128k untied (50k tied for d ≤ 1,024). Sparsity scales routed MLP weights at fixed active compute. <b>Check:</b> at d=4,096, L=32, 1× dense, active and total equal ~6.69B. Switch to 18× MoE (d=7,168, L=60) for 34.21B active and 453.5B total.",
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
                "<p>Classic scaling laws treat each weight as an exact real number. Real silicon bills you by the bit. On an NVIDIA H100 SXM, dropping math from <b>BF16 (16-bit)</b> to <b>FP8 (8-bit)</b> doubles peak speed from <b>989 to 1,979 TFLOPs/s</b> and halves weight bytes. On Blackwell B200, peak dense speed jumps from <b>2,250 TF/s (BF16)</b> to <b>4,500 TF/s (FP8)</b> and about <b>9,000 TF/s (FP4)</b>. The key question is how much capacity each dropped bit costs.</p>",
                "<p><a href=\"#ref-2411.04330\">Kumar et al. (Scaling Laws for Precision)</a> tested this across <b>465+ runs</b> up to 1.7B weights and 26B tokens. Lower precision <code>P</code> acts as a smooth discount on <b>effective parameter count</b>: <code>N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)</code>. Bit-weighted compute scales in proportion to <code>P</code>, while <code>N<sub>eff</sub></code> levels off fast past 6–8 bits. Cutting precision from 16-bit BF16 to 8-bit FP8 lets you <b>double model size at the exact same bit-FLOP budget</b>. You keep ~98% fidelity per weight and gain almost <b>2× the effective capacity</b>.</p>",
                "<p>That same law revealed a trap for heavy overtraining. <a href=\"#ref-2411.04330\">Kumar et al.</a> found that post-training quantization loss grows with tokens per weight (<code>D / N</code>). As a fixed model absorbs trillions of tokens, its weights grow denser and less tolerant of rounding noise. Past a critical token count, <b>more training data makes the quantized model worse</b>. Long low-bit runs hold other traps. <a href=\"#ref-2409.12517\">Fishman et al.</a> trained 7B FP8 models to <b>2 trillion tokens</b> (20× longer than prior work) and hit late divergence from SwiGLU weight alignment. Their fix, <b>Smooth-SwiGLU</b>, matched BF16 accuracy at <b>~34% higher throughput</b>.</p>",
                "<p><a href=\"#ref-2412.19437\">DeepSeek-V3</a> proved native FP8 at frontier scale. Rather than quantize whole tensors in bulk, it used fine block scales: <code>1×128</code> tiles for activations and <code>128×128</code> blocks for weights. It kept FP32 accumulation and BF16 master states. That trained <b>671B total weights on 14.8T tokens</b> in <b>2.664M H800-hours</b> ($5.33M pretraining) with zero rollbacks.</p>",
                "<p>Dropping to 4-bit training leaves even less margin. <a href=\"#ref-2505.19115\">Chmiel et al. (FP4 All the Way)</a> trained a <b>7B model in FP4 to 200B tokens</b> on 256 Gaudi2 chips. They used <b>NVFP4</b>—blocks of 16 E2M1 values sharing an E4M3 scale—with round-to-nearest forward and <b>stochastic rounding</b> backward. They also found a hard failure floor. Quantized training breaks once the <b>gradient norm drops below √3 times the quantization noise</b>. That is why FP4 runs often switch back to higher precision during late annealing.</p>",
            ],
            formula="N<sub>eff</sub>(N, P) = N · (1 − e<sup>−P / γ</sup>)   &nbsp;·&nbsp;   C<sub>BF16-eq</sub> = 6 · N · D · (P ÷ 16)",
            aside=(
                "Derivation: why FP8 beats BF16 at matched bit-compute (and when FP4 breaks)",
                [
                    "Hold bit-compute <code>C<sub>bit</sub> ∝ N · D · P</code> fixed, with illustrative <code>γ = 2.0</code> bits in Kumar et al.'s law. Start with an <b>8B BF16</b> model (<code>P = 16</code>, <code>D = 1.0T</code>). Here <code>N<sub>eff</sub> = 8 × (1 − e<sup>−8</sup>) = 7.997B</code> and <code>C<sub>BF16-eq</sub> = 4.80 × 10<sup>22</sup></code> FLOPs.",
                    "Switch to <b>FP8</b> (<code>P = 8</code>) to free 2× the bit budget. Now you can train <b>16B weights</b> on <code>1.0T</code> tokens in the same <code>16.0 GB</code> of weight memory. Effective weights jump to <code>N<sub>eff</sub> = 16 × (1 − e<sup>−4</sup>) = 15.707B</code>—a <b>1.96× gain</b>—while <code>D / N</code> halves from 125× to 62.5×. Dropping to <b>FP4</b> (<code>P = 4</code>) fits 32B weights (<code>N<sub>eff</sub> = 27.67B</code>, 86.5% per weight). That holds only while NVFP4 block scales and stochastic rounding keep gradient norms above Chmiel et al.'s <code>√3 × noise</code> floor.",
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
                        "<a href=\"#ref-2505.19115\">Chmiel et al.</a> matched BF16 on a 7B/200B run using NVFP4 (block-16 E2M1 + E4M3 scale) and stochastic rounding. On Blackwell, that unlocks 2× peak math over FP8 and 4× over BF16.",
                        ["2505.19115"],
                    ),
                    (
                        "FP8/BF16 hybrids remain safer at 10T+ overtraining",
                        "<a href=\"#ref-2411.04330\">Kumar et al.</a> showed precision loss climbs fast at high <code>D / N</code>. <a href=\"#ref-2409.12517\">Fishman et al.</a> found FP8 bugs can hide for trillions of tokens. Even <a href=\"#ref-2505.19115\">Chmiel et al.</a>'s <code>√3</code> floor warns that late low-LR annealing still needs more bits.",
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
            limits="Uses Kumar et al.'s law N<sub>eff</sub> = N · (1 − e<sup>−P/γ</sup>) with γ = 2.0 bits. Bit-compute is C<sub>BF16-eq</sub> = 6 N D · (P/16), and weight memory is N · (P/8). Ignores FP32 master weights, NVFP4 scale metadata (~0.5 bit/elem), and optimizer states. <b>Check:</b> 8B × 1.0T in BF16 gives N<sub>eff</sub> = 8.00B (7.997B) at 4.80×10²² BF16-eq FLOPs. Click 'FP8 @ same bit-FLOPs (16B)' to hold compute and GB fixed while N<sub>eff</sub> rises to 15.71B (+96.4%).",
        ),
    ],
    debates=[
        dict(
            title="Chinchilla compute-optimality vs. inference-optimal overtraining",
            question="Should a fixed budget train a larger model near 20 tokens/weight, or overtrain a small model 100×–300× past Chinchilla?",
            sides=[
                (
                    "Compute-optimal capacity",
                    "Gives the lowest loss per training FLOP (<a href=\"#ref-2203.15556\">Chinchilla</a>). Avoids fading token returns at extreme ratios (<a href=\"#ref-2401.00448\">Sardana et al.</a>) and limits post-training quantization loss (<a href=\"#ref-2411.04330\">Kumar et al.</a>).",
                    ["2203.15556", "2411.04330"],
                ),
                (
                    "Overtraining for deployment economics",
                    "Serving dominates lifetime spend past ~1B queries (<a href=\"#ref-2401.00448\">Sardana et al.</a>). Small overtrained models like <a href=\"#ref-2407.21783\">Llama 3 8B</a> (1,950×), <a href=\"#ref-2502.02737\">SmolLM2 1.7B</a> (6,470×), and <a href=\"#ref-2505.09388\">Qwen3</a> (36T) cut decode FLOPs and VRAM by 10×.",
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
                    "<a href=\"#ref-2305.17493\">Shumailov et al.</a> showed that feeding raw model outputs back into training erases rare tails for good. Future web crawls face that risk as synthetic text spreads.",
                    ["2305.17493"],
                ),
                (
                    "Curated & rephrased synthetic gains",
                    "<a href=\"#ref-2412.08905\">Phi-4</a> beat its GPT-4 teacher on STEM benchmarks with curated synthetic curricula. <a href=\"#ref-2412.02595\">Nemotron-CC</a> rephrased real crawl pages to stretch usable data 4× past DCLM.",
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
                    "<a href=\"#ref-2505.19115\">FP4 All the Way</a> trained a 7B model to 200B tokens at BF16 parity using NVFP4 and stochastic rounding. That fits <a href=\"#ref-2411.04330\">Kumar et al.</a>'s finding that bigger low-bit models win on compute.",
                    ["2505.19115", "2411.04330"],
                ),
                (
                    "Long-horizon stability favors FP8/BF16",
                    "<a href=\"#ref-2409.12517\">Fishman et al.</a> caught SwiGLU outlier spikes only after trillions of FP8 tokens. <a href=\"#ref-2411.04330\">Kumar et al.</a> proved low-bit loss worsens at high <code>D/N</code>. Even <a href=\"#ref-2412.19437\">DeepSeek-V3</a> kept master weights and sums in high precision.",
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
                    "<a href=\"#ref-2402.00159\">Dolma</a>, <a href=\"#ref-2406.17557\">FineWeb</a>, <a href=\"#ref-2406.11794\">DCLM</a>, <a href=\"#ref-2501.00656\">OLMo 2</a>, and <a href=\"#ref-2512.13961\">Olmo 3</a> publish data, filter code, and thousands of checkpoints. Outside labs can audit every data mix and scaling ablation.",
                    ["2402.00159", "2406.17557", "2406.11794", "2501.00656", "2512.13961"],
                ),
                (
                    "Weights-only frontier releases",
                    "Frontier open-weight teams (<a href=\"#ref-2407.21783\">Llama 3</a>, <a href=\"#ref-2412.19437\">DeepSeek-V3</a>, <a href=\"#ref-2505.09388\">Qwen3</a>, <a href=\"#ref-2507.20534\">Kimi K2</a>) share model weights and systems reports. They keep their corpora and filtering pipelines private for legal and business reasons.",
                    ["2407.21783", "2412.19437", "2505.09388", "2507.20534"],
                ),
            ],
        ),
    ],
    takeaway="One FLOP ledger links every pretraining trade-off. You balance active weights against tokens (6ND), GPU count against the scaling tax (1/e), and corpus size against decay past four passes. You also trade stored MoE experts against active compute, and bit width against effective weights in FP8 and FP4. You pay for training once, then serve billions of queries. Modern open labs overtrain small dense or sparse MoE models in low precision. They filter and rephrase web text, then test each change on untouched held-out data at matched compute.",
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
            "Billed GPU-hours scale as 1 / e. At 80% efficiency, 1 / 0.80 = 1.25 (104.17 vs. 83.33 GPU-hours, a 25% surcharge).",
        ),
        (
            "You run five passes over 4B deduplicated tokens (20B processed). How much unique text did the model see?",
            ["20B unique tokens", "4B unique tokens", "16B unique tokens"],
            1,
            "The GPUs read 20B token slots, yet repeating text leaves the 4B unique tokens unchanged. Pass 5 also sits past the ~4-epoch knee.",
        ),
        (
            "DeepSeek-V3 holds 671B total weights and activates 37B per token across 14.8T tokens. Which count enters C ≈ 6ND?",
            ["671B total parameters", "37B active parameters", "The average (354B)"],
            1,
            "Per-token FLOPs track active weights (6 × 37B × 14.8T ≈ 3.3 × 10²⁴ FLOPs). HBM weight memory tracks all 671B stored weights.",
        ),
        (
            "Under Kumar et al.'s law (γ = 2.0), switching from 8B in BF16 to 16B in FP8 at the same bit-compute changes N_eff from 8.00B to what?",
            ["8.00B (precision loss cancels the 2× size)", "15.71B (~1.96× effective capacity)", "31.4B (~4× effective capacity)"],
            1,
            "At P = 8 bits, 1 − e^(−8/2) keeps 98.17% per weight. Doubling N to 16B at fixed bit-FLOPs lifts N_eff to 15.71B.",
        ),
    ],
    timeline=[
        ("2019–21", "ZeRO & 3D Megatron-LM (1910.02054, 2104.04473)", "Cut duplicate optimizer states and stacked tensor, interleaved pipeline, and data parallelism. Held 52% peak on 3,072 GPUs for a 1T model."),
        ("2020", "Kaplan Scaling Laws (2001.08361)", "Mapped power-law loss across 7+ orders of magnitude and set 6ND FLOP accounting. At first, favored larger models stopped before convergence."),
        ("2022", "Chinchilla (2203.15556)", "Trained 400+ models with matched decay schedules. Proved compute-optimal runs scale weights and tokens at the same rate (~20 tok/param; 67.5% MMLU at 70B)."),
        ("2023", "Data-Constrained, Model Collapse & DiLoCo (2305.16264, 2305.17493, 2311.08105)", "Found the ~4-epoch reuse knee and proved Model Collapse on raw synthetic loops. DiLoCo cut cross-island traffic 500×."),
        ("2024", "Inference-Optimal Scaling, Open Corpora & Fine-Grained MoE (2401.00448, 2402.07871, 2406.11794, 2406.17557, 2407.21783)", "Added serving cost to scaling laws, built FineWeb (15T) and DCLM (6.6× efficiency), and proved fine-grained MoE leads widen with scale. Llama 3 logged 419 stops on 16K H100s."),
        ("2024–25", "Precision Scaling, FP8 Frontier MoE & Extreme Overtraining (2411.04330, 2412.19437, 2502.02737, 2505.09388, 2505.19115, 2507.20534)", "Kumar et al. unified precision scaling. DeepSeek-V3 trained 671B/37B in FP8 for $5.58M, SmolLM2 hit 6,470×, and Qwen3 hit 36T tokens. NVFP4 trained 7B to 200B, and Kimi K2 ran 1T/32B with zero spikes."),
        ("2025–26", "Infinite-Compute Regularization, Olmo 3 & Prescriptive Laws (2509.14786, 2512.13961, 2605.01640)", "30× weight decay plus ensembles cut data needs 5.17×. Olmo 3 opened the full pretrain-to-RL stack. Strong weight decay (λ=1.0) cut repeat overfitting by ~70%."),
    ],
    open_questions=[
        ("Where does the overtraining vs. quantization cliff land at 100B+ scale?", "Kumar et al. proved low-bit loss rises with D/N up to 1.7B models. Mapping that exact token cliff for 70B dense and 671B MoE checkpoints remains open."),
        ("How far can grounded synthetic rewrites push the 4-epoch wall?", "Nemotron-CC and Phi-4 dodge Model Collapse via real-web rephrasing and STEM synthesis. We still lack a crisp law for when synthetic diversity runs dry."),
        ("What is the practical MoE sparsity floor?", "Active shares fell from 25% (Mixtral) to 5.5% (DeepSeek-V3) to 3.2% (Kimi K2). All-to-all dispatch latency and multi-node HBM will decide if 1% active MoEs work."),
        ("Can low-communication island training match synchronous frontier runs?", "DiLoCo cuts inter-island traffic 500× on 8 workers. Proving zero loss gap on 32B–671B MoEs over trillions of tokens is an open systems test."),
        ("Does strong regularization hold from 200M tokens to 15T corpora?", "30× weight decay and λ=1.0 cut repeat overfitting ~70% in data-limited studies (2509.14786, 2605.01640). Confirming those gains at trillion-token scale is still ahead."),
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
    check="Checked all 5 lab models in Python: 6ND iso-FLOP, 80% cluster tax (1/e), and Muennighoff decay (R_D*=15 vs. 4). Also checked SwiGLU/GQA vs. 18× MoE weights and Kumar et al. precision scaling (γ=2.0). Verified all 29 arXiv IDs against papers.json. Cloud GPU rates are illustrative.",
    revisions=[
        ("2026-12-23", "Expanded to 5 deep Parts (adding Part 5: Precision Scaling & Low-Bit Pretraining with Kumar et al., DeepSeek-V3 FP8, and NVFP4), 5–6 prose paragraphs per Part, per-part and guide-level scientific debates, 5 quick estimates, and 29 verified arXiv citations; tightened prose for readability."),
        ("2026-12-22", "Upgraded to full interactive field guide with opening micro-lab, frontier budget blueprint, 4 responsive SVG labs (adding Dense vs. MoE parameter anatomy), derivations, timeline, open questions, and 18 arXiv citations."),
        ("2026-12-22", "Initial interactive launch: held compute work fixed in the budget experiment and removed the earlier calculator's 4.5× default combined multiplier."),
    ],
)
