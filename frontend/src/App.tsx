import { useEffect, useState } from "react";

type SystemStatus = {
  status: "ready";
  application: string;
  backend: string;
  database: string;
  schemaVersion: number;
  instanceId: string;
  initializedAt: string;
};

function isSystemStatus(value: unknown): value is SystemStatus {
  if (!value || typeof value !== "object") return false;
  const item = value as Record<string, unknown>;
  return (
    item.status === "ready" &&
    item.backend === "Spring Boot" &&
    item.database === "PostgreSQL" &&
    typeof item.application === "string" &&
    typeof item.instanceId === "string" &&
    typeof item.initializedAt === "string" &&
    Number.isInteger(item.schemaVersion)
  );
}

export default function App() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);
    let active = true;
    setLoading(true);
    setError("");
    setStatus(null);
    async function load() {
      try {
        const response = await fetch("/api/system", {
          signal: controller.signal,
          cache: "no-store",
        });
        if (!response.ok) throw new Error("Connection unavailable");
        const body: unknown = await response.json();
        if (!isSystemStatus(body)) throw new Error("Unexpected response");
        if (active) setStatus(body);
      } catch {
        if (active)
          setError(
            "Cannot reach the application database. Start PostgreSQL and the API, then try again.",
          );
      } finally {
        clearTimeout(timeout);
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
      clearTimeout(timeout);
      controller.abort();
    };
  }, [attempt]);

  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Invoice Review home">
          <span className="brand-mark" aria-hidden="true">
            ir
          </span>
          Invoice Review
        </a>
        <span className="local-label">LOCAL WORKSPACE</span>
      </header>
      <main>
        <div className="eyebrow">VALIDATION &amp; HUMAN REVIEW</div>
        <div className="intro">
          <div>
            <h1>
              A clear record.
              <br />
              <span>A considered decision.</span>
            </h1>
            <p>
              Read the invoice, check the evidence, and keep the reviewer in
              control.
            </p>
          </div>
          <span className="phase">Foundation · milestones 1–4</span>
        </div>
        <section className="connection" aria-labelledby="connection-title">
          <div className="section-heading">
            <div>
              <span className="eyebrow">APPLICATION CONNECTION</span>
              <h2 id="connection-title">The foundation is in place.</h2>
            </div>
            <button
              disabled={loading}
              onClick={() => setAttempt((value) => value + 1)}
            >
              {loading ? "Checking…" : "Check connection"}
            </button>
          </div>
          <div aria-live="polite" aria-busy={loading}>
            {loading && (
              <p className="status-message">Checking the API and database…</p>
            )}
            {error && (
              <p role="alert" className="error">
                {error}
              </p>
            )}
            {status && (
              <>
                <div className="status-grid">
                  <div>
                    <span className="label">Application API</span>
                    <strong>{status.backend}</strong>
                    <span className="connected">Connected</span>
                  </div>
                  <div>
                    <span className="label">Persistent storage</span>
                    <strong>{status.database}</strong>
                    <span className="connected">Connected</span>
                  </div>
                  <div>
                    <span className="label">Database schema</span>
                    <strong>Version {status.schemaVersion}</strong>
                    <span className="muted">Managed by Flyway</span>
                  </div>
                </div>
                <div className="instance">
                  <span className="label">Database instance</span>
                  <code data-testid="instance-id">{status.instanceId}</code>
                  <span className="muted">
                    Read from the database through the API.
                  </span>
                </div>
              </>
            )}
          </div>
        </section>
        <section className="next" aria-labelledby="next-title">
          <div>
            <span className="eyebrow">THE REVIEW WORKFLOW</span>
            <h2 id="next-title">Evidence at every step.</h2>
            <p>
              The design and evaluation protocol are documented. Invoice
              processing begins in milestone 5, after the first walkthrough.
            </p>
          </div>
          <ol>
            <li>
              <span>01</span>
              <div>
                <h3>Read the source</h3>
                <p>Inspect extracted fields beside the original document.</p>
              </div>
            </li>
            <li>
              <span>02</span>
              <div>
                <h3>Explain the differences</h3>
                <p>Compare the purchase order, quantities and exact amounts.</p>
              </div>
            </li>
            <li>
              <span>03</span>
              <div>
                <h3>Preserve the decision</h3>
                <p>Keep corrections, supporting evidence and review history.</p>
              </div>
            </li>
          </ol>
        </section>
        <aside className="scope">
          <strong>Current scope</strong>
          <p>
            This screen verifies the application connection. Uploads,
            extraction, accounts and invoice review are planned for later
            milestones. No invoices have been processed.
          </p>
        </aside>
      </main>
      <footer>
        <span>AI-Assisted Invoice Validation and Review System</span>
        <span>A discrepancy is a finding for review.</span>
      </footer>
    </div>
  );
}
