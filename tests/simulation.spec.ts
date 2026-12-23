import { test, expect } from "@playwright/test";
test("Mô phỏng đủ 47 bài trước khi xem lời giải", async ({ page, request }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const all = await (await request.get("/api/problems")).json();
  expect(all.length).toBe(47);
  await page.setViewportSize({ width: 1600, height: 1400 });
  await page.goto("/");
  for (const p of all) {
    await page.goto("/#" + p.id);
    await expect(page.locator("header")).toContainText(p.id);
    await page.getByRole("button", { name: "Mô phỏng", exact: true }).click();
    const walk = page.locator(".walk");
    await expect(walk.getByRole("img")).toBeVisible();
    const range = walk.getByRole("slider");
    await range.focus();
    await range.press("End");
    if (/^[GTDB]/.test(p.id))
      await expect(walk.getByText("Kết quả trả về")).toBeVisible();
    await walk.getByTitle("Reset", { exact: true }).click();
    await expect(range).toHaveValue("1");
    if (p.id === "G01") {
      await walk.getByRole("checkbox").check();
      await walk.getByRole("button", { name: "A", exact: true }).click();
      await expect(walk.getByText(/Đúng!/)).toBeVisible();
      await walk.getByRole("checkbox").uncheck();
      await walk.getByLabel("Ví dụ mô phỏng").selectOption("1");
      await expect(walk.getByText(/Khoảng cách từ 1/)).toBeVisible();
      await range.press("Home");
      await range.press("ArrowRight");
      await range.press("ArrowRight");
      await walk.getByRole("button", { name: /^3 ·/ }).click();
      await expect(walk.getByRole("status")).toContainText("Đỉnh 3");
      await walk.screenshot({ path: "docs/images/dijkstra.png" });
      await walk.getByText("Thay đổi dữ liệu mô phỏng").click();
      await walk
        .getByLabel("Dữ liệu mô phỏng")
        .fill("graph = {1: {2: 7}, 2: {}}\nstart = 1\nend = 2");
      await walk.getByText("Chạy lại mô phỏng").click();
      await expect(walk.getByLabel("Ví dụ mô phỏng")).toHaveValue("-2");
      await expect(walk.getByRole("img")).toBeVisible();
      await range.press("End");
      await expect(walk.locator("pre").first()).toHaveText("(7, [1, 2])");
    }
  }
  expect(errors).toEqual([]);
});
