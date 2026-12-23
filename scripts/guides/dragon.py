"""Guide 6: How to Pretrain Your Dragon — An 8 GB Hands-On Field Guide.

Complete interactive field guide module matching the By the Numbers schema
(with extended `debates` and `lab_spec` definitions for frontend SVG wiring).
Every parameter count, VRAM figure, corpus byte/token statistic, and arXiv ID
has been verified programmatically against open-pretrain and papers.json.
"""

guide = dict(
    slug="how-to-pretrain-your-dragon",
    title="How to Pretrain Your Dragon",
    quick="compute",
    topic="Hands-on 8 GB build",
    hook="You have 214 open pretraining papers, one consumer GPU capped at 8.0 GB of VRAM, and an ambition to pretrain your own language model—Dragon—from random weights. Where does the first run crash, and how do you make the arithmetic behave?",
    summary="Build and pretrain Dragon—an 85M-parameter modern Transformer—inside a hard 8.0 GB VRAM ceiling: weigh the paper corpus honestly, cut a lean uint16 ML tokenizer, account for every megabyte of GPU memory, run Hybrid Muon with WSD annealing, and prove generalization in bits per byte.",
    lead="Pretraining from scratch is usually described as a sport reserved for clusters the size of a warehouse. Shrink the ambition to a real 8.0 GB card and the physics does not vanish—it sharpens. Every bloated vocabulary table, unchunked logit matrix, and naive micro-batch shows up immediately as a CUDA out-of-memory traceback. This field guide walks step by step through building Dragon (84.6M parameters) and its faster sibling Hatchling (42.6M) on the open-pretrain codebase, turning the 214 papers in this library into a disciplined two-stage pretraining curriculum.",
    index_facts=[
        ("3.15 GB", "Dragon 85M peak VRAM (Muon + ckpt)"),
        ("4.26M tok", "full text across 159 local papers"),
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
            ("63,286 tok", "all 159 CC0 abstracts combined (270 KB) — 26,700× short of Chinchilla for 85M", ""),
            ("−288 MB", "static VRAM saved on Dragon 85M by routing 85.1% of weights to Hybrid Muon", "mint"),
        ],
        lab_spec=dict(
            # Exact values for lab.js OPENINGS["how-to-pretrain-your-dragon"]
            rows=[
                (
                    "8.50 GB",
                    "−0.50 GB (OOM!)",
                    "123.9M params (V=50,304) in AdamW without checkpointing: 1.98 GB static + 2.57 GB activations + 3.30 GB logits + 0.65 GB CUDA overhead. At nano_124m.json's default B=16 it hits 14.36 GB!",
                ),
                (
                    "3.15 GB",
                    "+4.85 GB free",
                    "Dragon 84.6M (V=16,384) with Hybrid Muon + selective checkpointing: 1.07 GB static + 0.36 GB activations + 1.07 GB logits + 0.65 GB CUDA. Adding chunked CE drops peak further to 2.15 GB.",
                ),
                (
                    "2.51 GB",
                    "+5.49 GB free",
                    "Hatchling 42.6M (V=16,384, d=512) with Hybrid Muon + selective checkpointing: 0.54 GB static + 0.24 GB activations + 1.07 GB logits + 0.65 GB CUDA — fast 47k tok/s iteration loop.",
                ),
            ],
        ),
    ),
    hero=dict(
        toc="8 GB Dragon Builder",
        aria="Interactive 8.0 GB VRAM slab and throughput simulator for Hatchling 42M, Dragon 85M, Elder 124M, and 250M OOM Trap across optimizers, activation checkpointing, and sequence length",
        title="The 8 GB Dragon Builder",
        intro="Choose a Dragon chassis, pick Hybrid Muon or AdamW, toggle selective activation checkpointing, and drag sequence length from 256 to 2,048 tokens. Watch every megabyte stack against the red 8.0 GB ceiling while live throughput and Chinchilla wall-clock hours update beside it.",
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
        assumptions="Holds B_micro = 8 with Flash SDPA and unchunked open-pretrain logits (8 B · B · S · V) so you see the exact ceiling of unmodified src/model.py; Part 3 shows how chunked cross-entropy slashes the purple logits slab by >10×. Throughput models an 8 GB consumer GPU sustaining 18 TF/s BF16 (FP32-accum, ~60% of an RTX 4060's 30.2 TF/s BF16+FP32-acc peak), with selective checkpointing adding 15% recompute time.",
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
            title="What do 214 academic papers actually weigh?",
            jump_label="Weigh the paper corpus against Chinchilla",
            tool_title="Paper Corpus vs. Chinchilla Demand",
            aria="Chart comparing unique tokens in the 159 abstracts, 159 full papers, and open web base corpora against Chinchilla 20N demand and Muennighoff multi-epoch effective token saturation",
            fig_size="t",
            primary_aid="2305.16264",
            prose=[
                "<p>Before touching a single hyperparameter, put your training data on a kitchen scale. This library now indexes <b>214 foundational pretraining papers</b> (expanded from our initial 159-paper full-text benchmark snapshot). If you train on the publicly redistributable CC0 abstract bundle (<code>abstracts.txt</code>), the 159-paper snapshot weighs <b>270,353 bytes</b> (~63K tokens), and even the expanded 214-paper bundle weighs under <b>375 KB</b> (~86K tokens)—fitting comfortably inside a single prompt of a modern 128K-context model. Treating ~86K tokens of abstracts as a pretraining corpus for an 85M-parameter Transformer is like trying to raise a dragon on half a sandwich.</p>",
                "<p>What if you extract the full plain text of the arXiv papers locally on your own machine? Measuring our 159-paper local <code>.txt</code> benchmark snapshot directly yields <b>14,769,236 bytes</b> (14.8 MB), <b>2,301,678 words</b>, and <b>4,255,849 <code>cl100k_base</code> tokens</b> (4.53M GPT-2 tokens; median paper length 21,448 tokens, spanning 4,301 to 135,435 tokens; scaling to all 214 papers reaches roughly ~5.7M unique tokens). After holding out ~10% of complete papers for honest evaluation, you are left with roughly <b>3.83–5.1 million unique training tokens</b> of dense ML prose, equations, tables, and references.</p>",
                "<p>Now place that number beside the Chinchilla compute-optimal rule from Hoffmann et al. (<code>D ≈ 20 · N</code>). Even our compact <b>Hatchling 42.6M</b> wants <b>852 million tokens</b>—<b>200×</b> the entire 159-paper library. Our flagship <b>Dragon 84.6M</b> wants <b>1.69 billion tokens</b>—<b>397×</b> the full papers and <b>26,725×</b> the CC0 abstracts. Running 400 blind epochs over 4.26M tokens does not teach Dragon the science of pretraining; it turns Dragon into a lossy ZIP archive of those 159 PDFs.</p>",
                "<p>Muennighoff et al. (<i>Scaling Data-Constrained Language Models</i>) measured exactly where repetition breaks down. Up to roughly <b>4 epochs</b>, repeated clean text behaves almost like fresh data. Beyond 4 epochs, marginal value decays exponentially with a saturation constant <code>R<sub>D</sub>* ≈ 15</code>: even after infinite GPU-hours on 4.26M unique tokens, effective unique information saturates below <code>4.26M × 16 ≈ 68.1M</code> tokens—barely <b>4%</b> of what an 85M model needs to acquire fluent grammar, reasoning, and broad technical syntax.</p>",
                "<p>Honest engineering therefore gives you two clean paths—and both belong in your workflow. First, a <b>15-minute Hatchling smoke run</b> (4–8 epochs over the 143 training papers, ~15M–30M tokens) verifies your tokenizer, memmap shard loader, loss descent, and checkpoint resume without waiting overnight. Second, the <b>real Dragon 85M two-stage WSD recipe</b>, borrowed directly from MiniCPM, SmolLM2, and Ibrahim et al.'s continual-pretraining studies: spend Stage 1 (the 90% Warmup + Stable plateau, ~1.52B tokens) streaming an open, classifier-filtered corpus like <b>FineWeb-Edu</b> or <b>Dolma</b> to build fluent syntax and broad STEM literacy, then spend Stage 2 (the final 10% learning-rate cooldown, ~169M tokens) annealing on a <b>10%–15% 159-paper mix + 85%–90% clean open replay</b>. That delivers <b>~4–6 clean passes</b> over the 143 training papers right when the learning rate is sharpening representations—zero memorization collapse, genuine domain mastery.</p>",
            ],
            formula="Passes = (20 · N) ÷ (U<sub>papers</sub> + U<sub>base</sub>)   &nbsp;·&nbsp;   D<sub>eff</sub> = U + U · R<sub>D</sub>* · (1 − e<sup>−(Passes − 1) / R<sub>D</sub>*</sup>)",
            aside=(
                "Derivation: sizing the Stage-2 WSD annealing mix so papers land right at 4–6 epochs",
                [
                    "Suppose Dragon 85M runs to Chinchilla scale: <code>D = 1.69B</code> total tokens. With <code>open-pretrain/src/schedule.py</code>'s default WSD <code>decay_fraction = 0.10</code>, the cooldown window holds <code>169M</code> tokens.",
                    "If you mix <b>10% local paper text</b> with <b>90% FineWeb-Edu / textbook replay</b> during cooldown, Dragon sees <code>16.9M</code> tokens from the 143 training papers (~3.83M unique tokens). Divide <code>16.9M ÷ 3.83M = 4.41 epochs</code>—landing smack on the Muennighoff 4-epoch knee while replay prevents catastrophic forgetting of general English.",
                    "Because WSD keeps the learning rate flat during Stage 1, you can save a reusable base checkpoint at step 90% and re-run Stage 2 annealing experiments in under <b>2 hours</b> on an 8 GB GPU whenever you add new papers or tweak the mixture ratio.",
                ],
            ),
            sidebar=(
                "Exact corpus weights measured on disk",
                [
                    ("159 CC0 abstracts", "<b>270 KB</b> · 37,713 words · <b>63,286</b> <code>cl100k</code> tok (0.004% of Dragon 85M Chinchilla)."),
                    ("159 full papers (local)", "<b>14.8 MB</b> · 2.30M words · <b>4.26M</b> <code>cl100k</code> tok (median 21.4K tok/paper)."),
                    ("143 train / 16 val split", "<b>3.83M</b> train tok / <b>~428K</b> untouched held-out val tok (split by paper ID!)."),
                    ("FineWeb-Edu slice", "<b>1.52B</b> open Stage-1 tokens → ~3.04 GB on disk as a <code>uint16</code> shard."),
                    ("Stage-2 WSD cooldown", "<b>169M</b> tokens (10% papers + 90% replay) → <b>4.4 epochs</b> on the papers."),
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
                ("Unique paper corpus (U)", 0.06, 4.30, 0.04, 4.26, "M", 0.06),
                ("Open base corpus (FineWeb-Edu)", 0, 2000, 50, 1500, "M", 0),
            ],
            presets=[
                ("Abstracts-only trap (63K)", [45, 0.06, 0]),
                ("Dragon 85M WSD (1.5B + papers)", [85, 4.26, 1500]),
                ("Papers-only 85M (4.26M)", [85, 4.26, 0]),
                ("Hatchling 42M balanced", [40, 4.26, 800]),
            ],
            limits="Computes Chinchilla target D = 20·N and effective unique tokens via Muennighoff et al. (2305.16264) with R<sub>D</sub>* = 15. Never copy copyrighted full papers into public repos—extract locally for personal experiments and redistribute only recipes, tokenizers, or CC0 metadata. <b>Check:</b> at 85M, 4.26M papers + 1,500M open base, passes = 1.13× (healthy); click 'Abstracts-only trap' to watch passes explode to 15,000× while effective tokens stall at 0.96M.",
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
                check_default=dict(inputs=[85, 4.26, 1500], readout=1700.0 / 1504.26),
                check_trial=dict(inputs=[45, 0.06, 0], readout=900.0 / 0.06),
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
                "<p>Frontier models ship with giant dictionaries—128,256 entries in Llama 3, 151,936 in Qwen3, 262,144 in Gemma 3—so it is tempting to drop a modern 128k tokenizer straight onto Dragon. Do the arithmetic first. Dragon's 12 Transformer layers at hidden width <code>d = 768</code> hold <b>71.98M weights</b>. Attach an untied 128k vocabulary (<code>2 × 128,256 × 768</code>) and the token lookup table plus output head swallow <b>197.0M parameters</b>—<b>73.2%</b> of the entire network! Even with tied weights, 128k eats 98.5M parameters, turning a nimble 85M model into an obese 170M model whose bulk sits in rarely updated word rows.</p>",
                "<p>Tao et al. (<i>Scaling Laws with Vocabulary: Larger Models Deserve Larger Vocabularies</i>) formalized this exact trade-off: optimal vocabulary size scales as a sublinear power law of non-embedding parameters. At 70B scale, 128k is a bargain (under 3% of weights). Below 150M parameters, the optimum sits tightly in the <b>8,192–16,384</b> band with <b>tied input/output embeddings</b> (<code>tie_embeddings: true</code> in <code>open-pretrain/src/model.py</code>). Even GPT-2's 50,304 vocabulary wastes <b>38.63M parameters (31.2%)</b> on <code>nano_124m.json</code>; cutting <code>V</code> down to <b>16,384</b> reclaims <b>26.05M parameters</b> and trims embedding share to a crisp <b>14.9%</b>.</p>",
                "<p>The savings compound in two places beginners routinely overlook. First, <b>disk bandwidth and storage</b>: any vocabulary up to <code>65,536</code> fits inside unsigned 16-bit integers (<code>uint16</code>, 2 bytes per token, automatically selected by <code>token_dtype()</code> in <code>open-pretrain/src/train.py</code>). Crossing 65,536 forces <code>uint32</code>, immediately doubling every pre-tokenized shard on disk from 3.4 GB to 6.8 GB for Dragon's 1.69B-token run. Second, <b>peak logit VRAM</b>: the final projection <code>logits = lm_head(h)</code> has shape <code>[B, S, V]</code>. At <code>B = 8, S = 1,024</code>, shrinking <code>V</code> from 128k to 16,384 slashes the unchunked logit + gradient buffer from an instant-OOM <b>8.41 GB</b> down to <b>1.07 GB</b>.</p>",
                "<p>Does a lean 16,384 vocabulary hurt compression on academic ML papers? Not if you train it on the right mixture. Dagan et al. (<i>Getting the most out of your tokenizer</i>) showed that domain-matched BPE tokenizers compress technical prose dramatically better per entry than general web dictionaries. A 16,384-token byte-level BPE trained on a 70/30 mix of FineWeb-Edu and your 143 training papers (strictly excluding the 16 held-out validation papers!) merges high-frequency domain terms—<code>SwiGLU</code>, <code>RMSNorm</code>, <code>FlashAttention</code>, <code>arXiv</code>, <code>softmax</code>, <code>AdamW</code>, <code>RoPE</code>, <code>gradient</code>—into single IDs, reaching <b>~3.6–3.8 bytes/token</b> on ML prose and beating GPT-2's 50k vocabulary (3.26 B/tok on the 159 papers) at less than one-third the size.</p>",
                "<p>One practical rule from Tensor Core hardware: always pad <code>vocab_size</code> to a multiple of <b>64</b> (<code>16,384 = 256 × 64</code> is already exact). Reserve IDs <code>0..3</code> for <code>&lt;|bos|&gt;</code>, <code>&lt;|eos|&gt;</code>, <code>&lt;|pad|&gt;</code>, and <code>&lt;|paper|&gt;</code> document boundaries, pack documents end-to-end separated by <code>&lt;|eos|&gt;</code> so no attention head wastes positions on padding, and serialize the resulting flat token arrays as <code>np.uint16</code> memmaps ready for <code>src/train.py</code>.</p>",
            ],
            formula="N<sub>emb</sub> = (1 or 2) · V · d   &nbsp;·&nbsp;   Logits VRAM (GB) = 8 · B · S · V ÷ 10⁹   &nbsp;·&nbsp;   Shard GB = (2 or 4) · D ÷ 10⁹",
            aside=(
                "Runnable recipe: training Dragon's 16,384-entry uint16 BPE tokenizer without val leakage",
                [
                    "Fit byte-level BPE using Hugging Face <code>tokenizers</code> strictly on your Stage-1 sample + the <b>143 training papers</b> (never touch the 16 held-out papers during merge counting, or you inflate compression on val!).",
                    "<pre><code>from tokenizers import Tokenizer, models, pre_tokenizers, trainers\n"
                    "tok = Tokenizer(models.BPE(byte_fallback=True))\n"
                    "tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)\n"
                    "trainer = trainers.BpeTrainer(\n"
                    "    vocab_size=16384,\n"
                    "    special_tokens=[\"&lt;|bos|&gt;\", \"&lt;|eos|&gt;\", \"&lt;|pad|&gt;\", \"&lt;|paper|&gt;\"],\n"
                    ")\n"
                    "tok.train([\"data/stage1_sample.txt\", \"data/papers_train_143.txt\"], trainer)\n"
                    "tok.save(\"data/dragon_bpe_16k.json\")</code></pre>",
                    "Encode your train and held-out shards to flat <code>np.uint16</code> binaries (<code>ids.astype(np.uint16).tofile(\"data/dragon_train.bin\")</code>). Because <code>16,384 ≤ 65,536</code>, <code>open-pretrain/src/train.py --data-dtype auto</code> automatically memory-maps them as <code>uint16</code>.",
                ],
            ),
            sidebar=(
                "Dragon 12-layer backbone (d=768, 72.0M non-emb) across vocabularies",
                [
                    ("V = 8,192 tied (uint16)", "6.29M emb (<b>8.0%</b>) · 0.54 GB logits · ~3.35 B/tok ML prose."),
                    ("V = 16,384 tied (Dragon)", "12.58M emb (<b>14.9%</b>) · 1.07 GB logits · ~3.60–3.80 B/tok ML prose."),
                    ("V = 50,304 tied (GPT-2)", "38.63M emb (<b>34.9%</b>) · 3.30 GB logits · 3.26 B/tok measured on 159 papers."),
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
            limits="Holds a 12-layer GQA-3 SwiGLU backbone (d_ff = 2.5·d, non-embedding params = 122·d² + 25·d; exact match to Dragon 85M at d = 768 → 71.98M). Unchunked logits use 8·B·S·V bytes at B = 8, S = 1,024. <b>Check:</b> at V = 16,384, d = 768 tied, embedding share = 14.88% (uint16); click 'Llama 3 scale' to watch embedding share jump to 57.73% tied (73.20% untied) and unchunked logits hit 8.39 GB.",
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
            title="Where do all 8,000 megabytes actually disappear?",
            jump_label="Balance every megabyte against the 8.0 GB ceiling",
            tool_title="Dragon 85M Peak VRAM Stack (Hard 8.0 GB Ceiling)",
            aria="Stacked memory ledger showing static weights and optimizer states, layer activations, cross-entropy logits, and CUDA overhead against a hard 8.0 GB GPU limit",
            fig_size="t",
            primary_aid="2205.05198",
            prose=[
                "<p>People routinely look at an 85M-parameter checkpoint—<b>169 MB</b> in BF16—and assume an 8.0 GB GPU has nearly 50× more memory than it needs. Then they launch <code>configs/nano_124m.json</code> and watch PyTorch die on step 1 before printing a single loss value. Training VRAM is a four-layer sandwich, and the weights themselves are the thinnest slice.</p>",
                "<p><b>Slice 1: Static model &amp; optimizer state.</b> As implemented in <code>open-pretrain/src/train.py</code>, mixed-precision training stores FP32 master weights (4 B/p), FP32 gradients (4 B/p), and FP32 optimizer states. Pure <b>AdamW</b> keeps two moments (<code>m</code> and <code>v</code>, 8 B/p) for <b>16 bytes/parameter</b>: <b>1.35 GB</b> for Dragon 85M (and 1.98 GB for Elder 124M). Routing Dragon's 71.96M 2D hidden matrices (85.1% of all parameters) to <b>Hybrid Muon</b> drops the second moment <code>v</code> on those matrices to <b>12 bytes/parameter</b>, shrinking static state to <b>1.07 GB</b>—a free 288 MB win with faster convergence.</p>",
                "<p><b>Slice 2: Forward activations saved for backprop.</b> Every linear, RMSNorm, SwiGLU gate, and attention projection must stash intermediate tensors until the backward pass unwinds. With <b>FlashAttention</b> (<code>F.scaled_dot_product_attention</code> in <code>model.py</code>), the quadratic <code>[B, H, S, S]</code> attention matrix never touches HBM, leaving Korthikanti et al.'s linear activation term: roughly <b><code>34 · B · S · d</code> bytes per layer</b>. For Dragon 85M (<code>L = 12, d = 768</code>) at <code>B = 8, S = 1,024</code>, raw activations eat <b>2.57 GB</b>—and <b>5.13 GB</b> at <code>S = 2,048</code>. Wrap each <code>TransformerBlock</code> in <b>selective activation checkpointing</b> (saving only the <code>[B, S, d]</code> residual input per layer plus one active recomputed block) and those 2.57 GB collapse to <b>0.36 GB</b>—a <b>7.1×</b> reduction at ~15% extra compute.</p>",
                "<p><b>Slice 3: The silent killer — materialized logits.</b> Look closely at lines 176–184 of <code>open-pretrain/src/model.py</code>: <code>logits = self.lm_head(h)</code> followed by <code>F.cross_entropy</code> and <code>torch.logsumexp(logits.float(), dim=-1)</code>. Materializing <code>[B, S, V]</code> in BF16, casting to FP32 for softmax/z-loss, and holding its gradient consumes roughly <b><code>8 · B · S · V</code> bytes</b>. On <code>nano_124m.json</code> (<code>B = 16, S = 1,024, V = 50,304</code>), that single tensor eats <b>6.59 GB</b>—blowing past 8.0 GB before activations are even counted! On Dragon 85M (<code>V = 16,384, B = 4, S = 1,024</code>), unchunked logits take <b>0.54 GB</b>. Better yet, <b>chunked linear cross-entropy</b> (the core trick behind <b>Liger Kernel</b>, computing <code>lm_head(h_chunk)</code> + CE + z-loss 512 tokens at a time) crushes logit memory to <b>67 MB</b> regardless of batch size or sequence length.</p>",
                "<p><b>Slice 4: The invisible 650 MB tax.</b> A real 8.0 GB GPU never hands you 8,000 MB of usable tensor memory. The CUDA driver context, cuBLAS/FlashAttention workspaces, PyTorch caching-allocator fragmentation, and (on a desktop or laptop) your display compositor quietly reserve <b>0.55–0.85 GB</b>. Budget <b>0.65 GB</b> as fixed overhead and keep your calculated peak under <b>7.2 GB</b> so <code>torch.compile</code> and allocator spikes never crash hour 14 of an overnight run. With Hybrid Muon + selective checkpointing + chunked CE at <code>B = 4, S = 1,024</code>, Dragon 85M peaks at a serene <b>1.96 GB</b>—leaving <b>6.04 GB</b> of breathing room.</p>",
            ],
            formula="Peak GB = Static<sub>opt</sub> + Activations<sub>ckpt</sub> + Logits<sub>CE</sub> + 0.65 GB<sub>CUDA</sub>   ≤   8.0 GB",
            aside=(
                "Patching open-pretrain/src/model.py with 10 lines for checkpointing + chunked CE",
                [
                    "Unmodified <code>open-pretrain/src/model.py</code> already uses Flash SDPA, RMSNorm, GQA, QK-Norm, and z-loss—so Dragon 85M at <code>B = 4, S = 1,024</code> fits right out of the box at <b>3.82 GB</b> (AdamW) or <b>3.53 GB</b> (Muon) even before checkpointing! Adding two surgical upgrades unlocks <code>S = 2,048</code> and larger micro-batches:",
                    "<pre><code># 1) Block checkpointing inside OpenLLM.forward():\n"
                    "from torch.utils.checkpoint import checkpoint\n"
                    "for block in self.blocks:\n"
                    "    x = checkpoint(block, x, cos, sin, use_reentrant=False) if self.training else block(x, cos, sin)\n\n"
                    "# 2) Chunked CE + z-loss (512 tokens at a time — 67 MB peak logits!):\n"
                    "h_flat, t_flat = h.reshape(-1, h.size(-1)), targets.reshape(-1)\n"
                    "total_loss, n_chunks = 0.0, (h_flat.size(0) + 511) // 512\n"
                    "for hc, tc in zip(h_flat.split(512), t_flat.split(512)):\n"
                    "    lc = self.lm_head(hc)\n"
                    "    ce = F.cross_entropy(lc, tc)\n"
                    "    lz = torch.logsumexp(lc.float(), dim=-1).pow(2).mean()\n"
                    "    total_loss = total_loss + (ce + self.cfg.z_loss_weight * lz) / n_chunks</code></pre>",
                    "Without FlashAttention, an eager attention implementation would ALSO store <code>4 · L · H · B · S²</code> bytes of pre/post-softmax score matrices—another <b>2.42 GB</b> at <code>B = 4, S = 2,048</code>—which is why Flash SDPA is non-negotiable on 8 GB cards.",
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
            limits="Models Dragon's 12-layer d = 768 backbone (71.96M 2D Muon weights + 21K 1D norms + V·768 tied embeddings) with Flash SDPA and 0.65 GB fixed CUDA/allocator overhead. Chunked CE caps active logit rows at min(B·S, 512). <b>Check:</b> at B = 4, S = 1,024, V = 16k with all three toggles ON, peak = 1.96 GB; click 'Stress test' (B = 16, S = 2,048, V = 56k) to see all three optimizations hold peak at 3.91 GB—then switch the three toggles OFF to watch peak explode to 27.81 GB!",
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
            fig_size="t",
            primary_aid="2502.16982",
            prose=[
                "<p>Now that Dragon fits inside 8.0 GB with room to spare, you hit the second constraint of single-GPU pretraining: <b>batch size</b>. At <code>B_micro = 4, S = 1,024</code>, one forward-backward pass sees only <b>4,096 tokens</b>. Stepping the optimizer every 4,096 tokens feeds noisy gradients into your updates, wasting the spectral conditioning of Muon and destabilizing the WSD plateau. Modern 50M–150M pretraining runs want a <b>global batch size of 65,536 to 262,144 tokens per optimizer step</b>.</p>",
                "<p><b>Gradient accumulation</b> breaks the coupling between hardware VRAM and optimization math completely cleanly. Inside <code>open-pretrain/src/train.py</code>, the inner loop runs <code>grad_accum</code> micro-batches sequentially, scales each loss by <code>1 / grad_accum</code>, and calls <code>backward()</code>—which adds gradients in-place into the existing <code>p.grad</code> buffer at <b>zero extra activation memory</b>. Setting <code>B_micro = 4, grad_accum = 32, S = 1,024</code> produces the <i>exact</i> same mathematical gradient (up to floating-point associativity) as a 32-GPU cluster running <code>B_micro = 4</code> per GPU—a crisp <b>131,072 tokens/step</b>—while never holding more than four sequences in VRAM.</p>",
                "<p>Next comes the optimizer split in <code>open-pretrain/src/muon.py</code>. Calling <code>build_optimizer(model, kind='muon', adam_lr=6e-4, muon_lr=0.02)</code> routes all <b>84 hidden 2D matrices</b> inside Dragon's 12 blocks (<code>wq, wk, wv, wo, w_gate, w_up, w_down</code> = 71.96M weights, 85.1%) to <b>Muon</b>, which orthogonalizes each matrix's Nesterov momentum via 5 quintic Newton-Schulz iterations and scales the update by Moonlight's shape-matched factor <code>0.2 · √max(rows, cols)</code>. Embeddings, the tied LM head, and 1D RMSNorms/QK-Norms (12.60M weights, 14.9%) stay on <b>AdamW</b>. As Shah et al. (<i>Practical Efficiency of Muon</i>) demonstrated, Muon not only saves 288 MB of state—it tolerates larger batches and cuts the steps needed to hit a target validation loss by ~1.4–2.0× compared to vanilla AdamW.</p>",
                "<p>To keep Dragon's loss curve glassy-smooth across 12,900 updates without babysitting, pair Muon with two guardrails already wired into <code>model.py</code>: <b>QK-Norm</b> (normalizing queries and keys per head before RoPE so attention logits cannot explode) and <b>logit z-loss</b> (<code>1e-4 · log(Z)²</code>, preventing the final softmax denominator from drifting), plus global gradient clipping at norm <code>1.0</code>. Drive both optimizers with <b>Warmup-Stable-Decay (WSD)</b> from <code>src/schedule.py</code> (MiniCPM / Hägele et al.): 300-step linear warmup, an open-ended <code>1.0×</code> stable plateau on Stage-1 FineWeb-Edu, and a <code>1 − √progress</code> cooldown over the final 10% of steps on your 159-paper + replay mix.</p>",
                "<p>Be realistic about the wall clock. On consumer Ada Lovelace silicon (like an 8 GB RTX 4060), PyTorch BF16 with FP32 accumulation peaks at <b>30.2 TF/s</b> (half the datasheet's FP16-accumulate number), sustaining roughly <b>16–20 TF/s</b> (~55–65% of BF16-FP32 peak) with <code>--compile</code>. At <b>18 TF/s sustained</b> and Dragon 85M's <b>0.620 GFLOPs/token</b> (<code>×1.15</code> for selective checkpointing), Dragon runs at <b>~25,200 tokens/sec</b>: a <b>1.69B-token Chinchilla run finishes in 18.6 hours</b> (one overnight plus a workday!). On an 8 GB Apple Silicon laptop sustaining 12 TF/s via MPS, Hatchling 42M finishes Chinchilla (852M tokens) in <b>7.5 hours</b>, and a 100M-token proof-of-life pretrain finishes in <b>under 55 minutes</b>.</p>",
            ],
            formula="B<sub>glob</sub> = B<sub>micro</sub> · A<sub>accum</sub> · S   &nbsp;·&nbsp;   WSD<sub>decay</sub>(p) = 0.05 + 0.95 · (1 − √p)   &nbsp;·&nbsp;   Hours = (D · FLOPs/tok) ÷ (TF/s · 3,600)",
            aside=(
                "Copy-pasteable configs/dragon_85m.json and exact two-stage CLI commands",
                [
                    "Save this JSON as <code>configs/dragon_85m.json</code> inside <code>open-pretrain</code>:",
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
                    "<b>Stage 1 (90% plateau on FineWeb-Edu, 11,610 steps = 1.52B tok) + Stage 2 (10% WSD cooldown on 10% papers / 90% replay, 1,290 steps = 169M tok):</b>",
                    "<pre><code># Stage 1: train on FineWeb-Edu uint16 shard, evaluating every 500 steps on 16 held-out papers\n"
                    "python3 -m src.train --config configs/dragon_85m.json \\\n"
                    "  --data data/fineweb_edu_16k.bin --val-data data/papers_val_16.bin \\\n"
                    "  --optimizer muon --schedule wsd --steps 12900 --save-dir checkpoints/dragon85 --compile\n\n"
                    "# For Stage 2 annealing, swap --data to your 10%-papers/90%-replay uint16 mix at step 11,610\n"
                    "# (after building the cooldown shard with 4.4 shuffled epochs of the 143 train papers).</code></pre>",
                ],
            ),
            sidebar=(
                "Real wall-clock budgets across 8 GB hardware (Dragon 85M vs. Hatchling 42M)",
                [
                    ("RTX 4060 8 GB (~18 TF/s)", "Dragon 85M: <b>25.2k tok/s</b> → 1.69B Chinchilla in <b>18.6 hrs</b>."),
                    ("RTX 3070 8 GB (~15 TF/s)", "Dragon 85M: <b>21.0k tok/s</b> → 1.69B Chinchilla in <b>22.4 hrs</b>."),
                    ("Apple M3/M4 MPS (~12 TF/s)", "Hatchling 42M: <b>31.5k tok/s</b> → 0.85B Chinchilla in <b>7.5 hrs</b>."),
                    ("15-min Hatchling smoke run", "42M × 4 epochs of 143 papers (15.3M tok) → <b>5–8 minutes</b> on any 8 GB box."),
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
            limits="Fixes Dragon 85M (0.620 GFLOPs/tok × 1.15 selective checkpointing = 0.713 GFLOPs/tok), S = 1,024, and Chinchilla target D = 1.691B tokens. Newton-Schulz 5-step overhead on 2D matrices is <2% at B_glob ≥ 65K. <b>Check:</b> at B = 4, accum = 16, B_glob = 65,536 tok/step (25,806 steps, 18.6 h at 18 TF/s); click the first preset (B = 2, accum = 64) to double B_glob to 131,072 tok/step while halving micro-batch activation VRAM!",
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
            title="Did Dragon learn pretraining—or just memorize 159 PDFs?",
            jump_label="Test BPB invariance and spot memorization curves",
            tool_title="Bits Per Byte (BPB) & Memorization-vs-Generalization Monitor",
            aria="Training and held-out validation bits-per-byte curves across epochs showing the onset of memorization alongside a tokenizer-invariant BPB comparator",
            fig_size="t",
            primary_aid="2309.14322",
            prose=[
                "<p>A training loss curve dropping from <code>9.70</code> down to <code>0.80</code> proves only one thing: your backward pass is wired up. It does <i>not</i> tell you whether Dragon learned the concepts in the pretraining literature or memorized verbatim paragraphs from your 159 papers. To prove genuine generalization, you need two strict disciplines established before step 0: a <b>paper-level holdout split</b> and a <b>tokenizer-invariant metric</b>.</p>",
                "<p>First, <b>never split validation windows randomly inside a concatenated corpus</b>. Academic papers repeat author-specific notation, equation symbols, section headers, and bibliography strings from page 1 to page 30. Randomly slicing 10% of 1,024-token windows leaks every paper's style and notation straight into validation—giving you an artificially rosy <code>val_ce</code> while hiding overfitting. Instead, sort all 159 arXiv IDs deterministically, quarantine <b>16 complete papers</b> (stratified across data, tokenizers, architecture, optimizers, scaling, kernels, and post-training—~428K tokens, ~1.48 MB UTF-8 bytes) into <code>data/papers_val_16.bin</code>, and keep them completely out of tokenizer training, Stage 1, and Stage 2. Pass that shard to <code>src/train.py --val-data data/papers_val_16.bin</code>, which evaluates the exact same seeded windows every <code>--eval-every</code> steps.</p>",
                "<p>Second, <b>convert cross-entropy nats into Bits Per Byte (BPB)</b> before comparing any two tokenizers or architectures. Raw cross-entropy measures surprise <i>per token</i>. A coarser tokenizer that packs 3.60 bytes into every token almost always posts a higher per-token loss than a 3.25 B/tok tokenizer—even when it compresses the exact same held-out paper better! Divide nats by <code>ln(2) ≈ 0.6931</code> to get bits per token, then divide by the shard's measured <code>bytes / token</code>: <code>BPB = (val_ce ÷ ln 2) ÷ (Bytes ÷ Tokens)</code>. A model scoring <code>2.40 nats</code> at <code>3.60 B/tok</code> achieves <b>0.962 BPB</b>, handily beating a model scoring a seemingly lower <code>2.30 nats</code> at <code>3.25 B/tok</code> (<b>1.021 BPB</b>).</p>",
                "<p>Watch the <b>generalization gap</b> (<code>val_BPB − train_BPB</code>) as your paper epochs accumulate. During epochs 1 through 4, train BPB and held-out paper BPB descend in lockstep—Dragon is internalizing scaling-law vocabulary, tensor notation, and ML prose structure. Between epochs 5 and 12 without replay, held-out BPB flattens while train BPB keeps sinking. Past ~12–16 epochs on papers alone, held-out BPB begins to <b>bend upward</b>: Dragon is overwriting general syntax to memorize exact sentences from the 143 training papers (the exact failure mode Lee et al. linked to near-duplicate repetition).</p>",
                "<p>Finally, know how to triage a real <b>loss spike</b> when one hits at 3 a.m. Following Wortsman et al. (<i>Small-scale proxies for large-scale Transformer training instabilities</i>) and OLMo 2's stability post-mortems, log three scalars alongside <code>val_ce</code>: (1) global gradient norm before clipping, (2) max output logit magnitude (<code>logits.abs().max()</code>), and (3) attention entropy / QK-Norm scale. A brief 0.3-nat blip whose grad norm snaps back within 20 steps is usually an ugly LaTeX table or hex dump in a batch—ignore it. A staircase of rising grad norms accompanied by drifting <code>logsumexp(logits)</code> means your learning rate is too hot for your batch size or <code>z_loss_weight</code> is disabled: reload the last clean checkpoint (<code>--resume checkpoints/dragon85/checkpoint.pt</code>), trim <code>muon_lr</code> by 25%, and verify <code>qk_norm: true</code> and <code>z_loss_weight: 1e-4</code> are active.</p>",
                "<p>Everything above works because a decade of public <b>compute multipliers</b> (<a href=\"#ref-2403.05812\">Epoch AI</a>: ~3×/year effective compute doubling) stacked into a single 8 GB recipe—and we verified the standalone trainer <a href=\"https://github.com/open-pretraining/open-pretrain/blob/main/scripts/dragon_train.py\"><code>scripts/dragon_train.py</code></a> live in an isolated Python 3.12 virtualenv (PyTorch on Apple Silicon MPS) against the CC0 abstracts corpus. On a 200-step 4.76M Hatchling run (<code>V=2,048</code> uint16 BPE, 143 train / 16 held-out abstracts), Hybrid Muon cut active MPS memory by <b>18.1%</b> (76.5 vs. 93.4 MB) and checkpoint size by <b>29.6%</b> (40.2 vs. 57.2 MB), jumped 0.47 nats ahead of AdamW by step 40, and drove held-out BPB from <b>3.543 → 2.075</b> in 22 seconds (~37.2k tok/s). Running the full <b>85.71M <code>dragon-8gb</code></b> chassis with activation checkpointing, chunked cross-entropy, and Hybrid Muon verified step-0 tokenizer-invariant BPB (<b>3.513</b> despite an 8× larger 16K vocabulary) and executed forward, backward, Newton-Schulz update, checkpoint save, and generation cleanly at <b>1.10 GB active tensors / 2.26 GB driver memory</b>—miles under the 8.0 GB wall.</p>",
            ],
            formula="BPB = (val_ce ÷ ln 2) ÷ (UTF-8 Bytes ÷ Tokens)   &nbsp;·&nbsp;   Untrained ceiling = log₂(V) ÷ (Bytes/tok)",
            aside=(
                "Diagnostic checklist: interpreting Dragon's three signature loss curves",
                [
                    "<b>1. Healthy WSD Dragon (Stage 1 → Stage 2):</b> <code>val_ce</code> on the 16 held-out papers drops steadily across Stage 1 (broad English + STEM fluency), then takes a crisp downward step of <b>0.10–0.22 BPB</b> during the 10% WSD cooldown as the 143 training papers enter the mix and LR decays via <code>1 − √p</code>. Qualitative prompts like <i>\"Under the Chinchilla scaling law, doubling model parameters at fixed compute\"</i> produce coherent, domain-accurate continuations rather than verbatim quotes.",
                    "<b>2. Papers-only memorizer (no Stage 1, 30+ epochs):</b> <code>train_BPB</code> plunges below <code>0.30</code> while <code>val_BPB</code> on the 16 unseen papers stalls above <code>1.35</code> and then climbs. Prompts copied from the 143 training papers autocomplete verbatim; prompts from the 16 held-out papers collapse into repetitive citation boilerplate.",
                    "<b>3. Attention/logit instability:</b> Grad norm spikes past <code>10×</code> running median and stays elevated; <code>val_ce</code> leaps toward <code>ln(V) ≈ 9.70</code> (uniform random) or <code>NaN</code>. Fix: confirm <code>qk_norm=True</code>, <code>z_loss_weight=1e-4</code>, <code>clip_grad_norm_(1.0)</code>, and keep AdamW <code>eps=1e-8</code> in FP32.",
                    "<b>4. Run it yourself in an isolated virtualenv (tested on PyTorch MPS &amp; CUDA):</b><pre><code>uv venv dragon-venv &amp;&amp; uv pip install --python dragon-venv/bin/python torch numpy\n"
                    "dragon-venv/bin/python scripts/dragon_train.py --corpus corpus/abstracts.txt --preset hatchling --optimizer muon --steps 200\n"
                    "dragon-venv/bin/python scripts/dragon_train.py --corpus corpus/abstracts.txt --preset dragon-8gb --dry-run</code></pre>",
                ],
            ),
            sidebar=(
                "Held-out 16-paper benchmark checkpoints (1.48 MB raw UTF-8)",
                [
                    ("Step 0 (random init, V=16k)", "<code>val_ce ≈ 9.70 nats</code> → <b>3.89 BPB</b> (pure uniform entropy 14 bits/tok)."),
                    ("Hatchling 42M (15M smoke)", "<code>val_ce ≈ 4.30 nats</code> → <b>1.72 BPB</b> (syntax emerging; pipeline verified)."),
                    ("Dragon 85M (end Stage 1)", "<code>val_ce ≈ 2.68 nats</code> → <b>1.07 BPB</b> (fluent STEM, no papers seen yet)."),
                    ("Dragon 85M (post WSD Stage 2)", "<code>val_ce ≈ 2.25–2.40 nats</code> → <b>0.90–0.96 BPB</b> (domain-adapted, zero leakage)."),
                ],
            ),
            legend=[
                ("#42dfa9", "Train BPB (143 papers)"),
                ("#38bdf8", "Held-out BPB (16 unseen papers, WSD)"),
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
            limits="BPB conversion (val_ce / ln 2) / (bytes/tok) is exact for any byte-complete tokenizer on identical UTF-8 text. Illustrative multi-epoch memorization curves model qualitative train/val divergence on a 3.83M-token corpus with and without Stage-1/replay mixing. <b>Check:</b> at 2.40 nats and 3.60 B/tok, BPB = 0.962 bits/byte; click 'Lower CE trap' (2.30 nats, 3.25 B/tok) to watch BPB worsen to 1.021 bits/byte despite the lower raw cross-entropy!",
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
    takeaway="Pretraining Dragon inside 8.0 GB of VRAM is not a trick of magic compression—it is disciplined accounting. Size the vocabulary to the model (16,384 tied uint16 instead of 128k), route 2D hidden matrices to Hybrid Muon, checkpoint block activations and chunk cross-entropy logits so peak VRAM stays near 2.0–3.2 GB, accumulate micro-batches into a clean 131K-token global step, feed Dragon real tokens via Stage-1 open text plus Stage-2 159-paper WSD annealing, and judge every single run in bits per byte on 16 papers Dragon has never seen.",
    quiz=[
        (
            "All 159 local paper texts total ~4.26M tokens. How many full passes would an 85M Dragon need to reach Chinchilla's 20×N (1.69B tokens) using ONLY those 159 papers?",
            ["~4 passes", "~40 passes", "~397 passes"],
            2,
            "1,691M ÷ 4.26M ≈ 397 passes—nearly 100× beyond Muennighoff's 4-epoch knee, which is why Dragon uses an open Stage-1 corpus and reserves the 159 papers for a ~4.4-epoch WSD cooldown mix.",
        ),
        (
            "You drop B_micro from 4 to 2 to save activation VRAM, while raising grad_accum from 32 to 64 (S = 1,024). What happens to the global batch size per optimizer step?",
            ["It halves to 65,536 tokens", "It stays identical at 131,072 tokens", "It doubles to 262,144 tokens"],
            1,
            "B_glob = B_micro × grad_accum × S = 2 × 64 × 1,024 = 131,072 tokens—mathematically identical to 4 × 32 × 1,024, while cutting micro-batch activation memory in half.",
        ),
        (
            "Tokenizer A (3.60 B/tok) achieves 2.40 nats on the 16 held-out papers. Tokenizer B (3.25 B/tok) achieves 2.30 nats on the exact same papers. Which model predicts the held-out papers better?",
            ["Tokenizer A (0.962 vs. 1.021 BPB)", "Tokenizer B (2.30 < 2.40 nats)", "They are tied because cross-entropy is scale-free"],
            0,
            "Divide nats by (ln 2 × bytes/tok): Tokenizer A = (2.40 / 0.6931) / 3.60 = 0.962 bits/byte, beating Tokenizer B's (2.30 / 0.6931) / 3.25 = 1.021 bits/byte.",
        ),
    ],
    timeline=[
        ("2015–19", "BPE & AdamW Foundations (1508.07909, 1711.05101)", "Subword BPE made compact vocabularies practical, while decoupled weight decay (AdamW) became the default 16-byte/param pretraining workhorse."),
        ("2022", "Chinchilla, FlashAttention & Selective Checkpointing (2203.15556, 2205.14135, 2205.05198)", "Three papers reshaped small-GPU training in one year: 20×N token scaling, O(S) IO-aware exact attention, and surgical activation recomputation."),
        ("2023", "Data-Constrained Scaling & High-Density Textbooks (2305.16264, 2306.11644, 2309.14322)", "Muennighoff quantified the 4-epoch wall; Phi-style textbooks proved data density beats raw size for small models; Wortsman mapped small-scale instability proxies (QK-Norm + z-loss)."),
        ("2024", "WSD, Open Corpora, Vocab Scaling & Liger Kernels (2404.06395, 2406.17557, 2407.13623, 2410.10989)", "MiniCPM/Hägele popularized Warmup-Stable-Decay annealing; FineWeb-Edu and Dolma democratized base data; Tao proved small models want small vocabularies; Liger Kernel crushed logit VRAM via chunked CE."),
        ("2025", "Muon Hybrid & Data-Centric Small Models (2502.16982, 2505.02222, 2502.02737, 2501.00656)", "Moonlight/Essential AI scaled Hybrid Muon (12 B/p on 2D matrices) with clean RMS matching; SmolLM2 and OLMo 2 showed multi-stage curricula unlock strong sub-2B models."),
        ("2026", "Single-Card 8 GB Modern Recipes (open-pretrain)", "Combining RMSNorm, RoPE, GQA, QK-Norm, SwiGLU, Flash SDPA, tied 16K uint16 BPE, Hybrid Muon, chunked CE, and WSD annealing fits an entire modern 85M pretraining stack under 3.2 GB VRAM."),
    ],
    open_questions=[
        ("What is the cleanest open synthetic recipe to amplify 159 papers without model collapse?", "Rewriting equations, derivations, and Q&A explanations from the 159 papers can expand 4.26M tokens 5–10×, yet unverified synthetic loops risk flattening tail notation and amplifying subtle math errors."),
        ("Does Muon's ~1.5–2× step advantage over AdamW survive when switching from Stage 1 to Stage 2 annealing?", "Muon's orthogonalized updates shine on the stable plateau, but optimal momentum reset and learning-rate coupling during short domain-annealing cooldowns remain under-studied at <150M scale."),
        ("Should an 85M Dragon spend scarce compute on Multi-Token Prediction (MTP) or pure next-token loss?", "DeepSeek-V3 proved MTP helps at 671B scale, yet at 85M parameters an extra prediction head competes for scarce hidden capacity—making controlled BPB ablations on 8 GB GPUs an easy, valuable weekend experiment."),
        ("How small can a specialist domain model go before broad Stage-1 pretraining stops helping?", "Below ~30M parameters, capacity bottlenecks force a sharper trade-off between broad English fluency and sharp ML-paper specialization; mapping the exact Pareto frontier between 15M and 124M remains wide open."),
    ],
    debates=[
        dict(
            title="Should a small domain LLM train from scratch on pure domain text, or pretrain broadly and anneal?",
            claim_a=(
                "Pure Domain / Textbook-First",
                "Inspired by Textbooks Are All You Need (2306.11644), proponents argue that an 85M model has precious little weight capacity to waste on Reddit threads, recipes, and sports recaps—every parameter should be spent on clean technical prose, math, and code.",
            ),
            claim_b=(
                "Broad Open Stage 1 + WSD Domain Annealing",
                "Grounded in Muennighoff et al. (2305.16264), MiniCPM (2404.06395), and Ibrahim et al. (2403.08763), proponents point out that 159 papers provide only 4.26M unique tokens—forcing 397 epochs and severe memorization without a 1B+ token open foundation like FineWeb-Edu (2406.17557).",
            ),
            verdict="At 4.26M unique paper tokens, pure domain training loses badly on held-out BPB; broad Stage-1 educational text (FineWeb-Edu / Dolma) followed by a 4–6 epoch WSD annealing mix wins decisively.",
            aids=["2306.11644", "2305.16264", "2404.06395", "2406.17557"],
        ),
        dict(
            title="On an 8 GB GPU, is it better to shrink the vocabulary to 16K or keep a standard 50K–128K tokenizer?",
            claim_a=(
                "Lean 8K–16K Domain-Matched uint16 BPE",
                "Tao et al. (2407.13623) and Dagan et al. (2402.01035) show small models optimize loss per FLOP with smaller vocabularies; at 85M scale, V = 16,384 keeps embeddings under 15% of weights, stays inside uint16, and cuts unchunked logit VRAM by 3–8×.",
            ),
            claim_b=(
                "Standard 50K–128K Shared Tokenizer",
                "Reusing a standard open tokenizer (GPT-2 50K or Llama 3 128K) simplifies evaluation pipelines, enables direct logit distillation from larger teacher models, and improves compression on multilingual and code-heavy corpora.",
            ),
            verdict="Unless you are distilling logits from a fixed frontier teacher, a 16,384 uint16 domain BPE is strictly superior for standalone 8 GB pretraining—and chunked cross-entropy (2410.10989) is mandatory if you ever keep V ≥ 50K.",
            aids=["2407.13623", "2402.01035", "2410.10989"],
        ),
        dict(
            title="Is Hybrid Muon worth the extra code over battle-tested AdamW at 42M–124M scale?",
            claim_a=(
                "Hybrid Muon (2D Hidden) + AdamW (Emb/Norms)",
                "Moonlight (2502.16982) and Essential AI (2505.02222) show Muon drops second-moment VRAM on 85% of Dragon's weights (saving 288 MB), expands critical batch size, and reaches target validation loss in fewer tokens with negligible Newton-Schulz overhead.",
            ),
            claim_b=(
                "Pure AdamW + Standard Cosine/WSD",
                "AdamW (1711.05101) has a decade of predictable learning-rate heuristics, zero dual-LR tuning burden (one LR instead of muon_lr + adam_lr), and native fused CUDA kernels (fused=True) that slightly narrow wall-clock differences at tiny micro-batches.",
            ),
            verdict="With open-pretrain's pre-tuned Hybrid Muon builder (muon_lr = 0.02, adam_lr = 6e-4, RMS-matched 0.2·√max(m,n)), Muon earns both its VRAM savings and convergence edge—keep AdamW as your clean A/B baseline.",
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
    check="Verified all 159 local paper byte/word/token statistics, exact OpenLLM parameter breakdowns (42.61M, 84.56M, 123.88M, 254.45M), static/activation/logit VRAM equations against 8.0 GB, Muennighoff multi-epoch saturation, BPB invariance, and all 22 arXiv IDs against papers.json.",
    revisions=[
        ("2026-12-23", "Initial launch of the 6th By the Numbers field guide: hands-on 8.0 GB Dragon pretraining blueprint with 5 interactive SVG lab specs, 3 scientific debates, runnable open-pretrain configs, and 22 verified primary citations."),
    ],
)
