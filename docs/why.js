const answers = [...document.querySelectorAll("details")];
const toggle = document.getElementById("toggle");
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

toggle.addEventListener("click", () => {
  const show = answers.every((a) => !a.open);
  clearAsked();
  for (const a of answers) a.open = show;
});

// Close every answer, then jump to one random question. Say your answer, then open it to check.
document.getElementById("random").addEventListener("click", () => {
  if (left.length === 0) left = [...answers];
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
