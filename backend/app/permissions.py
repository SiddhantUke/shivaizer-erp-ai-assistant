ROLE_PERMISSIONS = {
    "ADMIN": {
        "dashboard.view",
        "sales.view",
        "customers.view",
        "purchase.view",
        "vendors.view",
        "inventory.view",
        "margin.view",
        "assistant.use",
        "users.manage",
    },
    "SALES": {
        "dashboard.view",
        "sales.view",
        "customers.view",
        "inventory.view",
        "assistant.use",
    },
    "PURCHASE": {
        "dashboard.view",
        "purchase.view",
        "vendors.view",
        "inventory.view",
        "assistant.use",
    },
    "MANAGEMENT": {
        "dashboard.view",
        "sales.view",
        "customers.view",
        "purchase.view",
        "vendors.view",
        "inventory.view",
        "margin.view",
        "assistant.use",
    },
}


def permissions_for(role: str) -> set:
    return ROLE_PERMISSIONS.get(role, set())


def has_permission(role: str, permission: str) -> bool:
    return permission in permissions_for(role)
