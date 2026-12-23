"""Guide 6: How to Pretrain Your Dragon — An 8 GB Hands-On Field Guide.

Complete interactive field guide module matching the By the Numbers schema
(with extended `debates` and `lab_spec` definitions for frontend SVG wiring).
Every parameter count, VRAM figure, corpus byte/token statistic, and arXiv ID
has been verified programmatically against open-pretrain and papers.json.
"""

guide = dict(
    slug="how-to-pretrain-your-dragon",
    title="How to Pretrain Your Dragon (LLM)",
    quick="compute",
    topic="Hands-on 8 GB build",
    hook="You have 214 open papers and a single 8.0 GB GPU, and you want to pretrain Dragon from random weights. Where does the first run crash, and how do you make the memory and data math fit?",
    summary="Build and pretrain Dragon, an 85M modern Transformer, inside an 8.0 GB VRAM budget. Weigh the 214-paper corpus, train a uint16 tokenizer, account for every megabyte, run Hybrid Muon with WSD, and evaluate held-out bits per byte.",
    lead="Pretraining from scratch looks forgiving on a cluster because spare HBM hides sloppy defaults. Shrink the target to one 8.0 GB card and every oversized vocabulary table, full logit tensor, and unbudgeted micro-batch triggers an immediate out-of-memory crash. This guide builds Dragon (84.6M parameters) and Hatchling (42.6M) on open-pretrain, turning the 214-paper catalog into a concrete two-stage training plan.",
    index_facts=[
        ("3.15 GB", "Dragon 85M peak VRAM (Muon + ckpt)"),
        ("5.73M tok", "full text across 214 local papers"),
        ("18.6 hrs", "Chinchilla 1.69B run on 8 GB GPU"),
    ],
    index_cta="Fit Dragon inside 8.0 GB VRAM",
    starter_anchor="dragon_vram",
    starter_label="Dragon: 8.0 GB VRAM ledger",
    opening=dict(
        label="Fitting Dragon inside an 8.0 GB GPU · B_micro = 8, S = 1,024 (Flash SDPA)",
        choices=[
            "Naive 124M AdamW (OOM!)",
            "Dragon 85M Hybrid Muon + Checkpointing (Fits!)",
            "Hatchling 42M Fast Loop (Fits with room!)",
        ],
        m1="Peak VRAM",
        m2="Free Headroom",
        explain="Decimal GB (10⁹ B) matching open-pretrain/src/model.py & src/train.py: FP32 weights + grads + optimizer states (16 B/p AdamW, 12 B/p Muon 2D), BF16 activations (Flash SDPA), unchunked cross-entropy + z-loss logits, and 0.65 GB CUDA/allocator overhead.",
        stats=[
            ("14.36 GB", "configs/nano_124m.json at default B=16, S=1024 — OOMs an 8 GB GPU by 6.36 GB", "amber"),
            ("92.6K tok", "all 214 CC0 abstracts combined (370 KB) — 18,300× short of Chinchilla for 85M", ""),
            ("−288 MB", "static VRAM saved on Dragon 85M by routing 85.1% of weights to Hybrid Muon", "mint"),
        ],
        lab_spec=dict(
            # Exact values for lab.js OPENINGS["how-to-pretrain-your-dragon"]
            rows=[
                (
                    "8.50 GB",
                    "−0.50 GB (OOM!)",
                    "123.9M weights (V=50,304) in AdamW with no checkpointing use 8.50 GB: 1.98 GB static, 2.57 GB activations, 3.30 GB logits, and 0.65 GB CUDA. At nano_124m.json default B=16 it hits 14.36 GB.",
                ),
                (
                    "3.15 GB",
                    "+4.85 GB free",
                    "Dragon 84.6M (V=16,384) with Hybrid Muon and selective checkpointing uses 3.15 GB: 1.07 GB static, 0.36 GB activations, 1.07 GB logits, and 0.65 GB CUDA. Chunked CE drops peak to 2.15 GB.",
                ),
                (
                    "2.51 GB",
                    "+5.49 GB free",
                    "Hatchling 42.6M (V=16,384, d=512) with Hybrid Muon and selective checkpointing uses 2.51 GB: 0.54 GB static, 0.24 GB activations, 1.07 GB logits, and 0.65 GB CUDA. It runs a fast 47k tok/s loop.",
                ),
            ],
        ),
    ),
    hero=dict(
        toc="8 GB Dragon Builder",
        aria="Interactive 8.0 GB VRAM slab and throughput simulator for Hatchling 42M, Dragon 85M, Elder 124M, and 250M OOM Trap across optimizers, activation checkpointing, and sequence length",
        title="The 8 GB Dragon Builder",
        intro="Pick a Dragon size, choose Hybrid Muon or AdamW, toggle checkpointing, and drag sequence length from 256 to 2,048. Watch each megabyte stack against the 8.0 GB ceiling as throughput and Chinchilla hours update live.",
        legend=[
            ("#38bdf8", "Static state (weights + grads + opt)"),
            ("#42dfa9", "Layer activations (Flash SDPA)"),
            ("#b4a0ff", "Logits + CE/z-loss buffer"),
            ("#f5a65b", "CUDA runtime + allocator (0.65 GB)"),
        ],
        groups=[
            (
                "size",
                "Model chassis (GQA + SwiGLU + QK-Norm)",
                [
                    ("dragon85", "85M Dragon"),
                    ("hatchling42", "42M Hatchling"),
                    ("elder124", "124M Elder"),
                    ("trap250", "250M OOM Trap"),
                ],
            ),
            (
                "opt",
                "Optimizer",
                [
                    ("muon", "Hybrid Muon"),
                    ("adamw", "AdamW"),
                ],
            ),
            (
                "ckpt",
                "Activation checkpointing",
                [
                    ("sel", "Selective"),
                    ("none", "None"),
                ],
            ),
        ],
        slider=("Sequence length (S)", 256, 2048, 256, 1024, " tok"),
        assumptions="Holds B_micro = 8 with Flash SDPA and unchunked logits (8 B · B · S · V) so you see the ceiling of plain src/model.py before Part 3 cuts the purple logit slab by over 10× with chunked cross-entropy. Throughput assumes 18 TF/s BF16 (about 60% of an RTX 4060's 30.2 TF/s FP32-accum peak), with selective checkpointing adding 15% compute.",
        lab_spec=dict(
            # Exact model table for lab.js HEROES["how-to-pretrain-your-dragon"]
            vram_limit_gb=8.0,
            b_micro=8,
            sustained_tflops=18.0,
            sel_ckpt_recompute_factor=1.15,
            cuda_overhead_gb=0.65,
            models=dict(
                hatchling42=dict(
                    label="42M Hatchling",
                    V=16384, L=12, H=8, H_kv=4, d=512, d_ff=1344,
                    N=42_612_736, muon_n=34_209_792, linear_n=42_598_400,
                ),
                dragon85=dict(
                    label="85M Dragon",
                    V=16384, L=12, H=12, H_kv=4, d=768, d_ff=1920,
                    N=84_562_176, muon_n=71_958_528, linear_n=84_541_440,
                ),
                elder124=dict(
                    label="124M Elder",
                    V=50304, L=12, H=12, H_kv=4, d=768, d_ff=2400,
                    N=123_883_776, muon_n=85_229_568, linear_n=123_863_040,
                ),
                trap250=dict(
                    label="250M OOM Trap",
                    V=50304, L=18, H=16, H_kv=4, d=1024, d_ff=2816,
                    N=254_450_944, muon_n=202_899_456, linear_n=254_410_752,
                ),
            ),
            formulas=[
                "static_gb = (muon_n * 12 + (N - muon_n) * 16) / 1e9 if opt == 'muon' else (N * 16) / 1e9",
                "act_gb = (L * B * S * d * 2 + 34 * B * S * d) / 1e9 if ckpt == 'sel' else (L * 34 * B * S * d) / 1e9",
                "logits_gb = (B * S * V * 8) / 1e9",
                "peak_gb = static_gb + act_gb + logits_gb + 0.65",
                "oom = peak_gb > 8.0",
                "flops_per_tok = 6 * linear_n + 12 * L * d * S",
                "tok_per_sec = 18e12 / (flops_per_tok * (1.15 if ckpt == 'sel' else 1.0))",
                "chinchilla_tokens = 20 * N",
                "chinchilla_hours = chinchilla_tokens / tok_per_sec / 3600",
            ],
            check_points=dict(
                dragon85_muon_sel_1024=dict(peak_gb=3.15, tok_s=25225, hrs=18.6, oom=False),
                dragon85_muon_none_2048=dict(peak_gb=9.00, oom=True),
                elder124_adamw_none_1024=dict(peak_gb=8.50, oom=True),
                elder124_muon_sel_1024=dict(peak_gb=5.95, oom=False),
                trap250_adamw_sel_1024=dict(peak_gb=8.61, oom=True),
                trap250_muon_sel_1024=dict(peak_gb=7.79, tok_s=8929, hrs=158.3, oom=False),
            ),
        ),
    ),
    parts=[
        # =====================================================================
        # PART 1 — FEEDING THE DRAGON
        # =====================================================================
        dict(
            key="dragon_corpus",
            toc="Papers vs. Chinchilla",
            kicker="Step 1 · Feeding the Dragon",
            title="What do 214 academic papers weigh?",
            jump_label="Weigh the paper corpus against Chinchilla",
            tool_title="Paper Corpus vs. Chinchilla Demand",
            aria="Chart comparing unique tokens in the 214 abstracts, 214 full papers, and open web base corpora against Chinchilla 20N demand and Muennighoff multi-epoch effective token saturation",
            fig_size="t",
            primary_aid="2305.16264",
            prose=[
                "<p>Weigh the corpus before tuning a single hyperparameter. Our catalog holds <b>214 open pretraining papers</b>, and the public CC0 bundle (<code>abstracts.txt</code>) totals <b>370,390 bytes</b> (~370 KB) and <b>51,570 words</b>. That encodes to <b>117,314</b> 2K-BPE tokens, or about <b>92.6K tokens</b> (0.09M) at 4 bytes per token—small enough to paste into one 128K context window. Pretraining an 85M parameter model from scratch on 92.6K tokens leaves the weights starving for signal.</p>",
                "<p>Extracting full plain text from all 214 arXiv papers on your own machine expands the pool. Scaling from our measured local mean of 92.9 KB and 26.8K tokens per paper gives <b>~19.9 MB</b>, <b>~3.10M words</b>, and <b>~5.73M tokens</b>. Next, quarantine 10% of full papers by arXiv ID for honest evaluation. That leaves <b>193 train papers</b> (<b>~5.17M unique train tokens</b>) and <b>21 held-out papers</b> (<b>~560K untouched tokens</b>, ~2.0 MB UTF-8).</p>",
                "<p>Compare those 5.73M tokens against Chinchilla's compute-optimal rule from Hoffmann et al. (<code>D ≈ 20 · N</code>). Compact <b>Hatchling 42.6M</b> needs <b>852M tokens</b>, or <b>~149×</b> the full 214-paper corpus. <b>Dragon 84.6M</b> needs <b>1.69B tokens</b>—<b>~295×</b> the full papers and <b>~18,300×</b> the CC0 abstracts. Training an 85M model from scratch on 5.73M paper tokens is like learning English by rereading one bookshelf of engineering manuals 295 times. The weights memorize those exact PDFs instead of general language. Build fluent reading on a full open library first (Stage-1 FineWeb-Edu), then study that bookshelf during cooldown (3.27 clean passes).</p>",
                "<p>Muennighoff et al. (<i>Scaling Data-Constrained Language Models</i>) measured where repetition stops paying off. Up to about <b>4 epochs</b>, repeated clean text behaves like fresh data; beyond that mark, marginal gains decay with saturation constant <code>R<sub>D</sub>* ≈ 15</code>. Even infinite passes over 5.73M unique tokens stall below <code>5.73M × 16 ≈ 91.7M</code> effective tokens. That covers only <b>5.4%</b> of the volume an 85M model needs for fluent grammar and coherent technical prose.</p>",
                "<p>A practical workflow pairs a fast smoke test with a two-stage training schedule. Start with a <b>10-minute Hatchling smoke test</b> (4 epochs over the 193 train papers, ~20.7M tokens) to verify your tokenizer, memmap loader, and checkpoint resume path before spending real GPU hours. For the full build, use the <b>two-stage WSD curriculum</b> from MiniCPM, SmolLM2, and Ibrahim et al. Spend Stage 1 (90% constant-LR plateau, ~1.52B tokens) on filtered open text like <b>FineWeb-Edu</b> or <b>Dolma</b> to build broad STEM fluency. Then run Stage 2 (10% cooldown, ~169M tokens) on a <b>10% paper mix plus 90% open replay</b>. Dragon sees <b>3.27 clean epochs</b> over the 193 train papers during decay, staying inside the 4-epoch knee while replay guards general English.</p>",
            ],
            formula="Passes = (20 · N) ÷ (U<sub>papers</sub> + U<sub>base</sub>)   &nbsp;·&nbsp;   D<sub>eff</sub> = U + U · R<sub>D</sub>* · (1 − e<sup>−(Passes − 1) / R<sub>D</sub>*</sup>)",
            aside=(
                "Derivation: sizing Stage-2 WSD annealing to land inside the 4-epoch knee",
                [
                    "Run Dragon 85M to Chinchilla scale: <code>D = 1.69B</code> tokens. With <code>open-pretrain/src/schedule.py</code> default <code>decay_fraction = 0.10</code>, the cooldown window holds <code>169M</code> tokens.",
                    "Mix <b>10% local papers</b> with <b>90% FineWeb-Edu replay</b> during cooldown. Dragon reads <code>16.9M</code> tokens from the 193 train papers (~5.17M unique). Divide <code>16.9M ÷ 5.17M = 3.27 epochs</code>—right inside Muennighoff's 4-epoch knee while replay guards general English.",
                    "WSD holds the learning rate flat through Stage 1, so you can save one base checkpoint at the 90% mark. Whenever you add papers or tune the mix, Stage-2 annealing reruns in under <b>2 hours</b> on an 8 GB GPU.",
                ],
            ),
            sidebar=(
                "214-paper corpus weights on disk",
                [
                    ("214 CC0 abstracts", "<b>370 KB</b> · 51,570 words · <b>117,314</b> 2K-BPE tok (~92.6K at 4 B/tok; 18,300× short)."),
                    ("214 full papers (local)", "<b>~19.9 MB</b> · ~3.10M words · <b>~5.73M</b> tok (mean 92.9 KB / 26.8K tok per paper)."),
                    ("193 train / 21 val split", "<b>~5.17M</b> train tok / <b>~560K</b> untouched val tok (~2.0 MB UTF-8, split by ID)."),
                    ("FineWeb-Edu slice", "<b>1.52B</b> Stage-1 tokens → ~3.04 GB on disk as a <code>uint16</code> shard."),
                    ("Stage-2 WSD cooldown", "<b>169M</b> tokens (10% papers + 90% replay) → <b>3.27 epochs</b> on 193 train papers."),
                ],
            ),
            legend=[
                ("#42dfa9", "Effective tokens (Muennighoff R_D*=15)"),
                ("#38bdf8", "Chinchilla 20N target"),
                ("#f5a65b", "Raw unique corpus (U_papers + U_base)"),
                ("#f26d7d", "4-epoch repetition knee"),
            ],
            fields=[
                ("Model size (N)", 10, 125, 5, 85, "M", 45),
                ("Unique paper corpus (U)", 0.05, 50, 0.01, 5.73, "M", 0.09),
                ("Open base corpus (FineWeb-Edu)", 0, 2000, 50, 1500, "M", 0),
            ],
            presets=[
                ("Abstracts-only trap (93K)", [45, 0.09, 0]),
                ("Two-stage Dragon: 1.5B FineWeb + 214 papers", [85, 5.73, 1500]),
                ("214 full papers only (5.73M)", [85, 5.73, 0]),
                ("Hatchling 42M balanced", [40, 5.73, 800]),
            ],
            limits="Computes Chinchilla target D = 20·N and effective tokens via Muennighoff et al. (2305.16264) with R<sub>D</sub>* = 15. Never push copyrighted PDFs to public repos; extract full text local to your machine and share only recipes or CC0 metadata. <b>Check:</b> at 85M with 5.73M papers and 1,500M open base, passes = 1.13× (healthy). Click 'Abstracts-only trap (93K)' to watch passes jump to 10,000× while effective tokens stall at 1.44M.",
            lab_spec=dict(
                key="dragon_corpus",
                inputs=["N_m", "U_papers_m", "U_base_m"],
                primary_readout="passes",
                formulas=[
                    "target_m = 20 * N_m",
                    "U_total_m = U_papers_m + U_base_m",
                    "passes = target_m / U_total_m",
                    "R_D = 15.0",
                    "d_eff_m = target_m if passes <= 1.0 else U_total_m * (1.0 + R_D * (1.0 - exp(-(passes - 1.0) / R_D)))",
                    "chinchilla_fill_pct = 100.0 * min(d_eff_m, target_m) / target_m",
                    "cooldown_paper_epochs = (0.10 * 0.10 * target_m) / U_papers_m if U_base_m > 0 else passes",
                ],
                check_default=dict(inputs=[85, 5.73, 1500], readout=1700.0 / 1505.73),
                check_trial=dict(inputs=[45, 0.09, 0], readout=900.0 / 0.09),
            ),
        ),
        # =====================================================================
        # PART 2 — CUTTING THE SCALES (LEAN UINT16 TOKENIZER)
        # =====================================================================
        dict(
            key="dragon_vocab",
            toc="Lean uint16 tokenizer",
            kicker="Step 2 · Cutting the Scales",
            title="Why a 128k vocabulary starves an 85M Dragon",
            jump_label="Optimize vocabulary size vs. embedding tax",
            tool_title="Vocabulary Size vs. Embedding Tax & Logit Spike",
            aria="Stacked parameter breakdown and unchunked logit memory chart showing how vocabulary size from 4k to 128k alters embedding share, uint16 vs uint32 disk size, and ML prose compression",
            fig_size="t",
            primary_aid="2407.13623",
            prose=[
                "<p>Frontier models ship with huge vocabularies: 128,256 entries in Llama 3, 151,936 in Qwen3, and 262,144 in Gemma 3. Bolting a 128k table onto an 85M model is like putting tractor-trailer tires on a compact hatchback. Most of the weight goes into the wheels before the engine starts. Dragon's 12 Transformer layers at width <code>d = 768</code> hold <b>71.98M non-embedding parameters</b>. An untied 128k table (<code>2 × 128,256 × 768</code>) spends <b>197.0M parameters</b>—<b>73.2%</b> of the whole network—on lookup rows alone. Even with tied input and output weights, 128k consumes 98.5M parameters and swells Dragon to 170M with sparse rare-word rows.</p>",
                "<p>Tao et al. (<i>Scaling Laws with Vocabulary</i>) mapped this trade-off, showing that optimal vocabulary size scales as a sublinear power law of non-embedding parameters. At 70B scale, 128k accounts for under 3% of total weights. Below 150M parameters, the sweet spot sits at <b>8,192–16,384</b> with <b>tied embeddings</b> (<code>tie_embeddings: true</code> in <code>src/model.py</code>). Even GPT-2's 50,304-entry table spends <b>38.63M parameters (31.2%)</b> on embeddings in <code>nano_124m.json</code>. Cutting <code>V</code> to <b>16,384</b> tied <code>uint16</code> entries saves <b>26.05M parameters</b> and trims embedding share to <b>14.9%</b>. That puts <b>85.1%</b> of Dragon's weights back into the layers that do reasoning.</p>",
                "<p>Keeping <code>V ≤ 16,384</code> brings two more hardware benefits. First, any vocabulary up to <code>65,536</code> fits inside <code>uint16</code> (2 bytes per token, picked by <code>token_dtype()</code> in <code>src/train.py</code>). Crossing 65,536 forces <code>uint32</code> and doubles a 1.69B-token shard from 3.4 GB to 6.8 GB on disk. Second, the unchunked output projection <code>logits = lm_head(h)</code> materializes a tensor of shape <code>[B, S, V]</code>. At <code>B = 8, S = 1,024</code>, shrinking <code>V</code> from 128k to 16,384 cuts unchunked logit memory from an instant-OOM <b>8.41 GB</b> down to <b>1.07 GB</b>.</p>",
                "<p>A lean 16,384-entry vocabulary still compresses ML papers well when trained on the right mixture. Dagan et al. showed that domain-matched BPE packs technical prose tighter per entry than general web tables. Fit a 16,384 byte-level BPE on 70% FineWeb-Edu plus the <b>193 train papers</b>, excluding all 21 held-out validation papers. Frequent terms like <code>SwiGLU</code>, <code>RMSNorm</code>, <code>FlashAttention</code>, <code>arXiv</code>, <code>softmax</code>, <code>AdamW</code>, and <code>RoPE</code> merge into single IDs. The tokenizer hits <b>~3.6–3.8 bytes/token</b> on ML prose, beating GPT-2's 50k vocabulary (3.26 B/tok) at one-third the size.</p>",
                "<p>For Tensor Core alignment, pad <code>vocab_size</code> to a multiple of <b>64</b> (<code>16,384 = 256 × 64</code>) and reserve IDs <code>0..3</code> for <code>&lt;|bos|&gt;</code>, <code>&lt;|eos|&gt;</code>, <code>&lt;|pad|&gt;</code>, and <code>&lt;|paper|&gt;</code>. Pack documents end-to-end with <code>&lt;|eos|&gt;</code> separators so attention heads spend every slot on real text rather than padding. Write the flat stream as a <code>np.uint16</code> memmap for <code>src/train.py</code>.</p>",
            ],
            formula="N<sub>emb</sub> = (1 or 2) · V · d   &nbsp;·&nbsp;   Logits VRAM (GB) = 8 · B · S · V ÷ 10⁹   &nbsp;·&nbsp;   Shard GB = (2 or 4) · D ÷ 10⁹",
            aside=(
                "Runnable recipe: training Dragon's 16,384-entry uint16 BPE tokenizer without val leakage",
                [
                    "Fit byte-level BPE with Hugging Face <code>tokenizers</code> on your Stage-1 sample plus the <b>193 train papers</b>. Never feed the 21 held-out papers into merge counts, or you leak validation density.",
                    "<pre><code>from tokenizers import Tokenizer, models, pre_tokenizers, trainers\n"
                    "tok = Tokenizer(models.BPE(byte_fallback=True))\n"
                    "tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)\n"
                    "trainer = trainers.BpeTrainer(\n"
                    "    vocab_size=16384,\n"
                    "    special_tokens=[\"&lt;|bos|&gt;\", \"&lt;|eos|&gt;\", \"&lt;|pad|&gt;\", \"&lt;|paper|&gt;\"],\n"
                    ")\n"
                    "tok.train([\"data/stage1_sample.txt\", \"data/papers_train_193.txt\"], trainer)\n"
                    "tok.save(\"data/dragon_bpe_16k.json\")</code></pre>",
                    "Write train and held-out shards as flat <code>np.uint16</code> binaries (<code>ids.astype(np.uint16).tofile(\"data/dragon_train.bin\")</code>). Since <code>16,384 ≤ 65,536</code>, <code>open-pretrain/src/train.py --data-dtype auto</code> maps them as <code>uint16</code>.",
                ],
            ),
            sidebar=(
                "Dragon 12-layer backbone (d=768, 72.0M non-emb) across vocabularies",
                [
                    ("V = 8,192 tied (uint16)", "6.29M emb (<b>8.0%</b>) · 0.54 GB logits · ~3.35 B/tok ML prose."),
                    ("V = 16,384 tied (Dragon)", "12.58M emb (<b>14.9%</b>) · 1.07 GB logits · ~3.60–3.80 B/tok ML prose."),
                    ("V = 50,304 tied (GPT-2)", "38.63M emb (<b>34.9%</b>) · 3.30 GB logits · 3.26 B/tok on local ML papers."),
                    ("V = 65,536 tied (uint16 max)", "50.33M emb (<b>41.2%</b>) · 4.29 GB logits · exact 2-byte ceiling."),
                    ("V = 128,256 untied (Llama 3)", "197.00M emb (<b>73.2%</b>) · <b>8.41 GB logits (OOM!)</b> · forces <code>uint32</code>."),
                ],
            ),
            legend=[
                ("#b4a0ff", "Embeddings + LM head share"),
                ("#38bdf8", "12-layer Transformer backbone"),
                ("#f5a65b", "Unchunked logits GB (B=8, S=1024)"),
                ("#f26d7d", "65,536 uint16 storage cliff"),
            ],
            fields=[
                ("Vocabulary size (V)", 4096, 131072, 1024, 16384, "", 128000),
                ("Hidden width (d)", 512, 1024, 128, 768, "", 768),
            ],
            toggles=[
                ("tied", "Tie emb + LM head", True),
            ],
            presets=[
                ("Llama 3 scale (V=128k)", [128000, 768]),
                ("Dragon sweet spot (V=16,384)", [16384, 768]),
                ("Ultra-lean (V=8,192)", [8192, 768]),
                ("GPT-2 Nano (V=50,176)", [50176, 768]),
            ],
            limits="Holds a 12-layer GQA-3 SwiGLU backbone (d_ff = 2.5·d; 71.98M non-emb weights at d = 768). Non-embedding count follows 122·d² + 25·d. Unchunked logits use 8·B·S·V bytes at B = 8, S = 1,024. <b>Check:</b> at V = 16,384, d = 768 tied, embedding share is 14.88% (uint16). Click 'Llama 3 scale' to watch share hit 57.73% tied (73.20% untied) and logits hit 8.39 GB.",
            lab_spec=dict(
                key="dragon_vocab",
                inputs=["V", "d"],
                toggles=["tied"],
                primary_readout="emb_share_pct",
                formulas=[
                    "backbone = 122 * d * d + 25 * d",
                    "emb = (1 if tied else 2) * V * d",
                    "total = backbone + emb",
                    "emb_share_pct = 100.0 * emb / total",
                    "bytes_per_id = 2 if V <= 65536 else 4",
                    "shard_1_69b_gb = (bytes_per_id * 1.69e9) / 1e9",
                    "logits_b8_s1024_gb = (8 * 1024 * V * 8) / 1e9",
                    "est_ml_bpt = 2.0 + 0.40 * log2(V / 1024.0)",
                ],
                check_default=dict(inputs=[16384, 768], toggles=dict(tied=True), readout=100.0 * (16384 * 768) / (122 * 768 * 768 + 25 * 768 + 16384 * 768)),
                check_trial=dict(inputs=[128000, 768], toggles=dict(tied=True), readout=100.0 * (128000 * 768) / (122 * 768 * 768 + 25 * 768 + 128000 * 768)),
            ),
        ),
        # =====================================================================
        # PART 3 — THE 8.0 GB MEMORY LEDGER
        # =====================================================================
        dict(
            key="dragon_vram",
            toc="8.0 GB memory ledger",
            kicker="Step 3 · Every Megabyte Accounted For",
            title="Where do all 8,000 megabytes go?",
            jump_label="Balance every megabyte against the 8.0 GB ceiling",
            tool_title="Dragon 85M Peak VRAM Stack (Hard 8.0 GB Ceiling)",
            aria="Stacked memory ledger showing static weights and optimizer states, layer activations, cross-entropy logits, and CUDA overhead against a hard 8.0 GB GPU limit",
            fig_size="t",
            primary_aid="2205.05198",
            prose=[
                "<p>An 85M BF16 checkpoint weighs just <b>169 MB</b> on disk, so an 8.0 GB card looks generous until <code>configs/nano_124m.json</code> crashes on step 1 before printing a single loss. Active training memory splits into four pools, and the weights themselves form the smallest slice.</p>",
                "<p><b>Slice 1: Static model and optimizer state.</b> In <code>src/train.py</code>, mixed-precision training holds FP32 master weights (4 B/p), FP32 gradients (4 B/p), and optimizer buffers. Pure <b>AdamW</b> stores two moments (<code>m</code> and <code>v</code>, 8 B/p) for <b>16 B/p</b> total—<b>1.35 GB</b> on Dragon 85M and 1.98 GB on Elder 124M. Routing Dragon's 71.96M 2D hidden matrices (85.1% of parameters) to <b>Hybrid Muon</b> drops the second moment on those matrices. That cuts them to <b>12 B/p</b> and lowers static state to <b>1.07 GB</b>, saving 288 MB.</p>",
                "<p><b>Slice 2: Saved forward activations.</b> Every linear projection, RMSNorm, SwiGLU gate, and attention block retains intermediate tensors for backprop. Using <b>FlashAttention</b> (<code>F.scaled_dot_product_attention</code> in <code>model.py</code>) keeps the quadratic <code>[B, H, S, S]</code> score matrix out of HBM, leaving Korthikanti et al.'s linear activation term of about <b><code>34 · B · S · d</code> bytes per layer</b>. At <code>B = 4, S = 1,024</code>, Dragon 85M (<code>L = 12, d = 768</code>) uses <b>1.28 GB</b> of raw activations, rising to <b>2.57 GB</b> at <code>B = 8</code> and <b>5.13 GB</b> at <code>S = 2,048</code>. Selective block checkpointing works like keeping only chapter summaries on a small desk and re-working one chapter's scratch paper when grading it. Holding layer inputs plus one active block cuts activations from <b>1.28 GB to 0.18 GB</b>—a <b>7.1×</b> drop for ~15% extra compute. At <code>B = 8</code>, it shrinks <b>2.57 GB to 0.36 GB</b>.</p>",
                "<p><b>Slice 3: Materialized cross-entropy logits.</b> In lines 176–184 of <code>src/model.py</code>, <code>logits = self.lm_head(h)</code> feeds both <code>F.cross_entropy</code> and <code>logsumexp(logits.float())</code>. Storing <code>[B, S, V]</code> in BF16, casting to FP32, and holding its backward gradient takes about <b><code>8 · B · S · V</code> bytes</b>—<b>6.59 GB</b> for one tensor on <code>nano_124m.json</code> (<code>B = 16, S = 1,024, V = 50,304</code>). Dragon 85M (<code>V = 16,384, B = 4, S = 1,024</code>) brings unchunked logits down to <b>0.54 GB</b>. <b>Chunked linear cross-entropy</b> (the <b>Liger Kernel</b> pattern) grades 512 tokens at a time instead of spreading the whole <code>[B, S, V]</code> logit matrix across GPU RAM. That caps peak logit memory at <b>67 MB</b> for any batch size or sequence length.</p>",
                "<p><b>Slice 4: Fixed CUDA and allocator overhead.</b> An 8.0 GB card never hands all 8,000 MB to PyTorch tensors; the CUDA context, cuBLAS workspaces, allocator fragmentation, and desktop compositor claim <b>0.55–0.85 GB</b> up front. Budget <b>0.65 GB</b> as fixed overhead and stay under <b>7.2 GB</b> so <code>torch.compile</code> has room mid-run. With Hybrid Muon, selective checkpointing, and chunked CE at <code>B = 4, S = 1,024</code>, Dragon 85M peaks at <b>1.96 GB</b>, leaving <b>6.04 GB</b> free.</p>",
            ],
            formula="Peak GB = Static<sub>opt</sub> + Activations<sub>ckpt</sub> + Logits<sub>CE</sub> + 0.65 GB<sub>CUDA</sub>   ≤   8.0 GB",
            aside=(
                "Patching open-pretrain/src/model.py with 10 lines for checkpointing + chunked CE",
                [
                    "Plain <code>src/model.py</code> already includes Flash SDPA, RMSNorm, GQA, QK-Norm, and z-loss. Dragon 85M at <code>B = 4, S = 1,024</code> fits right away at <b>3.82 GB</b> (AdamW) or <b>3.53 GB</b> (Muon). Add two short patches to support <code>S = 2,048</code> and larger micro-batches.",
                    "<pre><code># 1) Block checkpointing inside OpenLLM.forward():\n"
                    "from torch.utils.checkpoint import checkpoint\n"
                    "for block in self.blocks:\n"
                    "    x = checkpoint(block, x, cos, sin, use_reentrant=False) if self.training else block(x, cos, sin)\n\n"
                    "# 2) Checkpointed chunked CE + z-loss (512 tokens at a time — 67 MB peak logits!):\n"
                    "# Wrapping each chunk in checkpoint() is required; an uncheckpointed loop retains every\n"
                    "# chunk's [512, V] logits in autograd until backward(). See scripts/dragon_train.py.\n"
                    "h_flat, t_flat = h.reshape(-1, h.size(-1)), targets.reshape(-1)\n"
                    "n_tok = t_flat.numel()\n"
                    "def chunk_loss(hc, tc, w):\n"
                    "    lc = F.linear(hc, w)\n"
                    "    ce = F.cross_entropy(lc.float(), tc, reduction=\"sum\")\n"
                    "    lz = torch.logsumexp(lc.float(), dim=-1).pow(2).sum()\n"
                    "    return ce + self.cfg.z_loss_weight * lz\n"
                    "total_loss = torch.zeros((), device=h.device, dtype=torch.float32)\n"
                    "for hc, tc in zip(h_flat.split(512), t_flat.split(512)):\n"
                    "    total_loss = total_loss + checkpoint(chunk_loss, hc, tc, self.lm_head.weight, use_reentrant=False)\n"
                    "total_loss = total_loss / n_tok</code></pre>",
                    "Without FlashAttention, eager attention stores <code>4 · L · H · B · S²</code> bytes of score matrices. That adds <b>2.42 GB</b> at <code>B = 4, S = 2,048</code>, making Flash SDPA mandatory on 8 GB GPUs.",
                ],
            ),
            sidebar=(
                "Dragon 85M exact megabyte ledger (B=4, S=1,024, V=16,384)",
                [
                    ("Weights + grads + opt", "<b>1,065 MB</b> Hybrid Muon (vs. 1,353 MB AdamW)."),
                    ("Activations (no ckpt)", "<b>1,283 MB</b> raw Flash SDPA → drops to <b>180 MB</b> with selective ckpt."),
                    ("Logits + CE + z-loss", "<b>537 MB</b> unchunked → drops to <b>67 MB</b> with 512-tok chunked CE."),
                    ("CUDA + allocator tax", "<b>650 MB</b> driver context, workspaces, fragmentation."),
                    ("Total peak VRAM", "<b>1,965 MB (1.96 GB)</b> optimized vs. <b>3,823 MB (3.82 GB)</b> vanilla."),
                ],
            ),
            legend=[
                ("#38bdf8", "Static (weights + grads + opt)"),
                ("#42dfa9", "Layer activations"),
                ("#b4a0ff", "Logits + CE/z-loss"),
                ("#f5a65b", "CUDA overhead (0.65 GB)"),
                ("#f26d7d", "Hard 8.0 GB ceiling"),
            ],
            fields=[
                ("Micro-batch (B_micro)", 1, 16, 1, 4, "", 16),
                ("Sequence length (S)", 256, 2048, 256, 1024, " tok", 2048),
                ("Vocab size (V, thousands)", 8, 64, 8, 16, "k", 56),
            ],
            toggles=[
                ("muon", "Hybrid Muon", True),
                ("ckpt", "Selective Ckpt", True),
                ("chunk_ce", "Chunked CE", True),
            ],
            presets=[
                ("Stress test (B=16, S=2048, 56k)", [16, 2048, 56]),
                ("Dragon 85M default (B=4, S=1024, 16k)", [4, 1024, 16]),
                ("Long context (B=4, S=2048, 16k)", [4, 2048, 16]),
                ("Big micro-batch (B=16, S=1024, 16k)", [16, 1024, 16]),
            ],
            limits="Models Dragon's 12-layer d = 768 backbone with Flash SDPA and 0.65 GB CUDA overhead. Weights split into 71.96M 2D Muon matrices, 21K 1D norms, and V·768 tied embeddings. Chunked CE caps active logit rows at min(B·S, 512). <b>Check:</b> at B = 4, S = 1,024, V = 16k with all toggles ON, peak is 1.96 GB. Click 'Stress test' (B = 16, S = 2,048, V = 56k) to hold peak at 3.91 GB. Toggle all three OFF to watch peak spike to 27.81 GB.",
            lab_spec=dict(
                key="dragon_vram",
                inputs=["B", "S", "V_k"],
                toggles=["muon", "ckpt", "chunk_ce"],
                primary_readout="peak_gb",
                formulas=[
                    "V = V_k * 1024",
                    "L = 12; d = 768; muon_n = 71958528; norms_n = 20736",
                    "emb_n = V * d",
                    "adam_n = emb_n + norms_n",
                    "static_gb = (muon_n * 12 + adam_n * 16) / 1e9 if muon else ((muon_n + adam_n) * 16) / 1e9",
                    "act_gb = (L * B * S * d * 2 + 34 * B * S * d) / 1e9 if ckpt else (L * 34 * B * S * d) / 1e9",
                    "logit_rows = min(B * S, 512) if chunk_ce else (B * S)",
                    "logits_gb = (logit_rows * V * 8) / 1e9",
                    "peak_gb = static_gb + act_gb + logits_gb + 0.65",
                ],
                check_default=dict(inputs=[4, 1024, 16], toggles=dict(muon=True, ckpt=True, chunk_ce=True), readout=1.9647),
                check_trial=dict(inputs=[16, 2048, 56], toggles=dict(muon=True, ckpt=True, chunk_ce=True), readout=3.9130),
            ),
        ),
        # =====================================================================
        # PART 4 — TEACHING DRAGON TO BREATHE FIRE
        # =====================================================================
        dict(
            key="dragon_loop",
            toc="Grad accum, Muon & WSD",
            kicker="Step 4 · Teaching Dragon to Breathe Fire",
            title="How an 8 GB GPU runs a 131K-token global batch",
            jump_label="Tune micro-batch, grad accum, and WSD schedule",
            tool_title="Gradient Accumulation, WSD Curve & Wall-Clock Planner",
            aria="Dual chart showing WSD warmup-stable-decay learning rate schedule alongside Stage-1 vs Stage-2 wall-clock hours and global batch size",
            fig_size="dual",
            primary_aid="2502.16982",
            prose=[
                "<p>Once Dragon fits inside 8.0 GB, the next constraint is <b>effective batch size</b>. At <code>B_micro = 4, S = 1,024</code>, one forward-backward pass sees only <b>4,096 tokens</b>, and stepping every 4,096 tokens feeds noisy gradients into Muon and shakes the WSD plateau. Small pretraining runs (50M–150M) work best at <b>65,536 to 262,144 tokens per optimizer step</b>.</p>",
                "<p><b>Gradient accumulation</b> hauls a 131K-token load across an 8 GB weight-limited bridge in 32 smaller 4K-token trips (<code>B_micro = 4, S = 1,024</code>). It averages the gradients before stepping the weights once—exact same math, fraction of the peak bridge load. Inside <code>src/train.py</code>, each step runs <code>grad_accum</code> micro-batches in sequence, scales each loss by <code>1 / grad_accum</code>, and calls <code>backward()</code>. Gradients sum in-place inside <code>p.grad</code> at <b>zero extra activation memory</b>. Setting <code>B_micro = 4, grad_accum = 32, S = 1,024</code> matches a 32-GPU cluster running <code>B_micro = 4</code> per card, giving <b>131,072 tokens/step</b> with just four sequences in VRAM.</p>",
                "<p>Next, wire the hybrid optimizer split in <code>src/muon.py</code>. Calling <code>build_optimizer(model, kind='muon', adam_lr=6e-4, muon_lr=0.02)</code> routes all <b>84 hidden 2D matrices</b> (<code>wq, wk, wv, wo, w_gate, w_up, w_down</code> = 71.96M parameters, 85.1%) to <b>Muon</b>. Muon orthogonalizes Nesterov momentum with 5 Newton-Schulz iterations and scales updates by Moonlight's <code>0.2 · √max(rows, cols)</code> factor. Embeddings, the LM head, and 1D norms (12.60M parameters, 14.9%) stay on <b>AdamW</b>. As Shah et al. showed, this split saves 288 MB, widens the critical batch size, and reaches target loss in ~1.4–2.0× fewer steps than AdamW alone.</p>",
                "<p>Two stability mechanisms already in <code>model.py</code> keep training smooth across all 12,900 steps. <b>QK-Norm</b> normalizes queries and keys per head before RoPE to keep attention logits bounded, while <b>logit z-loss</b> (<code>1e-4 · log(Z)²</code>) prevents softmax drift alongside gradient clipping at <code>1.0</code>. Both optimizers follow the <b>WSD schedule</b> in <code>src/schedule.py</code> (MiniCPM / Hägele et al.). Run a 300-step linear warmup, a flat <code>1.0×</code> Stage-1 plateau on FineWeb-Edu, and a <code>1 − √p</code> cooldown over the last 10% on your 214-paper plus replay mix.</p>",
                "<p>Wall-clock planning depends on sustained throughput rather than spec-sheet peaks. An 8 GB RTX 4060 peaks at <b>30.2 TF/s</b> in BF16 with FP32 accumulation—half its FP16-accumulation rating—and sustains about <b>16–20 TF/s</b> with <code>--compile</code>. At <b>18 TF/s</b> and Dragon's <b>0.620 GFLOPs/token</b> (<code>×1.15</code> for selective checkpointing), training runs at <b>~25,200 tok/s</b> and finishes a <b>1.69B-token Chinchilla run in 18.6 hours</b>. On an 8 GB Apple Silicon laptop sustaining 12 TF/s via MPS, Hatchling 42M finishes Chinchilla (852M) in <b>7.5 hours</b>. A 100M proof-of-life run finishes in <b>under 55 minutes</b>.</p>",
            ],
            formula="B<sub>glob</sub> = B<sub>micro</sub> · A<sub>accum</sub> · S   &nbsp;·&nbsp;   WSD<sub>decay</sub>(p) = 0.05 + 0.95 · (1 − √p)   &nbsp;·&nbsp;   Hours = (D · FLOPs/tok) ÷ (TF/s · 3,600)",
            aside=(
                "Copy-pasteable configs/dragon_85m.json and exact two-stage CLI commands",
                [
                    "Save this JSON as <code>configs/dragon_85m.json</code> inside <code>open-pretrain</code>.",
                    "<pre><code>{\n"
                    "  \"name\": \"dragon-85m-8gb\",\n"
                    "  \"notes\": \"84,562,176 params; 1.96 GB peak VRAM (ckpt+chunked CE) or 2.43 GB vanilla\",\n"
                    "  \"model\": {\n"
                    "    \"vocab_size\": 16384, \"n_layer\": 12, \"n_head\": 12, \"n_kv_head\": 4,\n"
                    "    \"d_model\": 768, \"d_ff\": 1920, \"max_seq_len\": 2048,\n"
                    "    \"rope_theta\": 500000.0, \"qk_norm\": true, \"tie_embeddings\": true,\n"
                    "    \"mtp_depth\": 0, \"z_loss_weight\": 0.0001\n"
                    "  },\n"
                    "  \"training\": {\n"
                    "    \"batch_size\": 4, \"grad_accum\": 32, \"seq_len\": 1024,\n"
                    "    \"steps\": 12900, \"warmup_steps\": 300,\n"
                    "    \"adam_lr\": 0.0006, \"muon_lr\": 0.02, \"weight_decay\": 0.1\n"
                    "  }\n"
                    "}</code></pre>",
                    "<b>Stage 1</b> runs 11,610 steps (1.52B tok) on FineWeb-Edu using <code>--stop-at 11610</code> so the full 12,900-step WSD horizon stays on its flat plateau. <b>Stage 2</b> resumes with <code>--allow-data-change</code> for the final 1,290 WSD cooldown steps (169M tok) on 10% papers and 90% replay.",
                    "<pre><code># Stage 1: run 11,610 plateau steps on FineWeb-Edu, keeping the 12,900-step WSD schedule horizon\n"
                    "python3 -m src.train --config configs/dragon_85m.json \\\n"
                    "  --data data/fineweb_edu_16k.bin --val-data data/papers_val_21.bin \\\n"
                    "  --optimizer muon --schedule wsd --steps 12900 --stop-at 11610 \\\n"
                    "  --save-dir checkpoints/dragon85 --compile\n\n"
                    "# Stage 2: resume from step 11,610 on the 10%-papers/90%-replay cooldown shard (3.27 epochs of 193 train papers)\n"
                    "python3 -m src.train --config configs/dragon_85m.json \\\n"
                    "  --data data/stage2_papers_replay_16k.bin --val-data data/papers_val_21.bin \\\n"
                    "  --optimizer muon --schedule wsd --steps 12900 \\\n"
                    "  --resume checkpoints/dragon85/checkpoint.pt --allow-data-change --compile</code></pre>",
                ],
            ),
            sidebar=(
                "Real wall-clock budgets across 8 GB hardware (Dragon 85M vs. Hatchling 42M)",
                [
                    ("RTX 4060 8 GB (~18 TF/s)", "Dragon 85M: <b>25.2k tok/s</b> → 1.69B Chinchilla in <b>18.6 hrs</b>."),
                    ("RTX 3070 8 GB (~15 TF/s)", "Dragon 85M: <b>21.0k tok/s</b> → 1.69B Chinchilla in <b>22.4 hrs</b>."),
                    ("Apple M3/M4 MPS (~12 TF/s)", "Hatchling 42M: <b>31.5k tok/s</b> → 0.85B Chinchilla in <b>7.5 hrs</b>."),
                    ("10-min Hatchling smoke run", "42M × 4 epochs of 193 papers (20.7M tok) → <b>7–11 minutes</b> on any 8 GB box."),
                ],
            ),
            legend=[
                ("#38bdf8", "WSD learning rate multiplier"),
                ("#42dfa9", "Stage 1: Open base plateau (90%)"),
                ("#f5a65b", "Stage 2: Paper annealing (10%)"),
                ("#b4a0ff", "Global batch tokens / step"),
            ],
            fields=[
                ("Micro-batch (B_micro)", 1, 8, 1, 4, "", 2),
                ("Grad accumulation steps", 1, 64, 1, 16, "×", 64),
                ("GPU sustained rate (TF/s)", 8, 45, 1, 18, " TF", 18),
            ],
            presets=[
                ("2× global batch at ½ VRAM (B=2, acc=64)", [2, 64, 18]),
                ("Dragon 85M 65K batch (B=4, acc=16)", [4, 16, 18]),
                ("Dragon 85M 131K batch (B=4, acc=32)", [4, 32, 18]),
                ("Apple Silicon laptop (B=2, acc=32, 12 TF)", [2, 32, 12]),
            ],
            limits="Fixes Dragon 85M (0.620 GFLOPs/tok × 1.15 checkpointing = 0.713 GFLOPs/tok), S = 1,024, and Chinchilla D = 1.691B tokens. Newton-Schulz adds under 2% time at B_glob ≥ 65K. <b>Check:</b> at B = 4, accum = 16, B_glob = 65,536 tok/step (25,807 steps, 18.6 h at 18 TF/s). Click preset 1 (B = 2, accum = 64) to double B_glob to 131,072 while halving activation VRAM.",
            lab_spec=dict(
                key="dragon_loop",
                inputs=["B_micro", "grad_accum", "tf_s"],
                primary_readout="tokens_per_step",
                formulas=[
                    "S = 1024; D_chinchilla = 1_691_243_520; eff_flops_tok = 0.6205e9 * 1.15",
                    "tokens_per_step = B_micro * grad_accum * S",
                    "total_steps = ceil(D_chinchilla / tokens_per_step)",
                    "tok_per_sec = (tf_s * 1e12) / eff_flops_tok",
                    "step_sec = tokens_per_step / tok_per_sec",
                    "chinchilla_hours = D_chinchilla / tok_per_sec / 3600.0",
                    "stage2_hours = 0.10 * chinchilla_hours",
                    "act_ckpt_mb = (12 * B_micro * S * 768 * 2 + 34 * B_micro * S * 768) / 1e6",
                ],
                check_default=dict(inputs=[4, 16, 18], readout=65536.0),
                check_trial=dict(inputs=[2, 64, 18], readout=131072.0),
            ),
        ),
        # =====================================================================
        # PART 5 — PROVING DRAGON LEARNED
        # =====================================================================
        dict(
            key="dragon_eval",
            toc="Held-out BPB & diagnostics",
            kicker="Step 5 · Proving Dragon Learned",
            title="Did Dragon learn pretraining—or memorize 214 PDFs?",
            jump_label="Test BPB invariance and spot memorization curves",
            tool_title="Bits Per Byte (BPB) & Memorization-vs-Generalization Monitor",
            aria="Training and held-out validation bits-per-byte curves across epochs showing the onset of memorization alongside a tokenizer-invariant BPB comparator",
            fig_size="dual",
            primary_aid="2309.14322",
            prose=[
                "<p>Watching training loss drop from <code>9.70</code> to <code>0.80</code> confirms your backward pass works, while leaving open whether Dragon learned general technical language or memorized 214 PDFs verbatim. Separating real generalization from memorization requires two ground rules before step 0: a <b>paper-level holdout split</b> and a <b>tokenizer-invariant metric</b>.</p>",
                "<p>First, <b>never split random token windows inside one joined text file</b>, since papers repeat notation, headers, and citations from page 1 to page 30. Random 1,024-token slices leak each paper's wording into validation and fake a low <code>val_ce</code>. Sort all 214 arXiv IDs and quarantine <b>21 full papers</b> (~560K tokens, ~2.0 MB UTF-8) across every topic into <code>data/papers_val_21.bin</code>. Keep them out of tokenizer merges, Stage 1, and Stage 2, and pass <code>--val-data data/papers_val_21.bin</code> to <code>src/train.py</code> so every <code>--eval-every</code> check scores the same seeded windows.</p>",
                "<p>Second, <b>convert cross-entropy nats into Bits Per Byte (BPB)</b> before comparing tokenizers or models. Comparing tokenizers by raw cross-entropy or perplexity is like comparing cars in miles per tank when one holds 10 gallons and the other holds 15. <b>BPB</b> puts every model on the same miles-per-gallon unit: bits per raw UTF-8 byte. Because a denser 3.60 B/tok vocabulary packs more text per token than a 3.25 B/tok table, it can show higher per-token loss while compressing UTF-8 better. Divide nats by <code>ln(2) ≈ 0.6931</code> for bits per token, then divide by <code>bytes / token</code>: <code>BPB = (val_ce ÷ ln 2) ÷ (Bytes ÷ Tokens)</code>. Scoring <code>2.40 nats</code> at <code>3.60 B/tok</code> equals <b>0.962 BPB</b>, beating <code>2.30 nats</code> at <code>3.25 B/tok</code> (<b>1.021 BPB</b>).</p>",
                "<p>Track the <b>generalization gap</b> (<code>val_BPB − train_BPB</code>) as paper epochs grow. From epochs 1 to 4, train and held-out BPB fall together as Dragon picks up ML terminology and tensor notation. Between epochs 5 and 12 with no replay, held-out BPB flattens while train BPB keeps sinking. Past 12–16 paper-only epochs, held-out BPB bends upward as the weights memorize verbatim lines from the 193 train papers—the repetition trap Lee et al. measured.</p>",
                "<p>Following Wortsman et al. and OLMo 2, log three scalars next to <code>val_ce</code> so you can triage a 3 a.m. <b>loss spike</b>: pre-clip grad norm, max logit (<code>logits.abs().max()</code>), and QK-Norm scale. A brief 0.3-nat blip that snaps back in 20 steps often comes from an ugly table or hex dump and needs no fix. Rising grad norms paired with drifting <code>logsumexp(logits)</code> point to an aggressive learning rate or disabled z-loss. Reload the last clean checkpoint (<code>--resume checkpoints/dragon85/checkpoint.pt</code>), cut <code>muon_lr</code> by 25%, and verify <code>qk_norm: true</code> with <code>z_loss_weight: 1e-4</code>.</p>",
                "<p>A decade of public <b>compute multipliers</b> (<a href=\"#ref-2403.05812\">Epoch AI</a>: ~3×/year effective gain across 2012–2023) makes this 8 GB stack practical. The guide's 84.6M (<code>d=768</code>) and 42.6M (<code>d=512</code>) sizes match <code>open-pretrain/src/model.py</code>, while <a href=\"https://github.com/open-pretraining/open-pretrain/blob/main/scripts/dragon_train.py\"><code>scripts/dragon_train.py</code></a> ships <code>--preset dragon-8gb</code> (<b>85.71M</b>) for the 8 GB build and a 20-second <code>--preset hatchling</code> (<b>4.76M</b>) smoke test. We verified <code>scripts/dragon_train.py</code> live in a Python 3.12 virtualenv on Apple Silicon MPS (default FP32 loop; pass <code>--bf16</code> on CUDA for mixed precision) using the 214-paper <code>abstracts.txt</code> (106,052 train + 11,262 val = 117,314 2K-BPE tokens). On a 200-step 4.76M Hatchling run, Hybrid Muon drove <code>val_bpb</code> from <b>3.534 → 1.919</b> in <b>23.3s</b> (~35.1k tok/s), with a <b>40.2 MB</b> checkpoint (<b>29.6% smaller</b> than AdamW's 57.1 MB) and post-step active MPS memory of <b>76.5 MB</b> vs. AdamW's 93.4 MB (note: transient forward/backward peaks are higher, and the script now samples across forward, backward, and optimizer steps). AdamW reached <b>1.967 BPB</b> in <b>19.3s</b> (~42.4k tok/s). On the full <b>85.71M <code>dragon-8gb</code></b> chassis (<code>L=12, d=640, GQA=10/2, V=16,384, S=1,024, ckpt=True, chunkCE=256</code>), <code>val_bpb</code> fell from <b>3.444 → 3.142</b> in 2 steps, confirming tokenizer-invariant BPB across an 8× larger vocab with <b>1.09 GB</b> post-step active tensors and <b>3.26 GB</b> driver memory. Full 1.69B-token Chinchilla runs were not executed here; the full-run targets in the sidebar below are illustrative projections.</p>",
            ],
            formula="BPB = (val_ce ÷ ln 2) ÷ (UTF-8 Bytes ÷ Tokens)   &nbsp;·&nbsp;   Untrained ceiling = log₂(V) ÷ (Bytes/tok)",
            aside=(
                "Diagnostic checklist: illustrative loss curves to watch for",
                [
                    "<b>1. Healthy WSD Dragon (Stage 1 → Stage 2, illustrative pattern):</b> <code>val_ce</code> on the 21 held-out papers drops steadily through Stage 1; during a well-tuned 10% WSD cooldown at 3.27 epochs on the 193 train papers, held-out BPB typically steps down another <b>~0.10–0.22 BPB</b> while prompts like <i>\"Under the Chinchilla scaling law, doubling model parameters at fixed compute\"</i> produce coherent domain text.",
                    "<b>2. Papers-only memorizer (no Stage 1, 30+ epochs, illustrative pattern):</b> <code>train_BPB</code> sinks toward <code>&lt;0.30</code> while <code>val_BPB</code> on the 21 unseen papers stalls and bends upward. Prompts from the 193 train papers autocomplete verbatim, while prompts from the 21 val papers dissolve into citation noise.",
                    "<b>3. Attention or logit spike:</b> Grad norm jumps past <code>10×</code> median and stays high, pushing <code>val_ce</code> toward <code>ln(V) ≈ 9.70</code> or <code>NaN</code>. Verify <code>qk_norm=True</code>, <code>z_loss_weight=1e-4</code>, <code>clip_grad_norm_(1.0)</code>, and FP32 AdamW <code>eps=1e-8</code>.",
                    "<b>4. Run it yourself in a clean virtualenv (PyTorch MPS &amp; CUDA).</b> Flags include <code>--corpus</code>, <code>--preset</code>, <code>--optimizer</code>, <code>--steps</code>, <code>--batch-size</code>, <code>--grad-accum</code>, <code>--seq-len</code>, <code>--seed</code>, <code>--out-dir</code>, <code>--prompt</code>, <code>--dry-run</code>, and <code>--metrics-out</code>.<pre><code>uv venv dragon-venv &amp;&amp; uv pip install --python dragon-venv/bin/python torch numpy\n"
                    "dragon-venv/bin/python scripts/dragon_train.py --corpus corpus/abstracts.txt --preset hatchling --optimizer muon --steps 200\n"
                    "dragon-venv/bin/python scripts/dragon_train.py --corpus corpus/abstracts.txt --preset dragon-8gb --dry-run</code></pre>",
                    "<b>5. Using open-weight models in OpenCode (and why Dragon 85M stops at pretraining).</b> An 85M base model trained from scratch predicts next tokens; it has no instruction tuning, tool-calling grammar, or 32K repo context, so it will not replace a coding agent. Once you want to run a post-trained open-weight coding model (such as Qwen3, DeepSeek, GLM-4.5, or Llama 3) locally inside <b>OpenCode</b>, serve it over an OpenAI-compatible endpoint with <b>Ollama</b> (<code>OLLAMA_CONTEXT_LENGTH=32768 ollama serve</code>, or <code>ollama launch opencode</code>) or <b>vLLM</b>, and point <code>~/.config/opencode/opencode.json</code> at it:<pre><code>{\n"
                    "  \"$schema\": \"https://opencode.ai/config.json\",\n"
                    "  \"provider\": {\n"
                    "    \"local\": {\n"
                    "      \"npm\": \"@ai-sdk/openai-compatible\",\n"
                    "      \"name\": \"Ollama (local)\",\n"
                    "      \"options\": { \"baseURL\": \"http://localhost:11434/v1\", \"apiKey\": \"ollama\" },\n"
                    "      \"models\": { \"qwen3:8b\": { \"name\": \"Qwen3 8B Local\" } }\n"
                    "    }\n"
                    "  },\n"
                    "  \"model\": \"local/qwen3:8b\"\n"
                    "}</code></pre>Raise <code>OLLAMA_CONTEXT_LENGTH</code> to at least <code>16384</code>–<code>32768</code> so OpenCode can hold repository files and tool traces without truncating at Ollama's 4K default.",
                ],
            ),
            sidebar=(
                "Illustrative held-out 21-paper BPB projections (~2.0 MB UTF-8; not measured full runs)",
                [
                    ("Step 0 (analytical uniform init, V=16k)", "<code>val_ce ≈ ln(16,384) = 9.70 nats</code> → <b>3.89 BPB</b> at 3.60 B/tok (exact mathematical baseline)."),
                    ("Hatchling 42M (20.7M smoke, projected)", "<code>val_ce ~4.3 nats</code> → <b>~1.72 BPB</b> (illustrative sanity-check range; not measured at 42M)."),
                    ("Dragon 85M (end Stage 1, projected)", "<code>val_ce ~2.7 nats</code> → <b>~1.07 BPB</b> (illustrative 1.52B-token target before paper cooldown)."),
                    ("Dragon 85M (post WSD Stage 2, projected)", "<code>val_ce ~2.25–2.40 nats</code> → <b>~0.90–0.96 BPB</b> (illustrative full-run projection; measured runs in this repo are the 200-step Hatchling and 2-step dragon-8gb checks above)."),
                ],
            ),
            legend=[
                ("#42dfa9", "Train BPB (193 papers)"),
                ("#38bdf8", "Held-out BPB (21 unseen papers, WSD)"),
                ("#f26d7d", "Held-out BPB (papers-only overfit)"),
                ("#f5a65b", "Your current BPB reading"),
            ],
            fields=[
                ("Held-out cross-entropy (nats)", 1.50, 4.50, 0.05, 2.40, " nat", 2.30),
                ("Tokenizer density (bytes/tok)", 2.20, 5.20, 0.05, 3.60, " B/t", 3.25),
                ("Paper epochs completed", 1, 40, 1, 4, " ep", 24),
            ],
            presets=[
                ("Lower CE trap (2.30 nat, 3.25 B/t, 24 ep)", [2.30, 3.25, 24]),
                ("Dragon 85M WSD sweet spot (4 ep)", [2.40, 3.60, 4]),
                ("Strong Dragon (2.10 nat, 3.60 B/t)", [2.10, 3.60, 4]),
                ("Early checkpoint (4.20 nat, 1 ep)", [4.20, 3.60, 1]),
            ],
            limits="BPB conversion (val_ce / ln 2) / (bytes/tok) is exact for any byte-complete tokenizer on the same UTF-8 text. Curves illustrate train/val split behavior on a ~5.17M-token train set with and without Stage-1 replay. <b>Check:</b> at 2.40 nats and 3.60 B/tok, BPB is 0.962 bits/byte. Click 'Lower CE trap' (2.30 nats, 3.25 B/tok) to see BPB worsen to 1.021 despite lower raw cross-entropy.",
            lab_spec=dict(
                key="dragon_eval",
                inputs=["ce_nats", "bpt", "epochs"],
                primary_readout="bpb",
                formulas=[
                    "bpb = (ce_nats / Math.LN2) / bpt",
                    "bits_per_token = ce_nats / Math.LN2",
                    "perplexity = Math.exp(ce_nats)",
                    # Qualitative curve functions over e in [1..40] for the SVG plot:
                    "train_bpb(e) = 0.22 + 1.25 * Math.pow(e, -0.48)",
                    "val_bpb_wsd(e) = 0.88 + 0.65 * Math.pow(e, -0.55) + 0.0025 * Math.max(0, e - 8)",
                    "val_bpb_papers_only(e) = 1.08 + 0.55 * Math.pow(e, -0.45) + 0.018 * Math.pow(Math.max(0, e - 5), 1.15)",
                ],
                check_default=dict(inputs=[2.40, 3.60, 4], readout=(2.40 / 0.6931471805599453) / 3.60),
                check_trial=dict(inputs=[2.30, 3.25, 24], readout=(2.30 / 0.6931471805599453) / 3.25),
            ),
        ),
    ],
    takeaway="Fitting Dragon inside 8.0 GB comes down to budgeting every tensor pool against the hardware limit. Pair a tied 16,384-entry uint16 vocabulary with Hybrid Muon on the 2D hidden matrices, then apply selective checkpointing and chunked cross-entropy logits to hold peak VRAM near 2.0–3.2 GB. Accumulate micro-batches into a 131K-token global step and run Stage 1 on open text before a 3.27-epoch WSD cooldown on the 193 training papers. Score every checkpoint in bits per byte on the 21 unseen papers.",
    quiz=[
        (
            "All 214 full papers total ~5.73M tokens. How many full passes would an 85M Dragon need to hit Chinchilla's 20×N (1.69B tokens) using ONLY those 214 papers?",
            ["~4 passes", "~30 passes", "~295 passes"],
            2,
            "1,691M ÷ 5.73M ≈ 295 passes—about 74× past Muennighoff's 4-epoch knee. That is why Dragon trains on an open Stage-1 corpus and saves the 193 train papers for a 3.27-epoch WSD cooldown.",
        ),
        (
            "You drop B_micro from 4 to 2 to save activation VRAM, while raising grad_accum from 32 to 64 (S = 1,024). What happens to the global batch size per optimizer step?",
            ["It halves to 65,536 tokens", "It stays identical at 131,072 tokens", "It doubles to 262,144 tokens"],
            1,
            "B_glob = B_micro × grad_accum × S = 2 × 64 × 1,024 = 131,072 tokens—identical to 4 × 32 × 1,024 while cutting micro-batch activation memory in half.",
        ),
        (
            "Tokenizer A (3.60 B/tok) scores 2.40 nats on the 21 held-out papers. Tokenizer B (3.25 B/tok) scores 2.30 nats on those same papers. Which model predicts them better?",
            ["Tokenizer A (0.962 vs. 1.021 BPB)", "Tokenizer B (2.30 < 2.40 nats)", "They tie because cross-entropy is scale-free"],
            0,
            "Divide nats by (ln 2 × bytes/tok): Tokenizer A = (2.40 / 0.6931) / 3.60 = 0.962 bits/byte, beating Tokenizer B's (2.30 / 0.6931) / 3.25 = 1.021 bits/byte.",
        ),
    ],
    timeline=[
        ("2015–19", "BPE & AdamW Foundations (1508.07909, 1711.05101)", "Subword BPE made compact vocabularies practical. Decoupled weight decay (AdamW) became the standard 16 B/param workhorse."),
        ("2022", "Chinchilla, FlashAttention & Selective Checkpointing (2203.15556, 2205.14135, 2205.05198)", "Three papers reshaped small-GPU training in one year: 20×N token scaling, O(S) IO-aware exact attention, and surgical activation recompute."),
        ("2023", "Data-Constrained Scaling & High-Density Textbooks (2305.16264, 2306.11644, 2309.14322)", "Muennighoff measured the 4-epoch wall. Phi textbooks showed data quality beats raw size. Wortsman mapped QK-Norm and z-loss stability rules."),
        ("2024", "WSD, Open Corpora, Vocab Scaling & Liger Kernels (2404.06395, 2406.17557, 2407.13623, 2410.10989)", "MiniCPM and Hägele spread WSD annealing. FineWeb-Edu and Dolma opened base data. Tao proved small models want small vocabs, and Liger Kernel chunked CE."),
        ("2025", "Muon Hybrid & Data-Centric Small Models (2502.16982, 2505.02222, 2502.02737, 2501.00656)", "Moonlight and Essential AI scaled Hybrid Muon (12 B/p on 2D matrices). SmolLM2 and OLMo 2 showed staged curricula lift sub-2B models."),
        ("2026", "Single-Card 8 GB Modern Recipes (open-pretrain)", "RMSNorm, RoPE, GQA, QK-Norm, SwiGLU, Flash SDPA, 16K uint16 BPE, Hybrid Muon, chunked CE, and WSD fit a full 85M stack under 3.2 GB VRAM."),
    ],
    open_questions=[
        ("What clean synthetic recipe can expand 214 papers without model collapse?", "Rewriting proofs, equations, and Q&A from the 214 papers can grow 5.73M tokens by 5–10×. Unchecked synthetic loops still risk flattening rare notation and spreading math bugs."),
        ("Does Muon's ~1.5–2× step edge over AdamW hold during Stage-2 annealing?", "Muon's orthogonal updates shine on the stable plateau. Momentum resets and LR coupling during short domain cooldowns remain open at sub-150M scale."),
        ("Should an 85M Dragon spend compute on Multi-Token Prediction (MTP) or next-token loss?", "DeepSeek-V3 proved MTP works at 671B scale. At 85M weights, an extra head fights for scarce hidden width—making BPB tests on 8 GB GPUs a sharp weekend project."),
        ("How small can a domain model shrink before broad Stage-1 data stops helping?", "Below 30M weights, tight capacity forces a harder trade between broad fluency and sharp ML focus. Mapping the Pareto curve from 15M to 124M stays open."),
    ],
    debates=[
        dict(
            title="Should a small domain LLM train on pure domain text, or pretrain broadly and anneal?",
            claim_a=(
                "Pure Domain / Textbook-First",
                "Inspired by Textbooks Are All You Need (2306.11644), this camp argues an 85M model cannot spare weights on web chatter. Spend every weight on clean technical prose, math, and code.",
            ),
            claim_b=(
                "Broad Open Stage 1 + WSD Domain Annealing",
                "Citing Muennighoff et al. (2305.16264), MiniCPM (2404.06395), and Ibrahim et al. (2403.08763), this camp notes 214 papers hold just 5.73M tokens. Pure paper training forces 295 epochs and memorization without a 1B+ base like FineWeb-Edu (2406.17557).",
            ),
            verdict="At 5.73M paper tokens, pure domain training loses on held-out BPB. Broad Stage-1 text (FineWeb-Edu or Dolma) plus a 3–4 epoch WSD cooldown wins.",
            aids=["2306.11644", "2305.16264", "2404.06395", "2406.17557"],
        ),
        dict(
            title="On an 8 GB GPU, shrink the vocab to 16K or keep a standard 50K–128K tokenizer?",
            claim_a=(
                "Lean 8K–16K Domain-Matched uint16 BPE",
                "Tao et al. (2407.13623) and Dagan et al. (2402.01035) show small models get better loss per FLOP from small vocabs. At 85M scale, V = 16,384 keeps embeddings under 15%, stays uint16, and cuts logit VRAM 3–8×.",
            ),
            claim_b=(
                "Standard 50K–128K Shared Tokenizer",
                "Reusing GPT-2 50K or Llama 3 128K keeps eval pipelines uniform. It also allows logit distillation from larger teachers and tighter compression on code or non-English text.",
            ),
            verdict="Unless you distill logits from a fixed teacher, a 16,384 uint16 domain BPE wins on 8 GB cards. If you keep V ≥ 50K, chunked CE (2410.10989) is mandatory.",
            aids=["2407.13623", "2402.01035", "2410.10989"],
        ),
        dict(
            title="Is Hybrid Muon worth the extra code over AdamW at 42M–124M scale?",
            claim_a=(
                "Hybrid Muon (2D Hidden) + AdamW (Emb/Norms)",
                "Moonlight (2502.16982) and Essential AI (2505.02222) show Muon drops second moments on 85% of Dragon's weights, saving 288 MB. It widens critical batch size and hits target loss in fewer tokens with tiny Newton-Schulz cost.",
            ),
            claim_b=(
                "Pure AdamW + Standard Cosine/WSD",
                "AdamW (1711.05101) has ten years of tuning rules and one LR instead of two. Native fused CUDA kernels also narrow wall-clock gaps at small micro-batches.",
            ),
            verdict="With open-pretrain's tuned builder (muon_lr = 0.02, adam_lr = 6e-4, scale 0.2·√max(m,n)), Muon earns its VRAM and loss edge. Keep AdamW as your clean A/B baseline.",
            aids=["2502.16982", "2505.02222", "1711.05101"],
        ),
    ],
    sources=[
        "2203.15556",
        "2305.16264",
        "2406.17557",
        "2402.00159",
        "2306.11644",
        "2404.06395",
        "2502.02737",
        "2403.05812",
        "2403.08763",
        "2407.13623",
        "2402.01035",
        "1508.07909",
        "2205.05198",
        "2205.14135",
        "2410.10989",
        "1711.05101",
        "2502.16982",
        "2505.02222",
        "2405.18392",
        "2305.13245",
        "2501.00656",
        "2309.14322",
        "2107.06499",
    ],
    verified_date="2026-12-23",
    check="Verified 214-paper CC0 abstract counts, scaled 214-paper full-text totals, and OpenLLM parameter counts (42.61M, 84.56M, 123.88M, 254.45M). Checked 8.0 GB VRAM math, attention-inclusive 18.6h Chinchilla throughput in both hero simulator and dragon_loop lab, Muennighoff saturation, BPB invariance, checkpointed chunked CE, two-stage --stop-at / --allow-data-change resume, short live MPS smoke runs (200-step Hatchling and 2-step dragon-8gb), and all 23 arXiv IDs against papers.json. Full 1.69B-token validation scores are labeled as illustrative projections.",
    revisions=[
        ("2026-12-23", "Upgraded under /guides/how-to-pretrain-your-dragon/ with an architecture pipeline diagram in the hero blueprint plus dual-panel conceptual visuals for gradient accumulation and Bits-Per-Byte unit conversion."),
        ("2026-12-23", "Verification corrections: added --stop-at 11610 and --allow-data-change to the Stage-2 WSD resume recipe; wrapped the Part 3 chunked cross-entropy example in torch.utils.checkpoint so it holds the 67 MB peak; included attention FLOPs (12·L·d·S) in the Dragon hero simulator so its 18.6h estimate matches the guide; labeled full-run held-out validation BPB figures as illustrative projections; and clarified FP32 vs. BF16 VRAM accounting and MPS memory sampling in scripts/dragon_train.py."),
        ("2026-12-23", "Updated all corpus counts, splits, quiz numbers, dragon_corpus lab presets, and live MPS benchmarks to the 214-paper catalog across 23 verified citations, and tightened prose for readability."),
    ],
)
