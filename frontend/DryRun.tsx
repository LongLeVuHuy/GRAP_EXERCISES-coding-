import React, { useEffect, useRef, useState } from "react";
import cytoscape from "cytoscape";
import { api } from "./ui";
import { SkipBack, StepBack, StepForward, Pause, Play } from "lucide-react";

interface Frame {
  text: string;
  caption?: string;
  values?: Record<string, string>;
  matrix?: string[][];
  result?: string;
  directed: boolean;
  nodes: [string, string][];
  edges: [string, string, string, string][];
}
const colors: Record<string, string> = {
  active: "#f472b6",
  normal: "#8392a7",
  S: "#2563eb",
  T: "#9333ea",
  seen: "#2563eb",
  zero: "#f59e0b",
  removed: "#f87171",
  chosen: "#34d399",
};

type Selection = { u: string; v?: string };
function Snapshot({
  frame,
  inspect,
}: {
  frame: Frame;
  inspect: (s: Selection) => void;
}) {
  const container = useRef<HTMLDivElement>(null);
  const cy = useRef<cytoscape.Core | null>(null);
  useEffect(() => {
    const graph = cytoscape({
      container: container.current,
      layout: { name: "preset" },
      style: [
        {
          selector: "node",
          style: {
            width: 34,
            height: 34,
            "background-color": "data(color)",
            color: "#fff",
            label: "data(label)",
            "font-size": 13,
            "text-valign": "center",
          },
        },
        {
          selector: "edge",
          style: {
            "curve-style": "bezier",
            "line-color": "data(color)",
            "target-arrow-color": "data(color)",
            "target-arrow-shape": frame.directed ? "triangle" : "none",
            width: "data(thickness)",
            label: "data(label)",
            color: "data(color)",
            "font-size": 13,
            "text-background-color": "#0d1117",
            "text-background-opacity": 1,
            "text-background-padding": "3px",
          },
        },
        { selector: ".removed", style: { "line-style": "dashed" } },
      ],
    });
    graph.on("tap", "node", (e) => inspect({ u: e.target.data("label") }));
    graph.on("tap", "edge", (e) =>
      inspect({
        u: e.target.source().data("label"),
        v: e.target.target().data("label"),
      }),
    );
    cy.current = graph;
    const observer = new ResizeObserver(() => graph.resize());
    observer.observe(container.current!);
    return () => {
      observer.disconnect();
      graph.destroy();
      cy.current = null;
    };
  }, [frame.directed]);
  useEffect(() => {
    const graph = cy.current!;
    const ids = new Map(frame.nodes.map(([label], i) => [label, "v" + i]));
    const layout = graph.nodes().length !== ids.size;
    graph.batch(() => {
      graph.edges().remove();
      if (layout) graph.nodes().remove();
      for (const [label, state] of frame.nodes) {
        const data = {
          id: ids.get(label),
          label,
          color: state === "normal" ? "#475569" : colors[state],
        };
        if (layout) graph.add({ group: "nodes", data });
        else graph.getElementById(data.id!).data({ color: data.color, label });
      }
      for (const [u, v, label, state] of frame.edges) {
        graph.add({
          group: "edges",
          classes: state,
          data: {
            source: ids.get(u),
            target: ids.get(v),
            label,
            color: colors[state],
            thickness: state === "active" ? 5 : state === "chosen" ? 4 : 2,
          },
        });
      }
    });
    if (layout) graph.layout({ name: "circle", padding: 34 }).run();
  }, [frame]);
  return (
    <div
      className="canvas"
      ref={container}
      role="img"
      aria-label={frame.text}
    />
  );
}

