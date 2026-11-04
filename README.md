# AI-Assisted Invoice Validation and Review System

## Session handoff and current status

This document is the project brief, architecture, roadmap and evidence-based progress record.

**Current state: milestones 1-4 are complete and locally verified. The React/TypeScript, Spring Boot and PostgreSQL foundation runs locally. No invoice processing or model results are claimed. Milestone 5 has not begun.**

The stack is now React/TypeScript, Java/Spring Boot, PostgreSQL and a Python document worker, selected by the user on November 4, 2026. See [design](docs/design.md), [stack decision](docs/decisions/001-stack-and-boundaries.md) and [dataset audit](docs/data-card.md).

Private repository: https://github.com/NickyCKC/invoice-validation-review-system (visibility verified). The milestones 1-4 walkthrough is [recorded here](docs/walkthrough-1.md) and accompanies this batch's delivery; no user-attended session or approval is claimed.

Current implementation: database-backed GET /api/system and GET /api/health, a local connection/status interface, Flyway migration 1, JPA schema validation and real PostgreSQL tests. Invoice uploads, extraction, accounts, PO comparison and the Python worker are later work. No extraction/model benchmark or final assessment has run.

Start and check the application using [PowerShell operations](docs/operations.md). Read [observed verification](docs/verification.md), [evaluation protocol](docs/evaluation-protocol.md), [dependency/version decision](docs/decisions/003-foundation-versions.md) and [first walkthrough](docs/walkthrough-1.md). The first walkthrough checkpoint precedes milestone 5.

## What we are building

A local web application that helps a reviewer process invoices. It extracts information from an invoice, compares it with a purchase order, highlights discrepancies with supporting evidence, and records the reviewer's corrections and decision.

A **purchase order (PO)** records what a buyer ordered, including items, quantities and agreed prices. An **invoice** records what the supplier is charging. A discrepancy between them is a finding for review; it does not by itself establish fraud.

Example:

- The purchase order specifies 10 units at 50 each.
- The invoice bills 12 units at 50 each.
- The application identifies the quantity difference and highlights the relevant document entries.
- A reviewer checks the documents, corrects any extraction errors, and records a decision with a reason.

The core workflow is:

```text
Sign in -> Choose workspace -> Upload invoice -> Process document
        -> Inspect extracted fields and their sources
        -> Link a purchase order -> Check discrepancies
        -> Correct fields -> Rerun checks -> Record review decision
        -> Inspect history or export structured results
```

The project should demonstrate software engineering, applied document AI, reproducible evaluation, and an understandable operational workflow. Its value comes from correct behavior and measured limitations, not the number of frameworks or agents.

## Intended capabilities

- Private workspaces with Owner and Reviewer roles.
- Upload validation and persistent document/processing records.
- Text-based PDFs first; image-based documents and OCR later.
- Structured extraction of supported invoice headers, line items and totals.
- Source evidence for extracted values, such as page/text references and, where available, bounding boxes.
- Purchase-order import or entry, explicit invoice-to-order association, and explained matching results.
- Arithmetic checks, missing-field handling, duplicate detection and discrepancy flags.
- A document viewer beside editable fields and review findings.
- Preservation of original extraction, reviewer corrections, validation runs and final decisions.
- Background processing with visible failures and bounded retries.
- Reproducible model comparisons and a frozen final assessment.
- Browser checks, release packaging, monitoring and backup restoration.

Validation outcomes are consistent, discrepancy_found or unable_to_determine, followed by a separate human review decision. Exact names and allowed transitions are specified in [design](docs/design.md). Missing evidence must not silently become a successful match.

The initial scope is one invoice linked to one purchase order, with documented handling of line items and quantities. Version 1 represents full/partial/unknown billing scope but does not verify cumulative billing or deliveries. Partial/unknown cases explicitly require review, as specified in design.md.

This is a review application using demonstration data. Real bank integration, payment execution, legal/tax compliance certification, a general-purpose ERP, multi-agent orchestration, Kubernetes, and custom foundation-model training are outside the initial scope.

