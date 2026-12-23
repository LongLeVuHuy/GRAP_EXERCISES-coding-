import React from "react";
export async function api(path: string, data?: any, method = "POST") {
  const r = await fetch(
    "/api/" + path,
    data === undefined
      ? {}
      : {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        },
  );
  const json = await r.json();
  if (!r.ok)
    throw Error(
      typeof json.detail === "string"
        ? json.detail
        : JSON.stringify(json.detail),
    );
  return json;
}
export function Select({ value, set, list, label = "" }: any) {
  return (
    <select
      aria-label={label}
      value={value}
      onChange={(e) => set(e.target.value)}
    >
      {label && <option value="">{label}</option>}
      {list.map((x) => (
        <option key={x}>{x}</option>
      ))}
    </select>
  );
}
export const date = (t) =>
  new Date(t * 1000).toLocaleString("vi-VN", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
export const groups = [
  "Dijkstra",
  "Prim",
  "Kruskal",
  "Maximum Flow",
  "Euler & Hamilton",
  "Minimum Spanning Tree",
  "Maximum Flow & Minimum Cut",
  "Duyệt đồ thị & Euler",
  "Lý thuyết đồ thị",
];
export const duration = (s: number) =>
  [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60]
    .map((n) => ("0" + n).slice(-2))
    .join(":");
export const percent = (a, b) => Math.round((100 * a) / (b || 1)) + "%";
export function download(obj, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(obj)], { type: "application/json" }),
  );
  a.download = name + ".json";
  a.click();
  URL.revokeObjectURL(a.href);
}
export function Bar({ a, b }: any) {
  return (
    <div className="bar">
      <div style={{ width: percent(a, b) }} />
    </div>
  );
}
