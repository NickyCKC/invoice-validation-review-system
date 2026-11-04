# Invoice evaluation protocol v1

Reserved 2026-11-04, before extraction implementation or model selection. Reservation and hashes: `evaluation/splits/reservation.json`. No final assessment has been run. A manifest is a list fixing which document belongs to which split; it contains source identity and hashes, not document answers.

## Splits and leakage boundaries

Starter: 60 development/training, 20 validation, 20 final. Four manually audited samples are assigned development; remaining IDs are sorted by SHA-256 of a fixed protocol salt and ID. This tests new documents of one familiar layout, not layout generalization. Byte and normalized-text hashes are unique.

FATURA: 30 development/training templates (6,000 invoice identities), 10 validation templates (2,000), 10 final templates (2,000). Each identity includes both white/colored images and its original annotation hash in one manifest row. Audited templates 1, 29, 50 are development; other templates are assigned by the fixed salted hash. All instances/variants of a template stay together. This differs from publisher strategy 1 and strategy 2; do not claim published-split comparability. No image byte duplicates were found across identities. Any newly discovered near-duplicate/derived source must be grouped before use; a conflicting reservation requires a separately versioned protocol, not silent reassignment.

Controlled PO cases: 13 development, 3 validation, 4 final, reserved by case ID/split and a file checksum. They test deterministic rules/workflow, not real-world discrepancy detection. Expectations are directly authored from the design, not produced by the rules. The final set is small and not exhaustive.

Development includes learned preprocessing fitting and implementation. Validation chooses one method, prompts, OCR settings, thresholds and review-routing behavior. Record every candidate/version and validation selection. Do not inspect final metrics or use final documents for debugging. Initial source audits may inspect annotation structure/coverage, not optimize extraction. All manually inspected examples are development. Freeze code revision, model hashes, prompts, normalization, rules and runtime settings before milestone 12. Preserve the first final result, including failures. Any later tuning requires new protocol/data, retaining the observed v1 result.

## Document tasks and scoring

Starter header targets: invoice_no (exact trimmed), date_of_issue (day/month/year source convention -> ISO), seller.name, seller.tax_id, client.name (NFKC/whitespace/casefold), currency (explicit code), summary net_worth/vat_amount/gross_worth (decimal). INR is labelled in currency-prefixed totals, not inferred from geography. Report each field's labelled count, raw match, normalized match, missing and wrong predictions. Missing label is excluded and counted separately from a missing prediction. Report incorrect extra document IDs. Parsing/processing failures count as missing predictions, not excluded documents.

Starter line targets: description (normalized text), quantity, net_price, net_worth, vat_pct, gross_worth (decimal), unit_measure (normalized text). Preserve item order. Strict row-ordinal matching: predicted row i is compared with expected row i; no oracle realignment to hide split/merge/grouping mistakes. Report per-line-field correct/missing/wrong counts, exact complete rows, expected/missing/wrong/extra rows and per-document exact table rate. Reordered, split or merged rows fail strict grouping. This is intentionally conservative and limited to this source's labelled order.

Number adapters accept source-specific English thousands commas, decimal points and the seven documented wrapped values. They preserve raw strings and record transformations. The generic scorer does not guess decimal-comma locales; malformed/ambiguous outputs are wrong. Money comparisons use exact Decimal, with no score-improving tolerance. Application rounding is specified separately in design.md. Dates are normalized only with known conventions, otherwise missing/ambiguous. Do not add fuzzy name matching after viewing final errors.

FATURA v1 evaluates original **region text**, retaining field labels: DATE, NUMBER, SELLER_NAME, BUYER, BILL_TO, SUB_TOTAL, TAX, TOTAL, AMOUNT_DUE and PO_NUMBER. Each is separately reported with the original key's labelled denominator; BUYER and BILL_TO are separate contact-block tasks, not invented clean-name labels. NFKC, whitespace folding and casefold are the primary region metric; raw exact match is also reported. Do not assume unannotated regions mean the field is absent. DATE strings can differ from normalized application dates, so region results remain a separate task. Region-box localization, if implemented, reports class-aware IoU>=0.5 precision/recall separately, after verifying coordinate conversion. No FATURA item/cell scores, arithmetic ground truth or PO matching scores can be reported from these annotations.

`evaluation/scorer.py` is the initial generic field/strict-row scorer. Source-to-task adapters and full dataset runners arrive alongside extraction milestones; the current scorer consumes independent prediction JSON and is not an extractor. The known example in `evaluation/test_scorer.py` explicitly expects: invoice ID 1 correct/1 missing, totals 1 normalized correct/1 wrong, rows 1 correct/1 missing/1 extra. It also checks missing-document and unlabelled-field behavior and rejects ambiguous numbers. This is a contract check, not a dataset benchmark.

## Baselines, model selection and inputs

Text-PDF baseline at milestone 6 reads **PDF bytes**, extracts text and applies readable label/row rules. OCR baseline at milestone 11 reads **whole image bytes**, then applies the same supported field rules where meaningful. AI comparison reads the same source bytes or the explicitly named OCR output. Annotation CSV json_data/ocred_text, FATURA OTHER/words/boxes and benchmark answers are evaluator-only inputs, never end-to-end extractor inputs. Oracle-box/OCR diagnostic experiments must be labelled as such and excluded from end-to-end claims.

Select a locally runnable OCR/model only after licence, hardware and development-baseline checks. Record model/revision/checksum, prompt, decoding settings, seed, software versions and resource usage. Compare methods on identical IDs/fields and denominator definitions. Prefer normalized header/region macro accuracy, then exact line-row accuracy where labelled, then runtime among tied candidates; report every field to expose tradeoffs. Do not combine FATURA region text, starter semantic values and synthetic rule precision into a single accuracy number. No calibrated confidence claim without independent validation. Pretrained overlap with public data is unknown unless evidenced.

## Controlled rules and review routing

Run Java findings against fixed controlled-case expectations at milestone 7. For each finding type report TP, FP, FN, precision TP/(TP+FP), recall TP/(TP+FN), and case count. Undefined denominators are null, never 100%. Compare overall outcome and finding set per case. Report outcome confusion counts, consistent coverage, errors among consistent cases and unresolved cases. Missing evidence has precedence over discrepancies while preserving all findings. Scoring must not call the production validator to generate expected outcomes. Human decisions remain separate; no efficiency/time-saving claim without an actual study.

## Error/runtime report

Separate upload/parsing, OCR, extraction, normalization, matching/rule and reviewer-correction errors. Preserve raw model output and transformation records locally with permission controls. Include representative development errors and final error examples only after the assessment is frozen. Report sample counts, failed jobs, retries, wall-clock parsing/OCR/model/end-to-end timings, cold/warm conditions, CPU/GPU/RAM, document/page counts and concurrency. Initial machine inspection: about 15.7 GiB RAM, NVIDIA RTX 3060 Laptop GPU with 6,144 MiB VRAM; no model feasibility claim yet.

## Reproduce the milestone 3 checks

From the repository root, PowerShell:

```powershell
python -m unittest evaluation.test_scorer -v
python scripts\check_protocol.py
```

Expected: 3 tests pass and `PASS: reserved manifests, variants, templates and controlled case hashes`. Acquisition/audit is needed only to regenerate the identical reservation with `python scripts\reserve_splits.py`; existing reservations cannot be overwritten. A clean checkout can verify the protocol without downloading datasets.
