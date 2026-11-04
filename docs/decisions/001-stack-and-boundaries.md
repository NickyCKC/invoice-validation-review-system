# 001: One Java application and a Python document worker

Date: 2026-11-04. Status: accepted by the user before implementation.

Problem: the original plan repeated the existing Python/FastAPI application stack. The user requested practical experience with additional relevant technologies while retaining the invoice workflow and document evaluation.

Alternatives: retain FastAPI (least integration work); replace the application API with Spring Boot; rewrite extraction in Java (reduces access to Python document/model tooling).

Choice: React/TypeScript/Vite, a single Java/Spring Boot application API, PostgreSQL, and a Python document worker. Spring owns schema migrations (Flyway), accounts, permissions, arithmetic/matching rules and reviewer decisions. Python owns PDF/OCR/model execution. No second API, broker, microservice platform or agent framework. The worker's processing implementation remains milestone 10; document parsing starts at milestone 5.

Evidence: current source folder initially contained only README.md and AGENTS.md, so no implementation migration is necessary. The user explicitly selected this stack. Spring Boot's official requirements and published Maven artifacts will govern version selection; dependency evidence is recorded separately.

Boundary: the Java API creates immutable processing inputs and durable jobs. The future worker claims jobs with PostgreSQL row locking, writes an extraction result with contract_version, job_id, document_sha256, method_version, original values and evidence, and finishes the job in one transaction. Java alone produces validation findings and review revisions. Java migrations are the only schema authority; worker database grants will be restricted when worker execution is introduced. All application database objects belong to dedicated project databases.

Limitations: two languages require explicit contract tests and coordinated schema changes. No OCR/model has been selected. The foundation does not implement invoice processing, authentication or durable jobs yet. Local loopback operation is required until permissions are implemented.
