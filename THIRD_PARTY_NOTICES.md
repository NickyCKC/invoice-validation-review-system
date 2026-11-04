# Third-party attribution and reuse

No datasets, document binaries, model weights or third-party runtime distributions are committed. This file records sources used locally; it does not replace their licence texts. No extraction/OCR model is selected.

| Source/component | Licence | Scope/source |
| --- | --- | --- |
| High-Quality OCR-Ready Invoice PDFs v1, DEVKUMAR PATEL | Apache 2.0 according to Kaggle metadata; no licence file in archive | https://www.kaggle.com/datasets/devp1866/high-quality-ocr-ready-invoice-pdfs; retain attribution if redistributed |
| FATURA v2, Mahmoud Limam, Marwa Dhiaf, Yousri Kessentini | CC BY 4.0 according to Zenodo record | https://doi.org/10.5281/zenodo.10371464; generated invoices; no source redistribution here |
| pypdf 6.14.2 | BSD-3-Clause | https://github.com/py-pdf/pypdf; local audit/evaluation |
| PyMuPDF 1.28.0 | AGPL-3.0 or commercial | https://pymupdf.readthedocs.io/en/latest/about.html; existing local renderer used only for sample audit, not installed/shipped by this project |
| Eclipse Temurin JDK 21.0.13+9 | GPLv2 with Classpath Exception | https://adoptium.net/; local development runtime, archive checksum verified |
| Apache Maven 3.9.11 | Apache-2.0 | https://maven.apache.org/; local build tool, distribution SHA-512 verified |

FATURA citation: Mahmoud Limam, Marwa Dhiaf and Yousri Kessentini (2023), *FATURA: A Multi-Layout Invoice Image Dataset for Document Analysis and Understanding*, arXiv:2311.11856, dataset DOI above. See docs/data-card.md for changes and limitations. Dependency licence/version evidence is extended when the application foundation is installed.

Foundation dependencies were inspected through installed npm package metadata and resolved Maven POMs, including inherited licences. [dependency-inventory.json](docs/dependency-inventory.json) records 125 installed third-party npm packages (lockfile integrity) and 86 application/test JARs (SHA-256 and licence metadata), with no missing licence declarations in that scope. This is a versioned audit record, not vendored source or runtime binaries; re-run after dependency changes. Unused Mockito test dependencies are excluded; these tests use real PostgreSQL and HTTP requests.

Primary runtime components: React/React DOM 19.3.1, Vite 8.3.5 (MIT); TypeScript 5.9.3 (Apache-2.0); Spring Boot 3.5.16, Spring Framework 6.2.19 and Spring Data JPA 3.5.13 (Apache-2.0); Hibernate ORM 6.6.53.Final (LGPL-2.1-or-later); Flyway core/PostgreSQL module 11.20.3 (Apache-2.0 community components); PostgreSQL JDBC 42.7.11 (BSD-2-Clause). Tests use JUnit 5.12.2 (EPL-2.0), Vitest 4.1.12 (MIT), Testing Library React 16.3.0 (MIT), jsdom 29.1.1 (MIT), Playwright 1.64.1 (Apache-2.0). Prettier 3.6.2 (MIT) was run locally for source formatting and is not a runtime dependency.

Local PostgreSQL 18.6 binaries are supplied by @embedded-postgres/windows-x64 18.6.0-beta.19. Lei Nelissen's embedded-postgres launcher/platform packaging is MIT; the underlying PostgreSQL server uses the [PostgreSQL licence](https://www.postgresql.org/about/licence/), Copyright PostgreSQL Global Development Group and Regents of the University of California. Wrapper metadata must not be treated as relicensing the database. Browser/tool distributions and transitive dependency notices must be preserved/reviewed before future packaging; no such redistribution occurs in this batch. Inventory excludes Maven build plugins, browser binaries and uninstalled other-platform optional packages.
