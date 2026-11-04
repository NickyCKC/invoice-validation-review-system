# 003: Foundation versions and isolated local PostgreSQL

Date: 2026-11-04.

Problem: Windows has Java 22.0.2, Node 22.14.0 and Python 3.13.14, but no Maven command, PostgreSQL service or Docker command was found. Reusing another application's database/credentials is prohibited. Exact runtime/dependency choices must be reproducible.

Alternatives: require a system-wide PostgreSQL/Docker install; use SQLite/H2 as a test substitute; start a separate real PostgreSQL cluster using project-local development tooling.

Choice: verified project-local Temurin Java 21.0.13+9 and Maven 3.9.11; Spring Boot 3.5.16, using its dependency management for JPA, Flyway, JDBC and JUnit; Node 22.14.0, React 19.3.1, TypeScript 5.9.3, Vite 8.3.5. Python 3.13.14 for the current audit/evaluation utilities only; OCR/model runtime selection remains later. npm packages are pinned in manifests and package-lock with package integrity. Use npm 11.21.1 locally via npx after installed npm 11.2.0 hit a peer-dependency resolver crash. No global npm upgrade.

PostgreSQL development launcher: embedded-postgres 18.6.0-beta.19 (MIT wrapper, platform package includes PostgreSQL under its separate PostgreSQL licence), fixed loopback port 55435, persistent data under ignored .local/postgres, separate invoice_review/invoice_review_test databases and non-superuser owner roles. Admin credentials are randomly generated for this cluster only and never exposed to Java/frontend. Node is development tooling, not another application backend. No existing service, credentials or project files are modified. No SQLite/H2 substitution. The wrapper is a beta package; the observed server version and integration evidence are recorded in verification. Docker/Testcontainers remain deferred until a usable container engine is available; real PostgreSQL integration checks run now.

Evidence: official Spring Boot 3.5 system requirements support Java 21; Maven Central publishes 3.5.16. Vite 8 supports installed Node 22.14.0. Tool archives verified against SHA-256/SHA-512. Source licence metadata inspected; dependency inventory records resolved versions and hashes. These choices introduce no paid service.

Compatibility correction observed in the first clean-checkout run: Boot's managed Flyway 11.7.2 warned that PostgreSQL 18 was newer than its supported/tested version 17, despite the migration passing. Pin both Flyway community modules to 11.20.3 through the Maven flyway.version property. Its published PostgreSQLDatabase.java source explicitly recommends no upgrade through major 18; parent POM declares Apache-2.0. Repeat fresh-database migration/integration checks after this change. Source: https://repo.maven.apache.org/maven2/org/flywaydb/flyway-database-postgresql/11.20.3/ and https://documentation.red-gate.com/flyway/reference/database-driver-reference/postgresql-database.

Limitations: current PowerShell tooling is Windows/x64-specific. System package/browser caches may be reused during clean-checkout checks. Spring 3.5 is an explicitly pinned stable line, not a claim that it is the newest major. Recheck dependencies/advisories before a release. Model/production-container selection is outside milestone 4.

Sources: https://docs.spring.io/spring-boot/3.5/system-requirements.html, https://vite.dev/guide/, https://github.com/leinelissen/embedded-postgres, https://www.postgresql.org/about/licence/.
