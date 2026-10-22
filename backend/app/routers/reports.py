from fastapi import APIRouter, Depends

from app import analytics
from app.db import AnalyticsSession
from app.deps import require_permission
from app.permissions import has_permission

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary")
def summary(current_user: dict = Depends(require_permission("dashboard.view"))):
    tenant_id = current_user["tenant_id"]
    role = current_user["role"]
    result = {"tenant_id": tenant_id}
    with AnalyticsSession() as session:
        if has_permission(role, "sales.view"):
            result["sales"] = {
                "total_sales": analytics.get_total_sales(session, tenant_id),
                "order_count": analytics.get_sales_order_count(session, tenant_id),
            }
        if has_permission(role, "purchase.view"):
            result["purchase"] = {
                "total_purchases": analytics.get_total_purchases(session, tenant_id)
            }
        if has_permission(role, "margin.view"):
            result["margin"] = {
                "sales_margin": analytics.get_sales_margin(session, tenant_id)
            }
        if has_permission(role, "inventory.view"):
            result["inventory"] = {
                "low_stock_items": analytics.get_low_stock_count(session, tenant_id)
            }
    return result


@router.get("/margin")
def margin(current_user: dict = Depends(require_permission("margin.view"))):
    with AnalyticsSession() as session:
        return {
            "tenant_id": current_user["tenant_id"],
            "sales_margin": analytics.get_sales_margin(
                session, current_user["tenant_id"]
            ),
        }
