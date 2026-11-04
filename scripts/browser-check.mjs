import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { chromium } from "@playwright/test";

const origin = "http://127.0.0.1:5175";
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
try {
  await mkdir(".local/browser", { recursive: true });
  const response = await page.request.get(`${origin}/api/system`);
  assert.equal(response.status(), 200);
  const status = await response.json();
  assert.equal(status.schemaVersion, 1);
  for (const width of [390, 900, 1366]) {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto(origin);
    await page.getByText(status.instanceId, { exact: true }).waitFor();
    assert.equal(await page.getByText("Connected", { exact: true }).count(), 2);
    assert.equal(
      await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth,
      ),
      false,
    );
    await page.screenshot({
      path: `.local/browser/foundation-${width}.png`,
      fullPage: true,
    });
  }
  await page.route("**/api/system", (route) =>
    route.fulfill({ status: 503, json: { code: "DATABASE_UNAVAILABLE" } }),
  );
  await page.getByRole("button", { name: "Check connection" }).click();
  await page.getByRole("alert").waitFor();
  assert.equal(await page.getByText("Connected", { exact: true }).count(), 0);
  await page.unroute("**/api/system");
  await page.getByRole("button", { name: "Check connection" }).focus();
  await page.keyboard.press("Enter");
  await page.getByText(status.instanceId, { exact: true }).waitFor();
  assert.deepEqual(errors, []);
  console.log(
    "PASS: browser -> API -> PostgreSQL, 3 widths, error/retry and keyboard activation",
  );
} finally {
  await browser.close();
}
