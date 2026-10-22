import uuid

from sqlalchemy import text


def write_audit_event(
    session,
    action,
    outcome,
    username=None,
    user_id=None,
    tenant_id=None,
    detail=None,
    ip_address=None,
):
    session.execute(
        text(
            "INSERT INTO audit_log (correlation_id, user_id, username, tenant_id, "
            "action, outcome, detail, ip_address) VALUES (:correlation_id, :user_id, "
            ":username, :tenant_id, :action, :outcome, :detail, :ip_address)"
        ),
        {
            "correlation_id": str(uuid.uuid4()),
            "user_id": user_id,
            "username": username,
            "tenant_id": tenant_id,
            "action": action,
            "outcome": outcome,
            "detail": detail,
            "ip_address": ip_address,
        },
    )
    session.commit()

