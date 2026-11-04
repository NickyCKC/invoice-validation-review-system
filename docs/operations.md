# Local foundation operation (milestones 1-4)

Windows x64, PowerShell. Working directory for all commands:

```powershell
Set-Location C:\Dev\projects\portfolio\invoice-validation-review-system
```

Prerequisites: Git, Node 22.14.0 and Python 3.13.14. The tool setup downloads Temurin 21.0.13+9 and Maven 3.9.11 into `.local/tools`, verifies pinned checksums and leaves system installation settings unchanged. Node/Python versions listed are the observed local versions, not bundled binaries. The npm lock records exact package integrity. Internet is needed for first tool/package/dataset acquisition.

## First setup

```powershell
.\scripts\setup-tools.ps1
npx --yes npm@11.21.1 ci
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-evaluation.txt
npx playwright install chromium
```

Expected: tool readiness message, successful package install, pypdf 6.14.2 installed and Chromium installed. Use pinned npm through npx because the previously installed npm 11.2.0 hit a dependency-resolver crash during initial installation. This does not globally upgrade npm. A missing package/postinstall or checksum mismatch is an error to investigate, not bypass.

## Start three terminals

Terminal 1, project root:

```powershell
npm run db
```

Expected: `PostgreSQL ready at 127.0.0.1:55435; dedicated invoice_review and invoice_review_test databases.` Keep open. First run initializes a dedicated real PostgreSQL 18.6 cluster, random local admin/app/test passwords in ignored `.local/database.json`, and separate non-superuser roles. Database files persist in `.local/postgres`. No other project's server, database or credentials are reused. Port conflicts fail; do not stop an unrelated process. The launcher package has a beta version; this local setup is not a production database distribution claim.

Terminal 2, project root:

```powershell
.\scripts\backend.ps1 run
```

Expected: Flyway applies migration 1 on an empty development database; JPA validates the schema; Spring reports `Tomcat started on port 8085` and `Started InvoiceReviewApplication`. Subsequent starts validate the same migration rather than recreate the database. Credentials are read locally and not passed on the command line. The script disables inherited DEBUG logging for this child execution and restores the prior value afterward.

Terminal 3, project root:

```powershell
npm run dev
```

Expected: Vite prints `http://127.0.0.1:5175/`. Open that address. The interface reads `/api/system` through a same-origin development proxy to Spring Boot. The API reads the migrated PostgreSQL row using Spring Data JPA. The database instance UUID stays stable across reloads/restarts. Schema version is 1; it is not an invoice/model result.

The website and API bind to loopback only. There are no upload, account, PO or invoice-processing routes yet. No public deployment or hosted resource has been created. Authentication/permissions remain milestone 8, before any external exposure. There is no Python worker process to start at milestone 4.

Stop with Ctrl+C in terminals 3, 2, then 1. Restart the same commands to use the persistent cluster again. Never delete `.local/postgres` or its credential settings as an ordinary restart step.

## Automated checks

Keep the database running. From the project root:

```powershell
.\scripts\check.ps1
```

Expected: 4 Java integration tests pass, Maven `BUILD SUCCESS`, TypeScript/Vite build succeeds, 3 frontend tests pass, 3 evaluator tests pass, reservation check passes, then `PASS: Java/PostgreSQL, frontend build/tests and evaluation protocol`.

Tests require the exact invoice_review_test URL/role before Spring migrations run, check database identity and verify that the test role cannot connect to development. No in-memory substitute is used. Flyway owns schema changes; JPA uses validate, never create/update. The test database is persistent for local convenience; fresh-database migration evidence is recorded in verification.md.

With all three terminals running:

```powershell
npm run check:browser
Invoke-RestMethod http://127.0.0.1:8085/api/health
```

Expected: browser PASS for actual browser/API/database reads, widths 390/900/1366, simulated HTTP failure/retry and keyboard activation; health reports ready. Screenshots remain under ignored `.local/browser`. These are selected foundation checks, not a full accessibility or invoice workflow assessment.

For dependency versions and licence/checksum evidence:

```powershell
.\scripts\backend.ps1 versions > .local\dependency-tree.log
python scripts\dependency_inventory.py
```

Expected: dependency tree succeeds; inventory lists installed npm packages with lockfile integrity and resolved JARs with SHA-256/POM licence metadata. Review any missing licence before reuse. Docker packaging, backups/restoration and dependable processing belong to later milestones.

## Data and evaluation

Acquisition/audit commands and limitations are in data-card.md. A clean checkout can run scorer/protocol checks without the source datasets. Never feed `.local/data` annotation answers/pre-extracted benchmark text into an end-to-end extractor. Final assessment remains reserved. Files, labels, credentials, browser captures, raw logs and tool distributions are ignored by Git.

## Troubleshooting

If the page reports connection unavailable, verify terminals 1 and 2, then press Check connection. A non-200 or malformed API response clears prior success. Check that loopback ports 55435/8085/5175 are free before startup. Runtime output is local; do not upload unsanitized logs. Exact startup commands above apply to the current foundation, not the future packaged release.

GitHub Actions is planned later; no hosted workflow has been enabled in this batch. Local automated checks incur no hosted runner use. Any future hosted workflow must respect existing free-usage settings and avoid enabling paid overages.
