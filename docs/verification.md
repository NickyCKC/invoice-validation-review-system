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
