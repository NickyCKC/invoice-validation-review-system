package local.invoice.review;

import java.time.Instant;
import java.util.Map;
import java.util.UUID;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class SystemController {
    private final AppMetadataRepository metadata;
    private final JdbcTemplate database;

    public SystemController(AppMetadataRepository metadata, JdbcTemplate database) {
        this.metadata = metadata;
        this.database = database;
    }

    public record SystemStatus(String status, String application, String backend,
                               String database, Integer schemaVersion,
                               UUID instanceId, Instant initializedAt) {}

    @GetMapping("/api/system")
    public ResponseEntity<SystemStatus> system() {
        AppMetadata row = metadata.findById((short) 1)
            .orElseThrow(() -> new DataAccessResourceFailureException("Foundation metadata unavailable"));
        return ResponseEntity.ok().header(HttpHeaders.CACHE_CONTROL, "no-store")
            .body(new SystemStatus("ready", "Invoice Validation and Review System", "Spring Boot",
                "PostgreSQL", row.getSchemaVersion(), row.getInstanceId(), row.getCreatedAt()));
    }

    @GetMapping("/api/health")
    public Map<String, String> health() {
        database.queryForObject("SELECT 1", Integer.class);
        return Map.of("status", "ready");
    }
}
