// When the code is public, put its address here, e.g. "https://github.com/you/research_assistant"
const REPO = "";

// The 5 test questions that need several papers.
// "needs" lists the right papers. The other two lists say which of them each version missed.
const QUESTIONS = [
  {
    text: "InstInfer was later published as InstAttention. Which of my other papers cite it?",
    needs: ["Tutti", "Exploring HBF", "HBF endurance"],
    missed: { search: ["Exploring HBF", "HBF endurance"], graph: [] },
  },
  {
    text: "Which of my papers cite or use Splitwise?",
    needs: ["Mooncake", "InstInfer", "Managed-Retention", "RIHA", "HBF endurance"],
    missed: { search: ["Managed-Retention", "HBF endurance"], graph: ["RIHA"] },
  },
  {
    text: "Which of my papers report that HBF improves LLM serving, and which report that it makes serving slower?",
    needs: ["Exploring HBF", "Characterizing HBF", "H3", "HBF Sucks?", "HBF endurance"],
    missed: {
      search: ["Exploring HBF", "Characterizing HBF", "H3", "HBF Sucks?", "HBF endurance"],
      graph: ["Characterizing HBF", "H3"],
    },
  },
  {
    text: "Which of my papers give a write endurance of 100,000 program/erase cycles for SLC-type flash?",
    needs: ["Exploring HBF", "Characterizing HBF", "HBF endurance"],
    missed: { search: ["Characterizing HBF"], graph: ["Characterizing HBF"] },
  },
  {
    text: "Which of my papers consider RRAM as a memory technology for LLM inference?",
    needs: ["RIHA", "Managed-Retention"],
    missed: { search: [], graph: [] },
  },
];

// A simplified example, not a recording of a real run.
const WALK = [
  { part: "question", text: "You ask: “Which of my papers cite InstInfer?”" },
  { part: "loop", text: "The Python code sends the question to Claude. Claude doesn't answer yet. It replies with the name of the tool it wants." },
  { part: "graph", text: "The question asks “which papers”, so Claude picks the graph first. Python looks up “InstInfer” and gets facts from several papers, each with a page." },
  { part: "loop", text: "Python sends those facts back to Claude, along with everything so far. Claude asks for a search to check them." },
  { part: "search", text: "Python searches all the passages by keyword and by meaning, and returns the best five with their pages." },
  { part: "answer", text: "Claude now has enough, so it answers and names each paper and page. If it had found nothing, it would say the papers don't contain the answer." },
];

const $ = (id) => document.getElementById(id);

// ---------- 1. The paper stack ----------

function showQuestion() {
  const question = QUESTIONS[$("question").value];
  const mode = $("mode-graph").checked ? "graph" : "search";
  const missed = question.missed[mode];

  for (const part of document.querySelectorAll("#stack [data-paper]")) {
    const name = part.dataset.paper;
    const needed = question.needs.includes(name);
    const wasMissed = missed.includes(name);
    part.classList.toggle("cited", needed && !wasMissed);
    part.classList.toggle("missed", wasMissed);

    if (part.classList.contains("label")) {
      part.querySelector(".mark").textContent = !needed ? "" : wasMissed ? "✗" : "✓";
      part.setAttribute("aria-label", name + (!needed ? "" : wasMissed ? ", missed" : ", cited"));
    }
  }

  const total = question.needs.length;
  const score = document.createElement("strong");
  score.textContent = `${mode === "graph" ? "With the graph" : "With search only"}, it cited ${total - missed.length} of the ${total} right papers.`;
  $("result").replaceChildren(`“${question.text}” `, score);
}

function showPaper(name) {
  for (const label of document.querySelectorAll("#stack .label")) {
    label.classList.toggle("picked", label.dataset.paper === name);
  }
  // Reuse the title, link and description from the paper list further down the page.
  const item = [...document.querySelectorAll(".papers li")].find((li) => li.dataset.paper === name);
  const title = item.firstElementChild.cloneNode(true);
  $("paper").replaceChildren(title, ": " + item.querySelector("span").textContent + ".");
}

function setUpStack() {
  QUESTIONS.forEach((question, i) => $("question").add(new Option(question.text, i)));
  $("question").addEventListener("change", showQuestion);
  $("mode-search").addEventListener("change", showQuestion);
  $("mode-graph").addEventListener("change", showQuestion);

  for (const part of document.querySelectorAll("#stack [data-paper]")) {
    part.addEventListener("click", () => showPaper(part.dataset.paper));
    if (part.classList.contains("label")) {
      part.setAttribute("role", "button");
      part.setAttribute("tabindex", "0");
      part.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault(); // stops the space bar from scrolling the page
          showPaper(part.dataset.paper);
        }
      });
    }
  }

  $("stack").classList.add("live");
  $("controls").hidden = false;
  $("paper").textContent = "Click any layer to see what that paper is about.";
  showQuestion();
}

// ---------- 2. The walk through the agent loop ----------

let step = -1; // -1 means not started

function showStep() {
  for (const part of document.querySelectorAll("#flow [data-part]")) {
    part.classList.toggle("now", step >= 0 && part.dataset.part === WALK[step].part);
  }
  $("walk-text").textContent = step < 0
    ? "Walk through a simplified example, one step at a time."
    : `Step ${step + 1} of ${WALK.length}. ${WALK[step].text}`;
  $("walk-next").textContent = step < 0 ? "Start" : step === WALK.length - 1 ? "Start again" : "Next step";
  $("walk-back").disabled = step < 0;
}

function setUpWalk() {
  $("walk-next").addEventListener("click", () => {
    step = step === WALK.length - 1 ? 0 : step + 1;
    showStep();
  });
  $("walk-back").addEventListener("click", () => {
    step -= 1;
    showStep();
  });
  $("walk").hidden = false;
}

// ---------- 3. The link to the code ----------

function setUpCodeLink() {
  if (!REPO) return;
  const link = document.createElement("a");
  link.href = REPO;
  link.textContent = "View the code on GitHub";
  $("code-link").replaceChildren(link);
}

setUpStack();
setUpWalk();
setUpCodeLink();
