# 002: Reserve disjoint layouts and use only available labels

Date: 2026-11-04. Status: accepted within the dataset-audit scope in the original plan.

Problem: FATURA original annotations label full table boxes, not item rows/cells; original keys and collapsed training formats differ. Publisher strategy 2 shares validation/final templates. The starter has line labels but a single layout.

Alternatives: invent row labels from pre-extracted answers (invalid end-to-end evidence); manually annotate a new broad dataset (new scope); use audited source labels for separate tasks and reserve disjoint layouts.

Choice: starter semantic headers/line items; FATURA original header-region text/layout tasks; independent controlled PO/rule cases. Keep full application line-item functionality. Reserve 30/10/10 FATURA templates and 60/20/20 starter documents before method development. No source variants cross splits. Manually inspected samples stay in development.

Evidence: full audit found TABLE entries with bbox only for all 10,000 invoices, INVOICE_INFO empty throughout, 35 original keys, 20,000 unique image hashes. Coverage counts and reservation hashes are committed. Three independent toy scorer checks passed. No model results exist.

Limitations: no large multi-layout line-item benchmark or independent real PO pairs. Original region text is not clean semantic-field ground truth. Synthetic data cannot establish real banking quality. Any expanded annotations/protocol require a new version and provenance before use.

Serialization correction during milestone 4, before any extraction/assessment: controlled-case checksum originally covered Windows CRLF bytes (`a5f93e7e19226f425a1d1511aa9851d6274252bad95c999653b1a9efb5175a2e`). It now explicitly covers canonical UTF-8/LF bytes (`59862210c969e3bcefb1b1307af2095dd09e249cbb0bca0aa9314ddbd9f9fb01`) so Git checkout settings cannot invalidate identical cases. No case content, ID, expected outcome, split assignment or manifest hash changed. Git attributes force LF for source/manifests. Prior hash remains recorded here and in history; no final result exists.
