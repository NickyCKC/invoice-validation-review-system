# Dataset card

Audit date: 2026-11-04. Source bytes, raw labels and generated reports stay in ignored `.local/data` and `.local/audit`. The repository contains acquisition/audit code, hashes, split identifiers and aggregate evidence only. No real matched PO/discrepancy collection is established.

## Starter v1

Source: [High-Quality OCR-Ready Invoice PDFs](https://www.kaggle.com/datasets/devp1866/high-quality-ocr-ready-invoice-pdfs), DEVKUMAR PATEL (`devp1866`). Kaggle API identifies dataset 10494490, version 1, updated 2026-05-20, licence Apache 2.0. Archive has no embedded licence/NOTICE file; preserve attribution and consult the source terms before any redistribution. Project does not redistribute source PDFs/CSV.

Archive: 308,758 bytes, SHA-256 `7db74f8fd974f53a04584aad1d0714755b7a2bf34339d9a09c56a8d2e98ee463`.

Observed: 100 one-page text PDFs, 100 unique matching CSV rows, no byte-identical or normalized-text duplicates, one seller, one layout family, 455 item rows (1-8 per invoice). Every row has invoice_no, date_of_issue, seller, client, items and summary. All 455 rows label description, quantity, unit, net price, net amount, tax rate and gross amount. All 100 summaries label net, tax and gross totals, including INR currency-prefixed totals. No PO, SKU, delivery record, discrepancy label, bounding box or independent purchase evidence.

`scripts/audit_starter.py` checks every document/row pair, nonempty text, leaf-label containment and arithmetic. No arithmetic disagreement after the declared comma/line-wrap normalization. Seven gross-value labels wrap the final digit onto a new line: 51109337, 51109338, 51109340, 51109360, 51109362, 51109381 and 51109397. Original labels remain unchanged. Exactly 200 leaf strings fail contiguous normalized-text containment: the seller/client addresses contain commas that are absent from the PDFs. Addresses are outside v1 extraction scoring; do not silently reinterpret this as perfect label correspondence.

Content and rendered pages inspected for 51109301, 51109350 and 51109400, plus wrap case 51109337. Invoice identity, seller/buyer, row grouping, quantities and totals agree in these samples. The last digit of the large gross amount in 51109337 visibly wraps. This is a limited sample audit, not human verification of all labels. Rendering used locally installed PyMuPDF 1.28.0 (AGPL-3.0/commercial dual licensing), audit use only; it is not selected as an application dependency. PDF text checks use pypdf 6.14.2 (BSD-3-Clause).

Date strings follow day/month/year in the inspected single-template source (including unambiguous 18/02/2024). Source-specific normalization uses that convention; arbitrary uploaded numeric dates without a convention remain ambiguous. Fictional tax values are not legal tax guidance.

Reproduce from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-evaluation.txt
.\.venv\Scripts\python.exe scripts\acquire_data.py starter
.\.venv\Scripts\python.exe scripts\audit_starter.py
```

Expected: checksum verification; 100 PDFs/rows, 455 line items, zero arithmetic failures and 200 address containment exceptions. Full reports are local; split manifests will fix document hashes and membership before extraction development.

## FATURA v2

Source: https://zenodo.org/records/10371464, DOI 10.5281/zenodo.10371464. Authors: Mahmoud Limam, Marwa Dhiaf and Yousri Kessentini, Digital Research Center of Sfax. Official API identifies CC BY 4.0. No embedded licence file was found; retain attribution, link to the licence and identify changes for any redistribution. Project does not redistribute the dataset.

Release archive FATURA2.zip: 690,717,658 bytes; publisher MD5 `4c9404462f22c5241eb1a290a02eb2a2` verified; SHA-256 `984e3812b8b7c632e668a2dd92afab5ae44631face24efe53e543910e5fca474`.

Observed across the full archive: 10,000 invoice identities, 50 templates x 200 instances, 10,000 white plus 10,000 colored images, 10,000 annotations in each of three formats. No byte-identical images across the 20,000 images. Every identity has both backgrounds and an original annotation. TABLE has only bbox entries in all 10,000; no row/cell text or relationship ground truth. INVOICE_INFO is empty in all 10,000. OTHER contains pre-extracted text and must never be fed to an end-to-end extractor.

The original format has **35 distinct keys**, including encoded GST-rate variants; this is not interchangeable with the release description of 24 classes. HF/COCO encode collapsed numeric categories, and are not adopted as the v1 taxonomy. The full observed key/coverage table is in [fatura-coverage.json](data/fatura-coverage.json). Useful nonempty header-region counts: DATE 9,800; NUMBER 8,800; SELLER_NAME 6,800; BUYER 6,200; BILL_TO 1,600; SUB_TOTAL 6,797; TAX 3,800; TOTAL 8,000; AMOUNT_DUE 799; PO_NUMBER 1,400. A buyer region contains a whole contact block, not a separately labelled buyer name.

Images and original labels inspected for Template1_Instance1, Template29_Instance124 and Template50_Instance125, including both backgrounds. Header texts agree in these limited samples. Original coordinates use a bottom-origin convention in these samples; conversion must be checked against image dimensions before using boxes as browser evidence. Synthetic monetary/tax combinations are not certified consistent (e.g. Template29_Instance124 shows subtotal 158.07, VAT 9.62 and total 160.92, plus a separate GST field). These are document contents, not known correct accounting answers.

Publisher strategy 1: train 7,500 / dev 1,250 / test 1,250 images with templates shared. Strategy 2 assigns 40 training templates and 10 shared dev/test templates (`test_inds = dev_inds`). Project protocol will instead reserve disjoint validation/final templates, explicitly a new protocol rather than a reproduced published result.

**Task boundary resolved:** FATURA evaluates selected original header-region texts/layout generalization. It cannot establish line-item grouping, arithmetic correctness, PO matches or discrepancy precision/recall. The application still supports line items and PO checks; starter annotations assess line items, and independently authored fictional cases assess matching rules. No unavailable labels are invented.

Reproduce: `.\.venv\Scripts\python.exe scripts\acquire_data.py fatura`, then `.\.venv\Scripts\python.exe scripts\audit_fatura.py`. Documents/labels are under `.local/data/fatura/invoices_dataset_final/{images,colored_images,Annotations/Original_Format}`. Expected: 10,000 identities, 20,000 images, 35 original keys, no duplicate image bytes, TABLE bbox-only. Both variants and any future derived files share one split.

## Controlled matching cases

`evaluation/cases/controlled.json` contains 20 fictional PO/invoice cases (13 development, 3 validation, 4 final) with inputs and explicit expected findings/outcomes, authored from the design without invoking implementation logic. They cover consistent, quantity/price/currency/total errors, missing/ambiguous values, duplicates and partial billing. Inputs are independent of benchmark invoice annotations. Author review checks the specified arithmetic and precedence; no independent human sign-off is claimed. Future Java validation must be assessed against these fixed expectations, not generate them.

## Optional sources

DocILE is not acquired and is not a milestone 1-4 dependency. Its dataset access/licence requires a separate review; its software licence does not grant dataset rights.
