"use strict";
const paths = {
  book: "M12 6C9 3 5 3 2 4v15c4-1 7-1 10 1 3-2 6-2 10-1V4c-3-1-7-1-10 2v14",
  down: "M12 4v16m-7-7 7 7 7-7",
  out: "M5 19 19 5M6 5h13v13",
  search: "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16 16l5 5",
  sort: "M3 6h12M3 11h9M3 16h6M18 5v15m-4-4 4 4 4-4",
  filter: "M3 7h4m4 0h10M3 17h10m4 0h4M7 4v6h4V4zM13 14v6h4v-6z",
  chevron: "m6 9 6 6 6-6",
  right: "m9 6 6 6-6 6",
  left: "m15 6-6 6 6 6",
  menu: "M3 6h18M3 12h18M3 18h18",
  close: "M5 5l14 14M5 19 19 5",
  download: "M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5",
  graph: "M3 3v18h18M6 15l5-6 4 3 6-8",
  stack: "m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5",
  data: "M4 6c0-5 16-5 16 0S4 11 4 6v12c0 5 16 5 16 0V6M4 12c0 5 16 5 16 0",
  token: "M9 4H4v16h5M15 4h5v16h-5M8 9h8M12 9v7",
  cpu: "M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3",
  model: "m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10",
  rl: "M18 5a8 8 0 0 0-14 6M2 5l2 6 6-2M6 19a8 8 0 0 0 14-6m2 6-2-6-6 2",
  user: "M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21a8 7 0 0 1 16 0",
};
const topics = [
  "Data",
  "Tokenization",
  "Architecture",
  "Optimizers",
  "Scaling laws",
  "Systems",
  "Post-training",
  "Model reports",
  "Personalization",
];
const symbols = ["data", "token", "stack", "filter", "graph", "cpu", "rl", "model", "user"];
const colors = [
  "#45dfac",
  "#f5c173",
  "#ac99ff",
  "#ff9f83",
  "#52c4ff",
  "#63dcdf",
  "#ef94c7",
  "#82acff",
  "#ce9dea",
];
const starters = [
  "2001.08361",
  "1706.03762",
  "2203.15556",
  "2406.17557",
  "2205.14135",
  "2502.16982",
  "2407.21783",
  "2412.19437",
  "2305.13245",
  "1508.07909",
  "2305.18290",
  "2106.09685",
];
const $ = (id) => document.getElementById(id);
const icon = (name) =>
  '<svg width="18" height="18" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="' +
  paths[name] +
  '"/></svg>';
const badge = (i) => '<span class="icon" style="--c:' + colors[i] + '">' + icon(symbols[i]) + "</span>";
const chip = (i) => '<span class="chip" style="--c:' + colors[i] + '">' + topics[i] + "</span>";
const esc = (value) =>
  String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const arxiv = (id) => "https://arxiv.org/abs/" + encodeURIComponent(id);
document
  .querySelectorAll("[data-icon]")
  .forEach((el) => el.insertAdjacentHTML("beforeend", icon(el.dataset.icon)));
const menu = document.querySelector(".hamburger");
function mobile(open) {
  $("nav").classList.toggle("open", open);
  menu.setAttribute("aria-expanded", open);
}
menu.onclick = () => mobile(!$("nav").classList.contains("open"));
$("nav").onclick = () => mobile(false);
topics.forEach((name, i) => $("topic").add(new Option(name, i)));
let papers = [],
  loading = true,
  page = 1;
