import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import App from "./App";

const status = {
  status: "ready",
  application: "Invoice Validation and Review System",
  backend: "Spring Boot",
  database: "PostgreSQL",
  schemaVersion: 1,
  instanceId: "known-db-id",
  initializedAt: "2026-11-04T00:00:00Z",
};
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("shows database-backed identity after loading", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({ ok: true, json: async () => status }),
  );
  render(<App />);
  expect(screen.getByText("Checking the API and database…")).toBeTruthy();
  expect(await screen.findByText("known-db-id")).toBeTruthy();
  expect(screen.getByText("Version 1")).toBeTruthy();
});

it("shows a recoverable error and retries without showing stale success", async () => {
  const fetch = vi
    .fn()
    .mockResolvedValueOnce({ ok: false })
    .mockResolvedValueOnce({ ok: true, json: async () => status });
  vi.stubGlobal("fetch", fetch);
  render(<App />);
  expect(await screen.findByRole("alert")).toBeTruthy();
  expect(screen.queryByText("Connected")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Check connection" }));
  expect(await screen.findByText("known-db-id")).toBeTruthy();
  expect(screen.queryByRole("alert")).toBeNull();
});

it("rejects malformed success responses", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue({ ok: true, json: async () => ({ status: "ready" }) }),
  );
  render(<App />);
  expect(await screen.findByRole("alert")).toBeTruthy();
  expect(screen.queryByText("Connected")).toBeNull();
});
