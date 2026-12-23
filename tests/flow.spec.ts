import { test, expect } from "@playwright/test";
test("Docker, Monaco, persistence, graphs, custom, stress and exam", async ({
  page,
  request,
}) => {
  page.on("pageerror", (e) => {
    throw e;
  });
  page.on("response", (r) => {
    if (r.status() >= 400) console.log(r.status(), r.url());
  });
  const btn = (name) =>
    page.getByRole("button", { name, exact: true }).first().click();
  const paste = async (code) => {
    await page.locator(".monaco-editor .view-lines").first().click();
    await page.evaluate((s) => navigator.clipboard.writeText(s), code);
    await page.keyboard.press("Control+a");
    await page.keyboard.press("Control+v");
    await expect(
      page.getByText("Đã lưu", { exact: false }).first(),
    ).toBeVisible();
  };
  const prior = (
    await (await request.get("/api/dashboard")).json()
  ).history.filter((s) => s.pid === "G01").length;
  await page.goto("/");
  await page.evaluate(() => document.fonts.ready);
  await expect(page.locator("tbody tr")).toHaveCount(47);
  await page.screenshot({ path: "docs/images/library.png" });
  await page.getByText("G01", { exact: true }).click();
  await paste(
    "def dijkstra_shortest_path(graph, start, end):\n    return False",
  );
  await btn("Submit");
  await expect(page.locator(".result h1")).toHaveText("0/100");
  await page.locator(".result summary").first().click();
  await expect(page.getByText("Run This Test").first()).toBeVisible();
  await page.screenshot({ path: "docs/images/workspace.png" });
  await page.locator(".result").getByRole("button", { name: "Đồ thị" }).click();
  await expect(page.locator("canvas").first()).toBeVisible();
  for (const id of ["G01", "G08", "G11", "G16"]) {
    if (id !== "G01") await page.goto("/#" + id);
    await expect(page.locator("header")).toContainText(id);
    const solution = await (
      await request.post("/api/problems/" + id + "/solution")
    ).json();
    await expect(page.locator(".view-lines").first()).toContainText("def");
    await paste(solution);
    await btn("Submit");
    await expect(page.locator(".result h1")).toHaveText("100/100");
    if (id === "G01") {
      await page.reload();
      await expect(page.locator(".view-lines").first()).toContainText(
        "distances",
      );
      await btn("Lịch sử");
      await expect(page.locator("article:first-child details")).toHaveCount(
        prior + 2,
      );
      await btn("Custom Test");
      await btn("Run Custom Test");
      await expect(page.locator(".result h1")).toHaveText("AC");
      await btn("Stress Test");
      await expect(page.locator(".result summary")).toHaveCount(100);
      await btn("Lịch sử");
      const selected = page.locator("article:first-child details input");
      await selected.nth(0).check();
      await selected.nth(1).check();
      await btn("So sánh 2 lần nộp");
      await expect(page.locator(".modal")).toBeVisible();
      await expect(page.locator(".modal .monaco-diff-editor")).toBeVisible();
      await btn("Đóng");
    }
  }
  await page.goto("/");
  await btn("Thi thử");
  await btn("Tự chọn");
  await page.getByText("G01 · Dijkstra Shortest Path").click();
  await btn("Bắt đầu thi");
  await expect(page.locator(".monaco-editor").first()).toBeVisible();
  await page.reload();
  await expect(page.getByText("Gợi ý", { exact: true })).toHaveCount(0);
  await expect(page.locator(".view-lines").first()).toContainText("def");
  await paste(
    "def dijkstra_shortest_path(graph, start, end):\n    return False",
  );
  await btn("Run Code");
  await expect(page.locator(".result summary")).toHaveCount(3);
  page.once("dialog", (d) => d.accept());
  await btn("Nộp bài thi");
  await expect(page.getByText(/0.00\/10/).first()).toBeVisible();
});

test("Visual editor, dashboard, saved history and settings", async ({
  page,
}) => {
  await page.setViewportSize({ width: 2560, height: 1600 });
  await page.goto("/");
  const button = (name) =>
    page.getByRole("button", { name, exact: true }).first();
  await page.getByText("G01", { exact: true }).click();
  await button("Custom Test").click();
  await button("Visual Mode").click();
  const canvas = page.locator(".canvas").first();
  await canvas.scrollIntoViewIfNeeded();
  const b = (await canvas.boundingBox())!;
  await page.mouse.click(b.x + 80, b.y + 100);
  await expect(
    page.locator("article:first-child textarea").first(),
  ).toHaveValue(/2: \{\}/);
  await canvas.screenshot({ path: "test-results/visual.png" });
  page.once("dialog", (d) => d.accept("7"));
  await page.mouse.move(b.x + b.width / 2, b.y + 55);
  await page.mouse.down();
  await page.mouse.move(b.x + b.width / 2 - 115, b.y + 255, { steps: 20 });
  await page.mouse.up();
  await expect(
    page.locator("article:first-child textarea").first(),
  ).toHaveValue(/2: 7/);
  await button("Tạo đáp án").click();
  await expect(page.locator("article:first-child pre").first()).toContainText(
    "inf",
  );
  await button("Lưu test").click();
  await expect(page.getByText("Test đã lưu 1")).toBeVisible();
  await button("Gợi ý").click();
  page.once("dialog", (d) => d.dismiss());
  await button("Xem lời giải").click();
  await expect(
    page
      .locator("article:first-child")
      .getByText("def distances", { exact: false }),
  ).toHaveCount(0);
  await button("Bài sau").click();
  await expect(page.locator("header")).toContainText("G02");
  await button("Format Code").click();
  await button("GraphJudge").click();
  await button("Tổng quan").click();
  await expect(page.locator(".heat div")).toHaveCount(365);
  await button("Lịch sử").click();
  await expect(page.locator("h1")).toContainText("Lịch sử");
  await button("Cài đặt").click();
  await expect(page.getByRole("checkbox")).toHaveCount(47);
  await button("Đổi giao diện").click();
  await expect(page.locator(".app")).toHaveClass(/light/);
});
