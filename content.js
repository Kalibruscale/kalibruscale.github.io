const repo = "https://github.com/open-pretraining/open-pretrain";
const siteRepo = "https://github.com/open-pretraining/open-pretraining.github.io";
const terms = "https://info.arxiv.org/help/api/tou.html";
const story =
  "https://www.nytimes.com/2026/12/21/business/openai-agents-experiment-model-wedding-daughter.html";
const credit =
  '<p class="credit">Research credit belongs to the original authors linked above. We used Antigravity, Codex, and Kimi with OpenCode to help build and verify these guides. <a href="by-the-numbers/#verification">Methods and checks</a> · <a href="by-the-numbers/#corrections">Public revisions</a> · <a href="#contribute">Suggest a correction →</a></p>';
const guides = [
  {
    id: "compute",
    label: "Training budget",
    topic: 4,
    file: "pretraining",
    title: "How much compute does a training run need?",
    intro: "Estimate GPU hours and cost from model size, token count, and sustained throughput.",
    paragraphs: [
      [
        "Count the tokens",
        "Multiply batch size by sequence length, gradient accumulation, and optimizer steps. Nano processes 16 × 1,024 × 16 × 9,600 = 2,516,582,400 tokens. Repeated samples count every time they pass through the model.",
      ],
      [
        "Estimate the work",
        "Kaplan et al. approximate the cost of training dense layers as six floating-point operations per parameter per token. A forward multiply and add cost about two operations. Computing the two gradients adds about four more. The paper excludes embeddings. Our quick estimate uses the whole dense parameter count as a proxy.",
      ],
      [
        "Turn compute into time",
        "With 124 million parameters and 2.5 billion tokens, the estimate is 1.86 × 10¹⁸ FLOPs. At a sustained 400 trillion FLOPs per second on one GPU, that takes about 1.29 hours. Measure sustained throughput with the intended sequence length and batch size. Long-context attention, recomputation, and checkpoint writes can change the result.",
      ],
      [
        "Choose a comparison",
        "Hoffmann et al. studied how to split a fixed budget between model size and training data. For your own comparison, hold compute constant, vary one split at a time, and measure held-out loss.",
      ],
    ],
    refs: [
      ["2001.08361", "Kaplan et al. · Scaling Laws for Neural Language Models, §2.1"],
      ["2203.15556", "Hoffmann et al. · Training Compute-Optimal Large Language Models"],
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
    intro: "Compare the static memory footprint of AdamW and a hybrid Muon training run.",
    paragraphs: [
      [
        "Account for each buffer",
        "The reference trainer uses FP32 parameters and gradients. Each takes four bytes per weight. AdamW maintains two more four-byte buffers for its first and second moments. A billion weights need about 16 GB of static memory before activations.",
      ],
      [
        "Count the hybrid split",
        "Muon keeps a momentum buffer for the matrices it updates. That saves four bytes per eligible weight. The trainer still routes the embedding table, output head and normalization weights to AdamW. If 70% of a billion parameters use Muon, the saving is 2.8 GB.",
      ],
      [
        "Benchmark the trade-off",
        "The Moonlight paper reports an efficiency gain in its scaling experiments. To check whether it transfers, measure the time and tokens each optimizer takes to reach a common validation loss. Match initialization, data order, and batch size, and tune each learning rate on its own.",
      ],
    ],
    refs: [
      ["1711.05101", "Loshchilov & Hutter · Decoupled Weight Decay Regularization"],
      ["2502.16982", "Liu et al. · Muon is Scalable for LLM Training"],
      ["2505.02222", "Shah et al. · Practical Efficiency of Muon for Pretraining"],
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
    intro: "Work out how vocabulary size affects embedding tables and token storage.",
    paragraphs: [
      [
        "Measure the same text twice",
        "A subword tokenizer can express rare words as sequences of shorter units. Compare two tokenizers on identical documents in each language or domain you care about. Record tokens per megabyte and look at the distribution across documents.",
      ],
      [
        "Price the embedding table",
        "Each token has a vector of hidden width d. Adding 10,000 entries at width 768 adds 7.68 million weights. An independent output projection adds the same number again. When the two matrices share weights, count them once.",
      ],
      [
        "Check the largest ID",
        "Unsigned 16-bit integers hold IDs 0 through 65,535. With contiguous IDs, a vocabulary of 65,536 fits. Above that threshold the trainer uses 32-bit storage. Count special and reserved IDs, and write validation data with the same type.",
      ],
    ],
    refs: [
      ["1508.07909", "Sennrich et al. · Neural Machine Translation of Rare Words with Subword Units"],
      ["2402.01035", "Dagan et al. · Getting the most out of your tokenizer"],
      ["2407.13623", "Tao et al. · Scaling Laws with Vocabulary"],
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
    intro: "Trace the keys and values stored at each attention layer during generation.",
    paragraphs: [
      [
        "Follow one token",
        "Autoregressive decoders cache past key and value vectors so the next step can reuse them. Each cached token needs two vectors for every key/value head at every layer. Multiply by the number of live sequences.",
      ],
      [
        "Compare head counts",
        "Multi-head attention uses one key/value head per query head. Grouped-query attention lets multiple query heads share one key/value head. With 32 query heads and eight key/value heads, that part of the cache is a quarter as large at fixed head width.",
      ],
      [
        "Separate storage from traffic",
        "FlashAttention tiles the attention calculation to reduce memory traffic. The persistent key/value cache has a different lifetime. For the cache, count only the retained tokens. For training memory, also account for parameters, gradients, and activations.",
      ],
    ],
    refs: [
      ["1706.03762", "Vaswani et al. · Attention Is All You Need"],
      ["2305.13245", "Ainslie et al. · GQA"],
      ["2205.14135", "Dao et al. · FlashAttention"],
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
    intro: "Estimate generation time for grouped samples and compare preference training approaches.",
    paragraphs: [
      [
        "Define the group",
        "In GRPO, a model samples multiple completions for each prompt and compares their rewards within a group. At 128 prompts and eight completions per prompt, a batch contains 1,024 answers.",
      ],
      [
        "Measure completion length",
        "An average of 512 generated tokens per answer yields 524,288 output tokens per batch. Include truncated answers in the average. A length cap alone overestimates work when many answers stop early.",
      ],
      [
        "Choose a baseline",
        "DPO can use an existing set of chosen and rejected responses. For personalization, try retrieving preferred examples into the prompt and evaluate on new prompts from the same user. Compare quality and cost before committing to a rollout pipeline.",
      ],
    ],
    refs: [
      ["2402.03300", "Shao et al. · DeepSeekMath, §4"],
      ["2305.18290", "Rafailov et al. · Direct Preference Optimization"],
      ["2409.20296", "Zollo et al. · PersonalLLM"],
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
};
function sources(g) {
  return (
    '<p class="margin-note">' +
    marginalia[g.id] +
    '</p><p><a href="by-the-numbers/' +
    g.file +
    '/">Explore the interactive By the Numbers guide →</a></p><h2>Sources</h2><ol>' +
    g.refs.map(([id, label]) => '<li><a href="' + arxiv(id) + '">' + label + " ↗</a></li>").join("") +
    '</ol><p><a href="' +
    repo +
    "/blob/main/website/" +
    g.file +
    '-by-the-numbers.md">Companion notes and bibliography ↗</a></p>'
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
      '<a class="btn primary" href="#calculators/' +
      id +
      '">Try the calculator →</a>' +
      sources(g) +
      credit +
      "</article>"
    : '<h1>Field guides</h1><p class="intro">Five questions to work through before a run. Each guide gives you a worked example, a calculator, and the source papers. All you need is a hunch that someone rounded up.</p>' +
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
            '</p><span class="textlink">Read guide →</span></a>',
        )
        .join("") +
      '<a class="panel" href="' +
      repo +
      '/blob/main/guides/personal-llm-and-pretraining-guide.md">' +
      badge(8) +
      '<h3>When should you personalize a model?</h3><p>Compare in-context examples, preference data, and fine-tuning for a single user.</p><span class="textlink">Read on GitHub ↗</span></a></div>' +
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
    sources(g) +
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
    '<p>On December 18, <a href="https://www.anthropic.com/news/expanding-safeguards-ai-research">Anthropic went further</a>. Starting with its next Opus model, it will block outside users from LLM pretraining work—data, tokenizers, architectures, optimizers, and scaling, at every size. Those prompts will route back to an older model. The same post admitted an earlier hidden filter had weakened answers without telling users. Meanwhile, Anthropic keeps its own in-house models uncapped.</p>' +
    '<h2>A quick word on “compute multipliers”</h2>' +
    '<p>Anthropic’s December 18 post leaned on one phrase: <em>compute multipliers</em>. These are methods that do the same work with fewer chips. <a href="https://arxiv.org/abs/2403.05812">Epoch AI</a> measured that curve across 2012–2023. Pretraining efficiency doubled about every eight months through public gains in architectures, scaling laws, optimizers, and data. That is not a shadowy exploit. It is normal computer science. Transformers, AdamW, Chinchilla, FlashAttention, GQA, LoRA, FineWeb, and DCLM all came from public papers written so strangers could check the math. Calling efficiency unsafe for the public while running uncapped in-house models does not cut frontier risk. It just raises the hardware bill to stay in the room.</p>' +
    '<p>We can state the other side fairly. Ideas spread faster than chips, and short embargoes make sense while teams patch a live cipher. What fails the straight-face test is exempting yourself. As writers at <a href="https://techcrunch.com/2026/12/19/is-anthropic-restricting-ai-research-for-safety-or-to-kneecap-its-competitors/">TechCrunch</a>, <a href="https://www.axios.com/2026/12/20/anthropic-claude-research-nvidia-musk-ai">Axios</a>, and <a href="https://www.interconnects.ai/p/anthropics-guardrails-against-open">Interconnects</a> noted, borrowing the whole public library and then bolting the door behind you is not cool.</p>' +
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
    '<h2>How to check an estimate</h2><p>Every interactive guide and calculator prints its assumptions inline. Follow the cited papers, try <a href="by-the-numbers/how-to-pretrain-your-dragon/">How to Pretrain Your Dragon</a> in 8 GB of VRAM, or inspect the <a href="' +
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