export default function DryRun({
  p,
  custom,
}: {
  custom?: string;
  p: { id: string; examples: { input: string }[] };
}) {
  const [sample, select] = useState(0);
  const [frames, setFrames] = useState<Frame[]>([]);
  const [step, seek] = useState(0);
  const [playing, play] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [error, setError] = useState("");
  const [draft, edit] = useState(p.examples[0].input);
  const [input, apply] = useState(draft);
  const [selected, inspect] = useState<Selection>();
  const [answer, guess] = useState<string>();
  const [challenge, toggle] = useState(false);
  const choose = (n: number) => {
    const src = n < 0 ? custom! : p.examples[n].input;
    select(n);
    edit(src);
    apply(src);
    move(0);
    inspect(undefined);
  };
  const flow = p.id.startsWith("MF") || /^G1[2-6]$/.test(p.id);
  useEffect(() => {
    let live = true;
    setFrames([]);
    inspect(undefined);
    play(false);
    seek(0);
    setError("");
    api("problems/" + p.id + "/trace", { code: "", input })
      .then((data) => {
        if (live) setFrames(data);
      })
      .catch((e) => {
        if (live) setError(String(e));
      });
    return () => {
      live = false;
    };
  }, [p.id, input]);
  useEffect(() => {
    if (!playing) return;
    if (step >= frames.length - 1) {
      play(false);
      return;
    }
    const t = window.setTimeout(() => seek((i) => i + 1), 1500 / speed);
    return () => clearTimeout(t);
  }, [playing, step, speed, frames]);
  const move = (index: number) => {
    play(false);
    seek(index);
  };
  const frame = frames[step];
  const next = frames[step + 1];
  const changed =
    next?.nodes
      .filter(([u, s]) => frame.nodes.some(([x, old]) => x === u && old !== s))
      .map(([u]) => u) ?? [];
  const updates =
    next?.values && frame?.values
      ? next.nodes
          .filter(([u]) => next.values![u] !== frame.values![u])
          .map(([u]) => u)
      : [];
  const valueQuiz = changed.length !== 1 && updates.length === 1;
  const target =
    changed.length === 1 ? changed[0] : valueQuiz ? updates[0] : undefined;
  const prediction =
    challenge && target !== undefined && frame.nodes.length > 1;
  useEffect(() => guess(undefined), [step, input, challenge]);
  const advance = () => {
    if (step < frames.length - 1) move(step + 1);
  };
  const arrow = frame?.directed ? " → " : " – ";
  const incident =
    selected &&
    frame?.edges.filter(([u, v]) => u === selected.u || v === selected.u);
  const edge = incident?.find(
    ([u, v]) => u === selected?.u && v === selected?.v,
  );
  const labels: Record<string, string> = {
    chosen: "đã chọn",
    active: "đang xét",
    removed: "đã xóa",
    zero: "hết sức chứa",
    normal: "chưa chọn",
  };
  const details =
    selected &&
    (selected.v === undefined
      ? "Đỉnh " +
        selected.u +
        (frame?.values
          ? " · " + frame.caption + " = " + frame.values[selected.u]
          : "") +
        " · " +
        (frame?.directed
          ? "Ra " +
            incident?.filter((e) => e[0] === selected.u).length +
            " / vào " +
            incident?.filter((e) => e[1] === selected.u).length
          : "Bậc " + incident?.length)
      : selected.u +
        arrow +
        selected.v +
        " · " +
        (edge
          ? (edge[2] !== ""
              ? (flow ? "Sức chứa " : "Trọng số ") + edge[2] + " · "
              : "") + labels[edge[3]]
          : "Không có cạnh ở bước này"));

  return (
    <section className="walk">
      <h3>Mô phỏng thuật toán tham khảo</h3>
      <div className="walk-note">
        Bấm vào đỉnh hoặc cạnh để xem chi tiết. Đây là các bước của lời giải
        mẫu.
      </div>
      <div className="row wrap">
        <select
          aria-label="Ví dụ mô phỏng"
          value={sample}
          onChange={(e) => choose(+e.target.value)}
        >
          {p.examples.map((_, i) => (
            <option key={i} value={i}>
              Ví dụ {i + 1}
            </option>
          ))}
          {custom && <option value={-1}>Từ tab Tự tạo</option>}
          <option value={-2} disabled>
            Đã chỉnh sửa
          </option>
        </select>
        <select
          aria-label="Tốc độ phát"
          value={speed}
          onChange={(e) => setSpeed(+e.target.value)}
        >
          {[0.5, 1, 1.5, 2, 3].map((v) => (
            <option key={v} value={v}>
              {v}×
            </option>
          ))}
        </select>
        {frame && (
          <b>
            Bước {step + 1}/{frames.length}
          </b>
        )}
      </div>
      <details className="walk-edit">
        <summary>Thay đổi dữ liệu mô phỏng</summary>
        <textarea
          aria-label="Dữ liệu mô phỏng"
          spellCheck={false}
          value={draft}
          onChange={(e) => edit(e.target.value)}
        />
        <div className="row wrap">
          <button
            className="primary"
            onClick={() => {
              select(-2);
              apply(draft);
              move(0);
            }}
          >
            Chạy lại mô phỏng
          </button>
          <button onClick={() => choose(0)}>Dùng ví dụ 1</button>
        </div>
      </details>
      {error && <p className="red">{error}</p>}
      {frame && (
        <>
          <Snapshot
            frame={frame}
            inspect={(s) => {
              play(false);
              inspect(s);
            }}
          />
          <div
            style={{ fontSize: 12, padding: "6px 8px", background: "#0d1117" }}
            className="row wrap"
          >
            {frame.nodes.some((n) => n[1] === "S") ? (
              <>
                <span style={{ color: "#60a5fa" }}>Tập S</span>
                <span style={{ color: "#c084fc" }}>Tập T</span>
              </>
            ) : (
              <span style={{ color: "#60a5fa" }}>Đã thăm</span>
            )}
            <span style={{ color: colors.chosen }}>Cạnh đã chọn</span>
            {frame.edges.some((e) => e[3] === "active") && (
              <span style={{ color: colors.active }}>Đang xét</span>
            )}
            {flow && <span style={{ color: colors.zero }}>Sức chứa 0</span>}
            {p.id === "MST03" && (
              <span style={{ color: colors.removed }}>Cạnh đã xóa</span>
            )}
          </div>
          {details && (
            <div role="status" className="walk-info">
              {details}
            </div>
          )}
          <input
            aria-label="Chọn bước"
            type="range"
            min="1"
            max={frames.length}
            value={step + 1}
            onChange={(e) => move(+e.target.value - 1)}
          />
          <p
            aria-live="polite"
            style={{ minHeight: 38, overflowWrap: "anywhere" }}
          >
            {frame.text}
          </p>
          <div className="row wrap">
            <button title="Reset" onClick={() => move(0)}>
              <SkipBack />
              Đặt lại
            </button>
            <button
              title="Previous Step"
              disabled={!step}
              onClick={() => move(step - 1)}
            >
              <StepBack />
              Trước
            </button>
            <button
              className="primary"
              title={playing ? "Pause" : "Auto Play"}
              onClick={() => {
                if (step === frames.length - 1) seek(0);
                toggle(false);
                play(!playing);
              }}
            >
              {playing ? (
                <>
                  <Pause />
                  Tạm dừng
                </>
              ) : (
                <>
                  <Play />
                  Tự chạy
                </>
              )}
            </button>
            <button
              title="Next Step"
              disabled={step === frames.length - 1}
              onClick={advance}
            >
              Tiếp
              <StepForward />
            </button>
          </div>
          {frame.values && (
            <div className="walk-data">
              <b>{frame.caption}</b>
              <div className="row wrap">
                {frame.nodes.map(([u]) => (
                  <button
                    key={u}
                    onClick={() => {
                      play(false);
                      inspect({ u });
                    }}
                    className={
                      frames[step - 1]?.values &&
                      frames[step - 1].values![u] !== frame.values![u]
                        ? "green"
                        : ""
                    }
                  >
                    {u} · {frame.values![u]}
                  </button>
                ))}
              </div>
            </div>
          )}
          {frame.matrix && (
            <div style={{ overflow: "auto" }}>
              <table>
                <tbody>
                  {frame.matrix.map((row, i) => (
                    <tr key={i}>
                      {row.map((v, j) => (
                        <td key={j}>{v}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {frame.result !== undefined && (
            <>
              <b>Kết quả trả về</b>
              <pre>{frame.result}</pre>
            </>
          )}
          {frames.length > 1 && (
            <div className="walk-data">
              <label>
                <input
                  type="checkbox"
                  checked={challenge}
                  onChange={(e) => {
                    play(false);
                    toggle(e.target.checked);
                  }}
                />{" "}
                Tự dự đoán bước tiếp theo
              </label>
              {challenge &&
                (prediction ? (
                  <>
                    <p>
                      {valueQuiz
                        ? "Giá trị của đỉnh nào sẽ thay đổi ở bước tiếp theo?"
                        : "Đỉnh nào sẽ đổi màu ở bước tiếp theo?"}
                    </p>
                    <div className="row wrap">
                      {frame.nodes.map(([u]) => (
                        <button
                          key={u}
                          onClick={() => guess(u)}
                          className={
                            answer === u
                              ? answer === target
                                ? "green"
                                : "red"
                              : ""
                          }
                        >
                          {u}
                        </button>
                      ))}
                    </div>
                    {answer !== undefined && (
                      <p role="status">
                        {answer === target
                          ? "Đúng! " + next.text
                          : "Chưa đúng. Hãy xem lại các đỉnh và cạnh đang được xét."}
                      </p>
                    )}
                  </>
                ) : (
                  <p>
                    {next
                      ? "Bước này không có câu hỏi dự đoán. Bấm Tiếp để quan sát."
                      : "Đã đến bước cuối."}
                  </p>
                ))}
            </div>
          )}
          <details>
            <summary>Input đang dùng</summary>
            <pre>{input}</pre>
          </details>
        </>
      )}
    </section>
  );
}
