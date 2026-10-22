from sqlalchemy import text


def get_total_sales(session, tenant_id: str) -> float:
    value = session.execute(
        text(
            "SELECT COALESCE(SUM(l.quantity * l.unit_price), 0) "
            "FROM sales_orders o "
            "JOIN sales_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.sales_order_id = o.sales_order_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('CONFIRMED', 'SHIPPED')"
        ),
        {"tenant_id": tenant_id},
    ).scalar()
    return float(value)


def get_sales_order_count(session, tenant_id: str) -> int:
    value = session.execute(
        text(
            "SELECT COUNT(*) FROM sales_orders "
            "WHERE tenant_id = :tenant_id AND status IN ('CONFIRMED', 'SHIPPED')"
        ),
        {"tenant_id": tenant_id},
    ).scalar()
    return int(value)


def get_total_purchases(session, tenant_id: str) -> float:
    value = session.execute(
        text(
            "SELECT COALESCE(SUM(l.quantity * l.unit_price), 0) "
            "FROM purchase_orders o "
            "JOIN purchase_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.purchase_order_id = o.purchase_order_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('APPROVED', 'RECEIVED')"
        ),
        {"tenant_id": tenant_id},
    ).scalar()
    return float(value)


def get_sales_margin(session, tenant_id: str) -> float:
    value = session.execute(
        text(
            "SELECT COALESCE(SUM(l.quantity * (l.unit_price - l.unit_cost)), 0) "
            "FROM sales_orders o "
            "JOIN sales_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.sales_order_id = o.sales_order_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('CONFIRMED', 'SHIPPED')"
        ),
        {"tenant_id": tenant_id},
    ).scalar()
    return float(value)


def get_low_stock_count(session, tenant_id: str) -> int:
    value = session.execute(
        text(
            "SELECT COUNT(*) FROM ("
            "SELECT i.item_id FROM items i "
            "JOIN inventory inv "
            "ON inv.tenant_id = i.tenant_id AND inv.item_id = i.item_id "
            "WHERE i.tenant_id = :tenant_id "
            "GROUP BY i.item_id, i.reorder_level "
            "HAVING SUM(inv.available_quantity) < i.reorder_level"
            ") low_stock_items"
        ),
        {"tenant_id": tenant_id},
    ).scalar()
    return int(value)


def get_top_products(session, tenant_id: str, limit: int = 5) -> list:
    rows = session.execute(
        text(
            "SELECT i.item_name AS item_name, "
            "SUM(l.quantity * l.unit_price) AS revenue "
            "FROM sales_orders o "
            "JOIN sales_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.sales_order_id = o.sales_order_id "
            "JOIN items i "
            "ON i.tenant_id = l.tenant_id AND i.item_id = l.item_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('CONFIRMED', 'SHIPPED') "
            "GROUP BY i.item_name "
            "ORDER BY revenue DESC "
            "LIMIT :limit"
        ),
        {"tenant_id": tenant_id, "limit": limit},
    ).mappings().all()
    return [
        {"item_name": row["item_name"], "revenue": float(row["revenue"])}
        for row in rows
    ]


def get_top_vendors(session, tenant_id: str, limit: int = 5) -> list:
    rows = session.execute(
        text(
            "SELECT v.vendor_name AS vendor_name, "
            "SUM(l.quantity * l.unit_price) AS total_purchases "
            "FROM purchase_orders o "
            "JOIN purchase_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.purchase_order_id = o.purchase_order_id "
            "JOIN vendors v "
            "ON v.tenant_id = o.tenant_id AND v.vendor_id = o.vendor_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('APPROVED', 'RECEIVED') "
            "GROUP BY v.vendor_name "
            "ORDER BY total_purchases DESC "
            "LIMIT :limit"
        ),
        {"tenant_id": tenant_id, "limit": limit},
    ).mappings().all()
    return [
        {
            "vendor_name": row["vendor_name"],
            "total_purchases": float(row["total_purchases"]),
        }
        for row in rows
    ]


def get_low_stock_items(session, tenant_id: str) -> list:
    rows = session.execute(
        text(
            "SELECT i.item_name AS item_name, "
            "SUM(inv.available_quantity) AS available, "
            "i.reorder_level AS reorder_level "
            "FROM items i "
            "JOIN inventory inv "
            "ON inv.tenant_id = i.tenant_id AND inv.item_id = i.item_id "
            "WHERE i.tenant_id = :tenant_id "
            "GROUP BY i.item_id, i.item_name, i.reorder_level "
            "HAVING SUM(inv.available_quantity) < i.reorder_level "
            "ORDER BY i.item_name"
        ),
        {"tenant_id": tenant_id},
    ).mappings().all()
    return [
        {
            "item_name": row["item_name"],
            "available": float(row["available"]),
            "reorder_level": float(row["reorder_level"]),
        }
        for row in rows
    ]


def get_sales_trend(session, tenant_id: str) -> list:
    rows = session.execute(
        text(
            "SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS month, "
            "SUM(l.quantity * l.unit_price) AS total "
            "FROM sales_orders o "
            "JOIN sales_order_lines l "
            "ON l.tenant_id = o.tenant_id AND l.sales_order_id = o.sales_order_id "
            "WHERE o.tenant_id = :tenant_id AND o.status IN ('CONFIRMED', 'SHIPPED') "
            "GROUP BY month "
            "ORDER BY month"
        ),
        {"tenant_id": tenant_id},
    ).mappings().all()
    return [
        {"month": row["month"], "total": float(row["total"])} for row in rows
    ]


def search_vendors(session, tenant_id: str, keyword: str) -> list:
    pattern = "%" + keyword + "%"
    rows = session.execute(
        text(
            "SELECT vendor_name, city, supplied_categories FROM vendors "
            "WHERE tenant_id = :tenant_id AND approved = TRUE "
            "AND (vendor_name LIKE :pattern OR city LIKE :pattern "
            "OR supplied_categories LIKE :pattern) "
            "ORDER BY vendor_name LIMIT 10"
        ),
        {"tenant_id": tenant_id, "pattern": pattern},
    ).mappings().all()
    return [
        {
            "vendor_name": row["vendor_name"],
            "city": row["city"],
            "supplied_categories": row["supplied_categories"],
        }
        for row in rows
    ]
