const repo = "https://github.com/open-pretraining/open-pretrain";
const siteRepo = "https://github.com/open-pretraining/open-pretraining.github.io";
const terms = "https://info.arxiv.org/help/api/tou.html";
const story =
  "https://www.nytimes.com/2026/12/21/business/openai-agents-experiment-model-wedding-daughter.html";
const credit =
  '<p class="credit">Maintained by <a href="https://tryardent.com">Ardent</a>. Research credit belongs to the original authors linked above. We used Antigravity, Codex, and Kimi with OpenCode to help build and verify these guides. <a href="by-the-numbers/#verification">Methods and checks</a> · <a href="by-the-numbers/#corrections">Public revisions</a> · <a href="#contribute">Suggest a correction →</a></p>';
const guides = [
  {
    id: "compute",
    label: "Training budget",
    topic: 4,
    file: "pretraining",
    title: "How much compute does a training run need?",
    intro: "Estimate FLOPs, GPU-hours, and cost across Chinchilla scaling, inference-driven overtraining, and FP8 throughput.",
    paragraphs: [
      [
        "Count every token through the model",
        "Multiply micro-batch size by sequence length, gradient accumulation, and optimizer steps. Our Nano config feeds input tensors of shape [B, S] = [16, 1,024] (16,384 tokens per micro-step, 262,144 tokens per optimizer step across 16 accumulation steps) for 16 × 1,024 × 16 × 9,600 = 2,516,582,400 tokens. Repeated samples count on every epoch because each pass runs the same forward and backward matmuls.",
      ],
      [
        "Estimate the dense FLOPs",
        "Kaplan et al. approximate dense training cost as six floating-point operations per parameter per token: two FLOPs in the forward pass (one multiply and one add per weight in Y = XW) and four in the backward pass (two each for activation gradients dX = dYWᵀ and weight gradients dW = XᵀdY). For 124M parameters over 2.5B tokens, that is 1.86 × 10¹⁸ FLOPs—about 1.29 hours at 400 sustained TFLOP/s on one GPU. Measure sustained throughput at your actual sequence length and batch size, since long-context attention, activation checkpointing (which adds ~2N FLOPs of recomputation for ~8ND total), and checkpoint writes lower utilization.",
      ],
      [
        "Chinchilla vs. inference-driven overtraining",
        "Think of pretraining like kitchen prep before dinner service, and inference like the dinner shift itself: spending extra hours prepping lets a smaller line serve far more tables per night. Hoffmann et al. showed that compute-optimal pretraining pairs roughly 20 tokens per parameter—Chinchilla 70B trained on 1.4T tokens matched Gopher 280B's training compute while reaching 67.5% on MMLU (+7 points over Gopher). Deployed open models deliberately pay extra prep compute to shrink the serving footprint: Llama 3 8B trained on 15.6T tokens—1,950× its parameter count, or 97.5× Chinchilla—so a compact 16 GB BF16 model carries high-volume inference.",
      ],
      [
        "Account for algorithmic compute multipliers",
        "Hardware speed is only half the budget curve. Epoch AI audited over 200 language model evaluations on WikiText and Penn Treebank from 2012 to 2023 and measured the compute needed for a fixed loss halving roughly every eight months (95% CI: 5 to 14 months, about 3× effective compute per year) through published improvements in architectures, data filtering, scaling laws, and optimizers.",
      ],
      [
        "Price BF16 vs. FP8 precision realistically",
        "Peak spec-sheet rates overstate cluster throughput. An NVIDIA H100 SXM peaks at 989 TFLOP/s in BF16 (2 bytes/weight) and 1,979 TFLOP/s in FP8 (1 byte/weight), while real multi-node runs typically sustain 35% to 55% MFU. Block-scaled FP8 with FP32 accumulation—used by DeepSeek-V3 (671B total, 37B active MoE parameters) across 14.8T tokens in 2.664M H800-hours of pretraining (2.788M total)—captures that speedup cleanly, though heavily overtrained models degrade faster under aggressive post-training quantization.",
      ],
    ],
    refs: [
      ["2001.08361", "Kaplan et al. · Scaling Laws for Neural Language Models, §2.1"],
      ["2203.15556", "Hoffmann et al. · Training Compute-Optimal Large Language Models"],
      ["2403.05812", "Ho et al. (Epoch AI) · Algorithmic progress in language models"],
      ["2407.21783", "Grattafiori et al. · The Llama 3 Herd of Models"],
      ["2412.19437", "DeepSeek-AI · DeepSeek-V3 Technical Report"],
    ],
    fields: [
      ["Parameters (millions)", 124],
      ["Tokens (billions)", 2.5],
      ["Sustained TFLOP/s per GPU", 400],
      ["USD per GPU-hour", 2.5, 0, true],
      ["GPU count", 1, 1],
    ],
    formula: "FLOPs ≈ 6 × parameters × tokens",
    note: "Example rates are editable assumptions. Use active parameters for a rough MoE estimate. Elapsed time assumes even scaling across devices.",
    calculate([n, d, rate, cost, gpus]) {
      const work = 6 * n * d * 1e15,
        hours = work / (rate * 1e12 * 3600);
      return {
        "Training FLOPs": work.toExponential(2),
        "GPU-hours": fmt(hours),
        "Elapsed hours": fmt(hours / gpus),
        "Estimated cost": "$" + fmt(cost * hours),
      };
    },
  },
  {
    id: "optimizer",
    label: "Optimizer memory",
    topic: 3,
    file: "optimizers",
    title: "Where does optimizer memory go?",
    intro: "Compare static VRAM, Newton-Schulz batch amortization, WSD schedules, and stability controls across AdamW, Muon, and SOAP.",
    paragraphs: [
      [
        "Account for every static buffer",
        "A BF16 checkpoint is only the engine block; training has to haul the spare parts and gauges alongside it. Mixed-precision AdamW holds FP32 master weights (4 bytes), FP32 gradients (4 bytes), and two FP32 moment buffers—first moment m and second moment v (4 + 4 = 8 bytes)—for 16 bytes per parameter. A 1B-parameter model that weighs 2 GB on disk in BF16 therefore claims 16 GB of static VRAM before a single activation or KV cache allocates (18 GB if BF16 working weights stay resident beside the FP32 master copy).",
      ],
      [
        "Count the hybrid Muon split",
        "Muon keeps a single FP32 momentum buffer for the 2D hidden projection matrices [d_out, d_in] it orthogonalizes (Q/K/V/O and MLP weights), dropping the second moment buffer to save 4 bytes per eligible weight (12 B/param). Token embeddings [V, d], the output head, and 1D normalization scales [d] stay on AdamW. Routing 70% of a billion parameters to Muon frees 2.8 GB of static memory while matching or beating AdamW convergence.",
      ],
      [
        "Weigh Muon, AdamW, and SOAP on wall-clock time",
        "Matrix-aware optimizers spend extra step math to reach target loss in fewer tokens. Moonlight (3B active / 16B total MoE trained on 5.7T tokens) matched update RMS with 0.2 · √max(m, n) and reported roughly 2× compute efficiency at compute-optimal scale. SOAP runs Adam inside Shampoo's eigenbasis—maintaining Adam's 16 B/param state plus shape-dependent Kronecker preconditioner and eigenbasis matrices (L, Q_L, R, Q_R)—and reported over 40% fewer iterations and over 35% faster wall-clock time than AdamW (~20% faster than Shampoo) on 360M and 660M large-batch runs. Always compare wall-clock hours to a matched validation loss with independently tuned learning rates.",
      ],
      [
        "Amortize Newton-Schulz with larger batches",
        "Five BF16 Newton-Schulz orthogonalization steps execute m × m matrix multiplies once per optimizer step, not per token. Their FLOP overhead relative to forward and backward matmuls scales roughly as 4m / B_tok for hidden width m and global token batch B_tok. At m = 4,096 and a tiny 16K-token batch, orthogonalization matches the matmul cost (100%); at a 4M-token batch it drops to 0.41%—which pairs naturally with Essential AI's finding that Muon retains data efficiency at large batch sizes beyond AdamW's critical batch size.",
      ],
      [
        "Pair WSD schedules with QK-Clip stability",
        "MiniCPM (1.2B and 2.4B non-embedding models) replaced horizon-locked cosine decay with Warmup-Stable-Decay (WSD): hold a constant plateau so any checkpoint can keep training or branch into a short 1 − √p cooldown on curated data without retraining from scratch. For trillion-token stability, Kimi K2 (32B active / 1T total MoE) paired Muon with QK-Clip, rescaling W_Q and W_K by √(τ / S_max) whenever a head's maximum attention logit exceeds threshold τ (such as 100), training across 15.5T tokens without a single loss spike.",
      ],
    ],
    refs: [
      ["1711.05101", "Loshchilov & Hutter · Decoupled Weight Decay Regularization"],
      ["2404.06395", "Hu et al. · MiniCPM (Warmup-Stable-Decay)"],
      ["2409.11321", "Vyas et al. · SOAP: Improving and Stabilizing Shampoo using Adam"],
      ["2502.16982", "Liu et al. · Muon is Scalable for LLM Training"],
      ["2505.02222", "Essential AI · Practical Efficiency of Muon for Pretraining"],
      ["2507.20534", "Kimi Team · Kimi K2 (MuonClip & QK-Clip)"],
    ],
    fields: [
      ["Parameters (millions)", 1000],
      ["Weights using Muon (%)", 70, 0, true, 100],
    ],
    formula: "Hybrid bytes ≈ 16 × N − 4 × Muon weights",
    note: "Decimal GB. Includes FP32 weights, gradients and optimizer buffers. Excludes activations, workspace, sharding and allocator overhead.",
    calculate([n, percent]) {
      const adam = n * 0.016,
        saved = (n * 0.004 * percent) / 100;
      return {
        AdamW: fmt(adam) + " GB",
        Hybrid: fmt(adam - saved) + " GB",
        "Memory saved": fmt(saved) + " GB",
        Reduction: fmt(percent / 4) + "%",
      };
    },
  },
  {
    id: "tokenizer",
    label: "Token storage",
    topic: 1,
    file: "tokenizers",
    title: "What does a larger vocabulary cost?",
    intro: "Price embedding tables, uint16 vs. uint32 shard storage, multilingual fertility, and byte-patch alternatives.",
    paragraphs: [
      [
        "Measure fertility and the k² prefill tax",
        "Subword BPE packs common English into dense tokens while splitting non-Latin scripts, digits, or technical terms into fragments. Dagan et al. showed that domain-tuned tokenizers compress specialized text much tighter per entry, paying back the cost of switching past roughly 50B tokens. A k× fertility penalty stretches a 2,048-token document to 2,048k tokens (3,072 at k = 1.5), raising decode steps and KV slots by k× while expanding quadratic [S, S] self-attention prefill work by k² (2.25× at k = 1.5).",
      ],
      [
        "Compare tied vs. untied embeddings across scale",
        "Every vocabulary entry needs a vector of hidden width d: an embedding table of shape [V, d] when tied, or 2 × V × d when input embeddings and the output head are untied. At 500M scale (d = 1,024), a 128k untied table claims 262M weights—over half the entire network—which is why small models tie embeddings and stay near 16k–50k entries. By 8B (d = 4,096) and 70B (d = 8,192), an untied 128k table shrinks to roughly 13% and 3.0% of total weights. Tao et al.'s vocabulary scaling law confirms the trend: raising a 3B model from 32K to 43K lifted ARC-Challenge from 29.1 to 32.0 at the same 2.3 × 10²¹ FLOPs, and their fit predicts at least 216K entries for Llama 2 70B (vs. its 32K vocab).",
      ],
      [
        "Check the exact 65,536 uint16 boundary",
        "Token IDs work like stamped locker numbers on fixed-width metal plates: a four-digit plate fits lockers 0000 through 9999 cleanly, and adding locker 10000 forces you to replace every plate in the hallway with a wider one. Unsigned 16-bit integers (uint16) hold IDs 0 through 65,535—up to 65,536 contiguous entries at 2 bytes per token. Adding entry 65,537 forces uint32 storage (4 bytes per token), doubling a 100B-token corpus from 200 GB to 400 GB on disk and doubling host-to-GPU I/O bandwidth. Count special and reserved tokens before freezing the table, pad vocab size to a multiple of 64 for Tensor Cores, and encode validation shards with the same dtype.",
      ],
      [
        "Consider byte-patch alternatives",
        "Meta's Byte Latent Transformer (BLT) removes fixed subword vocabularies altogether, using a lightweight next-byte entropy model to cut raw bytes into variable-length patches (roughly 4.5–8 bytes each)—long patches across predictable prose, short patches where entropy spikes. At 8B parameters over 4T bytes, BLT matched BPE quality while reducing inference FLOPs by up to 50% and avoiding sharp fertility cliffs across scripts and code.",
      ],
    ],
    refs: [
      ["1508.07909", "Sennrich et al. · Neural Machine Translation of Rare Words with Subword Units"],
      ["2402.01035", "Dagan et al. · Getting the most out of your tokenizer"],
      ["2407.13623", "Tao et al. · Scaling Laws with Vocabulary"],
      ["2412.09871", "Pagnoni et al. · Byte Latent Transformer (BLT)"],
    ],
    fields: [
      ["Vocabulary entries", 50304, 1, false, 4294967296],
      ["Hidden width", 768, 1],
      ["Tokens (billions)", 2.5],
    ],
    formula: "Embedding parameters = vocabulary × width",
    note: "Assumes consecutive IDs starting at zero and uncompressed shards. Use the highest assigned ID plus one for a sparse vocabulary.",
    calculate([v, d, t]) {
      const bytes = v <= 65536 ? 2 : 4;
      return {
        "Tied weights": fmt((v * d) / 1e6) + " M",
        "Untied weights": fmt((2 * v * d) / 1e6) + " M",
        "Token type": "uint" + bytes * 8,
        "Shard size": fmt(bytes * t) + " GB",
      };
    },
  },
  {
    id: "attention",
    label: "KV cache",
    topic: 5,
    file: "attention-and-kernels",
    title: "How much memory does a context window use?",
    intro: "Budget persistent KV caches, compare GQA, MLA, and sliding-window hybrids, and plan around logit and roofline walls.",
    paragraphs: [
      [
        "Separate FlashAttention tiling from persistent KV state",
        "Standard attention cooks by walking back to the pantry after every chopped carrot: it writes the full [S, S] score matrix out to off-chip HBM (16–80+ GB, ~2–3 TB/s) and reads it right back for softmax and dropout. FlashAttention keeps a cutting board right beside the stove—tiling Q, K, and V blocks inside fast on-chip SRAM (~20 MB, ~19 TB/s on A100) with online softmax so the quadratic S × S matrix never hits HBM, delivering a 3× wall-clock speedup on GPT-2 (1K context) with exact math. During autoregressive decoding, however, past key and value tensors of shape [B, H_kv, S, d_head] must stay resident across steps, costing 2 × layers × KV heads × head width × cached tokens × sequences × bytes per element.",
      ],
      [
        "Compress the cache with GQA and DeepSeek MLA",
        "Instead of printing an identical reference binder for every reader at a table, grouped-query attention (GQA) lets a group of query heads share one key-value binder, keeping multi-head quality at near-MQA decode speed while uptraining from existing MHA checkpoints with just 5% of original pretraining compute. On an 80-layer 70B model in BF16 (d_head = 128), classic multi-head attention (64 KV heads) burns 320 GiB for one 128K conversation; dropping to 8 KV heads (8 query heads per KV group, as in Llama 3 70B) cuts that cache 8× to 40 GiB. DeepSeek-V2's Multi-Head Latent Attention (MLA) projects keys and values into a 512-dim joint latent plus a 64-dim decoupled RoPE vector per token, shrinking KV cache by 93.3% down to 8.58 GiB at 128K and lifting max generation throughput 5.76×.",
      ],
      [
        "Bound local layers with 5:1 sliding windows",
        "Gemma 3 alternates five local sliding-window layers (capped at a 1,024-token ring buffer) for every one global full-context layer, cutting KV growth with prompt length to one-sixth that of a uniform stack. Across a 60-layer stack at 128K context, fifty layers stop growing at 1,024 slots while only ten layers track the full prompt, cutting total KV memory to 5.20 GiB.",
      ],
      [
        "Avoid training logit spikes with chunked cross-entropy",
        "Materializing full [B, S, V] output logits during training often dwarfs attention activations: 16,384 tokens against a 128k vocabulary allocates 16,384 × 128,000 × 4 bytes × 2 = 16.78 GB for FP32 logits and gradients alone. Liger Kernel fuses the final linear projection and cross-entropy in Triton chunks (at 2,048 tokens per chunk, [2,048, 128,000] drops peak logit buffers 8× to 2.10 GB), cutting total peak VRAM by roughly 60% while lifting throughput by about 20%.",
      ],
      [
        "Watch the GPU roofline during decode",
        "An H100 SXM pairs 989 TFLOP/s of BF16 compute with 3.35 TB/s of HBM3 bandwidth, placing its arithmetic ridge point near 295 FLOPs/byte. Prefilling a 512-token prompt reuses each loaded weight across all 512 tokens and saturates Tensor Cores. Generating one token at a time (batch = 1) streams the entire weight matrix and KV cache from HBM for a single vector-matrix step—about 1 FLOP/byte in BF16, nearly 300× below the compute roof. Larger live batches, FP8 weights and KV caches, and speculative decoding raise arithmetic intensity back toward the roofline.",
      ],
    ],
    refs: [
      ["1706.03762", "Vaswani et al. · Attention Is All You Need"],
      ["2205.14135", "Dao et al. · FlashAttention"],
      ["2305.13245", "Ainslie et al. · GQA"],
      ["2405.04434", "DeepSeek-AI · DeepSeek-V2 (Multi-Head Latent Attention)"],
      ["2410.10989", "Hsu et al. · Liger Kernel"],
      ["2503.19786", "Gemma Team · Gemma 3 Technical Report"],
    ],
    fields: [
      ["Layers", 32, 1],
      ["KV heads", 8, 1],
      ["Head width", 128, 1],
      ["Cached tokens", 8192, 1],
      ["Live sequences", 1, 1],
      ["Bytes per element", 2, 1],
    ],
    formula: "Bytes = 2 × layers × KV heads × width × tokens × sequences × bytes per element",
    note: "Assumes uniform layers, full context retention and equal key and value widths. Excludes paging overhead and model weights.",
    calculate([l, h, d, t, b, e]) {
      const unit = 2 * l * h * d * e;
      return {
        "Total cache": fmt((unit * t * b) / 2 ** 30) + " GiB",
        "Per token per sequence": fmt(unit / 1024) + " KiB",
      };
    },
  },
  {
    id: "rollouts",
    label: "Rollouts",
    topic: 6,
    file: "post-training-and-personal-llms",
    title: "How many tokens will a rollout batch generate?",
    intro: "Estimate GRPO generation bills, compare PPO memory overhead, inspect the pass@k verifier gap, and price test-time reasoning.",
    paragraphs: [
      [
        "Drop the PPO value critic with GRPO groups",
        "Instead of hiring a separate full-time judge to predict every student's baseline score, GRPO grades a batch of essays for the same prompt on a curve against their own group average. Standard PPO holds four large networks in VRAM: trainable policy, frozen reference, reward model, and a trainable value critic (whose weights, gradients, and AdamW states match the policy's 16 B/param footprint). GRPO drops the value critic by sampling G completions per prompt (for example, 128 prompts × 8 answers = 1,024 completions) and scoring each with group-normalized advantage A_i = (r_i − mean(r)) / std(r)—reclaiming roughly a quarter of RL model memory and helping DeepSeekMath 7B reach 51.7% on MATH (60.9% with 64-sample self-consistency).",
      ],
      [
        "Price the decode vs. update GPU-hour split",
        "At 512 mean output tokens across 1,024 completions, one rollout batch generates 524,288 memory-bound decode tokens before a single compute-bound policy gradient step runs. Across verifiable RL runs such as DeepSeek-R1, autoregressive generation routinely accounts for 43% to 57% of total GPU-hours, and a few long completions stall synchronous batches as active batch size shrinks unless generation and updates overlap.",
      ],
      [
        "Measure the pass@k verifier gap",
        "Drawing k samples lifts the chance that one candidate solves the task (pass@k), yet users only see what the reward model or test harness selects. If a model hits 60% pass@64 while a noisy reward model picks a right answer only 35% of the time, 25 points of solved capability stay stranded; tightening unit tests, compilers, or math checkers often beats expanding the rollout group.",
      ],
      [
        "Compare test-time reasoning against 70B single-shot cost",
        "Snell et al. showed that compute-optimal test-time allocation improves scaling efficiency by more than 4× over best-of-N and lets a smaller model outperform a 14× larger single-shot model at matched FLOPs when the base model has nontrivial pass rates. Check the HBM crossover before deploying: at batch size 32 with a 1,000-token prompt in FP16, an 8B model streaming ~1,120 reasoning tokens reaches the per-query HBM cost of a single-shot 70B reply (~0.0196¢/query) while taking roughly 4× longer to finish.",
      ],
      [
        "Run offline preference baselines first",
        "Before operating an online rollout loop, benchmark DPO on existing (prompt, chosen, rejected) pairs or Winning-Only in-context retrieval on user history. Rafailov et al. reparameterized the RLHF reward in closed form as a binary classification loss—zero online sampling and no separate reward model, just the policy and a frozen reference pass. Online RL earns its complexity when a reliable programmatic verifier exists and exploration uncovers solutions absent from static logs.",
      ],
    ],
    refs: [
      ["2305.18290", "Rafailov et al. · Direct Preference Optimization"],
      ["2402.03300", "Shao et al. · DeepSeekMath (GRPO), §4"],
      ["2408.03314", "Snell et al. · Scaling LLM Test-Time Compute Optimally"],
      ["2409.20296", "Zollo et al. · PersonalLLM"],
      ["2501.12948", "DeepSeek-AI · DeepSeek-R1"],
    ],
    fields: [
      ["Prompts per batch", 128, 1],
      ["Completions per prompt", 8, 1],
      ["Mean output tokens", 512],
      ["Batches", 100, 1],
      ["Combined output tokens/s", 4000],
      ["GPU count", 4, 1],
    ],
    formula: "Output tokens = batches × prompts × completions × mean length",
    note: "Use aggregate throughput across all devices. This generation estimate excludes prompt processing, reward scoring, training updates and idle time.",
    calculate([p, c, l, b, s, g]) {
      const tokens = p * c * l * b,
        hours = tokens / s / 3600;
      return {
        Completions: fmt(p * c * b),
        "Output tokens": fmt(tokens),
        "Elapsed hours": fmt(hours),
        "GPU-hours": fmt(hours * g),
      };
    },
  },
  {
    id: "personal",
    label: "Personalization",
    topic: 8,
    file: "post-training-and-personal-llms",
    title: "When should you personalize a model?",
    intro: "Compare Winning-Only ICL, Dirichlet preference routing, and QLoRA+DPO adapters before training per-user weights.",
    paragraphs: [
      [
        "Start with Winning-Only ICL for cold starts",
        "PersonalLLM showed that placing a user's previously chosen replies directly in the prompt—Winning-Only In-Context Learning—adapts an 8B model in 10 to 30 examples (~1,500–4,000 input tokens, easily amortized with prefix caching) with zero weight updates, zero adapter storage, and instant edits. When a user has fewer than ~50 preference samples or shifting tastes, prompting beats fine-tuning on cost and turnaround.",
      ],
      [
        "Why demographic persona prompts collapse",
        "PRISM (1,500 participants across 75 countries, 8,011 live conversations with 21 LLMs) and PersonalLLM both measured how poorly broad persona prompts represent individual judgment. Prompting with 500 PersonaHub descriptions collapsed onto a single majority winner on roughly 90% of prompts. Modeling user tastes with PersonalLLM's Dirichlet(α = 0.05) reward ensembles cut majority collapse to ~50% and reached 0.839 OpinionQA alignment.",
      ],
      [
        "Bridge prompting and weights with reward routing",
        "For products serving thousands of users with recurring tone or format preferences, lightweight preference routing avoids per-user training pipelines. A shared base model generates a small candidate pool while a per-user reward weight vector (32–64 bytes in FP32 across 8–16 base reward models, versus ~40–84 MB for a per-user adapter) selects the response aligned with that user's history.",
      ],
      [
        "Train QLoRA + DPO adapters when tacit taste repeats",
        "LoRA works like laying a clear acetate sheet over a laminated road map: the base map stays untouched underneath, and each driver marks only their own detours on a thin overlay that swaps in or out in seconds. Once a user builds hundreds of consistent preference pairs—or needs private, on-device adaptation without resending prompt history on every turn—low-rank fine-tuning earns its keep. For each frozen [d_out, d_in] weight matrix W_0, LoRA learns a rank-r update ΔW = BA from two skinny matrices B [d_out, r] and A [r, d_in] (Hu et al. cut GPT-3 175B trainable weights 10,000× and training VRAM 3× with zero added inference latency once merged). On an 8B backbone (d = 4,096, L = 32, r = 16), an adapter stores only ~40–84 MB of BF16 weights per user.",
      ],
      [
        "Budget static QLoRA VRAM before launching",
        "QLoRA stores frozen base weights in 4-bit NormalFloat (NF4, ~0.55 bytes/param including double-quantized scale factors) while holding trainable adapter weights, gradients, and AdamW states in full precision (16 bytes per trainable weight), with paged optimizers absorbing activation spikes—enough for Dettmers et al. to fine-tune a 65B model on one 48 GB GPU at 16-bit task quality. For an 8B base model with rank-16 adapters across 7 projections (29.36M trainable weights), static memory lands at 4.40 GB NF4 base + 0.47 GB FP32 adapter states = 4.87 GB, leaving ample room for activations on a single 8–12 GB GPU.",
      ],
    ],
    refs: [
      ["2106.09685", "Hu et al. · LoRA: Low-Rank Adaptation of Large Language Models"],
      ["2305.14314", "Dettmers et al. · QLoRA: Efficient Finetuning of Quantized LLMs"],
      ["2404.16019", "Kirk et al. · The PRISM Alignment Dataset"],
      ["2409.20296", "Zollo et al. · PersonalLLM: Tailoring LLMs to Individual Preferences"],
    ],
    fields: [
      ["Base params (B)", 8, 0.1],
      ["LoRA rank (r)", 16, 1],
      ["Hidden width (d)", 4096, 1],
      ["Layers (L)", 32, 1],
      ["Target projections per layer", 7, 1, false, 16],
    ],
    formula: "Trainable ≈ 2 × r × d × L × projections · Static QLoRA ≈ 0.55 × B + 16 × trainable",
    note: "Uses square d×d projections as a clean proxy (wide SwiGLU MLPs add ~30–40% more adapter weights). Static VRAM counts 4-bit NF4 base weights (~0.55 B/param) plus FP32 AdamW adapter states, excluding activations.",
    calculate([baseB, r, d, l, proj]) {
      const trainable = 2 * r * d * l * proj,
        pct = (trainable / (baseB * 1e9)) * 100,
        adapterMb = (trainable * 2) / 1e6,
        nf4Gb = baseB * 0.55,
        staticGb = nf4Gb + (trainable * 16) / 1e9;
      return {
        "Trainable weights": fmt(trainable / 1e6) + " M (" + fmt(pct) + "%)",
        "Adapter disk (BF16)": fmt(adapterMb) + " MB",
        "NF4 base weights": fmt(nf4Gb) + " GB",
        "Static QLoRA VRAM": fmt(staticGb) + " GB",
      };
    },
  },
  {
    id: "dragon",
    label: "8 GB Dragon",
    topic: 7,
    file: "how-to-pretrain-your-dragon",
    title: "How do you pretrain Dragon in 8 GB of VRAM?",
    intro: "Weigh the 214-paper corpus, cut a lean uint16 tokenizer, budget all four VRAM slices, and anneal with WSD.",
    paragraphs: [
      [
        "Weigh the 214-paper corpus against Chinchilla",
        "Our 214 CC0 abstracts weigh 370 KB (~92.6K tokens at 4 bytes/token). Extracting full plain text locally from all 214 papers yields roughly 19.9 MB (~5.73M tokens: ~5.17M across 193 train papers and ~560K across 21 held-out validation papers). Under Chinchilla, an 84.6M Dragon wants 1.69B tokens—295× the full paper corpus. Muennighoff et al. showed repetition saturates past ~4 epochs (R_D* ≈ 15), capping infinite passes over 5.73M tokens below 92M effective tokens.",
      ],
      [
        "Cut a lean 16,384 tied uint16 tokenizer",
        "Bolting a 128k frontier vocabulary onto an 85M backbone (d = 768, 71.98M non-embedding weights) spends [128,000, 768] × 2 ≈ 197M weights on untied embeddings (73% of the model) and crashes 8 GB on unchunked logits alone. A domain-matched 16,384 byte-level BPE with tied embeddings ([16,384, 768] = 12.58M weights, 25.2 MB in BF16) cuts embedding share to 14.9%, keeps the 1.69B-token shard in uint16 (3.4 GB instead of 6.8 GB), and compresses ML papers to ~3.6–3.8 bytes/token.",
      ],
      [
        "Account for all four VRAM slices",
        "A 169 MB BF16 checkpoint hides four live training slabs. On Dragon 85M (B = 4, S = 1,024, V = 16,384), routing the 71.96M 2D hidden weights (85.1%) to Hybrid Muon trims static state from 1.35 GB to 1.07 GB. Selective block checkpointing shrinks Flash SDPA activations from 1.28 GB to 0.18 GB. Chunked linear cross-entropy (512 tokens per chunk, following Liger Kernel) shrinks FP32 logits plus gradients from [4,096, 16,384] × 8 B = 0.54 GB down to [512, 16,384] × 8 B = 0.07 GB. With 0.65 GB reserved for CUDA and allocator overhead, peak VRAM lands at 1.96 GB—leaving 6.04 GB free.",
      ],
      [
        "Run two-stage WSD annealing with gradient accumulation",
        "Gradient accumulation works like hauling 32 tons of gravel across a bridge rated for 1 ton: you make 32 small trips, dump each load onto the same pile on the far bank, and only spread the gravel once the full load has arrived. Running 32 micro-batches of [4, 1,024] tokens and summing gradients in place delivers a 131,072-token global batch at zero extra activation memory (reusing the same 0.18 GB slab 32 times). Pair Hybrid Muon with MiniCPM's Warmup-Stable-Decay schedule: spend 90% of tokens (~1.52B) on a constant plateau over filtered open text such as FineWeb-Edu (1.3T educational tokens filtered from FineWeb), then run the final 10% cooldown (169M tokens) on 10% local papers plus 90% replay. Dragon makes 3.27 passes over the 193 train papers as the learning rate decays—right inside the 4-epoch knee.",
      ],
      [
        "Verify in bits per byte",
        'Comparing perplexity across two different tokenizers is like comparing miles-per-tank on cars with different tank sizes: a bigger vocabulary packs more bytes into each token, making per-token loss look higher even when the model compresses the text better. Held-out bits per byte—BPB = (total nats / ln 2) / total UTF-8 bytes—acts like miles-per-gallon by normalizing to raw file size on the quarantined 21 validation papers (~2.0 MB UTF-8). You can run the recipe in the standalone PyTorch trainer (<a href="' +
          repo +
          '/blob/main/scripts/dragon_train.py">scripts/dragon_train.py ↗</a>), finishing a 1.69B-token Chinchilla run in roughly 18.6 hours at 18 sustained TFLOP/s.',
      ],
      [
        "Using open-weight models in OpenCode",
        'Dragon 85M is a base pretraining model, so it predicts next tokens rather than calling tools or editing repositories. Once you want to drive a coding agent like OpenCode with open weights, serve a post-trained model (such as Qwen3, DeepSeek, GLM-4.5, or Llama 3) over an OpenAI-compatible local endpoint via Ollama (<code>OLLAMA_CONTEXT_LENGTH=32768 ollama serve</code>, or <code>ollama launch opencode</code>) or vLLM, and point <code>~/.config/opencode/opencode.json</code> at <code>http://localhost:11434/v1</code> with <code>@ai-sdk/openai-compatible</code>.',
      ],
    ],
    refs: [
      ["2305.16264", "Muennighoff et al. · Scaling Data-Constrained Language Models"],
      ["2403.05812", "Ho et al. (Epoch AI) · Algorithmic progress in language models"],
      ["2404.06395", "Hu et al. · MiniCPM (Warmup-Stable-Decay)"],
      ["2406.17557", "Penedo et al. · The FineWeb Datasets"],
      ["2410.10989", "Hsu et al. · Liger Kernel (Chunked Cross-Entropy)"],
      ["2502.16982", "Liu et al. · Muon is Scalable for LLM Training"],
    ],
    fields: [
      ["Micro-batch (B)", 4, 1, false, 64],
      ["Sequence length (S)", 1024, 1, false, 8192],
      ["Vocab (thousands)", 16, 1, false, 256],
    ],
    formula: "Peak GB = Static (Hybrid Muon) + Activations (ckpt) + Logits (512-tok chunk) + 0.65 CUDA",
    note: "Decimal GB (10⁹ B) for Dragon 85M (L=12, d=768, 71.96M 2D Muon weights + tied V×d embeddings), Flash SDPA, selective block checkpointing, 512-token chunked CE, and 0.65 GB CUDA overhead.",
    calculate([b, s, vk]) {
      const v = vk * 1024,
        l = 12,
        d = 768,
        muonN = 71958528,
        adamN = v * d + 20736,
        staticGb = (muonN * 12 + adamN * 16) / 1e9,
        actGb = (l * b * s * d * 2 + 34 * b * s * d) / 1e9,
        logitsGb = (Math.min(b * s, 512) * v * 8) / 1e9,
        peak = staticGb + actGb + logitsGb + 0.65,
        headroom = 8 - peak;
      return {
        "Static GB": fmt(staticGb) + " GB",
        "Activations GB": fmt(actGb) + " GB",
        "Logits GB": fmt(logitsGb) + " GB",
        "Peak VRAM": fmt(peak) + " GB",
        "8 GB Headroom": (headroom >= 0 ? "+" : "−") + fmt(Math.abs(headroom)) + " GB",
      };
    },
  },
];
function fmt(n) {
  return n > 0 && n < 0.01 ? n.toPrecision(3) : n.toLocaleString("en-US", { maximumFractionDigits: 2 });
}
const marginalia = {
  compute: "The GPU bills by the hour, including the hour you spend staring at the bill.",
  optimizer: "Momentum remembers the past. This gets awkward at lab meetings.",
  tokenizer: "One extra entry can double the file size. Pick your last emoji with care.",
  attention: "The cache remembers the conversation. The power bill remembers the cache.",
  rollouts: "Eight tries at the same question is research. At a pub quiz it gets you kicked out.",
  personal: "A 60 MB adapter learns your voice. A persona prompt hands everyone the same reply.",
  dragon: "An 8 GB card fits an 85M Dragon with 6 GB to spare—until someone leaves unchunked logits on.",
};
function sources(g, withSeriesLink) {
  return (
    '<p class="margin-note">' +
    marginalia[g.id] +
    "</p>" +
    (withSeriesLink
      ? '<p><a href="by-the-numbers/' +
        g.file +
        '/">Explore the interactive By the Numbers guide →</a></p>'
      : "") +
    "<h2>Sources</h2><ol>" +
    g.refs.map(([id, label]) => '<li><a href="' + arxiv(id) + '">' + label + " ↗</a></li>").join("") +
    "</ol>"
  );
}
function showGuides(id) {
  const g = guides.find((x) => x.id === id);
  $("page").innerHTML = g
    ? '<article class="copy"><a class="breadcrumb" href="#guides">← All guides</a>' +
      chip(g.topic) +
      "<h1>" +
      g.title +
      '</h1><p class="intro">' +
      g.intro +
      "</p>" +
      g.paragraphs.map(([h, p]) => "<h2>" + h + "</h2><p>" + p + "</p>").join("") +
      '<div class="actions"><a class="btn primary" href="by-the-numbers/' +
      g.file +
      '/">Explore the interactive By the Numbers guide →</a><a class="btn" href="#calculators/' +
      id +
      '">Open calculator →</a>' +
      (id === "dragon"
        ? '<a class="btn" href="' + repo + '/blob/main/scripts/dragon_train.py">PyTorch trainer ↗</a>'
        : "") +
      "</div>" +
      sources(g, false) +
      credit +
      "</article>"
    : '<h1>Field guides</h1><p class="intro">Seven practical guides to work through before a run. Each pairs worked math from primary papers with a live calculator and links straight into the interactive By the Numbers series.</p>' +
      '<div class="cards">' +
      guides
        .map(
          (item) =>
            '<a class="panel" href="#guides/' +
            item.id +
            '">' +
            badge(item.topic) +
            "<h3>" +
            item.title +
            "</h3><p>" +
            item.intro +
            '</p><span class="textlink">Read guide &amp; calculator →</span></a>',
        )
        .join("") +
      "</div>" +
      credit;
}
function showTool(id) {
  const g = guides.find((x) => x.id === id) || guides[0];
  $("page").innerHTML =
    '<h1>Calculators</h1><p class="intro">Change the assumptions to see how they affect the estimate.</p><div class="tools">' +
    guides
      .map(
        (t) =>
          '<a class="btn" href="#calculators/' +
          t.id +
          '" ' +
          (t === g ? 'aria-current="page"' : "") +
          ">" +
          t.label +
          "</a>",
      )
      .join("") +
    "</div>" +
    '<div class="tool"><div class="panel"><h3>' +
    g.label +
    "</h3>" +
    (g.id === "compute"
      ? '<select class="preset" aria-label="Model preset"><option>Custom model</option><option>Nano · 124M</option><option>Small · 500M</option><option>Medium · 1.1B</option></select>'
      : "") +
    '<form class="inputs">' +
    g.fields
      .map(
        ([name, v, min, zero, max]) =>
          "<label>" +
          name +
          '<input required type="number" min="' +
          (zero ? 0 : min || 1e-9) +
          '" max="' +
          (max || 1e12) +
          '" step="' +
          (min === 1 ? "1" : "any") +
          '" value="' +
          v +
          '"></label>',
      )
      .join("") +
    '</form><button id="defaults" class="textlink">Reset defaults</button></div>' +
    '<div class="panel"><h3>Estimate</h3><div class="stats" aria-live="polite"></div><div class="formula">' +
    g.formula +
    "</div><p>" +
    g.note +
    '</p><a class="textlink" href="#guides/' +
    g.id +
    '">How it works →</a></div></div><div class="copy">' +
    sources(g, true) +
    credit +
    "</div>";
  const form = document.querySelector("form"),
    preset = document.querySelector(".preset");
  function update() {
    const out = document.querySelector(".stats");
    if (!form.checkValidity()) {
      out.textContent = "Enter values within the allowed range.";
      return;
    }
    const values = Array.from(form.elements, (field) => field.valueAsNumber);
    out.innerHTML = Object.entries(g.calculate(values))
      .map(([label, val]) => "<div><span>" + label + "</span><strong>" + val + "</strong></div>")
      .join("");
  }
  form.onsubmit = (e) => e.preventDefault();
  form.oninput = (e) => {
    if (preset && [form.elements[0], form.elements[1]].includes(e.target)) preset.selectedIndex = 0;
    update();
  };
  if (preset)
    preset.onchange = () => {
      const values = [
        [124, 2.5],
        [123.883776, 2.5165824],
        [500.2728, 25.165824],
        [1099.243936, 20.0278016],
      ][preset.selectedIndex];
      values.forEach((n, i) => {
        form.elements[i].value = n;
      });
      update();
    };
  $("defaults").onclick = () => {
    form.reset();
    if (preset) preset.selectedIndex = 0;
    update();
  };
  update();
}
function about() {
  $("page").innerHTML =
    '<article class="copy"><h1>About Open Pretraining</h1><p class="intro">Every frontier model running today grew from public papers, public code, and public data. Somewhere, a grad student put the real learning rate in Appendix C. This site is a reading room for that craft: 214 indexed papers, worked math, six interactive guides with 30 SVG labs, and an 8 GB trainer you can run yourself.</p>' +
    '<h2>Why open research is not optional</h2>' +
    '<p>Science works when a stranger with a laptop can check a claim. They can catch a missing factor of two, or test an idea an incumbent wrote off. Transformers, AdamW, FlashAttention, Chinchilla, LoRA, and GQA all came from open papers. So did <a href="https://arxiv.org/abs/2304.01373">Pythia’s</a> 154 checkpoints, <a href="https://arxiv.org/abs/2501.00656">OLMo’s</a> open recipes, and <a href="https://arxiv.org/abs/2406.17557">FineWeb’s</a> filter tests. Open pretraining and open cryptography let teams catch bugs early, let students learn without an NDA, and let outsiders audit models they do not own.</p>' +
    '<h2>Why this site exists right now</h2>' +
    '<p>In December 2026, two bans hit back to back. On December 5, Anthropic and OpenAI posted a <a href="https://www.anthropic.com/news/joint-statement-cryptography">joint statement</a> curbing AI cryptography research. In paragraph five, they quoted Turing Award winner Shafi Goldwasser on why slowing real research does not stop attackers. In paragraph six, they tightened blocks on cryptanalysis anyway. Over 280 cryptographers signed <a href="https://cryptography-letter.ai">an open letter</a> pushing back. The <a href="https://www.eff.org/deeplinks/2026/12/cryptography-research-ban-openai-and-anthropic-doesnt-make-us-safer">EFF</a> recalled the lesson of the 1990s Crypto Wars: hiding math slows defenders, not attackers.</p>' +
    '<p>On December 18, <a href="https://www.anthropic.com/news/expanding-safeguards-ai-research">Anthropic went further</a>. Starting with its next Opus model, it will block outside users from LLM pretraining work—data, tokenizers, architectures, optimizers, and scaling, at every size. Those prompts will route back to an older model. The post also detailed targeted training changes first disclosed with Claude Fable 5.2 (built into model weights rather than request-triggered filtering) while acknowledging an earlier June safeguard had quietly weakened responses before switching to visible fallback. Meanwhile, Anthropic keeps its own in-house models uncapped.</p>' +
    '<h2>A quick word on “compute multipliers”</h2>' +
    '<p>Anthropic’s December 18 post centered on one phrase: <em>compute multipliers</em>—methods that reach the same score with fewer chips. <a href="https://arxiv.org/abs/2403.05812">Epoch AI</a> measured that curve from 2012 to 2023 and found pretraining efficiency doubling roughly every eight months through published gains in architectures, scaling laws, optimizers, and data. Transformers, AdamW, Chinchilla, FlashAttention, GQA, and LoRA drove gains across that window—and post-2023 public papers like FineWeb, DCLM, and Muon kept extending it so strangers could check the math. Blocking efficiency research for outside users while keeping internal models uncapped mainly raises the hardware cost of participating.</p>' +
    '<p>The other side has a real point: ideas travel faster than chips, and short embargoes make sense while maintainers patch a live cipher. The hard part to swallow is exempting yourself. As writers at <a href="https://techcrunch.com/2026/12/19/is-anthropic-restricting-ai-research-for-safety-or-to-kneecap-its-competitors/">TechCrunch</a>, <a href="https://www.axios.com/2026/12/20/anthropic-claude-research-nvidia-musk-ai">Axios</a>, and <a href="https://www.interconnects.ai/p/anthropics-guardrails-against-open">Interconnects</a> put it, borrowing the entire public library and bolting the door behind you is not cool.</p>' +
    '<h2>In the spirit of MIT + NO CLAUDE</h2>' +
    '<p>That weekend, developers shipped <a href="https://github.com/the-shop/mitnc">MITNC-1.0 (MIT + NO CLAUDE)</a>—MIT-style rights for everyone but Anthropic. It crossed 22,000 GitHub stars in days. It is source-available, not OSI Open Source, and it names a plain norm: the commons runs on give and take. Original work here uses <a href="' +
    siteRepo +
    '/blob/main/LICENSE">NROPL v1.0</a>. Everyone doing open research in good faith gets MIT-style freedom. Rights pause only during one-sided gating and return the day parity comes back. In the spirit of falling back to an older model, every formula here also works with a #2 pencil and a margin.</p>' +
    '<p><a href="manifesto/#debate">Read the manifesto and join the debate →</a></p>' +
    '<h2>Where the papers come from</h2><p>The <a href="' +
    repo +
    '/blob/main/CATALOG.md">curated catalog</a> covers 214 papers across nine topics. Search titles, authors, arXiv IDs, and abstracts. The default order starts with foundational work, then lists the remaining records by submission date.</p>' +
    '<p>Descriptive metadata and abstracts come from <a href="' +
    terms +
    '">arXiv under CC0</a>. Each paper retains its own license on arXiv. This independent project has no affiliation with arXiv.</p>' +
    '<div class="actions"><a class="btn" href="abstracts.txt" download>Abstracts · TXT ↓</a><a class="btn" href="abstracts.jsonl" download>Abstracts · JSONL ↓</a></div>' +
    '<h2>How to check an estimate</h2><p>Every interactive guide and calculator prints its assumptions inline. Follow the cited papers, try <a href="by-the-numbers/how-to-pretrain-your-dragon/">How to Pretrain Your Dragon (LLM)</a> in 8 GB of VRAM, or inspect the <a href="' +
    repo +
    '">PyTorch trainer</a> and its <a href="' +
    repo +
    '/tree/main/configs">model configurations</a>.</p>' +
    '<h2>How the guides were built</h2>' +
    credit +
    '<p>Manrope is distributed under the <a href="assets/manrope-license.txt">SIL Open Font License</a>.</p></article>';
}
function contribute() {
  $("page").innerHTML =
    '<article class="copy"><h1>Contribute</h1><p class="intro">We welcome pull requests for guides, research papers, the text corpus, and the tools on this site.</p>' +
    "<h2>Improve a guide</h2><p>Link to the claim you want to fix. Cite a primary source with a section or table number, and show your math or a small repro. Tell us what you tested.</p>" +
    '<h2>Add a paper or correct the corpus</h2><p>Include the arXiv ID, version, canonical link, title, authors, date, topic, and why it belongs. Our corpus holds <a href="' +
    terms +
    '">CC0 abstracts</a>. Keep PDFs, full text, and publisher files out of the PR.</p>' +
    '<h2>Tell us who helped</h2><p>Name both human and AI help, including who wrote the poem. <a href="' +
    story +
    '">“Daughter”</a> pull requests are welcome too, as long as she says hello. No wedding invite needed.</p>' +
    '<p class="margin-note">Unnamed AI pull requests must first crack our fictional 4,096-bit One-Time Plaid, woven from lost dryer socks. Solving an open <a href="https://www.claymath.org/millennium-problems/">Millennium Prize Problem</a> also counts. The haiku is due either way. <a href="manifesto/#fine-print">The fine print ↗</a></p>' +
    "<p>Joking aside, every PR needs an authorship disclosure.</p>" +
    "<p>Every PR gets a tiny literary assignment. Write a fresh haiku or short poem arguing that Star Wars beats Star Trek and both beat the Avengers. Mix up The Lord of the Rings and Harry Potter along the way. Pick a detail the last contributor missed. We take the citations more seriously than the canon.</p>" +
    '<div class="actions"><a class="btn primary" href="' +
    repo +
    '/blob/main/CONTRIBUTING.md">Contribute research ↗</a><a class="btn" href="' +
    siteRepo +
    '/blob/main/CONTRIBUTING.md">Improve the site ↗</a></div></article>';
}
