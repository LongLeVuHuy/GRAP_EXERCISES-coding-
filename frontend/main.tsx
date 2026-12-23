import React, { useState as use, useEffect } from "react";
import {
  Network,
  BookOpen,
  ChartNoAxesCombined,
  Timer,
  History,
  Settings,
  Sun,
  Moon,
  Shuffle,
  Star,
  Search,
  Circle,
  CircleCheck,
  CircleDashed,
  CircleDot,
  ChevronRight,
  PanelLeft,
  Box,
  ArrowRight,
  Play,
  CalendarDays,
} from "lucide-react";
import {
  LineChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";
import {
  api,
  date,
  duration,
  groups,
  percent,
  Bar,
  Select,
  download,
} from "./ui";
import { createRoot } from "react-dom/client";
import Workspace from "./Workspace";
import "@fontsource/inter/400.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";
import "@fontsource/jetbrains-mono/400.css";
import "./style.css";
const pages = ["Kho bài tập", "Tổng quan", "Thi thử", "Lịch sử", "Cài đặt"];
const icons = [BookOpen, ChartNoAxesCombined, Timer, History, Settings];
const states = ["Not Started", "Attempted", "Partial", "Accepted"];
const statuses = [Circle, CircleDashed, CircleDot, CircleCheck];
const def = {
  stress: [],
  history: [],
  options: {},
  sessions: {},
  custom: [],
  exams: [],
};
function App() {
  const [page, go] = use(
      decodeURIComponent(location.hash.slice(1)) || pages[0],
    ),
    [list, set] = use<any[]>([]),
    [data, put] = use<any>(def),
    [health, H] = use<any>({}),
    [light, L] = use(localStorage.theme === "light"),
    [hide, fold] = use(false),
    [err, E] = use(""),
    [record, R] = use<any>(null);
  const exam = health.exam;
  function nav(p, s = null) {
    R(s);
    go(p);
    location.hash = p;
  }
  async function refresh() {
    const h = await api("health");
    H(h);
    set(await api("problems"));
    if (h.exam) {
      put(def);
      if (!h.exam.ids.includes(page)) nav(h.exam.ids[0]);
    } else put(await api("dashboard"));
  }
  useEffect(() => {
    refresh();
    window.onhashchange = () =>
      go(decodeURIComponent(location.hash.slice(1)) || pages[0]);
    window.onunhandledrejection = (e) => {
      E(String(e.reason));
      setTimeout(() => E(""), 6000);
    };
  }, []);
  useEffect(() => {
    if (!exam) return;
    const i = setInterval(async () => {
      const x = await api("exams/" + exam.id);
      if (x.state === "finished") {
        nav(pages[2]);
        location.reload();
      } else H({ ...health, exam: x });
    }, 1000);
    return () => clearInterval(i);
  }, [exam?.id]);
  async function opt(id, obj) {
    let v = { ...data.options[id], ...obj };
    put({ ...data, options: { ...data.options, [id]: v } });
    await api("options/" + id, v, "PUT");
  }
  const ps = [
    ...list,
    ...(exam ? [] : (data.review || []).filter((x) => x.id === page)),
  ].map((p) => {
    const h = data.history.filter((s) => s.pid === p.id),
      best = Math.max(0, ...h.map((s) => s.score));
    return {
      ...p,
      h,
      best,
      status: !h.length ? 0 : best === 100 ? 3 : best ? 2 : 1,
      ...data.options[p.id],
    };
  });
  const p = ps.find((x) => x.id === page);
  const pending = React.useRef(Promise.resolve());
  const props = {
    pending,
    ps,
    data,
    p,
    nav,
    refresh,
    opt,
    exam,
    record,
    light,
  };
  return (
    <div className={"app " + (light ? "light" : "")}>
      {err && <aside onClick={() => E("")}>{err}</aside>}
      {!p && !exam && !hide && (
        <nav>
          <h2>
            <Network className="logo" />
            GraphJudge
          </h2>
          <small>KHÔNG GIAN HỌC</small>
          {pages.map((x, i) => {
            const Icon = icons[i];
            return (
              <button
                key={x}
                className={page === x ? "active" : ""}
                onClick={() => nav(x)}
              >
                <Icon />
                {x}
              </button>
            );
          })}
          <div className="grow" />
          <div className="card">
            <b>Tiến độ ôn tập</b>
            <Bar a={ps.filter((x) => x.status === 3).length} b={ps.length} />
            {ps.filter((x) => x.status === 3).length} / {ps.length} bài hoàn
            thành
          </div>
          <hr />
          <div className="row">
            <div className="avatar">LT</div>
            <div>
              <b>Luyện tập cá nhân</b>
              <br />
              HCMUS · MTH00058
            </div>
          </div>
        </nav>
      )}
      <main>
        <header>
          {p ? (
            <>
              <button disabled={!!exam} onClick={() => nav(pages[0])}>
                <Network className="blue" />
                GraphJudge
              </button>
              <ChevronRight />
              <b>
                {p.id} · {p.title}
              </b>
            </>
          ) : (
            <>
              <button onClick={() => fold(!hide)}>
                <PanelLeft />
              </button>
              Lý thuyết đồ thị <ChevronRight />
              <b>{page}</b>
            </>
          )}
          <div className="grow" />
          {exam && (
            <>
              {exam.mode === "mock" && (
                <span>
                  Câu {exam.ids.indexOf(page) + 1}/5 ·{" "}
                  {exam.ids.indexOf(page) < 2 ? "Ôn tập" : "Biến thể"}
                  {exam.points &&
                    " · " +
                      exam.points[exam.ids.indexOf(page)]?.toFixed(1) +
                      " điểm"}
                </span>
              )}
              <Select value={page} list={exam.ids} set={nav} />
              <b className="amber">
                {exam.state === "running"
                  ? duration(
                      Math.max(0, Math.ceil(exam.end - Date.now() / 1000)),
                    )
                  : exam.state === "JE"
                    ? "Lỗi Docker"
                    : "Đang chấm…"}
              </b>
              <button
                disabled={exam.state === "grading"}
                onClick={async () => {
                  if (confirm("Kết thúc và chấm tất cả bài?")) {
                    await pending.current;
                    await api("exams/" + exam.id + "/finish", {});
                  }
                }}
              >
                {exam.state === "JE" ? "Chấm lại" : "Nộp bài thi"}
              </button>
            </>
          )}
          <span className={health.docker ? "green" : "amber"}>
            {health.docker ? "● Docker sẵn sàng" : "Mở Docker Desktop"}
          </span>
          <button
            title="Đổi giao diện"
            onClick={() => {
              localStorage.theme = light ? "dark" : "light";
              L(!light);
            }}
          >
            {light ? <Moon /> : <Sun />}
          </button>
        </header>
        {p ? (
          <Workspace key={(exam?.id || "") + page} {...props} />
        ) : (
          !exam && (
            <section className="page">
              {page === pages[0] ? (
                <Library {...props} />
              ) : page === pages[1] ? (
                <Stats {...props} />
              ) : page === pages[2] ? (
                <Exams {...props} />
              ) : page === pages[3] ? (
                <HistoryList {...props} />
              ) : (
                <SettingsPage {...props} />
              )}
            </section>
          )
        )}
      </main>
    </div>
  );
}
function Library({ ps, nav, opt }: any) {
  const [q, Q] = use(""),
    [g, G] = use(""),
    [d, D] = use(""),
    [s, S] = use(""),
    [star, F] = use(false),
    [sort, T] = use(0);
  const shown = ps
    .filter(
      (x) =>
        (!star || x.star) &&
        (!g || x.group === g) &&
        (!d || x.difficulty === d) &&
        (!s || states[x.status] === s) &&
        (x.id + " " + x.title).toLowerCase().includes(q.toLowerCase()),
    )
    .sort((a, b) => sort * (a.best - b.best));
  return (
    <>
      <div className="row">
        <div>
          <h1>Kho bài tập</h1>Chọn một bài để bắt đầu luyện thuật toán đồ thị.
        </div>
        <div className="grow" />
        <button
          className="primary"
          disabled={!shown.length}
          onClick={() =>
            nav(shown[Math.floor(Math.random() * shown.length)].id)
          }
        >
          <Shuffle />
          Bài ngẫu nhiên
        </button>
      </div>
      <div className="grid4 topics">
        {groups.map((name, i) => {
          const f = ps.filter((p) => p.group === name);
          return (
            <button
              key={name}
              className={"card topic t" + i + (g === name ? " chosen" : "")}
              onClick={() => G(g === name ? "" : name)}
            >
              <GraphIcon i={i} />
              <div>
                <b>{name}</b>
                <div>
                  {f.filter((x) => x.status === 3).length} / {f.length} bài hoàn
                  thành
                </div>
              </div>
            </button>
          );
        })}
      </div>
      <div className="row filters">
        <label className="row grow">
          <Search />
          <input
            placeholder="Tìm theo tên hoặc ID…"
            value={q}
            onChange={(e) => Q(e.target.value)}
          />
        </label>
        <Select label="Thuật toán" list={groups} value={g} set={G} />
        <Select
          label="Độ khó"
          list={["Dễ", "Trung bình", "Khó"]}
          value={d}
          set={D}
        />
        <Select label="Trạng thái" list={states} value={s} set={S} />
        <button className={star ? "amber" : ""} onClick={() => F(!star)}>
          <Star />
          Cần ôn
        </button>
      </div>
      <div className="table">
        <table>
          <thead>
            <tr>
              {[
                "Trạng thái",
                "ID",
                "Tên bài",
                "Thuật toán",
                "Độ khó",
                "Điểm " + (sort === 1 ? "↑" : sort === -1 ? "↓" : "↕"),
                "Số lần nộp",
                "Lần gần nhất",
                "",
              ].map((x, i) => (
                <th key={x} onClick={() => i === 5 && T(sort === -1 ? 1 : -1)}>
                  {x}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {shown.map((x) => {
              let Icon = statuses[x.status];
              return (
                <tr key={x.id} onClick={() => nav(x.id)}>
                  <td title={states[x.status]}>
                    <Icon
                      className={["muted", "blue", "amber", "green"][x.status]}
                    />
                  </td>
                  <td>{x.id}</td>
                  <td>
                    <b>{x.title}</b>
                  </td>
                  <td>
                    <span className={"tag t" + groups.indexOf(x.group)}>
                      {x.group}
                    </span>
                  </td>
                  <td
                    className={
                      x.difficulty === "Dễ"
                        ? "green"
                        : x.difficulty === "Khó"
                          ? "red"
                          : "amber"
                    }
                  >
                    {x.difficulty}
                  </td>
                  <td>{x.h.length ? x.best : "—"}</td>
                  <td>{x.h.length}</td>
                  <td>{x.h.length ? date(x.h[0].time) : "—"}</td>
                  <td>
                    <button
                      title="Đánh dấu"
                      onClick={(e) => {
                        e.stopPropagation();
                        opt(x.id, { star: !x.star });
                      }}
                    >
                      <Star
                        className={x.star ? "amber" : ""}
                        fill={x.star ? "currentColor" : "none"}
                      />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {!shown.length && <p>Không có bài phù hợp.</p>}
      </div>
    </>
  );
}
function GraphIcon({ i }) {
  const nodes = [
    [6, 24],
    [20, 6],
    [25, 38],
    [43, 16],
    [51, 39],
  ];
  return (
    <svg viewBox="0 0 58 48">
      {nodes.map(([x, y], j) =>
        nodes
          .slice(j + 1)
          .map(([a, b], k) => (
            <line
              key={j + "-" + k}
              x1={x}
              y1={y}
              x2={a}
              y2={b}
              stroke="currentColor"
              opacity={
                ["0147", "0359", "0269", "12458"][i % 4].includes(
                  String([0, 4, 7, 9][j] + k),
                )
                  ? 1
                  : 0.22
              }
              strokeWidth="2"
            />
          )),
      )}
      {nodes.map(([x, y]) => (
        <circle key={x} cx={x} cy={y} r="4" fill="currentColor" />
      ))}
    </svg>
  );
}
function Stats({ ps, data, nav }: any) {
  const h = data.history,
    n = h.length,
    sum = (f) => h.reduce((a, s) => a + f(s), 0),
    ac = ps.filter((p) => p.status === 3).length,
    blank = ps.filter((p) => !p.status).length;
  const days = Array.from({ length: 365 }, (_, i) => {
    const t = new Date();
    t.setDate(t.getDate() - i);
    return {
      date: t.toLocaleDateString("sv-SE"),
      n: h.filter(
        (s) => new Date(s.time * 1000).toDateString() === t.toDateString(),
      ).length,
    };
  });
  const errors: any = {};
  const topics: any = {};
  for (const p of ps)
    for (const s of p.h.slice(0, 5))
      for (const x of s.analytics || [])
        for (const tag of x.tags) {
          let t = (topics[p.id + tag] ??= { tag, id: p.id, n: 0, bad: 0 });
          t.n++;
          if (!x.ok) t.bad++;
        }
  for (const s of h)
    for (const e of s.errors.length ? s.errors : s.status === "AC" ? [] : [s])
      errors[e.status] = (errors[e.status] || 0) + 1;
  const edge = (i) => sum((s) => s.groups["Edge Cases"]?.[i] || 0);
  return (
    <>
      <h1>Tổng quan</h1>
      <div className="grid4">
        {Object.entries({
          "Hoàn thành": ac + " / " + ps.length,
          "Đang làm": ps.length - blank - ac,
          "Chưa làm": blank,
          "Trung bình": n ? (sum((s) => s.score) / n).toFixed(1) : "—",
          "Test đúng": percent(
            sum((s) => s.passed),
            sum((s) => s.passed + s.failed),
          ),
          "Lần nộp": n,
          "Thời gian": duration(
            Object.values<number>(data.sessions).reduce((a, b) => a + b, 0),
          ),
          "Chuỗi ngày":
            days.findIndex((x) => !x.n) === -1
              ? 365
              : days.findIndex((x) => !x.n),
        }).map(([k, v]) => (
          <div key={k} className="card">
            {k}
            <h2>{v}</h2>
          </div>
        ))}
      </div>
      {n > 0 && (
        <button onClick={() => nav(h[0].pid)}>
          Gần nhất · {h[0].pid}
          <ArrowRight />
        </button>
      )}
      <div className="grid2">
        <div className="card">
          <h3>Điểm theo lần nộp</h3>
          <ResponsiveContainer width="100%" height={190}>
            <LineChart data={[...h].reverse()}>
              <CartesianGrid stroke="#334155" />
              <YAxis domain={[0, 100]} />
              <XAxis dataKey="time" tickFormatter={date} />
              <Tooltip labelFormatter={date} />
              <Line stroke="#3b82f6" dataKey="score" />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h3>Điểm tốt nhất trung bình</h3>
          {groups.map((g) => {
            const f = ps.filter((p) => p.group === g),
              a = f.reduce((a, x) => a + x.best, 0);
            return (
              <div key={g}>
                {g} · {percent(a, f.length * 100)}
                <Bar a={a} b={f.length * 100} />
              </div>
            );
          })}
          Edge Cases · {percent(edge(0), edge(1))}
          <Bar a={edge(0)} b={edge(1)} />
        </div>
        <div className="card">
          <h3>Hoạt động trong 1 năm</h3>
          <div className="heat">
            {days.reverse().map((x) => (
              <div
                key={x.date}
                title={x.date + " · " + x.n}
                style={{
                  background: x.n
                    ? "rgba(34,197,94," + Math.min(1, 0.35 + x.n * 0.15) + ")"
                    : "var(--line)",
                }}
              />
            ))}
          </div>
        </div>
        <div className="card">
          <h3>Phân bố lỗi</h3>
          {!Object.keys(errors).length && "Chưa ghi nhận lỗi."}
          {Object.keys(errors).map((k) => (
            <div key={k}>
              {k} · {errors[k]}
              <Bar
                a={errors[k]}
                b={Object.values<number>(errors).reduce((a, b) => a + b, 0)}
              />
            </div>
          ))}
        </div>
      </div>
      <h3>Gợi ý ôn tập</h3>
      <p>
        Thống kê theo đặc điểm testcase trong tối đa 5 lần nộp gần đây mỗi bài.
        Một test có thể thuộc nhiều nhóm.
      </p>
      {Object.values<any>(topics)
        .filter((t) => t.bad)
        .sort((a, b) => b.bad - a.bad)
        .slice(0, 6)
        .map((t) => (
          <button key={t.id + t.tag} onClick={() => nav(t.id)}>
            {t.id} · {t.tag} · Sai {t.bad}/{t.n} test
          </button>
        ))}
      <h3>Test cần xem lại</h3>
      {ps.map((p) => {
        const f = p.h.slice(0, 5),
          bad = f.flatMap((s) => s.errors),
          names = bad.map((e) => e.name),
          top = names.sort(
            (a, b) =>
              names.filter((n) => n === b).length -
              names.filter((n) => n === a).length,
          )[0];
        return (
          top && (
            <button key={p.id} onClick={() => nav(p.id)}>
              {p.id} · {top} — {names.filter((n) => n === top).length} lỗi trong{" "}
              {f.length} lần nộp gần nhất
            </button>
          )
        );
      })}
    </>
  );
}
function Exams({ ps, data, nav }: any) {
  const [group, G] = use(""),
    [ids, I] = use<string[]>([]),
    [mock, mode] = use(true),
    [minutes, M] = use("90"),
    [count, C] = use("1");
  const f = ps.filter((p) => !group || group === p.group);
  return (
    <>
      <h1>Thi thử</h1>
      <div className="card">
        <div className="row">
          <button
            className={mock ? "primary" : ""}
            aria-pressed={mock}
            onClick={() => mode(true)}
          >
            Đề tổng hợp
          </button>
          <button
            className={!mock ? "primary" : ""}
            aria-pressed={!mock}
            onClick={() => mode(false)}
          >
            Tự chọn
          </button>
        </div>
        {mock ? (
          <>
            <h2 className="exam-title">5 câu tăng dần độ khó</h2>
            <div className="table">
              <table className="exam-plan">
                <thead>
                  <tr>
                    <th>Câu</th>
                    <th>Nội dung</th>
                    <th>Độ khó</th>
                    <th>Điểm</th>
                  </tr>
                </thead>
                <tbody>
                  {data.examPlan?.map((row, i) => (
                    <tr key={row.topic}>
                      <td>{i + 1}</td>
                      <td>{row.topic}</td>
                      <td>{row.difficulty}</td>
                      <td>{row.points.toFixed(1)}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan={3}>Tổng điểm</td>
                    <td>
                      {data.examPlan
                        ?.reduce((sum, row) => sum + row.points, 0)
                        .toFixed(1)}
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <p>
              Câu 1 và 2 lấy nguyên đề từ kho ôn tập. Câu 3 đến 5 là biến thể.
              Mỗi câu được tính điểm theo tỉ lệ test đúng.
            </p>
            <p>
              Trong giờ thi chỉ được chạy ba ví dụ. Hết giờ, hệ thống tự nộp bản
              nháp.
            </p>
          </>
        ) : (
          <h3>
            Chọn tối đa 5 bài hoặc để trống để bốc ngẫu nhiên · {ids.length}/5
          </h3>
        )}
        <div className="row">
          {!mock && (
            <Select
              label="Mọi nhóm"
              list={groups}
              value={group}
              set={(v) => {
                G(v);
                I([]);
                C("1");
              }}
            />
          )}
          <Select list={[30, 45, 60, 90, 120]} value={minutes} set={M} /> phút{" "}
          {!mock && !ids.length && (
            <>
              <Select
                list={f.slice(0, 5).map((_, i) => i + 1)}
                value={count}
                set={C}
              />{" "}
              bài
            </>
          )}
          <button
            className="primary"
            onClick={async () => {
              let e = await api("exams", {
                mode: mock ? "mock" : "custom",
                group: mock ? "" : group,
                ids: mock ? [] : ids,
                minutes: +minutes,
                count: mock ? 5 : +count,
              });
              nav(e.ids[0]);
              location.reload();
            }}
          >
            Bắt đầu thi
          </button>
        </div>
        <div className="grid2">
          {!mock &&
            f.map((p) => (
              <label key={p.id}>
                <input
                  type="checkbox"
                  disabled={ids.length >= 5 && !ids.includes(p.id)}
                  checked={ids.includes(p.id)}
                  onChange={(e) =>
                    I(
                      e.target.checked
                        ? [...ids, p.id]
                        : ids.filter((x) => x !== p.id),
                    )
                  }
                />{" "}
                {p.id} · {p.title}
              </label>
            ))}
        </div>
      </div>
      {[...data.exams].reverse().map((e) => {
        const f = data.history
            .filter((s) => s.exam === e.id)
            .sort((a, b) => e.ids.indexOf(a.pid) - e.ids.indexOf(b.pid)),
          avg = f.reduce((a, s) => a + s.score, 0) / Math.max(1, f.length);
        return (
          <div className="card" key={e.id}>
            <h3>
              {e.mode === "mock" ? "Đề tổng hợp" : "Tự chọn"} · {date(e.end)} ·{" "}
              {e.total != null
                ? e.total.toFixed(3).replace(/(\.\d\d)0$/, "$1") + "/10"
                : avg.toFixed(1) + "/100 · " + (avg / 10).toFixed(2) + "/10"}
            </h3>
            {f.map((s) => (
              <button key={s.id} onClick={() => nav(s.pid, s)}>
                {s.pid} ·{" "}
                {e.earned
                  ? e.earned[s.pid] +
                    " / " +
                    e.points[e.ids.indexOf(s.pid)].toFixed(1)
                  : s.score}{" "}
                điểm ·{" "}
                {duration(
                  Object.keys(data.sessions)
                    .filter((k) => k.startsWith(e.id + s.pid))
                    .reduce((a, k) => a + data.sessions[k], 0),
                )}{" "}
                {s.failed
                  ? "Cần ôn " +
                    (ps.find((x) => x.id === s.pid)?.group ||
                      data.review?.find((x) => x.id === s.pid)?.title ||
                      s.pid)
                  : ""}
              </button>
            ))}
          </div>
        );
      })}
    </>
  );
}
function HistoryList({ data, nav }: any) {
  return (
    <>
      <h1>Lịch sử nộp bài</h1>
      <button
        onClick={async () =>
          download(
            await Promise.all(
              (await api("submissions")).map(async (s) => ({
                ...s,
                results: await api("submissions/" + s.id + "/results"),
              })),
            ),
            "history",
          )
        }
      >
        Xuất JSON
      </button>
      {!data.history.length && !data.stress.length && <p>Chưa nộp bài nào.</p>}
      {[...data.history, ...data.stress]
        .sort((a, b) => b.time - a.time)
        .map((s) => (
          <button className="wide" key={s.id} onClick={() => nav(s.pid, s)}>
            {date(s.time)} · {s.pid} · {s.status} ·{" "}
            {s.mode === "submit"
              ? s.score + "/100"
              : "Stress · " + s.passed + "/" + (s.failed + s.passed)}{" "}
            <ChevronRight />
          </button>
        ))}
    </>
  );
}
function SettingsPage({ ps, opt }: any) {
  return (
    <>
      <h1>Cài đặt</h1>
      <div className="card">
        <h3>Dữ liệu cục bộ</h3>
        <button
          onClick={async () => download(await api("backup"), "GraphJudge")}
        >
          Sao lưu JSON
        </button>
        <p>Khôi phục từ bản sao lưu</p>
        <input
          type="file"
          accept=".json"
          onChange={async (e) => {
            const f = e.target.files?.[0];
            if (f && confirm("Thay thế toàn bộ dữ liệu luyện tập hiện tại?")) {
              await api("restore", JSON.parse(await f.text()));
              location.reload();
            }
          }}
        />
      </div>
      <h3>Ngắt dòng trong editor</h3>
      <div className="grid2">
        {ps.map((p) => (
          <label key={p.id}>
            <input
              type="checkbox"
              checked={!!p.wrap}
              onChange={(e) => opt(p.id, { wrap: e.target.checked })}
            />{" "}
            {p.id} · {p.title}
          </label>
        ))}
      </div>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
