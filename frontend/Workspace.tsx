import React, { useEffect, useState as use, useRef } from "react";
import Editor, { loader, DiffEditor } from "@monaco-editor/react";
import {
  Play,
  Send,
  RotateCcw,
  Maximize,
  Settings,
  ChevronLeft,
  ChevronRight,
  PanelLeft,
  PanelBottom,
  AlignLeft,
  FlaskConical,
  Terminal,
  FileCode,
  Check,
} from "lucide-react";
import { api, date, Select, percent, Bar } from "./ui";
import DryRun from "./DryRun";
import { Graph, Custom, Results } from "./Tests";
loader.config({ paths: { vs: location.origin + "/vs" } });
export default function Workspace({
  pending,
  ps,
  p,
  nav,
  refresh,
  opt,
  light,
  exam,
  record,
  data,
}: any) {
  const id = p.id,
    path = "problems/" + id + "/",
    key = (exam?.id || "practice") + id;
  const [tab, T] = use("Đề bài"),
    [left, L] = use(40),
    [bottom, B] = use(36),
    [text, X] = use(p.examples[0].input),
    [r, R] = use<any>(),
    [code, C] = use<string>(),
    [busy, Q] = use(""),
    [setting, S] = use(false),
    [saved, A] = use(true),
    [solution, V] = use(""),
    [diff, D] = use<any>(),
    [diffReady, setDiffReady] = use(false),
    [two, W] = use<string[]>([]),
    [sample, M] = use(1),
    [graph, H] = use<any>(),
    [count, N] = use("100");
  const ed = useRef<any>(null),
    idx = ps.indexOf(p),
    theme = light ? "vs" : "vs-dark";
  const queue = pending,
    live = useRef(true);
  function save(c) {
    C(c);
    A(false);
    localStorage[key] = c;
    queue.current = queue.current
      .catch(() => {})
      .then(async () => {
        await api(
          "drafts/" + id + "?scope=" + (exam?.id || "practice"),
          { code: c },
          "PUT",
        );
        if (localStorage[key] === c) {
          delete localStorage[key];
          A(true);
        }
      });
    return queue.current;
  }
  useEffect(() => {
    live.current = true;
    api("drafts/" + id).then((x) => {
      if (localStorage[key] !== undefined) save(localStorage[key]);
      else C(x.code);
    });
    if (record) open(record);
    let last = Date.now();
    function tick() {
      let seconds = Math.round((Date.now() - last) / 1000);
      last = Date.now();
      if (seconds > 0 && !document.hidden)
        api("sessions/" + id + "?seconds=" + seconds, {});
    }
    const h = setInterval(tick, 5000);
    return () => {
      clearInterval(h);
      tick();
      live.current = false;
    };
  }, []);
  useEffect(() => {
    if (tab === "Đồ thị")
      api(path + "preview", { input: p.examples[sample].input, code: "" }).then(
        H,
      );
  }, [sample, tab]);
  async function open(s) {
    R({ ...s, results: await api("submissions/" + s.id + "/results") });
    B(52);
  }
  async function run(mode = "run", input = text) {
    if (busy || code === undefined || (exam && exam.state !== "running"))
      return;
    Q("Đang chuẩn bị…");
    B(48);
    R(null);
    try {
      await queue.current;
      const job = await api(path + mode, { code, input, count: +count });
      for (;;) {
        await new Promise((res) => setTimeout(res, 240));
        const j = await api("jobs/" + job);
        if (j.result) {
          R({ ...j.result, mode });
          if (!exam && live.current) refresh();
          if (j.result.line) jump(j.result.line);
          break;
        }
        if (j.total)
          Q(
            "Đang chấm " +
              j.done +
              "/" +
              j.total +
              " · " +
              j.passed +
              " đúng · " +
              (j.done - j.passed) +
              " sai",
          );
      }
    } finally {
      Q("");
    }
  }
  function jump(line) {
    ed.current?.revealLineInCenter(line);
    ed.current?.setPosition({ lineNumber: line, column: 1 });
    ed.current?.focus();
  }
  useEffect(() => {
    function shortcut(e) {
      if (e.ctrlKey && ["Enter", "s"].includes(e.key)) {
        e.preventDefault();
        e.stopPropagation();
        if (e.key === "s" && code !== undefined) save(code);
        else run(e.shiftKey && !exam ? "submit" : "run");
      }
    }
    window.addEventListener("keydown", shortcut, true);
    return () => window.removeEventListener("keydown", shortcut, true);
  });
  function drag(e, vertical = false) {
    const rect = e.currentTarget.parentNode.getBoundingClientRect();
    document.onmousemove = (m) =>
      vertical
        ? B(
            Math.min(
              78,
              Math.max(12, (100 * (rect.bottom - m.clientY)) / rect.height),
            ),
          )
        : L(
            Math.min(
              65,
              Math.max(22, (100 * (m.clientX - rect.left)) / rect.width),
            ),
          );
    document.onmouseup = () => {
      document.onmousemove = null;
      document.onmouseup = null;
    };
  }
  async function compare() {
    const order = p.h.filter((s) => two.includes(s.id)).reverse();
    const [a, b] = order;
    const [x, y] = await Promise.all(
      order.map((s) => api("submissions/" + s.id + "/results")),
    );
    const ac = (f) =>
      new Set(f.filter((t) => t.status === "AC").map((t) => t.id));
    const first = ac(x),
      second = ac(y);
    setDiffReady(false);
    D({
      a,
      b,
      fixed: [...second].filter((k) => !first.has(k)),
      lost: [...first].filter((k) => !second.has(k)),
    });
  }
  if (exam && exam.state !== "running")
    return (
      <div className="empty">
        {exam.state === "JE"
          ? "Hãy mở Docker Desktop và chọn Chấm lại."
          : "Đã khóa bản nháp. Đang chấm bài thi…"}
      </div>
    );
  const tools = [
    ["Ẩn hoặc hiện đề", PanelLeft, () => L(left ? 0 : 40)],
    ["Bài trước", ChevronLeft, () => nav(ps[idx - 1].id), !idx],
    ["Bài sau", ChevronRight, () => nav(ps[idx + 1].id), idx === ps.length - 1],
    [
      "Reset Code",
      RotateCcw,
      () => confirm("Khôi phục mẫu hàm?") && save(p.template),
    ],
    ["Format Code", AlignLeft, async () => save(await api("format", { code }))],
    ["Cài đặt", Settings, () => S(!setting)],
    [
      "Toàn màn hình",
      Maximize,
      () =>
        document.fullscreenElement
          ? document.exitFullscreen()
          : document.documentElement.requestFullscreen(),
    ],
  ] as any[];
  return (
    <div className="work">
      <div className="tools row">
        {tools.map(([title, Icon, click, disabled]) => (
          <button title={title} key={title} disabled={disabled} onClick={click}>
            <Icon />
          </button>
        ))}
        <div className="grow" />
        {!exam && (
          <>
            <button
              onClick={() => {
                L(left || 40);
                T("Tự tạo");
              }}
            >
              <FlaskConical />
              Custom Test
            </button>
            <Select list={[100, 500, 1000]} value={count} set={N} />
            <button disabled={!!busy} onClick={() => run("stress-test")}>
              Stress Test
            </button>
          </>
        )}
        <button disabled={!!busy} onClick={() => run()} title="Ctrl + Enter">
          <Play />
          Run Code
        </button>
        {!exam && (
          <button
            className="primary"
            disabled={!!busy}
            title="Ctrl + Shift + Enter"
            onClick={() => run("submit")}
          >
            <Send />
            Submit
          </button>
        )}
      </div>
      {setting && (
        <div className="row tools">
          Cỡ chữ{" "}
          <Select
            list={[12, 14, 16, 18, 20, 24]}
            value={p.font || 16}
            set={(v) =>
              exam
                ? ed.current.updateOptions({ fontSize: +v })
                : opt(id, { font: +v })
            }
          />
          <label>
            <input
              type="checkbox"
              checked={!!p.wrap}
              onChange={(e) =>
                exam
                  ? ed.current.updateOptions({
                      wordWrap: e.target.checked ? "on" : "off",
                    })
                  : opt(id, { wrap: e.target.checked })
              }
            />{" "}
            Ngắt dòng
          </label>
        </div>
      )}
      <div className="split">
        {!!left && (
          <>
            <article style={{ width: left + "%" }}>
              <div className="tabs">
                {[
                  "Đề bài",
                  "Ví dụ",
                  "Ràng buộc",
                  ...(exam
                    ? []
                    : ["Mô phỏng", "Đồ thị", "Gợi ý", "Lịch sử", "Tự tạo"]),
                ].map((v) => (
                  <button
                    key={v}
                    onClick={(event) => {
                      T(v);
                      event.currentTarget.parentElement!.nextElementSibling!.scrollTop = 0;
                    }}
                    className={tab === v ? "selected" : ""}
                  >
                    {v}
                  </button>
                ))}
              </div>
              <div className="scroll">
                {tab === "Đề bài" && (
                  <>
                    <h2>
                      {id} · {p.title}
                    </h2>
                    <span className="tag t0">{p.group}</span>　{p.difficulty}
                    <p>{p.description}</p>
                    <h3>Hàm cần viết</h3>
                    <pre>{p.template}</pre>
                    {p.helper_names?.length > 0 && (
                      <>
                        <h3>Hàm có sẵn</h3>
                        <p>
                          Bạn có thể gọi trực tiếp các hàm sau trong bài làm.
                        </p>
                        <pre>{p.helper_names.join("\n")}</pre>
                      </>
                    )}
                    <h3>Dữ liệu vào</h3>
                    <p>{p.constraints}</p>
                    <p>
                      Chỉ nộp hàm chính và các hàm hỗ trợ. Không dùng input(),
                      print() hay viết sẵn đáp án.{" "}
                      {["T01", "B05"].includes(id)
                        ? "Chỉ được dùng from collections import deque (có thể đặt bí danh)."
                        : "Không dùng import."}{" "}
                      {["G10", "G15", "D04", "D05", "D06"].includes(id)
                        ? "Cập nhật đối tượng đầu vào theo đề."
                        : "Giữ nguyên đầu vào."}
                    </p>
                  </>
                )}
                {tab === "Ràng buộc" && (
                  <>
                    <h3>Giới hạn</h3>
                    {p.constraints}
                    <p>{p.limits}</p>
                    {p.description}
                    {!exam && (
                      <>
                        <h3>Trường hợp biên</h3>
                        {p.edges.map((x) => (
                          <div key={x}>• {x}</div>
                        ))}
                      </>
                    )}
                  </>
                )}
                {["Ví dụ", "Đề bài"].includes(tab) &&
                  p.examples.map((e, i) => (
                    <div key={i}>
                      <h3>Ví dụ {i + 1}</h3>
                      <pre>{e.input}</pre>
                      <pre className="green">{e.expected}</pre>
                      {e.explanation}
                    </div>
                  ))}
                {tab === "Mô phỏng" && (
                  <DryRun p={p} custom={text} code={code} editor={ed} />
                )}
                {tab === "Đồ thị" && (
                  <>
                    <Select
                      list={[1, 2, 3]}
                      value={sample + 1}
                      set={(v) => M(+v - 1)}
                    />
                    <pre>{p.examples[sample].input}</pre>
                    {graph && <Graph p={p} d={graph} />}
                  </>
                )}
                {tab === "Gợi ý" && (
                  <>
                    {p.hints.map((v, i) => (
                      <details key={i}>
                        <summary>
                          Cấp {i + 1} · {["Ý tưởng", "Cách làm", "Mã giả"][i]}
                        </summary>
                        <p>{v}</p>
                      </details>
                    ))}
                    <button
                      onClick={async () => {
                        if (confirm("Xem toàn bộ lời giải tham khảo?"))
                          V(await api(path + "solution", {}));
                      }}
                    >
                      Xem lời giải
                    </button>
                    {solution && (
                      <>
                        <h3>Lời giải tham khảo</h3>
                        <pre>{solution}</pre>
                        <h3>Độ phức tạp</h3>
                        <p>{p.complexity}</p>
                        <DryRun p={p} custom={text} />
                      </>
                    )}
                  </>
                )}
                {tab === "Lịch sử" && (
                  <>
                    <button disabled={two.length !== 2} onClick={compare}>
                      So sánh 2 lần nộp
                    </button>
                    {p.h.map((s) => (
                      <details key={s.id}>
                        <summary>
                          <input
                            type="checkbox"
                            checked={two.includes(s.id)}
                            onChange={(e) =>
                              W(
                                e.target.checked
                                  ? [...two.slice(-1), s.id]
                                  : two.filter((x) => x !== s.id),
                              )
                            }
                          />{" "}
                          {date(s.time)} · {s.status} · {s.score}/100
                        </summary>
                        <button onClick={() => open(s)}>Xem kết quả</button>
                        <button
                          onClick={() =>
                            confirm("Thay bản nháp?") && save(s.code)
                          }
                        >
                          Khôi phục
                        </button>
                        <pre>{s.code}</pre>
                      </details>
                    ))}
                  </>
                )}
                {tab === "Tự tạo" && (
                  <Custom {...{ p, text, X, run, busy, refresh, data, path }} />
                )}
              </div>
            </article>
            <div className="drag" onMouseDown={(e) => drag(e)} />
          </>
        )}
        <article className="grow">
          <div className="row title">
            <FileCode className="blue" />
            solution.py
            <div className="grow" />
            {saved ? "Đã lưu" : "Đang lưu…"} · Python 3.12
          </div>
          <div className="grow editor">
            {code !== undefined && (
              <Editor
                language="python"
                value={code}
                theme={theme}
                onMount={(editor) => (ed.current = editor)}
                onChange={(v) => v !== undefined && v !== code && save(v)}
                options={{
                  readOnly: !!exam && exam.state !== "running",
                  fontFamily: "JetBrains Mono",
                  fontSize: p.font || 16,
                  wordWrap: p.wrap ? "on" : "off",
                  minimap: { enabled: false },
                  automaticLayout: true,
                  padding: { top: 18 },
                  scrollBeyondLastLine: false,
                  quickSuggestions: false,
                }}
              />
            )}
          </div>
          <div className="drag y" onMouseDown={(e) => drag(e, true)} />
          <div className="row title">
            <Terminal />
            Kết quả {busy}
            <div className="grow" />
            <button title="Thu gọn kết quả" onClick={() => B(bottom ? 0 : 36)}>
              <PanelBottom />
            </button>
          </div>
          {!!bottom && (
            <div className="result" style={{ height: bottom + "%" }}>
              {r ? (
                <Results
                  {...{ r, p, run, jump, busy, exam, refresh, path, X, T, L }}
                />
              ) : (
                !busy && (
                  <div className="empty">
                    Nhấn Ctrl + Enter để chạy 3 ví dụ.
                  </div>
                )
              )}
            </div>
          )}
        </article>
      </div>
      {diff && (
        <div className="modal">
          <button disabled={!diffReady} onClick={() => D(null)}>
            Đóng
          </button>{" "}
          Đã sửa {diff.fixed.join(", ")} · Sai lại {diff.lost.join(", ")}
          <DiffEditor
            keepCurrentOriginalModel
            keepCurrentModifiedModel
            onMount={(editor) => {
              const models = editor.getModel();
              const ready = () => setDiffReady(true);
              if (editor.getLineChanges() !== null) ready();
              const changed = editor.onDidUpdateDiff(ready);
              const fallback = window.setTimeout(ready, 2000);
              editor.onDidDispose(() => {
                changed.dispose();
                window.clearTimeout(fallback);
              });
              editor.onDidDispose(() =>
                queueMicrotask(() => {
                  models?.original.dispose();
                  models?.modified.dispose();
                }),
              );
            }}
            original={diff.a.code}
            modified={diff.b.code}
            theme={theme}
            language="python"
            height="85%"
            options={{ readOnly: true, renderGutterMenu: false }}
          />
        </div>
      )}
    </div>
  );
}