## Implementation approach and tools

Priority order: **correct functioning and secure behavior, readable/simple code, then brevity**. Keep one backend and one database. Add tools only when a milestone needs them.

| Component | Planned choice | Purpose and reason |
| --- | --- | --- |
| Interface | React, TypeScript and Vite | Forms, document review and processing states; the same core stack as the existing issue tracker |
| API | Java and Spring Boot | Uploads, validation, permissions, processing and review endpoints |
| Database | PostgreSQL | Accounts, workspaces, orders, extracted fields, jobs, review decisions and history |
| Database access | Spring Data JPA and Flyway | Explicit transactions and versioned database migrations |
| Document files | Private local storage, with metadata in PostgreSQL | A small local implementation; retrieve files through authenticated API routes |
| Text PDF parsing | Evaluate PyMuPDF and/or pdfplumber when needed | Extract embedded text before introducing image recognition; inspect dependency licenses before choosing |
| Image text recognition | A local OCR tool chosen in milestone 11 | OCR means optical character recognition: reading text from an image |
| AI extraction | A suitable locally runnable document or language model, selected later | Compare it against a simple baseline using the actual dataset and available hardware |
| Background processing | A separate Python worker using PostgreSQL jobs | Durable work and retries without introducing a separate message broker initially |
| Verification | JUnit, real PostgreSQL integration tests, Python evaluator checks, Vitest/Testing Library and Playwright | Check extraction/rules, database behavior, interface interactions and complete browser workflows |
| Automation | GitHub Actions | Repeat checks from a clean checkout, subject to existing account/free usage settings |
| Release package | Docker, introduced at milestone 13 | Package the backend, built interface and worker reproducibly |

The user selected the Java/Spring Boot API with a Python document worker on November 4, 2026; see docs/decisions/001-stack-and-boundaries.md. The exact OCR library and extraction model are not yet selected. Choose them after inspecting the environment, licenses, dataset requirements and measured baseline behavior. A paid API is not required by this plan.

Use Java BigDecimal for application money rules and Python Decimal for evaluation. Record the rounding/tolerance policy. Preserve original text when normalizing dates, numbers, currencies and supplier names. Treat unsupported or ambiguous formats explicitly.

## Planned architecture

```mermaid
flowchart LR
    B[Browser: review interface] --> A[Spring Boot: permissions and workflow]
    A --> D[(PostgreSQL)]
    A --> F[Private document storage]
    W[Python processing worker] --> D
    W --> F
    W --> P[PDF parsing or OCR]
    P --> E[Baseline or AI extraction]
    E --> D
    A --> V[Java validation and matching rules]
    V --> D
```

The API accepts a document, saves its metadata and queues a processing job. The worker reads the document, performs extraction and stores a versioned result. Validation uses extracted values and the associated purchase order. The review interface shows the result with its source evidence. A correction creates a recorded revision and a new validation run rather than erasing the original extraction.

Use ordinary code for arithmetic and documented business rules. Use a model for interpreting document content where it improves the measured result. Do not make an LLM responsible for deciding whether 10 multiplied by 50 equals 500.

Suggested data entities, to finalize at milestone 1:

- User, session, workspace and membership.
- Document, stored file reference and processing job.
- Extraction run, extracted header fields, line items and source evidence.
- Purchase order and purchase-order line.
- Validation run and individual findings.
- Reviewer correction, review decision and activity history.

Preserve the relationship between a result and its source document, extraction method/model version, validation-rule version, reviewer changes and creation time. Avoid generic service/repository frameworks unless a concrete need emerges.

## Dataset plan and evidence so far

Historical research snapshot: November 3, 2026. The November 4 acquisition/audit is recorded in [data-card](docs/data-card.md), with source/version/checksum evidence, exact FATURA taxonomy/coverage and limitations. Starter and FATURA are stored only under ignored .local/data. The older research bullets below are not the current audit record.

### 1. Kaggle starter: High-Quality OCR-Ready Invoice PDFs