const perPage = 10;
function authors(p) {
  return p.authors.length > 2 ? p.authors[0] + " et al." : p.authors.join(" & ");
}
function render() {
  if (loading) return;
  const query = $("query").value.trim().toLowerCase().split(/\s+/),
    topic = $("topic").value;
  $("topic").classList.toggle("wide", topic !== "" && topics[topic].length > 9);
  const filtered = papers.filter(
    (p) => (topic === "" || p.topic === Number(topic)) && query.every((q) => p.index.includes(q)),
  );
  const sort = $("sort").value;
  if (sort === "az") filtered.sort((a, b) => a.title.localeCompare(b.title));
  else if (sort) filtered.sort((a, b) => (sort === "old" ? 1 : -1) * a.published.localeCompare(b.published));
  const n = filtered.length;
  const start = (page - 1) * perPage,
    end = Math.min(start + perPage, n);
  $("count").textContent = n;
  $("summary").textContent = n + " papers found";
  $("results").innerHTML =
    filtered
      .slice(start, end)
      .map(
        (p) =>
          '<button class="paper-row" data-id="' +
          esc(p.arxiv_id) +
          '">' +
          badge(p.topic) +
          '<span class="info"><strong>' +
          esc(p.title) +
          '</strong><span class="meta">' +
          esc(authors(p)) +
          "<b>·</b>" +
          esc(p.published.slice(0, 4)) +
          "<b>·</b>arXiv " +
          esc(p.arxiv_id) +
          "</span></span>" +
          chip(p.topic) +
          icon("right") +
          "</button>",
      )
      .join("") ||
    '<div class="empty">No papers match these filters. <button class="textlink" id="reset">Clear filters</button></div>';
  $("pages").innerHTML = n
    ? "<span>Showing " +
      (start + 1) +
      "–" +
      end +
      " of " +
      n +
      '</span><div class="pager"><button aria-label="Previous page" ' +
      (page === 1 ? "disabled" : "") +
      ' data-step="-1">' +
      icon("left") +
      "</button>" +
      page +
      " / " +
      Math.ceil(n / perPage) +
      '<button aria-label="Next page" ' +
      (end >= n ? "disabled" : "") +
      ' data-step="1">' +
      icon("right") +
      "</button></div>"
    : "";
}
function paperInfo(p) {
  const dialog = $("paper");
  dialog.innerHTML =
    '<button class="close" aria-label="Close">' +
    icon("close") +
    "</button>" +
    chip(p.topic) +
    '<h2 id="paperTitle">' +
    esc(p.title) +
    '</h2><div class="authors">' +
    esc(p.authors.join(", ")) +
    "</div>" +
    "<small>" +
    esc(p.published) +
    " · arXiv " +
    esc(p.arxiv_id) +
    "</small><p>" +
    esc(p.abstract) +
    "</p>" +
    "<small>Abstract from arXiv · CC0. See the original record for the paper license.</small>" +
    '<div class="actions"><a class="btn primary" href="' +
    arxiv(p.arxiv_id) +
    '" target="_blank" rel="noopener">Read on arXiv ' +
    icon("out") +
    "</a>" +
    '<button class="btn" id="cite">Copy BibTeX</button></div>';
  dialog.querySelector(".close").onclick = () => dialog.close();
  dialog.showModal();
  dialog.scrollTop = 0;
  $("cite").onclick = async () => {
    const bib =
      "@misc{arxiv" +
      p.arxiv_id.replace(".", "") +
      ",\n  title = {{" +
      p.title +
      "}},\n  author = {" +
      p.authors.join(" and ") +
      "},\n  year = {" +
      p.published.slice(0, 4) +
      "},\n  archivePrefix = {arXiv},\n  eprint = {" +
      p.arxiv_id +
      "},\n  url = {" +
      arxiv(p.arxiv_id) +
      "}\n}";
    try {
      await navigator.clipboard.writeText(bib);
      $("cite").textContent = "Copied";
    } catch {
      window.prompt("Copy this BibTeX citation", bib);
    }
  };
}
$("paper").onclick = (e) => {
  if (e.target !== $("paper")) return;
  const box = e.target.getBoundingClientRect();
  if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom)
    e.target.close();
};
function filter() {
  page = 1;
  render();
}
$("query").oninput = filter;
$("sort").onchange = $("topic").onchange = filter;
$("results").onclick = (e) => {
  const row = e.target.closest("[data-id]");
  if (row) paperInfo(papers.find((p) => p.arxiv_id === row.dataset.id));
  if (e.target.id === "reset") {
    $("query").value = $("topic").value = "";
    filter();
    $("query").focus();
  }
};
$("pages").onclick = (e) => {
  const btn = e.target.closest("[data-step]");
  if (btn && !btn.disabled) {
    page += Number(btn.dataset.step);
    render();
    $("papers").scrollIntoView();
    $("results").querySelector("button").focus({ preventScroll: true });
  }
};
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") mobile(false);
  if (
    e.key === "/" &&
    !e.metaKey &&
    !e.ctrlKey &&
    !$("paper").open &&
    !$("papers").hidden &&
    !e.target.matches("input,select")
  ) {
    e.preventDefault();
    $("query").focus();
    $("papers").scrollIntoView();
  }
});
const guideSlugs = {
  compute: "pretraining",
  optimizer: "optimizers",
  tokenizer: "tokenizers",
  attention: "attention-and-kernels",
  rollouts: "post-training-and-personal-llms",
  personal: "post-training-and-personal-llms",
  dragon: "how-to-pretrain-your-dragon",
};
function route() {
  const [view, sub] = location.hash.slice(1).split("/");
  if (view === "guides") {
    const slug = sub && guideSlugs[sub] ? guideSlugs[sub] + "/" : "";
    location.replace("guides/" + slug);
    return;
  }
  const library = !["calculators", "about", "contribute"].includes(view);
  $("paper").close();
  $("hero").hidden = $("papers").hidden = !library;
  $("page").hidden = library;
  document.querySelectorAll("nav a").forEach((link) => {
    if (link.hash === "#" + view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  document.title =
    "Open Pretraining — " +
    (library ? "Language model research and tools" : view[0].toUpperCase() + view.slice(1));
  if (library) {
    if (view === "papers") $("papers").scrollIntoView();
    else window.scrollTo(0, 0);
    return;
  }
  if (view === "calculators") showTool(sub);
  if (view === "about") about();
  if (view === "contribute") contribute();
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
route();
fetch("papers.json")
  .then((res) => res.json())
  .then((data) => {
    papers = data;
    for (const p of papers) {
      p.index = [
        p.title,
        p.short_label,
        p.arxiv_id,
        p.authors.join(" "),
        topics[p.topic],
        p.abstract,
        p.published,
      ]
        .join(" ")
        .toLowerCase();
      const rank = starters.indexOf(p.arxiv_id);
      p.rank = rank < 0 ? Infinity : rank;
    }
    papers.sort((a, b) => a.rank - b.rank || b.published.localeCompare(a.published));
    loading = false;
    render();
  })
  .catch(() => {
    $("results").innerHTML =
      '<p class="empty">Could not load the library. <a href="https://github.com/open-pretraining/open-pretrain/blob/main/CATALOG.md">Browse the catalog on GitHub</a>.</p>';
  });
