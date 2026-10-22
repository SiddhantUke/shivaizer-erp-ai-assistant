from app.assistant.tools import TOOL_PERMISSIONS, run_tool
from app.audit import write_audit_event
from app.db import AnalyticsSession, AppSession
from app.permissions import has_permission

VENDOR_KEYWORDS = [
    "steel", "copper", "fasteners", "electrical", "metal",
    "industrial", "delhi", "noida", "gurugram", "faridabad", "mumbai",
]

SUPPORTED = (
    "I can help with: total sales, total purchases, sales margin "
    "(authorised roles only), top products, top vendors, low stock "
    "items, monthly sales trend, and finding approved vendors."
)


def find_keyword(text: str) -> str:
    for word in VENDOR_KEYWORDS:
        if word in text:
            return word
    return ""


def choose_tool(question: str):
    q = question.lower()
    if "margin" in q or "profit" in q:
        return "margin_summary", ""
    if "low stock" in q or "reorder" in q or "stock" in q:
        return "low_stock", ""
    if "vendor" in q or "supplier" in q:
        if "top" in q or "biggest" in q or "highest" in q:
            return "top_vendors", ""
        return "vendor_search", find_keyword(q)
    if "product" in q:
        return "top_products", ""
    if "purchase" in q or "buying" in q:
        return "purchase_summary", ""
    if "trend" in q or "month" in q:
        return "sales_trend", ""
    if "sales" in q or "revenue" in q or "sold" in q:
        return "sales_summary", ""
    return None, ""


def money(value: float) -> str:
    return "Rs. " + format(value, ",.0f")


def format_answer(tool_name: str, data: dict) -> str:
    if tool_name == "sales_summary":
        return (
            "Your total eligible sales are " + money(data["total_sales"])
            + " from " + str(data["order_count"])
            + " confirmed or shipped orders."
        )
    if tool_name == "purchase_summary":
        return (
            "Your total eligible purchases are "
            + money(data["total_purchases"])
            + " from approved or received orders."
        )
    if tool_name == "margin_summary":
        return (
            "Your sales margin on eligible orders is "
            + money(data["sales_margin"]) + "."
        )
    if tool_name == "top_products":
        if not data["products"]:
            return "No sales data is available yet."
        lines = []
        for index, product in enumerate(data["products"], start=1):
            lines.append(
                str(index) + ". " + product["item_name"]
                + " - " + money(product["revenue"])
            )
        return "Top products by sales revenue: " + "; ".join(lines) + "."
    if tool_name == "top_vendors":
        if not data["vendors"]:
            return "No purchase data is available yet."
        lines = []
        for index, vendor in enumerate(data["vendors"], start=1):
            lines.append(
                str(index) + ". " + vendor["vendor_name"]
                + " - " + money(vendor["total_purchases"])
            )
        return "Top vendors by purchase value: " + "; ".join(lines) + "."
    if tool_name == "low_stock":
        if not data["items"]:
            return "No items are below their reorder level right now."
        lines = []
        for item in data["items"]:
            lines.append(
                item["item_name"] + " (available "
                + format(item["available"], ",.0f")
                + ", reorder level "
                + format(item["reorder_level"], ",.0f") + ")"
            )
        return (
            "These items are below their reorder level: "
            + "; ".join(lines) + "."
        )
    if tool_name == "sales_trend":
        if not data["trend"]:
            return "No sales data is available yet."
        lines = []
        for point in data["trend"]:
            lines.append(point["month"] + ": " + money(point["total"]))
        return "Sales by month: " + "; ".join(lines) + "."
    if tool_name == "vendor_search":
        if not data["vendors"]:
            return (
                "I could not find any approved vendor matching your "
                "search. Only approved vendors are shown."
            )
        lines = []
        for vendor in data["vendors"]:
            lines.append(
                vendor["vendor_name"] + " (" + vendor["city"]
                + ") - supplies: " + vendor["supplied_categories"]
            )
        return "Approved vendors matching your search: " + "; ".join(lines) + "."
    return "Here is the information you asked for."


def record_audit(current_user: dict, outcome: str, detail: str):
    with AppSession() as session:
        write_audit_event(
            session,
            user_id=current_user["user_id"],
            username=current_user["username"],
            tenant_id=current_user["tenant_id"],
            action="ASSISTANT_ASK",
            outcome=outcome,
            detail=detail,
        )


def answer_question(question: str, current_user: dict) -> dict:
    tenant_id = current_user["tenant_id"]
    role = current_user["role"]
    tool_name, keyword = choose_tool(question)

    if tool_name is None:
        record_audit(current_user, "UNKNOWN", "no matching tool")
        return {
            "answer": (
                "I could not match that question to a supported report. "
                + SUPPORTED
            ),
            "tool": None,
            "data": None,
            "allowed": False,
        }

    needed = TOOL_PERMISSIONS[tool_name]
    if not has_permission(role, needed):
        record_audit(current_user, "DENIED", tool_name)
        return {
            "answer": (
                "I am sorry, I cannot share that information. Your role ("
                + role
                + ") does not have permission to view it. "
                "This attempt has been recorded."
            ),
            "tool": tool_name,
            "data": None,
            "allowed": False,
        }

    with AnalyticsSession() as session:
        data = run_tool(session, tool_name, tenant_id, keyword)
    record_audit(current_user, "ALLOWED", tool_name)
    return {
        "answer": format_answer(tool_name, data),
        "tool": tool_name,
        "data": data,
        "allowed": True,
    }