Source: https://www.kaggle.com/datasets/devp1866/high-quality-ocr-ready-invoice-pdfs

- The dataset describes 100 fully synthetic, machine-readable invoice PDFs.
- Kaggle metadata lists Apache 2.0. Record the actual terms and attribution when acquiring the data.
- The earlier research downloaded the small archive into memory and confirmed 100 PDFs, one CSV and 100 annotation rows.
- CSV columns observed: `filename`, `json_data`, `ocred_text`.
- JSON sections observed: `invoice_no`, `date_of_issue`, `seller`, `client`, `items`, `summary`.
- Line-item fields observed include `item_no`, `description`, `quantity`, `unit_measure`, `net_price`, `net_worth`, `vat_pct` and `gross_worth`.
- One inspected PDF had an embedded text layer. All document/annotation pairs and calculations still need auditing.
- This is a small synthetic collection with a single synthetic seller and limited layout diversity. Use it for the first working pipeline, not as proof of broad real-world performance.
- Its fictional tax values are dataset content, not a statement of actual tax rules in India or Singapore.

The supplied JSON is ground truth for evaluation. It must not become an input to an extractor that is supposed to read the invoice. Likewise, do not feed the supplied CSV's extracted text into an end-to-end PDF extraction benchmark and describe the result as if the system parsed the PDFs itself.

### 2. Main larger candidate: FATURA

Official release: https://zenodo.org/records/10371464

Paper: https://arxiv.org/abs/2311.11856

- The release describes 10,000 synthetic invoices generated from 50 templates, with 200 instances per template.
- It provides white-background and coloured-background image versions of the invoices.
- Annotations include bounding boxes, text and 24 object classes, in multiple formats.
- The release archive is approximately 691 MB. Its API metadata identifies CC BY 4.0.
- It includes documented evaluation splits; inspect them before choosing the project protocol.
- The full archive, exact field taxonomy, line-item relationships, label quality and suitability for each proposed check have not yet been audited.
- Coloured and white versions of the same invoice are related examples, not independent invoices. Keep all variants together in any split.

Use FATURA to assess layout generalization if the annotation audit supports the selected extraction tasks. Do not promise that it supplies every header, line-item grouping or purchase-order field needed by the application.

### 3. Optional later candidate: DocILE

Official source: https://docile.rossum.ai/

Tools: https://github.com/rossumai/docile

- Its official description lists 6,680 annotated business documents, plus synthetic and unlabelled data.
- It supports field extraction and line-item recognition.
- Access requires a research request. Review and satisfy the actual dataset terms before use or redistribution.
- The repository's software license must not be assumed to license the dataset.
- It is an optional later candidate, not a dependency that blocks the initial implementation.

### Purchase orders and discrepancy cases

The research did not establish a verified real-world collection of matched invoices, their original purchase orders and labelled discrepancies. Do not claim that such a collection is already available.

Prepare explicit fictional purchase orders and controlled cases for correct matches, quantity/price differences, missing fields, duplicate invoices, partial deliveries/invoicing where supported, currency mismatches and incorrect totals. Include ambiguous cases that should remain undecided.

These cases test application rules and workflow correctness. Label them synthetic, and report them separately from document extraction benchmarks. Expected outcomes should be reviewed independently; do not generate expected answers by calling the same validation code being tested. Building a PO from invoice ground truth can create a controlled fixture but does not reproduce independent real-world procurement evidence.

## Evaluation principles

- Perform the dataset audit and reserve the final assessment before tuning methods or thresholds.
- Record dataset versions/checksums, document IDs, template/source groups and split membership.
- Keep duplicate documents, alternate backgrounds and derived versions in the same split.
- Use development data to implement; use validation data to select methods and settings; use the reserved final set for the frozen assessment.
- Fit any learned preprocessing/reranking only on training data.
- Compare a simple baseline and the selected AI method on the same documents, fields and scoring rules.
- Preserve raw model output and normalization steps so errors can be diagnosed.
- Separate parsing/OCR failures, extraction errors, matching/rule errors and reviewer corrections.
- Describe any model-training overlap with public benchmarks when known; do not assume pretrained models have never seen a public dataset.
- Do not present model-generated confidence scores as calibrated probabilities without validation.
- Keep plans, implemented capabilities and measured results distinct. No invented accuracy, time savings, adoption, throughput or deployment claims.

