export function getHistory(username) {
  const real = JSON.parse(localStorage.getItem("history_" + username) || "[]");
  const mock = JSON.parse(localStorage.getItem("history_mock") || "[]");
  return [...real, ...mock];
}

export function saveHistory(username, item) {
  const hist = JSON.parse(localStorage.getItem("history_" + username) || "[]");
  hist.unshift(item);
  localStorage.setItem("history_" + username, JSON.stringify(hist));
}