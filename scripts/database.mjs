// Dedicated project cluster. No global service, existing project data or credentials.
import EmbeddedPostgres from "embedded-postgres";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

const local = resolve(import.meta.dirname, "../.local");
mkdirSync(local, { recursive: true });
const settingsPath = resolve(local, "database.json");
const databaseDir = resolve(local, "postgres");
if (!existsSync(settingsPath)) {
  if (existsSync(resolve(databaseDir, "PG_VERSION")))
    throw new Error(
      "Cluster exists without its settings; restore the project settings file.",
    );
  writeFileSync(
    settingsPath,
    JSON.stringify({
      port: 55435,
      user: "invoice_admin",
      password: randomBytes(24).toString("hex"),
      appPassword: randomBytes(24).toString("hex"),
      testPassword: randomBytes(24).toString("hex"),
    }),
    { mode: 0o600 },
  );
}
const settings = JSON.parse(readFileSync(settingsPath, "utf8"));
if (settings.port !== 55435 || settings.user !== "invoice_admin")
  throw new Error("Unexpected project database settings");
const pg = new EmbeddedPostgres({
  user: settings.user,
  password: settings.password,
  port: settings.port,
  databaseDir,
  persistent: true,
  authMethod: "scram-sha-256",
  initdbFlags: ["--encoding=UTF8", "--locale=C"],
  postgresFlags: ["-h", "127.0.0.1"],
  onLog: () => {},
  onError: () => {},
});
let stopping = false;
async function stop() {
  if (stopping) return;
  stopping = true;
  await pg.stop();
  process.exit(0);
}
try {
  if (!existsSync(resolve(databaseDir, "PG_VERSION"))) await pg.initialise();
  await pg.start();
  const client = pg.getPgClient();
  await client.connect();
  try {
    // Values are locally generated hex; identifiers are fixed, never user input.
    for (const [role, database, password] of [
      ["invoice_app", "invoice_review", settings.appPassword],
      ["invoice_test", "invoice_review_test", settings.testPassword],
    ]) {
      const roles = await client.query(
        "SELECT 1 FROM pg_roles WHERE rolname=$1",
        [role],
      );
      if (!roles.rowCount)
        await client.query(
          `CREATE ROLE ${role} LOGIN PASSWORD '${password}' NOSUPERUSER NOCREATEDB NOCREATEROLE`,
        );
      const databases = await client.query(
        "SELECT 1 FROM pg_database WHERE datname=$1",
        [database],
      );
      if (!databases.rowCount)
        await client.query(`CREATE DATABASE ${database} OWNER ${role}`);
      await client.query(`REVOKE CONNECT ON DATABASE ${database} FROM PUBLIC`);
    }
  } finally {
    await client.end();
  }
  console.log(
    "PostgreSQL ready at 127.0.0.1:55435; dedicated invoice_review and invoice_review_test databases. Ctrl+C stops it.",
  );
  process.on("SIGINT", stop);
  process.on("SIGTERM", stop);
  process.stdin.resume();
} catch (error) {
  console.error(`Project PostgreSQL startup failed: ${error.message}`);
  process.exitCode = 1;
  try {
    await pg.stop();
  } catch {
    /* No server may have started. */
  }
}