Measures are finalized in [evaluation protocol v1](docs/evaluation-protocol.md); the task summary is:

| Area | Measures |
| --- | --- |
| Header fields | Per-field exact/normalized match, missing predictions, incorrect predictions and sample counts |
| Line items | Correct grouping and extraction under a documented matching/scoring procedure |
| Discrepancies | Precision, recall and false flags per controlled discrepancy type |
| Review routing | Coverage, error rates among accepted/suggested results and unresolved cases |
| Human corrections | Required corrections in a defined review exercise; no productivity claim without an actual measured study |
| Runtime | Parsing/OCR/model time and full processing time under stated machine, document and concurrency conditions |
| Reliability | Failed jobs, bounded retries, restart/replay consistency and preservation of review records |

Report synthetic-data results as synthetic-data results. A high score on generated documents alone does not establish real-world banking document quality.

## Milestones and progress

Completion requires both implemented behavior and observed acceptance evidence. Mark a milestone complete only when its checks pass and its limitations are recorded.

- [x] 1. Define the application and rules.
- [x] 2. Acquire and audit the datasets.
- [x] 3. Establish the evaluation protocol.
- [x] 4. Build the application foundation.
- [ ] 5. Complete the first invoice flow.
- [ ] 6. Implement baseline field extraction.
- [ ] 7. Add purchase orders and validation rules.
- [ ] 8. Add accounts and document permissions.
- [ ] 9. Build the review interface and history.
- [ ] 10. Add dependable background processing.
- [ ] 11. Add OCR and compare AI extraction methods.
- [ ] 12. Run the frozen assessment.
- [ ] 13. Verify reliability and package the release.
- [ ] 14. Polish, demonstrate and document.

### Milestone 1: Define the application and rules

Specify screens, supported fields, PO format, review outcomes, processing states and permitted transitions. Decide rules for arithmetic, rounding, missing data, duplicates, ambiguity, partial invoices and cumulative billing. Keep the first supported case small and explicit.

Acceptance:

- Walk through an invoice from upload to final review on paper or screen sketches.
- Document correct, mismatched, duplicate, incomplete and undecidable cases with expected outcomes.
- Define the schema/API outline and supported boundaries.
- Record major decisions and unresolved data dependencies.

### Milestone 2: Acquire and audit the datasets

Acquire the starter and inspect FATURA. Verify licenses, versions, checksums, document counts, annotation coverage, supported fields and examples. Establish which tasks each dataset can evaluate. Create a small independently reviewed synthetic PO/case collection.

Acceptance:

- Reproduce the acquisition process and locate documents and labels.
- Verify document-to-annotation correspondence and audit samples for correctness.
- Inspect FATURA's exact classes and line-item representation before promising related capabilities.
- Record dataset limitations, reuse/redistribution conditions and any changes to the planned field scope.

### Milestone 3: Establish the evaluation protocol

Define splits, supported fields, normalization/scoring, simple baselines, error categories and model-selection rules. Reserve unseen-layout evaluation where the dataset supports it.

Acceptance:

- Save split manifests with stable IDs and group related variants together.
- Record the reserved final assessment and what is allowed for development/tuning.
- Define separate reports for document extraction and controlled matching cases.
- Make the evaluation runnable against a small known example with independently specified expected output.

### Milestone 4: Build the application foundation

Establish the Java/Spring Boot backend, React/TypeScript frontend, Python audit/evaluation environment, PostgreSQL connection, Flyway migrations, configuration and initial automated checks. Inspect existing local database services and use dedicated project/test databases. Do not modify another project's database or assume its credentials/ports are reusable.

Acceptance:

