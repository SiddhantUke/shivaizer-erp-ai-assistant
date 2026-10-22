CREATE TABLE IF NOT EXISTS audit_log (
    audit_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    correlation_id VARCHAR(36) NULL,
    user_id VARCHAR(40) NULL,
    username VARCHAR(80) NULL,
    tenant_id VARCHAR(20) NULL,
    action VARCHAR(60) NOT NULL,
    outcome VARCHAR(20) NOT NULL,
    detail VARCHAR(255) NULL,
    ip_address VARCHAR(45) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_audit_tenant_time (tenant_id, created_at)
) ENGINE = InnoDB;
