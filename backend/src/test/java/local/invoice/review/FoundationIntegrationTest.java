package local.invoice.review;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.Map;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.ContextConfiguration;
import org.springframework.context.ApplicationContextInitializer;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
@ContextConfiguration(initializers = FoundationIntegrationTest.RequireDedicatedDatabase.class)
class FoundationIntegrationTest {
    static class RequireDedicatedDatabase implements ApplicationContextInitializer<ConfigurableApplicationContext> {
        @Override
        public void initialize(ConfigurableApplicationContext context) {
            var environment = context.getEnvironment();
            if (!"jdbc:postgresql://127.0.0.1:55435/invoice_review_test".equals(environment.getProperty("spring.datasource.url"))
                    || !"invoice_test".equals(environment.getProperty("spring.datasource.username"))) {
                throw new IllegalStateException("Tests require the dedicated project test database before any migration runs");
            }
        }
    }
    @Autowired JdbcTemplate database;
    @Autowired TestRestTemplate http;
    @Autowired Flyway flyway;

    @Test
    void realPostgresIsDedicatedAndMigrationIsReplaySafe() {
        assertThat(database.queryForObject("SELECT current_database()", String.class)).isEqualTo("invoice_review_test");
        assertThat(database.queryForObject("SELECT current_user", String.class)).isEqualTo("invoice_test");
        assertThat(database.queryForObject("SELECT has_database_privilege(current_user, 'invoice_review', 'CONNECT')", Boolean.class)).isFalse();
        flyway.validate();
        assertThat(flyway.migrate().migrationsExecuted).isZero();
        assertThat(database.queryForObject("SELECT count(*) FROM app_metadata", Integer.class)).isEqualTo(1);
    }

    @Test
    void apiReadsPersistedIdentityAndExcludesCredentials() {
        var response = http.getForEntity("/api/system", Map.class);
        assertThat(response.getStatusCode().value()).isEqualTo(200);
        Map<?, ?> body = response.getBody();
        assertThat(body.get("schemaVersion")).isEqualTo(1);
        assertThat(body.get("instanceId")).isEqualTo(database.queryForObject("SELECT instance_id::text FROM app_metadata", String.class));
        assertThat(body.keySet().stream().map(Object::toString).toList()).doesNotContain("password", "url", "username");
        assertThat(response.getHeaders().getCacheControl()).isEqualTo("no-store");
    }

    @Test
    void databaseRejectsInvalidSingletonAndVersion() {
        assertThatThrownBy(() -> database.update("INSERT INTO app_metadata(id, schema_version) VALUES (2, 1)"))
            .isInstanceOf(DataIntegrityViolationException.class);
        assertThatThrownBy(() -> database.update("UPDATE app_metadata SET schema_version=0 WHERE id=1"))
            .isInstanceOf(DataIntegrityViolationException.class);
    }

    @Test
    void healthChecksDatabaseAndUnknownRoutesAreAbsent() {
        assertThat(http.getForEntity("/api/health", Map.class).getStatusCode().value()).isEqualTo(200);
        assertThat(http.getForEntity("/api/documents", String.class).getStatusCode().value()).isEqualTo(404);
    }
}
