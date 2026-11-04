# Observed verification

Date: 2026-11-04 (Asia/Singapore). Statements here describe observed checks, not planned capabilities.

## Milestone 1

Read the original README and working instructions. Recorded the selected stack in both, plus a decision record. `docs/design.md` walks upload -> extraction/evidence -> PO link -> findings -> correction/revalidation -> decision/history, defines state transitions and outlines future schema/routes. Thirteen explicit fictional cases cover correct/mismatched/duplicate/incomplete/undecidable outcomes. Expected amounts and findings were authored from the specification, not validation code. Human sign-off is not claimed.

Limit: no invoice application feature is implemented by this milestone. Partial/cumulative billing is explicitly unverified, rather than silently accepted.

## Source control

Created and pushed the initial design commit to https://github.com/NickyCKC/invoice-validation-review-system. `gh repo view --json visibility` returned PRIVATE. GitHub connector has no repository-creation tool, so authenticated GitHub CLI was used. No public hosting or paid resource was created. Dataset/tool/archive directories are ignored.

## Milestone 2: dataset audit

Starter audit executed with Python 3.13.14 and pypdf 6.14.2: 100 matched one-page PDFs/rows, 455 item rows, zero duplicate byte/text hashes, zero arithmetic disagreements after explicitly removing number line wraps and thousands separators. Two hundred address values differ by punctuation; seven gross-value labels wrap. Four rendered examples were inspected; no claim of exhaustive human annotation review.

FATURA full archive checksum matched publisher MD5; audited 10,000 original annotations and paired 20,000 images, 50 templates, all three annotation representations and both publisher split files. No image byte duplicates. Confirmed table bbox-only annotations and 35 original keys. Three invoice identities were visually/content inspected. Source metadata/licence snapshots and raw reports remain local. See data-card for task limitations. Acquisition script rerun against verified cached archives and extracted source paths. Controlled cases now reserve development/validation/final separately.

## Milestone 3

Executed three independently specified scorer checks (all passed), reservation generation twice (identical manifests), and check_protocol.py (passed). Starter: 60/20/20 documents; FATURA: 6,000/2,000/2,000 identities grouped by 30/10/10 disjoint templates with paired backgrounds. Controlled cases: 13/3/4. Hashes are committed before extraction implementation. No final predictions, final metric or trained preprocessing exists. Full dataset adapters/extractors arrive in their later milestones; current runnable check verifies scoring and leakage boundaries only.

## Milestone 4

Observed on Windows x64, Node 22.14.0, npm 11.21.1 (via npx), Temurin 21.0.13+9, Maven 3.9.11, Python 3.13.14 and real PostgreSQL 18.6. Initial service/port inspection found no PostgreSQL service or Docker command; project-local PostgreSQL starts at 127.0.0.1:55435 with dedicated invoice_review/invoice_review_test databases and separate non-superuser roles. Website/API bind to 127.0.0.1:5175/8085. Source/runtime versions and licence/checksum evidence are in the dependency decision/inventory and lockfile.

| Check | Observed result and scope |
| --- | --- |
| Java integration | 4 passed, 0 failed/errors/skipped. Real HTTP API, persisted identity, dedicated DB/user, denied test-role access to development, migration validation/replay, SQL constraints and absent future invoice route. Test context checks the exact test URL/user before migrations. |
| Frontend | TypeScript checking and Vite production build passed; 3 Vitest tests passed for loading/success, HTTP error/retry and malformed success response. |
| Evaluator/protocol | 3 independent toy scorer tests passed; committed split/case hashes and grouped templates/variants passed. No invoice model evaluation run. |
| Browser | Chromium 156.0.8078.4 via Playwright 1.64.1: actual browser -> same-origin API proxy -> Spring Boot -> PostgreSQL identity at 390/900/1366 widths, no horizontal overflow, simulated 503 clears stale success, retry/keyboard Enter recovers, no page errors. Wide/mobile screenshots visually inspected. This is selected foundation coverage, not a complete accessibility audit. |
| API restart | Stopped only the verified project Java executable/main class, restarted with the documented script; same persisted database UUID and schema version 1 returned. Browser check passed again against the updated Flyway runtime. |
| Fresh checkout | Local Git clone under ignored .local/clean-checkout, no copied node_modules/target/venv. npm ci from lock, new Python venv and pinned pypdf install passed. Tool archives were copied as cached downloads, reverified and extracted through setup-tools.ps1. Shared Maven/package/browser caches were reused; this is not a cache-empty or cross-platform claim. Dedicated test DB was checked for owner invoice_test and zero connections, then recreated empty without touching development. |
| Fresh migration/final check | Source commit 8ef21d9 (final functional changes): scripts/check.ps1 exited 0; log showed migration public -> 1 - foundation, JPA schema validation, 4 Java tests passing, BUILD SUCCESS, frontend build + 3 tests, 3 evaluator tests and both protocol/overall PASS messages. Git status in the clean checkout was clean. |
| Dependencies | npm install/ci audit and production-only npm audit reported 0 known vulnerabilities at execution time. 125 installed npm packages and 86 resolved application/test JARs have version/licence/checksum records; no missing POM licence declarations in that scope. This is not a full security assessment or a Maven vulnerability-scan claim. |

Corrections found by verification: installed npm 11.2.0 crashed during dependency resolution, so use pinned npm 11.21.1 without a global upgrade. Windows PowerShell redirected native stderr initially aborted the wrapper on normal warnings/test output; the Maven wrapper now uses native exit codes and the evaluator runner writes normal results to stdout. Unused Mockito dependencies were removed. The first clean run passed but reported Flyway 11.7.2 did not yet support/test PostgreSQL 18; pinning 11.20.3 removed that compatibility warning, and empty-database migration/full checks were rerun. Controlled-case checksum serialization now explicitly uses canonical LF (decision 002 records old/new hash; no cases/splits/results changed).

Limitations: one local Windows machine; no Docker/Testcontainers engine available, hosted CI, production deployment, load/recovery study, authentication, uploaded invoice, OCR/model, Python processing worker or final assessment. Java package generation is the basic build, not milestone 13 release packaging. Later capability boxes remain unchecked. No files/databases/credentials belonging to another project were modified. Raw logs/screenshots/data/tool distributions remain ignored; Git contains source, manifests and selected evidence records only.

## First walkthrough checkpoint

docs/walkthrough-1.md explains the invoice/PO example, correction-versus-original separation, dataset annotation limits, frozen splits, browser/API/database path, PowerShell startup/check commands and the boundary before milestone 5. It accompanies this batch's delivery. No user attendance, independent human sign-off or permission to begin milestone 5 is claimed. Milestone 5 code has not been created.