- Start the website, API and database using documented PowerShell commands.
- Verify browser-to-API-to-database communication.
- Create an empty database from migrations and check schema consistency.
- Run the initial checks from a clean checkout/environment and document expected successful output.

**First walkthrough checkpoint: milestones 1-4. Walk through the design, dataset evidence, evaluation boundaries and starting the application before beginning milestone 5.**

### Milestone 5: Complete the first invoice flow

Upload a text PDF, validate the file, extract its text, save metadata/status and display the document with its extracted text. Initial development stays local; workspace permissions follow in milestone 8 before any external exposure.

Acceptance:

- Upload and retrieve a valid invoice, including after a restart.
- Reject unsupported, oversized, unreadable and damaged files with useful errors.
- Preserve document identity and page/text evidence references.
- Prevent user-controlled filenames from determining arbitrary storage paths.

### Milestone 6: Implement baseline field extraction

Implement a readable baseline for the supported header fields, line items and totals. Preserve source text, normalization and missing/ambiguous values.

Acceptance:

- Show structured output beside supporting document text.
- Record baseline results on development data using the fixed scorer.
- Exercise missing values, varied number/date formats and invalid outputs.
- Keep original extraction results available after future reviewer corrections.

### Milestone 7: Add purchase orders and validation rules

Import or enter POs, explicitly associate an invoice, and compare supported items/amounts. Implement explained arithmetic, duplicate and discrepancy checks. Keep uncertain line matches open for review.

Acceptance:

- Known cases yield expected findings and explanations.
- Use exact decimal arithmetic and the documented rounding policy.
- Missing evidence and unsupported cumulative/partial cases remain explicit.
- Duplicate submissions do not silently count as new independent invoices.

**Second walkthrough checkpoint: milestones 5-7. Upload an invoice, inspect its extraction, associate a PO and review discrepancies.**

### Milestone 8: Add accounts and document permissions

Implement authentication and private workspaces with Owner/Reviewer roles. Apply permissions to source files, OCR text, extraction runs, purchase orders, jobs, review records and exports. Use tested session/password practices rather than inventing cryptography.

Acceptance:

- Two authorized accounts can collaborate in their workspace.
- Outsiders cannot read or modify its records through direct API calls or file URLs.
- Validate authentication/session lifecycle, write protections and role boundaries.
- Protect any stored original documents through the same permission boundary as their derived data.

### Milestone 9: Build the review interface and history

Display source documents alongside editable extracted fields and findings. Record corrections, rerun validation and support final review decisions with reasons. Preserve original output and a chronological history.

Acceptance:

- Complete a correct invoice, mismatch and extraction-correction review end to end.
- Show who changed what and which validation run supported the decision.
- Reject conflicting edits without silently overwriting a newer review.
- Keep failed form input and show recoverable errors clearly.

### Milestone 10: Add dependable background processing

Move processing into a separate worker with persistent jobs, visible states, bounded retries and sanitized failures. Make repeated requests safe for the selected operations.

Acceptance:

- Refresh/close the browser while processing continues.
- Restart the worker and resume pending work correctly.
- Competing workers and repeated submissions do not create duplicate committed effects.
- Surface exhausted retries and provide an authorized retry path.

**Third walkthrough checkpoint: milestones 8-10. Demonstrate permissions, corrections/history, processing states and recovery.**

### Milestone 11: Add OCR and compare AI extraction methods

Choose OCR and a suitable local model after checking hardware, licenses and dataset requirements. Compare the simple baseline, OCR pipeline and AI extraction approach under the same protocol. Avoid training a large model from scratch.

Acceptance:

- Process supported image-based documents and preserve text/page evidence.
- Compare methods on identical evaluation inputs and selected fields.
- Select the pipeline/settings using validation data, documenting failures and resource requirements.
- Record model version, prompts/settings where applicable, and uncertainty-handling behavior.

### Milestone 12: Run the frozen assessment

Freeze the selected method, normalization, rules and review settings. Run the reserved final evaluation and publish measured results with sample counts and limitations.

Acceptance:

