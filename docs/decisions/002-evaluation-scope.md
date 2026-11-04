# 002: Reserve disjoint layouts and use only available labels

Date: 2026-11-04. Status: accepted within the dataset-audit scope in the original plan.

Problem: FATURA original annotations label full table boxes, not item rows/cells; original keys and collapsed training formats differ. Publisher strategy 2 shares validation/final templates. The starter has line labels but a single layout.

Alternatives: invent row labels from pre-extracted answers (invalid end-to-end evidence); manually annotate a new broad dataset (new scope); use audited source labels for separate tasks and reserve disjoint layouts.

Choice: starter semantic headers/line items; FATURA original header-region text/layout tasks; independent controlled PO/rule cases. Keep full application line-item functionality. Reserve 30/10/10 FATURA templates and 60/20/20 starter documents before method development. No source variants cross splits. Manually inspected samples stay in development.

Evidence: full audit found TABLE entries with bbox only for all 10,000 invoices, INVOICE_INFO empty throughout, 35 original keys, 20,000 unique image hashes. Coverage counts and reservation hashes are committed. Three independent toy scorer checks passed. No model results exist.

Limitations: no large multi-layout line-item benchmark or independent real PO pairs. Original region text is not clean semantic-field ground truth. Synthetic data cannot establish real banking quality. Any expanded annotations/protocol require a new version and provenance before use.
