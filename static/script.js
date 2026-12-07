const $ = (id) => document.getElementById(id);

async function post(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong");
  return data;
}

// ---------- Tabs ----------
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => {
      t.classList.remove("active");
      t.setAttribute("aria-selected", "false");
    });
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    tab.classList.add("active");
    tab.setAttribute("aria-selected", "true");
    $(tab.dataset.tab).classList.add("active");
  });
});

// ---------- Scientific ----------
const KEYS = [
  ["sin(", "sin"], ["cos(", "cos"], ["tan(", "tan"], ["log(", "log"], ["ln(", "ln"],
  ["sqrt(", "√"], ["factorial(", "n!"], ["^", "xʸ"], ["pi", "π"], ["e", "e"],
  ["7"], ["8"], ["9"], ["÷", "÷", "op"], ["(", "("],
  ["4"], ["5"], ["6"], ["×", "×", "op"], [")", ")"],
  ["1"], ["2"], ["3"], ["-", "−", "op"], ["⌫", "⌫"],
  ["0"], ["."], ["%", "%"], ["+", "+", "op"], ["=", "=", "equals"],
];

KEYS.forEach(([value, label, cls]) => {
  const btn = document.createElement("button");
  btn.textContent = label || value;
  if (cls) btn.className = cls;
  btn.addEventListener("click", () => {
    if (value === "=") return calculate();
    if (value === "⌫") { $("expr").value = $("expr").value.slice(0, -1); return; }
    $("expr").value += value;
    $("expr").focus();
  });
  $("keys").appendChild(btn);
});

async function calculate() {
  $("sci-error").textContent = "";
  const expression = $("expr").value;
  try {
    const { result } = await post("/api/scientific", { expression, mode: $("mode").value });
    $("sci-result").textContent = result;
    addHistory(expression, result);
  } catch (err) {
    $("sci-error").textContent = err.message;
  }
}

function addHistory(expression, result) {
  const list = $("history");
  const empty = list.querySelector(".empty");
  if (empty) empty.remove();
  const li = document.createElement("li");
  li.innerHTML = "<span></span><strong></strong>";
  li.children[0].textContent = expression;
  li.children[1].textContent = "= " + result;
  li.addEventListener("click", () => { $("expr").value = expression; });
  list.prepend(li);
  while (list.children.length > 8) list.lastChild.remove();
}

$("expr").addEventListener("keydown", (e) => { if (e.key === "Enter") calculate(); });
$("clear").addEventListener("click", () => {
  $("expr").value = "";
  $("sci-result").textContent = "0";
  $("sci-error").textContent = "";
});

// ---------- Area ----------
let shapes = {};

async function loadShapes() {
  shapes = await (await fetch("/api/shapes")).json();
  Object.entries(shapes).forEach(([key, s]) => {
    $("shape").add(new Option(s.label, key));
  });
  renderFields();
}

function renderFields() {
  const shape = shapes[$("shape").value];
  $("shape-fields").innerHTML = "";
  shape.fields.forEach((f) => {
    const label = document.createElement("label");
    label.textContent = f.charAt(0).toUpperCase() + f.slice(1);
    const input = document.createElement("input");
    input.type = "number"; input.min = "0"; input.step = "any"; input.dataset.field = f;
    label.appendChild(input);
    $("shape-fields").appendChild(label);
  });
  $("area-result").textContent = "";
  $("area-error").textContent = "";
}

$("shape").addEventListener("change", renderFields);

$("area-go").addEventListener("click", async () => {
  $("area-error").textContent = "";
  const values = {};
  document.querySelectorAll("#shape-fields input").forEach((i) => { values[i.dataset.field] = i.value; });
  try {
    const { area, formula } = await post("/api/area", { shape: $("shape").value, values });
    $("area-result").textContent = `${area}  (${formula})`;
  } catch (err) {
    $("area-result").textContent = "";
    $("area-error").textContent = err.message;
  }
});

// ---------- Scale ----------
Object.keys({ mm: 1, cm: 1, m: 1, km: 1, inch: 1, ft: 1 }).forEach((u) => {
  $("from_unit").add(new Option(u, u));
  $("to_unit").add(new Option(u, u));
});
$("from_unit").value = "cm";
$("to_unit").value = "m";

$("scale-go").addEventListener("click", async () => {
  $("scale-error").textContent = "";
  try {
    const { result, area_factor } = await post("/api/scale", {
      ratio: $("ratio").value,
      value: $("value").value,
      from_unit: $("from_unit").value,
      to_unit: $("to_unit").value,
      direction: $("direction").value,
    });
    $("scale-result").textContent = `${result} ${$("to_unit").value}`;
    $("scale-note").textContent = `Area scale: 1 : ${area_factor.toLocaleString()}`;
  } catch (err) {
    $("scale-result").textContent = "";
    $("scale-note").textContent = "";
    $("scale-error").textContent = err.message;
  }
});

loadShapes();
