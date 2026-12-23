import React, { useEffect, useRef, useState as use } from "react";
import cytoscape from "cytoscape";
import { api, percent, Bar, Select } from "./ui";
const plain = (p) => /^(T|EH|X3|XP)/.test(p.id);
const mst = (p) =>
  ["B06", "B07"].includes(p.id) ||
  plain(p) ||
  p.id.startsWith("X4") ||
  p.id.startsWith("XM") ||
  ["Prim", "Kruskal", "Minimum Spanning Tree", "Euler & Hamilton"].includes(
    p.group,
  );
function Canvas({ view, base, undirected, wrong, edit }: any) {
  const el = useRef<HTMLDivElement>(null),
    cy = useRef<any>(null);
  useEffect(() => {
    const g = view.graph,
      names = Object.keys(g);
    const elements: any[] = names.map((x, i) => ({
      data: {
        id: "n" + i,
        label: x,
        color: view.left?.includes(x)
          ? "#0d9488"
          : view.right?.includes(x)
            ? "#9333ea"
            : x === view.start
              ? "#2563eb"
              : x === view.end
                ? "#9333ea"
                : "#475569",
      },
    }));
    const pair = (a, b) => JSON.stringify([a, b]);
    const high = new Set(view.edges.map(([u, v]) => pair(u, v)));
    for (const u of names)
      for (const v of Object.keys(g[u])) {
        if (!names.includes(v) || (undirected && u > v)) continue;
        const hit =
          high.has(pair(u, v)) || (undirected && high.has(pair(v, u)));
        const back = base?.graph?.[u]?.[v] === undefined;
        const different = wrong && wrong.graph?.[u]?.[v] !== g[u][v];
        const error =
          wrong &&
          hit &&
          !wrong.edges.some(
            ([a, b]) =>
              (a === u && b === v) || (undirected && a === v && b === u),
          );
        elements.push({
          data: {
            source: "n" + names.indexOf(u),
            target: "n" + names.indexOf(v),
            label: g[u][v],
            color:
              error || different || (hit && view.removed)
                ? "#ef4444"
                : hit
                  ? "#22c55e"
                  : g[u][v] === "0"
                    ? "#d97706"
                    : "#8495ac",
            style: back || (hit && view.removed) ? "dashed" : "solid",
          },
        });
      }
    const a = (cy.current = cytoscape({
      container: el.current,
      elements,
      layout: { name: "circle", padding: 35 },
      wheelSensitivity: 0.3,
      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            "background-color": "data(color)",
            color: "white",
            "text-valign": "center",
            "font-size": 12,
            width: 34,
            height: 34,
          },
        },
        {
          selector: "edge",
          style: {
            "curve-style": "bezier",
            width: 2,
            "line-color": "data(color)",
            "line-style": "data(style)" as any,
            "target-arrow-shape": undirected ? "none" : "triangle",
            "target-arrow-color": "data(color)",
            label: "data(label)",
            color: "data(color)",
            "text-background-color": "#111827",
            "text-background-opacity": 1,
            "font-size": 13,
            "text-background-padding": "3px",
          },
        },
        {
          selector: ":selected",
          style: { "line-color": "#f59e0b", "background-color": "#f59e0b" },
        },
      ],
    }));
    if (edit) {
      a.autoungrabify(true);
      let from: any;
      a.on("tap", (e) => {
        if (e.target === a) edit();
      });
      a.on("tapstart", "node", (e) => (from = e.target.data("label")));
      a.on("tapend", (e) => {
        if (from !== undefined) {
          let t = a
            .nodes()
            .filter(
              (n) =>
                Math.hypot(
                  n.position().x - e.position.x,
                  n.position().y - e.position.y,
                ) < 25,
            )[0];
          if (t && t.data("label") !== from) edit(from, t.data("label"));
          from = undefined;
        }
      });
    }
    const resize = new ResizeObserver(() => a.resize());
    resize.observe(el.current!);
    return () => {
      resize.disconnect();
      a.destroy();
    };
  }, [view]);
  return (
    <>
      <div className="canvas" ref={el} />
      <button
        onClick={() => cy.current.layout({ name: "circle", padding: 35 }).run()}
      >
        Đặt lại bố cục
      </button>{" "}
      {view.cost !== "" && view.cost != null && "Tổng · " + view.cost}
    </>
  );
}
function components(v) {
  const sets = Object.keys(v.graph).map((n) => [n]);
  let cycle = false;
  for (const [a, b] of v.edges) {
    const x = sets.find((s) => s.includes(a)),
      y = sets.find((s) => s.includes(b));
    if (!x || !y) continue;
    if (x === y) cycle = true;
    else {
      x.push(...y);
      sets.splice(sets.indexOf(y), 1);
    }
  }
  return (
    (cycle ? "Có chu trình · " : "") +
    "Thành phần " +
    sets.map((s) => "{" + s.join(", ") + "}").join(" ")
  );
}
export function Graph({ p, d }: any) {
  const [mode, M] = use("Tham khảo");
  if (p.id.startsWith("B") && !Object.keys(d.base?.graph ?? {}).length)
    return <p>Chọn tab Mô phỏng để xem từng bước xử lý danh sách.</p>;
  if (!d.base?.graph)
    return <p>Dữ liệu thành phần được hiển thị bằng dictionary.</p>;
  const choices = { "Đầu vào": d.base, "Tham khảo": d.ref, "Bài làm": d.user };
  const v = choices[mode]?.graph ? choices[mode] : d.base;
  return (
    <div>
      <div className="tabs">
        {Object.keys(choices)
          .filter((k) => choices[k]?.graph)
          .map((k) => (
            <button
              key={k}
              className={mode === k ? "selected" : ""}
              onClick={() => M(k)}
            >
              {k}
            </button>
          ))}
      </div>
      <Canvas
        view={v}
        base={d.base}
        undirected={mst(p)}
        wrong={
          mode === "Bài làm" &&
          d.status !== "AC" &&
          !["G01", "EH04", "EH05", "MF03"].includes(p.id)
            ? d.ref
            : null
        }
      />
      {["G08", "G11"].includes(p.id) && <p>{components(v)}</p>}
      {p.group.startsWith("Maximum Flow") && (
        <p>Nét đứt biểu thị cạnh ngược được thêm.</p>
      )}
    </div>
  );
}
function Visual({ p, X }: any) {
  const [graph, G] = use<any>({ 0: {}, 1: {} }),
    [start, S] = use("0"),
    [end, E] = use("1"),
    [dir, D] = use(!mst(p));
  const names = Object.keys(graph);
  useEffect(() => {
    const dict =
      "{" +
      names
        .map(
          (n) =>
            n +
            ": {" +
            Object.keys(graph[n])
              .map((k) => k + ": " + graph[n][k])
              .join(", ") +
            "}",
        )
        .join(", ") +
      "}";
    const adjacency =
      "{" +
      names
        .map((n) => n + ": [" + Object.keys(graph[n]).join(", ") + "]")
        .join(", ") +
      "}";
    const vals = {
      distance:
        "{" +
        names
          .map((x) => x + ": " + (x === start ? "0" : "float('inf')"))
          .join(", ") +
        "}",
      parent: "{" + names.map((x) => x + ": None").join(", ") + "}",
      edges: "[]",
      u: start,
      v: end,
      S: "{" + start + "}",
      graph: plain(p) ? adjacency : dict,
      residual: dict,
      start,
      end,
      source: start,
      sink: end,
      via: start,
      limit: 5,
      destinations: "[" + end + "]",
      visited: "{" + start + "}",
      path: "[" + start + ", " + end + "]",
      delta: 1,
    };
    X(
      p.template
        .split("(")[1]
        .split(")")[0]
        .split(", ")
        .map((k) => k + " = " + vals[k])
        .join("\n"),
    );
  }, [graph, start, end]);
  function edit(u, v) {
    if (u === undefined) {
      if (names.length < 10) G({ ...graph, [names.length]: {} });
      return;
    }
    const w = plain(p) ? "1" : prompt("Trọng số " + u + " → " + v, "1");
    if (!w || !Number.isSafeInteger(+w)) return;
    const next = structuredClone(graph);
    next[u][v] = +w;
    if (!dir) next[v][u] = +w;
    else if (["G13", "G14", "G15", "MF01"].includes(p.id)) next[v][u] ??= 0;
    G(next);
  }
  return (
    <>
      <p>
        Nhấp nền thêm đỉnh. Kéo từ đỉnh này tới đỉnh khác để nối. Sửa tham số
        bên dưới nếu cần.
      </p>
      <label>
        <input
          type="checkbox"
          checked={dir}
          onChange={() => {
            D(!dir);
            if (dir) {
              const next = structuredClone(graph);
              for (const u of names)
                for (const v of Object.keys(next[u])) next[v][u] = next[u][v];
              G(next);
            }
          }}
        />{" "}
        Có hướng
      </label>{" "}
      Nguồn <Select list={names} value={start} set={S} /> Đích{" "}
      <Select list={names} value={end} set={E} />
      <Canvas
        view={{ graph, start, end, edges: [] }}
        base={{ graph }}
        undirected={!dir}
        edit={edit}
      />
    </>
  );
}
export function Custom({ p, text, X, run, busy, refresh, data, path }: any) {
  const [v, V] = use(false),
    [preview, P] = use<any>(),
    [o, O] = use<any>({
      n: 5,
      density: 0.4,
      low: 0,
      high: 10,
      directed: !mst(p),
      connected: true,
      strings: false,
    }),
    [seed, F] = use("");
  async function act(a) {
    let r = await api(path + a, {
      code: "",
      input: text,
      seed: seed ? +seed : null,
      options: o,
    });
    P(r);
    if (a === "save") refresh();
    else X(r.input);
  }
  return (
    <>
      {!p.id.startsWith("B") &&
        !["G10", "D03", "D04", "D07"].includes(p.id) && (
          <button onClick={() => V(!v)}>
            {v ? "Text Mode" : "Visual Mode"}
          </button>
        )}
      {v && <Visual {...{ p, X }} />}
      <textarea
        value={text}
        onChange={(e) => {
          X(e.target.value);
          P(null);
        }}
      />
      <div className="row wrap">
        <button
          className="primary"
          disabled={busy}
          onClick={() => run("custom-test")}
        >
          Run Custom Test
        </button>
        <button onClick={() => act("preview")}>Tạo đáp án</button>
        <button onClick={() => act("save")}>Lưu test</button>
        <button onClick={() => act("edge")}>Edge Case</button>
      </div>
      <details>
        <summary>Sinh đồ thị ngẫu nhiên</summary>
        {Object.entries({
          n: "Số đỉnh",
          density: "Mật độ",
          low: "Min",
          high: "Max",
          directed: "Có hướng",
          connected: "Liên thông",
          strings: "Nhãn chuỗi",
        }).map(([k, title]) => (
          <label key={k} className="row">
            {title}
            {typeof o[k] === "boolean" ? (
              <input
                type="checkbox"
                checked={o[k]}
                onChange={() => O({ ...o, [k]: !o[k] })}
              />
            ) : (
              <input
                type="number"
                step={k === "density" ? 0.1 : 1}
                value={o[k]}
                onChange={(e) => O({ ...o, [k]: +e.target.value })}
              />
            )}
          </label>
        ))}
        Seed{" "}
        <input type="number" value={seed} onChange={(e) => F(e.target.value)} />
        <button onClick={() => act("random")}>Generate Random Graph</button>
      </details>
      {data.custom
        .filter((c) => c.pid === p.id)
        .map((c, i) => (
          <button
            key={i}
            onClick={() => {
              X(c.input);
              P(null);
            }}
          >
            Test đã lưu {i + 1}
          </button>
        ))}
      {preview && (
        <>
          <pre>{preview.expected}</pre>
          <Graph d={preview} p={p} />
        </>
      )}
    </>
  );
}
export function Results({
  r,
  p,
  run,
  jump,
  busy,
  exam,
  refresh,
  path,
  X,
  T,
  L,
}: any) {
  const [opened, Open] = use<Record<string, boolean>>({});
  const [filter, F] = use("Tất cả"),
    [sort, S] = use("Sai trước");
  const tests = r.results || [],
    prev = p.h[p.h.findIndex((s) => s.id === r.id) + 1];
  const filtered = tests
    .filter(
      (d) =>
        filter === "Tất cả" ||
        (filter === "Đúng" && d.status === "AC") ||
        (filter === "Sai" && d.status !== "AC") ||
        (filter === "Edge Cases" && d.group === filter) ||
        (filter === "Runtime Errors" &&
          ["RE", "TLE", "OLE", "MLE"].includes(d.status)),
    )
    .sort((a, b) =>
      sort === "ID"
        ? a.id.localeCompare(b.id)
        : sort === "Thời gian"
          ? b.ms - a.ms
          : Number(a.status === "AC") - Number(b.status === "AC"),
    );
  return (
    <>
      {r.message && (
        <pre className="red" onClick={() => r.line && jump(r.line)}>
          {r.status} {r.line && "· dòng " + r.line} {r.message}
        </pre>
      )}
      {r.status !== "JE" && (
        <>
          <div className="row wrap">
            <h1 className={r.status === "AC" ? "green" : "amber"}>
              {r.mode === "submit" ? r.score + "/100" : r.status}
            </h1>
            {r.passed} đúng · {r.failed} sai · {percent(r.passed, tests.length)}{" "}
            · {r.ms} ms {r.kb && " · " + r.kb + " KB"}{" "}
            {prev && r.mode === "submit" && " · Δ " + (r.score - prev.score)}
          </div>
          <div className="groups">
            {Object.keys(r.groups).map((g) => {
              const [a, b, c, d] = r.groups[g];
              return (
                <div key={g}>
                  {g} {a}/{b}
                  <Bar a={a} b={b} />
                  {r.mode === "submit" && c + "/" + d + " điểm"}
                </div>
              );
            })}
          </div>
        </>
      )}
      {!!tests.length && (
        <>
          <div className="row">
            <Select
              list={["Tất cả", "Đúng", "Sai", "Edge Cases", "Runtime Errors"]}
              value={filter}
              set={F}
            />
            <Select
              list={["Sai trước", "ID", "Thời gian"]}
              value={sort}
              set={S}
            />
          </div>
          {filtered.map((d) => (
            <details
              key={d.id}
              onToggle={(e) => {
                const v = e.currentTarget.open;
                Open((o) => ({ ...o, [d.id]: v }));
              }}
            >
              <summary>
                <b className={d.status === "AC" ? "green" : "red"}>
                  {d.status}
                </b>
                {" · "}
                {d.id} · {d.name} · {d.group} · {d.ms} ms · {d.kb} KB
              </summary>
              {opened[d.id] && (
                <Detail
                  {...{ p, d, run, jump, busy, exam, refresh, path, X, T, L }}
                />
              )}
            </details>
          ))}
        </>
      )}
    </>
  );
}
function Detail({ p, d, run, jump, busy, exam, refresh, path, X, T, L }: any) {
  const [visible, V] = use(false);
  if (d.hidden)
    return (
      <p>
        Ca ẩn chỉ công bố trạng thái và tài nguyên sử dụng. Bạn có thể thử thêm
        dữ liệu bằng Custom Test.
      </p>
    );
  const labels = {
    AC: "Đúng",
    WA: "Sai kết quả",
    RE: "Lỗi thực thi",
    IT: "Sai kiểu trả về",
    IM: "Đã thay đổi dữ liệu đầu vào",
    TLE: "Vượt thời gian",
    MLE: "Vượt bộ nhớ",
    OLE: "Vượt đầu ra",
  };
  return (
    <>
      <p>
        {labels[d.status]} · {!exam && d.purpose}{" "}
        {d.seed != null && " · seed " + d.seed}
      </p>
      <pre>{d.input}</pre>
      <div className="row wrap">
        <button onClick={() => navigator.clipboard.writeText(d.input)}>
          Copy Input
        </button>
        {!exam && (
          <>
            <button disabled={busy} onClick={() => run("custom-test", d.input)}>
              Run This Test
            </button>
            <button
              onClick={async () => {
                await api(path + "save", { code: "", input: d.input });
                X(d.input);
                T("Tự tạo");
                L(40);
                refresh();
              }}
            >
              Add to Custom Tests
            </button>
          </>
        )}
      </div>
      <div className="grid2">
        <div>
          {["G01", "EH04", "EH05", "MF03"].includes(p.id)
            ? "Một đáp án hợp lệ"
            : "Đáp án tham khảo"}
          <pre className="green">{d.expected}</pre>
        </div>
        <div>
          Kết quả của bạn
          <pre className={d.status === "AC" ? "green" : "red"}>{d.actual}</pre>
        </div>
      </div>
      {d.message && <pre className="red">{d.message}</pre>}
      {d.line && (
        <button onClick={() => jump(d.line)}>Tới dòng {d.line}</button>
      )}
      {!exam && d.cause && (
        <p>
          <b>Hướng kiểm tra</b> · {d.cause}
        </p>
      )}
      {!exam && d.status !== "AC" && (
        <details>
          <summary>Điều kiện đề bài và gợi ý sửa</summary>
          <p>{p.description}</p>
          {p.hints.map((h, i) => (
            <details key={i}>
              <summary>Gợi ý {i + 1}</summary>
              <p>{h}</p>
            </details>
          ))}
        </details>
      )}
      {d.changes.map(([k, a, b], i) => (
        <div key={i}>
          {k}　<span className="green">{a}</span> ←{" "}
          <span className="red">{b}</span>
        </div>
      ))}
      {d.matrix && (
        <table>
          <tbody>
            {d.matrix.map((row, i) => (
              <tr key={i}>
                {row.map(([a, b], j) => (
                  <td key={j} className={a === b ? "green" : "red"}>
                    {a === b ? a : b + " → " + a}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {d.small && (
        <>
          <p>Input sau thử thu nhỏ</p>
          <pre>{d.small}</pre>
          <button disabled={busy} onClick={() => run("custom-test", d.small)}>
            Chạy bản thu nhỏ
          </button>
        </>
      )}
      {!exam &&
        !p.id.startsWith("B") &&
        !["G10", "D03", "D04", "D07"].includes(p.id) && (
          <>
            <button onClick={() => V(!visible)}>Đồ thị</button>
            {visible && <Graph p={p} d={d} />}
          </>
        )}
    </>
  );
}
