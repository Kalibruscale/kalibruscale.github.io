// The same inputs drive each figure, numerical readout, and interpretation.
const fmt = (n, digits = 2) => n.toLocaleString("en-US", { maximumFractionDigits: digits });
function bars(rows, unit, ceiling = Math.max(...rows.map((row) => row[1]))) {
  return rows
    .map(
      ([label, value], i) =>
        `<div class="measure"><span>${label}</span><b>${fmt(value)} ${unit}</b><div class="track"><i class="fill c${i}" style="width:${(100 * value) / ceiling}%"></i></div></div>`,
    )
    .join("");
}
const examples = {
  budget(n) {
    const data = 20 / n;
    return [
      fmt(data) + "B tokens",
      bars(
        [
          ["1B model", 20],
          ["Your model", data],
        ],
        "B tokens",
      ),
      `Your model sees ${fmt(data / n)} tokens per parameter. Doubling its size halves its reading list at fixed compute. Whether the larger model learns more is still an empirical question.`,
      data,
    ];
  },
  deadline(n, e) {
    const base = 120e18 / 400e12 / 3600,
      hours = base / ((n * e) / 100);
    return [
      fmt(hours) + " hours",
      bars(
        [
          ["One GPU", base],
          ["This run", hours],
          ["Deadline", 10],
        ],
        "h",
      ),
      `You ${hours <= 10 ? "finish with" : "miss the deadline by"} ${fmt(Math.abs(hours - 10))} hours${hours <= 10 ? " to spare" : ""}. The invoice is $${fmt(hours * n * 2.5)} for ${fmt(hours * n)} GPU-hours. At 100% efficiency the total bill stays constant.`,
      hours,
    ];
  },
  repeat(unique) {
    return [
      fmt(20 / unique) + " passes",
      bars(
        [
          ["First exposure", unique],
          ["Repeated tokens", 20 - unique],
        ],
        "B tokens",
        20,
      ),
      `${fmt(100 * (1 - unique / 20))}% of token positions come from a repeat pass. You still pay for 20 billion positions, even if only ${fmt(unique)} billion are distinct corpus positions.`,
      20 / unique,
    ];
  },
  buffers(percent) {
    const state = 16 - (4 * percent) / 100;
    return [
      fmt(state) + " GB",
      bars(
        [
          ["Weights", 4],
          ["Gradients", 4],
          ["First moment", 4],
          ["Second moment", state - 12],
        ],
        "GB",
        4,
      ),
      `You save ${fmt(16 - state)} GB. ${state > 12 ? "The buffers alone exceed 12 GB." : "You have filled the entire 12 GB."} Even at the smallest footprint there is no room left here for activations.`,
      state,
    ];
  },
  batch(b) {
    const steps = 2 ** (24 - b),
      seconds = steps * 0.02;
    return [
      fmt(steps) + " updates",
      bars(
        [
          ["Batch of 16,384", 20.48],
          ["Selected batch", seconds],
        ],
        "s updating",
      ),
      `With ${fmt(2 ** b)} tokens per batch you spend ${fmt(seconds)} seconds on updates. The rest of the work takes ${fmt(2 ** 24 / 1e5)} seconds either way.`,
      steps,
    ];
  },
  race(steps, ms) {
    const t = (steps * ms) / 1000;
    return [
      fmt(t) + " seconds",
      bars(
        [
          ["Baseline", 100],
          ["Candidate", t],
        ],
        "s",
      ),
      `${t === 100 ? "They tie." : "The candidate finishes " + fmt(Math.abs(100 - t)) + " seconds " + (t < 100 ? "earlier." : "later.")} At ${ms} ms per step it can take at most ${fmt(Math.ceil(100000 / ms) - 1)} steps and still win.`,
      t,
    ];
  },
  pieces(stage) {
    const parts = [
      Array.from("retraining"),
      ["re", "t", "r", "a", "i", "n", "ing"],
      ["re", "train", "ing"],
      ["retraining"],
    ][stage];
    return [
      parts.length + " pieces",
      '<div class="pieces">' +
        parts.map((v, i) => '<span class="c' + (i % 3) + '">' + v + "</span>").join("") +
        "</div>",
      `The text still has ten letters. These ${parts.length} IDs use ${2 * parts.length} bytes in a 16-bit shard. Our chosen merges illustrate the principle. A real tokenizer may split the same word differently in context.`,
      parts.length,
    ];
  },
  width(v) {
    const bytes = v > 65536 ? 4 : 2;
    return [
      bytes + " GB",
      bars(
        [
          ["65,536 entries", 2],
          ["Your vocabulary", bytes],
        ],
        "GB",
        4,
      ),
      `The largest ID is ${fmt(v - 1)}. ${bytes === 2 ? "Every ID fits in 16 bits." : "At least one ID needs more than 16 bits, so the loader uses 32 bits for every position."}`,
      bytes,
    ];
  },
  table(v, d) {
    const n = (v * d) / 1000;
    return [
      fmt(n) + "M weights",
      bars(
        [
          ["Shared table", n],
          ["Separate tables", 2 * n],
        ],
        "M",
      ),
      `Sharing the two tables saves ${fmt(n)} million weights. At two bytes each, that frees ${fmt(2 * n)} MB. Doubling vocabulary and width together quadruples the table.`,
      n,
    ];
  },
  pairs(s) {
    const pairs = (s * (s + 1)) / 2;
    const rows = Array.from(
      { length: s },
      (_, i) => `<rect x="0" y="${i * 10}" width="${(i + 1) * 10 - 1}" height="9" fill="url(#fade)"/>`,
    ).join("");
    const grid = Array.from(
      { length: s },
      (_, i) => `<path d="M${i * 10} 0v${s * 10}" stroke="#0c1420" stroke-width="1"/>`,
    ).join("");
    return [
      fmt(pairs) + " pairs",
      `<svg class="pairs" viewBox="0 0 ${s * 10} ${s * 10}" role="img" aria-label="${s} rows of a triangular attention map. Row one has one visible key, the last has ${s}."><defs><linearGradient id="fade" gradientUnits="userSpaceOnUse" x2="${s * 10}" y2="${s * 10}"><stop stop-color="#38bdf8"/><stop offset="1" stop-color="#42dfa9"/></linearGradient></defs>${rows}${grid}</svg>`,
      `Each row is one query. Each lit square is a key it can see. Going from ${s} to ${2 * s} tokens grows the triangle by a factor of ${fmt(((2 * s + 1) * 2) / (s + 1))}.`,
      pairs,
    ];
  },
  cache(exponent, k) {
    const heads = 2 ** exponent,
      gib = (2 * 32 * heads * 128 * k * 1024 * 2) / 2 ** 30;
    return [
      fmt(gib) + " GiB",
      bars(
        [
          ["32 KV heads", (gib * 32) / heads],
          [heads + " KV heads", gib],
        ],
        "GiB",
      ),
      `At ${fmt(k * 1024)} positions, each KV head serves ${32 / heads} query ${heads === 32 ? "head" : "heads"}. You keep ${fmt((heads / 32) * 100)}% of the original cached values.`,
      gib,
    ];
  },
  window(k) {
    const full = 30 * k * 1024,
      kept = (25 + 5 * k) * 1024;
    return [
      fmt((100 * kept) / full) + "% retained",
      bars(
        [
          ["All global", full],
          ["Local + global", kept],
        ],
        "positions",
      ),
      `The five global layers keep ${fmt(5 * k * 1024)} positions in total. The other 25 keep ${fmt(25 * 1024)} between them. At longer contexts the retained share approaches one sixth.`,
      kept,
    ];
  },
  rollouts(n, l) {
    const tokens = 128 * n * l;
    return [
      fmt(tokens) + " tokens",
      bars(
        [
          ["Budget", 500000],
          ["Generated", tokens],
        ],
        "tokens",
      ),
      `${fmt(128 * n)} answers take you ${fmt(Math.abs(tokens - 500000))} tokens ${tokens > 500000 ? "over" : "under"} budget. At this length you can afford ${Math.floor(500000 / (128 * l))} complete attempts per problem.`,
      tokens,
    ];
  },
  odds(n, p) {
    const chance = (1 - (1 - p / 100) ** n) * 100;
    return [
      fmt(chance, 3) + "% success",
      bars(
        [
          ["One attempt", p],
          ["At least one success", chance],
          ["All attempts miss", 100 - chance],
        ],
        "%",
        100,
      ),
      `One more attempt adds ${fmt(((100 - chance) * p) / 100, 3)} percentage points, rounded to three decimals. If every answer repeats the first one exactly, the chance stays at ${p}%.`,
      chance,
    ];
  },
  adapter(r) {
    const train = 2 * 4096 * r;
    return [
      fmt(train) + " weights",
      bars(
        [
          ["Full projection", 4096 ** 2],
          ["Adapter only", train],
        ],
        "weights",
      ),
      `The adapter has ${fmt((100 * train) / 4096 ** 2, 3)}% as many weights as the full projection. In 16-bit storage the adapter alone occupies ${fmt((2 * train) / 1024)} KiB.`,
      train,
    ];
  },
};
for (const lab of document.querySelectorAll(".lab")) {
  const fields = [...lab.querySelectorAll("input")];
  function update() {
    fields.forEach((field) => {
      field.parentElement.querySelector("output").textContent = fmt(field.valueAsNumber) + field.dataset.unit;
    });
    const [n, graphic, text, value] = examples[lab.id](...fields.map((field) => field.valueAsNumber));
    lab.querySelector(".readout").textContent = n;
    lab.querySelector(".readout").dataset.value = value;
    lab.querySelector(".figure").innerHTML = graphic;
    lab.querySelector(".insight").textContent = text;
  }
  lab.addEventListener("input", update);
  lab.querySelector(".try").onclick = () => {
    fields.forEach((f) => {
      f.value = f.dataset.try;
    });
    update();
  };
  lab.querySelector(".reset").onclick = () => {
    fields.forEach((f) => {
      f.value = f.defaultValue;
    });
    update();
  };
  update();
}
for (const quiz of document.querySelectorAll(".question")) {
  const choices = [...quiz.querySelectorAll("button")];
  choices.forEach(
    (choice, i) =>
      (choice.onclick = () => {
        const correct = Number(quiz.dataset.answer);
        choices.forEach((c, k) => {
          c.setAttribute("aria-pressed", i === k);
          c.classList.toggle("correct", k === correct);
        });
        quiz.querySelector(".answer").textContent =
          (correct === i ? "Correct. " : "The answer is " + choices[correct].textContent + ". ") +
          quiz.dataset.why;
      }),
  );
}
