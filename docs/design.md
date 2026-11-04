# Application design, version 1

Milestone 1 design; this document specifies future behavior unless explicitly implemented in the README. Date: 2026-11-04.

## Supported boundaries

One invoice is explicitly associated with one purchase order (PO). A PO is the buyer's record of agreed goods, quantities and prices. One currency per document; initially INR, SGD, USD and EUR with two fractional monetary digits. Other currencies and ambiguous currency symbols require review. No exchange conversion, tax-law certification, bank/payment integration or goods-received verification. Text PDFs first, OCR later. File limits initially 10 MiB and 20 pages; encrypted, damaged, non-PDF and unsupported files fail visibly.

Application fields: invoice number, issue date, seller name and tax ID, buyer name, currency, optional PO reference; ordered line rows containing description, optional SKU, quantity, unit, unit net price, line net amount, optional tax rate and gross amount; subtotal, tax and total. Preserve raw strings alongside normalized values. Source evidence contains document hash, page (one-based), text offsets and optional bounding box/coordinate system. Dataset coverage is documented separately; a field can be supported by the application without being benchmark-labelled.

Partial billing: retain a declared billing_scope of full, partial or unknown. Version 1 does not maintain a cumulative invoicing ledger or verify deliveries. Partial/unknown billing or multiple linked invoice claims must produce CUMULATIVE_BILLING_UNVERIFIED and unable_to_determine. No automatic quantity approval based on a single partial invoice. This limitation is displayed beside the findings.

## Screens and walkthrough sketch

1. Sign in and select a private workspace (Owner or Reviewer).
2. Invoice list shows file identity, processing/review state and latest findings.
3. Upload screen explains limits and keeps errors/input visible.
4. Review screen has a document viewer on the left and evidence-linked fields on the right. Missing/ambiguous fields are labelled. Original extraction is always inspectable.
5. PO panel imports versioned JSON or allows entry, previews rows and requires explicit association.
6. Findings panel explains rule, observed/expected values, differences and source evidence.
7. A correction saves a new revision and validation run. Final decision requires a reason and references the exact revision/run.
8. History/export shows actor, timestamps, original extraction, revisions, runs and decisions under the same workspace permission boundary.

Example: PO contains 10 units at 50.00; invoice contains 12 units at 50.00. Extraction displays both the source and 12. Rule reports QUANTITY_MISMATCH with difference 2. If extraction was wrong, reviewer changes it to 10, creating revision 2 and a new run. The previous result remains. Reviewer records approve/reject/request_information with a reason; no payment occurs.

## State transitions

Processing: uploaded -> queued -> processing -> succeeded or failed. Later bounded retries permit failed -> queued with an authorized retry event. A lease-expired processing job can be reclaimed within its attempt limit; terminal extraction attempts remain recorded. Milestone 5 can execute synchronously; milestone 10 introduces the durable worker.

Validation outcome: consistent, discrepancy_found, unable_to_determine. These are computed findings, separate from human decisions. Missing required evidence always prevents consistent. If both discrepancies and missing evidence exist, outcome is unable_to_determine and all findings remain visible.

Human review: pending -> in_review -> approved, rejected or information_requested. information_requested -> in_review after new evidence. A correction or PO relink invalidates the current decision and returns to in_review. Reopening approved/rejected requires an explicit reason. Decisions and changes are append-only events. Owner manages membership; Owner and Reviewer can review, correct and decide within their workspace. Concurrent edits require the current version; stale submissions receive HTTP 409 with recovery guidance.

## Arithmetic, ambiguity and matching

Use Java BigDecimal in the application and Python Decimal in the evaluator; decimal JSON values travel as strings, never binary floats. Quantities must be positive and at most four fractional digits. Prices must be nonnegative with at most four fractional digits. Monetary totals have two fractional digits. Multiply quantity by unit price, round each line net to 0.01 with HALF_UP; compute line tax from rounded net and stated rate, HALF_UP to 0.01; sum rounded lines/taxes. Compare stated amounts exactly after this policy (zero tolerance). Alternative supplier rounding yields an explained discrepancy requiring review, never silent tolerance tuning. Unsupported discounts, shipping, negative credit notes and tax structures require review. Tax rates are document content, not validated legal rates.

Preserve original date; ISO dates normalize directly, unambiguous day/month dates use a documented source convention; 03/07/2023 without a source convention is ambiguous. Never infer currency from seller country. Normalize names using Unicode NFKC, whitespace folding and casefold only; do not remove meaningful legal suffixes. Thousands separators must match an explicit locale; conflicting formats remain ambiguous.

Line matching: unique exact SKU plus compatible units first; otherwise unique normalized exact description plus unit. Duplicate candidate descriptions, missing units or unmatched rows require review. No fuzzy/LLM match silently approves an item. Compare agreed quantity/unit price/currency and document arithmetic separately. PO JSON v1 contains external_id, seller, buyer, currency, billing_scope, lines[{line_id,sku?,description,quantity,unit,unit_net_price}], and optional invoice-independent expected totals. Validate unknown keys and ambiguous values before acceptance.

Duplicates: identical SHA-256 bytes within a workspace refer to the existing document; do not create independent billing effects. Same normalized seller + invoice number + currency is a suspected duplicate even if bytes differ; request review. Never deduplicate across private workspaces in a way that leaks existence.

## Independently specified cases

The controlled fictional case collection under evaluation/cases is authored as explicit inputs/expected findings, not generated by the validation implementation. It covers correct, quantity/price/currency mismatch, bad totals, duplicate identity, missing/ambiguous values, uncertain line matches and partial billing. It does not establish real procurement accuracy. Acceptance at milestone 7 must execute these cases against Java rules; milestone 3 checks the reporting/scoring contract only.

## Schema and API outline

Foundation: app_metadata singleton proves migration and database reads. Later tables: app_user, app_session, workspace, membership; document and processing_job; extraction_run and evidence-linked field/line values; purchase_order and purchase_order_line; review_revision; validation_run and finding; review_decision and activity_event. All workspace records carry workspace_id; immutable outputs reference source hash, method/rule version and created_at. Money uses NUMERIC, timestamps TIMESTAMPTZ, IDs UUID. Source files use random server-generated storage keys outside the public web root.

Planned API: /api/session, /api/workspaces, /api/documents (upload/list), /api/documents/{id}/file, /extractions, /purchase-orders, /documents/{id}/purchase-order, /documents/{id}/revisions, /validation-runs, /decisions, /history and /exports. Every read/write/file route will enforce workspace authorization at milestone 8. Foundation implements only GET /api/system and GET /api/health. It binds to loopback and offers no document processing or account routes.

## Data dependencies

Starter data may not label PO references or independently matched orders. FATURA object classes and row relationships must be audited before assigning evaluation tasks. Missing benchmark fields are excluded from extraction metrics with reasons; controlled PO cases remain separate. OCR/model/hardware selection is deferred to milestone 11. No field accuracy is claimed at milestone 4.
