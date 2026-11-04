# Walkthrough 1: milestones 1-4

Date: 2026-11-04. This is the teaching checkpoint before milestone 5. It explains the implemented foundation and the documented boundaries; it does not demonstrate implemented invoice processing.

## 1. Follow the future invoice review

Read docs/design.md. A purchase order records what was ordered; an invoice records what is charged. Ten units at 50.00 on the PO versus twelve at 50.00 on the invoice produces a quantity finding. An extraction error is corrected in a new revision, not by overwriting the original. A validation run is a versioned set of computed checks. A human then records a separate decision and reason. Partial/cumulative billing stays unverified in version 1.

Open evaluation/cases/controlled.json for explicit fictional inputs/expected outcomes. The default arithmetic is 10 x 50 = 500, plus 50 stated tax = 550. Missing currency cannot become a successful match. A discrepancy is not proof of fraud.

## 2. Inspect dataset evidence

Read docs/data-card.md. Starter has 100 one-page PDFs and 455 labelled item rows, one seller/layout, seven wrapped numeric labels and address punctuation differences. FATURA has 10,000 invoice identities across 50 templates, with both backgrounds. Its TABLE annotations have boxes only, so FATURA cannot evaluate item grouping or correct PO matching. Region labels and semantic field values are separate tasks. Dataset/model licences are separate from software licences.

Local source locations and acquisition commands are recorded. No data/document/model binaries are in Git. The application has not extracted any invoices yet.

## 3. Understand the reserved assessment

A split separates data used to build the system, data used to choose settings, and data reserved for final assessment. Read docs/evaluation-protocol.md and evaluation/splits/reservation.json. Starter is 60/20/20; FATURA is 30/10/10 disjoint templates, with backgrounds kept together. Controlled PO cases are reported separately. Final assessment has not been observed. Tests exercise the scorer using independent toy answers; their success is not extraction accuracy.

## 4. Trace the implemented foundation

React/TypeScript is the browser interface. Spring Boot is the only application API. PostgreSQL stores the foundation identity. Flyway applies SQL migrations (ordered database changes); JPA validates that Java's mapped fields match the database. The Python worker is a later document-processing component, with no second API.

Read backend/src/main/resources/db/migration/V1__foundation.sql, then SystemController.java, then frontend/src/App.tsx. The browser calls /api/system; Java reads app_metadata; the response contains schemaVersion and a persisted instanceId. Thus the displayed identity proves a database-backed request, rather than a static frontend success badge.

## 5. Start and check it

Use docs/operations.md from the project root. Run `npm run db`, `.\scripts\backend.ps1 run`, and `npm run dev` in separate terminals. Open http://127.0.0.1:5175/. Check connection should show Spring Boot/PostgreSQL connected and schema version 1. Reload and confirm the instance ID stays the same. The interface explicitly states that invoice features remain later work.

Keep the database running and run `.\scripts\check.ps1`. The checks cover real PostgreSQL, migrations/API responses, UI loading/failure/retry and independent evaluation scoring. Run `npm run check:browser` with all services running to verify the full connection path and narrow/wide layouts. Stop terminals with Ctrl+C in reverse order. Full commands and expected outputs are in operations.md.

## 6. Where the batch stops

Milestone 5 will add the first text-PDF upload/retrieval/text flow and choose the parser after a licence check. It has not begun. OCR/model selection, accounts, reviewer history, durable worker execution and final assessment remain later milestones. This walkthrough accompanies the milestone 1-4 delivery; it does not claim a live user-attended walkthrough or human approval.
