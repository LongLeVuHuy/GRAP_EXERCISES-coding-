import React, { useEffect, useRef, useState } from "react";
import cytoscape from "cytoscape";
import { api } from "./ui";
import { SkipBack, StepBack, StepForward, Pause, Play } from "lucide-react";

interface Frame {
  text: string;
  directed: boolean;
  nodes: [string, string][];
  edges: [string, string, string, string][];
}
const colors: Record<string, string> = {
  normal: "#8392a7",
  S: "#2563eb",
  T: "#9333ea",
  seen: "#2563eb",
  zero: "#f59e0b",
  removed: "#f87171",
  chosen: "#34d399",
};

function Snapshot({ frame }: { frame: Frame }) {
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
        else graph.getElementById(data.id!).data("color", data.color);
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
            thickness: state === "chosen" ? 4 : 2,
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
}: {
  p: { id: string; examples: { input: string }[] };
}) {
  const [sample, select] = useState(0);
  const [frames, setFrames] = useState<Frame[]>([]);
  const [step, seek] = useState(0);
  const [playing, play] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [error, setError] = useState("");
  const input = p.examples[sample].input;
  useEffect(() => {
    let live = true;
    setFrames([]);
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
  return (
    <section>
      <h3>Mô phỏng thuật toán tham khảo</h3>
      <p>
        Các bước dưới đây minh họa lời giải mẫu. Chương trình của bạn có thể
        thực hiện theo thứ tự khác.
      </p>
      <div className="row wrap">
        <select
          aria-label="Ví dụ mô phỏng"
          value={sample}
          onChange={(e) => select(+e.target.value)}
        >
          {p.examples.map((_, i) => (
            <option key={i} value={i}>
              Ví dụ {i + 1}
            </option>
          ))}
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
      {error && <p className="red">{error}</p>}
      {frame && (
        <>
          <Snapshot frame={frame} />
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
            {frame.directed && (
              <span style={{ color: colors.zero }}>Sức chứa 0</span>
            )}
            {p.id === "MST03" && (
              <span style={{ color: colors.removed }}>Cạnh đã xóa</span>
            )}
          </div>
          <p
            aria-live="polite"
            style={{ minHeight: 54, overflowWrap: "anywhere" }}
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
              onClick={() => move(step + 1)}
            >
              Tiếp
              <StepForward />
            </button>
          </div>
          <details>
            <summary>Dữ liệu mô phỏng</summary>
            <pre>{input}</pre>
          </details>
        </>
      )}
    </section>
  );
}
