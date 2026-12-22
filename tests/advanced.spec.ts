import { test, expect } from "@playwright/test";

test("27 bài, ba nhóm mới, ẩn dữ liệu và mô phỏng", async ({
  page,
  request,
}) => {
  page.on("pageerror", (e) => {
    throw e;
  });
  await page.setViewportSize({ width: 1600, height: 1000 });
  const btn = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await page.goto("/");
  await expect(page.locator("tbody tr")).toHaveCount(27);
  await page.locator(".topic").filter({ hasText: "Euler & Hamilton" }).click();
  await expect(page.locator("tbody tr")).toHaveCount(5);
  await page.getByText("EH01", { exact: true }).click();
  for (const id of ["EH01", "EH04", "EH05", "MST02", "MST03", "MF03"]) {
    await page.goto("/#" + id);
    await expect(page.locator("header")).toContainText(id);
    const code = await (
      await request.post("/api/problems/" + id + "/solution")
    ).json();
    const editor = page.locator(".monaco-editor .view-lines").first();
    await expect(editor).toContainText("def");
    await editor.click();
    await page.evaluate((s) => navigator.clipboard.writeText(s), code);
    await page.keyboard.press("Control+a");
    await page.keyboard.press("Control+v");
    await btn("Submit").click();
    await expect(page.locator(".result h1")).toHaveText("100/100");
    const rows = page.locator(".result summary");
    await expect(rows).toHaveCount(100);
    await rows.nth(35).click();
    await expect(page.getByText(/Ca ẩn chỉ công bố/)).toBeVisible();
    await btn("Gợi ý").click();
    page.once("dialog", (d) => d.accept());
    await btn("Xem lời giải").click();
    await page.getByTitle("Next Step", { exact: true }).click();
    await expect(page.getByText(/Bước 2\//)).toBeVisible();
    await page.getByTitle("Previous Step", { exact: true }).click();
    await page.getByTitle("Auto Play").click();
    await page.getByTitle("Pause").click();
    await page.getByTitle("Reset", { exact: true }).click();
    if (id === "MF03") {
      await page.getByTitle("Next Step", { exact: true }).click();
      await page.locator(".result").evaluate((el) => (el.scrollTop = 0));
      await page
        .locator("article:first-child .scroll")
        .evaluate((el) => (el.scrollTop = el.scrollHeight));
      await page
        .locator("article:first-child section")
        .screenshot({ path: "docs/images/dry-run.png" });
    }
  }
});
