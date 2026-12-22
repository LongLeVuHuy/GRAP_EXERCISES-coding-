import { test, expect } from "@playwright/test";
test("Xem code sai, đổi biến, sửa lỗi và chạy lại", async ({
  page,
  request,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.setViewportSize({ width: 1600, height: 1200 });
  const before = (await (await request.get("/api/dashboard")).json()).history
    .length;
  await page.goto("/#T01");
  const btn = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  const paste = async (code: string) => {
    await page.locator(".monaco-editor .view-lines").first().click();
    await page.evaluate((s) => navigator.clipboard.writeText(s), code);
    await page.keyboard.press("Control+a");
    await page.keyboard.press("Control+v");
    await expect(
      page.getByText("Đã lưu", { exact: false }).first(),
    ).toBeVisible();
  };
  await paste(
    "def bfs(graph, start):\n    route = [start]\n    for v in graph[start]:\n        route.append(v)\n    return route",
  );
  await btn("Mô phỏng").click();
  await btn("Chạy code của tôi").click();
  const walk = page.locator(".walk");
  await expect(walk.locator(".trace-line")).toHaveText("route = [start]");
  await expect(page.locator(".running-line").first()).toBeVisible();
  await walk.getByLabel("Biến tô đỉnh").selectOption("route");
  const range = walk.getByRole("slider");
  await range.press("End");
  await expect(walk.locator("pre").first()).toHaveText("['A', 'C', 'B']");
  // Exit, return statement, then the final loop condition.
  for (let i = 0; i < 3; i++) await range.press("ArrowLeft");
  await expect(walk.locator(".trace-line")).toHaveText("route.append(v)");
  await expect(walk.locator(".trace-vars")).toContainText("route = ['A', 'C']");
  await walk.screenshot({ path: "docs/images/playback.png" });
  await paste(
    "def bfs(graph, start):\n    seen = {start}\n    return graph['oops']",
  );
  await expect(walk.getByText(/Code đã thay đổi/)).toBeVisible();
  await btn("Chạy lại code của tôi").click();
  await expect(walk.getByRole("alert")).toContainText("KeyError");
  await range.press("End");
  await expect(walk.locator(".trace-vars")).toContainText("seen = {'A'}");
  await btn("Lời giải mẫu").click();
  await expect(walk.getByText("Mô phỏng thuật toán tham khảo")).toBeVisible();
  await expect(walk.getByRole("slider")).toBeVisible();
  expect(
    (await (await request.get("/api/dashboard")).json()).history.length,
  ).toEqual(before);
  expect(errors).toEqual([]);
});