- Report field and line-item extraction, discrepancy detection, review coverage, failures and timings.
- Keep controlled synthetic matching results distinct from extraction results.
- Preserve final artifacts/results and do not tune against the observed final set.
- Explain representative errors and the limits of synthetic data and public-model benchmark overlap.

**Fourth walkthrough checkpoint: milestones 11-12. Explain OCR/model choices, the evaluation, measured results and limitations.**

### Milestone 13: Verify reliability and package the release

Verify concurrent reviews, repeated uploads, partial failures, restarts and a defined local workload. Add health/readiness signals, private sanitized logs, reproducible Docker packaging and backup restoration.

Acceptance:

- Run the packaged application from a fresh setup with its stated dependencies/artifacts.
- Verify job/request recovery and review consistency under deliberate failures.
- Restore into a separate database/file location and check both database records and referenced source documents.
- Record latency, errors, dataset size, concurrency and machine conditions; make no unsupported capacity/availability claim.
- Keep migration and recovery steps explicit and protect credentials/data from Git and logs.

### Milestone 14: Polish, demonstrate and document

Verify narrow layouts, keyboard behavior, selected accessibility checks and complete browser workflows. Prepare a fictional demo, architecture guide, operating instructions, walkthrough and evidence-based project summary/resume wording.

Acceptance:

- Demonstrate a correct invoice, discrepancy, extraction correction, undecidable case and failed-job recovery.
- Verify layouts at meaningful narrow/intermediate/wide sizes, including source viewer and review fields.
- Test keyboard navigation, selected accessibility rules and end-to-end browser flows; document the tested scope.
- Verify setup and demonstration instructions, summarize results and retain honest limitations.

**Final walkthrough checkpoint: milestones 13-14. Demonstrate the packaged local application, recovery, final workflows and documentation.**

## Walkthrough schedule

| Batch | Milestones | Walkthrough focus |
| --- | --- | --- |
| 1 | 1-4 | Scope, data, evaluation boundaries and application startup |
| 2 | 5-7 | Upload, extraction and PO comparison |
| 3 | 8-10 | Accounts, access, review history and background jobs |
| 4 | 11-12 | OCR/AI comparisons and final results |
| 5 | 13-14 | Reliability, release package and final demonstration |

Explain meaningful choices during implementation. If dataset access/quality or hardware changes what can be built or measured, resolve that dependency before proceeding with affected work. A walkthrough is a teaching checkpoint; it is not a reason to request confirmation for every routine implementation choice.

## Cost, operation and source-control constraints

- Keep the application local by default. Public hosting is optional and requires a separate request.
- Do not add payment methods, create paid resources, purchase API credits or enable chargeable overages.
- Use separate development/test databases and isolate evaluation/demo records.
- Store credentials, datasets, uploaded documents, model binaries, private logs and generated artifacts outside tracked source.
- Record external licenses and attribution before reuse. Do not assume that a Kaggle listing removes the original author's terms.
- Keep the repository private until publication is authorized.
- Commit coherent verified milestones; configure/push a remote only when requested or authorized in the active session.
- Do not include the user's name or personal background in project documentation or demonstration business identities. Preserve required attribution to external authors.

## Supporting documents to create as needed

Avoid creating empty scaffolding for everything at once. Introduce these records when their milestone needs them:

```text
docs/design.md                 Scope, screens, workflow, rules, schema/API outline
docs/data-card.md              Sources, licenses, acquisition, versions and audit
docs/evaluation-protocol.md    Splits, metrics, baselines and selection rules
docs/decisions/                Concise problem/alternatives/choice/evidence/limits
docs/verification.md           Observed checks and their scope
docs/final-assessment.md       Frozen final results and limitations
docs/operations.md            Local startup, worker, backup, restore and release
docs/architecture.md           System/data flow and demonstration
docs/project-summary.md        Implemented capabilities, results and remaining work
```

For every milestone, explain what is being built, define unfamiliar technical terms, run appropriate checks, record observed outcomes and provide clear Windows PowerShell commands with the working directory and expected output. Update this README's progress checklist using evidence rather than intent.
