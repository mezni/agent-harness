const $ = (id) => document.getElementById(id);
let current = null;

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`Erreur ${response.status}`);
  return response.json();
}

async function act(action) {
  $("error").textContent = "";
  try { await action(); await refresh(); }
  catch (error) { $("error").textContent = error.message; }
}

function show(task) {
  $("detail").hidden = false;
  $("status").textContent = task.status;
  $("meta").textContent = `${task.agent} v${task.agent_version}, via ${task.source}, ${task.tokens} jetons`;
  for (const key of ["plan", "diff", "result"]) $(key).textContent = task[key] || "";
  $("actions").hidden = task.status !== "attente_validation";
}

async function refresh() {
  const list = await api("/api/tasks");
  $("history").replaceChildren(...list.map((task) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.textContent = `[${task.source}] ${task.status} : ${task.request}`;
    button.onclick = () => { current = task.id; show(task); };
    item.append(button);
    return item;
  }));
  if (current) show(await api(`/api/tasks/${current}`));
}

$("send").onclick = () => act(async () => {
  const body = JSON.stringify({ agent: $("agent").value, request: $("request").value });
  const data = await api("/api/tasks", { method: "POST", headers: { "Content-Type": "application/json" }, body });
  current = data.task_id;
});
$("approve").onclick = () => act(() => api(`/api/tasks/${current}/approve`, { method: "POST" }));
$("reject").onclick = () => act(() => api(`/api/tasks/${current}/reject`, { method: "POST" }));

act(async () => {
  const agents = await api("/api/agents");
  $("agent").replaceChildren(...agents.map((a) => new Option(`${a.name} v${a.version}`, a.name)));
});
setInterval(() => refresh().catch(() => {}), 2000);
