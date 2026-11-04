package local.invoice.review;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "app_metadata")
public class AppMetadata {
    @Id
    private Short id;
    private UUID instanceId;
    private Integer schemaVersion;
    private Instant createdAt;

    protected AppMetadata() {}

    public UUID getInstanceId() { return instanceId; }
    public Integer getSchemaVersion() { return schemaVersion; }
    public Instant getCreatedAt() { return createdAt; }
}
