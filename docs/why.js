const answers = [...document.querySelectorAll("details")];
const toggle = document.getElementById("toggle");
const topic = document.getElementById("topic");
const count = document.getElementById("count");
let left = []; // questions not asked yet, so none repeats until all are done

function update() {
  const open = answers.filter((a) => a.open).length;
  toggle.textContent = open > 0 ? "Hide the answers" : "Show the answers";
  count.textContent = `${open} of ${answers.length} answers showing`;
}

function clearAsked() {
  for (const a of answers) a.classList.remove("asked");
}

function chosen() {
  if (topic.value === "all") return [...answers];
  if (topic.value === "asked") return answers.filter((a) => "asked" in a.dataset);
  return answers.filter((a) => a.closest("section").id === topic.value);
}

// One choice for each section that has questions.
for (const section of document.querySelectorAll("section.topic")) {
  if (section.querySelector("details")) {
    topic.add(new Option(section.querySelector("h2").textContent, section.id));
  }
}
topic.addEventListener("change", () => { left = []; });

toggle.addEventListener("click", () => {
  const show = answers.every((a) => !a.open);
  clearAsked();
  for (const a of answers) a.open = show;
});

// Close every answer, then jump to one random question. Say your answer, then open it to check.
document.getElementById("random").addEventListener("click", () => {
  if (left.length === 0) left = chosen();
  const [pick] = left.splice(Math.floor(Math.random() * left.length), 1);
  clearAsked();
  for (const a of answers) a.open = false;
  pick.classList.add("asked");
  pick.scrollIntoView({ block: "center" });
  pick.querySelector("summary").focus({ preventScroll: true });
});

for (const a of answers) a.addEventListener("toggle", update);
document.getElementById("bar").hidden = false;
update();
