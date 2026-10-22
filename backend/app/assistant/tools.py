from app import analytics

TOOL_PERMISSIONS = {
    "sales_summary": "sales.view",
    "purchase_summary": "purchase.view",
    "margin_summary": "margin.view",
    "top_products": "sales.view",
    "top_vendors": "purchase.view",
    "low_stock": "inventory.view",
    "sales_trend": "sales.view",
    "vendor_search": "vendors.view",
}


def run_tool(session, tool_name: str, tenant_id: str, keyword: str = ""):
    if tool_name == "sales_summary":
        return {
            "total_sales": analytics.get_total_sales(session, tenant_id),
            "order_count": analytics.get_sales_order_count(session, tenant_id),
        }
    if tool_name == "purchase_summary":
        return {
            "total_purchases": analytics.get_total_purchases(session, tenant_id)
        }
    if tool_name == "margin_summary":
        return {"sales_margin": analytics.get_sales_margin(session, tenant_id)}
    if tool_name == "top_products":
        return {"products": analytics.get_top_products(session, tenant_id)}
    if tool_name == "top_vendors":
        return {"vendors": analytics.get_top_vendors(session, tenant_id)}
    if tool_name == "low_stock":
        return {"items": analytics.get_low_stock_items(session, tenant_id)}
    if tool_name == "sales_trend":
        return {"trend": analytics.get_sales_trend(session, tenant_id)}
    if tool_name == "vendor_search":
        return {
            "vendors": analytics.search_vendors(session, tenant_id, keyword)
        }
    return {}
