import { test, expect } from "@playwright/test";

test("Đề tổng hợp, chấm đủ 5 câu và xem lại biến thể", async ({
  page,
  request,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const btn = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await page.goto("/");
  await btn("Thi thử").click();
  await expect(page.locator(".exam-plan tbody tr")).toHaveCount(5);
  await expect(page.locator(".exam-plan tbody td:last-child")).toHaveText([
    "2.5",
    "2.5",
    "2.0",
    "1.5",
    "1.5",
  ]);
  await expect(page.locator(".exam-plan tfoot")).toContainText("10.0");
  await page
    .locator("main .card")
    .first()
    .screenshot({ path: "docs/images/mock.png" });
  await btn("Tự chọn").click();
  const picks = page.locator("main input[type=checkbox]");
  for (let i = 0; i < 5; i++) await picks.nth(i).check();
  await expect(picks.nth(5)).toBeDisabled();
  await btn("Đề tổng hợp").click();
  await btn("Bắt đầu thi").click();
  await expect(page.locator("header")).toContainText("Câu 1/5");
  const exam = (await (await request.get("/api/health")).json()).exam;
  expect(exam.ids).toHaveLength(5);
  expect(exam.points).toEqual([2.5, 2.5, 2, 1.5, 1.5]);
  await expect(page.locator("header")).toContainText("2.5 điểm");
  await page.locator("header select").selectOption(exam.ids[4]);
  await page.reload();
  await expect(page.locator("header")).toContainText("Câu 5/5");
  await expect(btn("Mô phỏng")).toHaveCount(0);
  await expect(page.locator(".view-lines").first()).toContainText("def");
  page.once("dialog", (d) => d.accept());
  await btn("Nộp bài thi").click();
  const score = page
    .getByRole("button", { name: new RegExp(exam.ids[4] + " ·") })
    .first();
  await expect(score).toBeVisible({ timeout: 45000 });
  await expect(score).toContainText("0 / 1.5 điểm");
  await score.click();
  await expect(page.locator("header")).toContainText(exam.ids[4]);
  await btn("Mô phỏng").click();
  await expect(page.locator(".walk").getByRole("slider")).toBeVisible();
  expect(errors).toEqual([]);
});
