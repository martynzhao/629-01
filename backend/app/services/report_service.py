from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy import func

from app.models import InventoryBalance, OrderDocument, OrderLine, PlatformFee, Sku, VoucherEntry
from app.services.currency_service import decimalize, round_money


def dashboard_summary(company_id=None, platform_id=None, start_date=None, end_date=None):
    order_query = OrderDocument.query
    fee_query = PlatformFee.query
    inventory_query = InventoryBalance.query
    if company_id:
        order_query = order_query.filter_by(company_id=company_id)
        fee_query = fee_query.filter_by(company_id=company_id)
        inventory_query = inventory_query.filter_by(company_id=company_id)
    if platform_id:
        order_query = order_query.filter_by(platform_id=platform_id)
        fee_query = fee_query.filter_by(platform_id=platform_id)
    if start_date:
        order_query = order_query.filter(OrderDocument.business_date >= start_date)
        fee_query = fee_query.filter(PlatformFee.business_date >= start_date)
    if end_date:
        order_query = order_query.filter(OrderDocument.business_date <= end_date)
        fee_query = fee_query.filter(PlatformFee.business_date <= end_date)

    orders = order_query.filter_by(status="audited").all()
    fees = fee_query.filter_by(status="audited").all()
    revenue = sum(decimalize(o.base_amount) for o in orders if o.document_type == "sale")
    revenue_original = sum(decimalize(o.original_amount) for o in orders if o.document_type == "sale")
    refunds = sum(decimalize(o.base_amount) for o in orders if o.document_type == "return")
    refunds_original = sum(decimalize(o.original_amount) for o in orders if o.document_type == "return")
    order_ids = [o.id for o in orders]
    lines = OrderLine.query.filter(OrderLine.order_id.in_(order_ids)).all() if order_ids else []
    cost = sum(decimalize(line.cost_amount_base) for line in lines)
    platform_fees = sum(decimalize(f.amount_base) for f in fees if f.fee_type != "ad")
    ad_fees = sum(decimalize(f.amount_base) for f in fees if f.fee_type == "ad")
    inventory_asset = sum(decimalize(i.amount_base) for i in inventory_query.all())
    gross_profit = revenue - refunds - cost - platform_fees - ad_fees
    return {
        "cards": {
            "total_revenue": _money_pair(revenue_original, revenue),
            "order_count": {"value": len([o for o in orders if o.document_type == "sale"])},
            "refund_amount": _money_pair(refunds_original, refunds),
            "outbound_cost": _money_pair(0, cost),
            "ad_fee": _money_pair(0, ad_fees),
            "platform_fee": _money_pair(0, platform_fees),
            "inventory_asset": _money_pair(0, inventory_asset),
            "gross_profit": _money_pair(0, gross_profit),
        },
        "revenue_pie": _group_orders(orders, "platform_id"),
        "fee_pie": _group_fees(fees),
        "sales_30_days": _sales_30_days(orders),
        "sku_top10": _sku_top10(lines),
    }


def sales_return_detail(filters):
    query = OrderDocument.query.filter_by(status="audited")
    if filters.get("company_id"):
        query = query.filter_by(company_id=filters["company_id"])
    if filters.get("platform_id"):
        query = query.filter_by(platform_id=filters["platform_id"])
    if filters.get("shipping_method"):
        query = query.filter(OrderDocument.shipping_method == filters["shipping_method"])
    if filters.get("start_date"):
        query = query.filter(OrderDocument.business_date >= filters["start_date"])
    if filters.get("end_date"):
        query = query.filter(OrderDocument.business_date <= filters["end_date"])
    orders = query.all()
    rows = []
    for order in orders:
        lines = OrderLine.query.filter_by(order_id=order.id).all()
        for line in lines:
            sku = Sku.query.get(line.sku_id)
            if filters.get("sku") and filters["sku"].lower() not in sku.sku_code.lower():
                continue
            rows.append(
                {
                    "business_date": order.business_date.isoformat(),
                    "company_id": order.company_id,
                    "platform_id": order.platform_id,
                    "sku": sku.sku_code,
                    "order_no": order.order_no,
                    "document_type": "销售单" if order.document_type == "sale" else "退货单",
                    "quantity": float(line.quantity),
                    "amount_original": float(line.amount_original),
                    "amount_base": float(line.amount_base),
                    "warehouse_id": order.warehouse_id,
                }
            )
    sale_amount = sum(decimalize(row["amount_base"]) for row in rows if row["document_type"] == "销售单")
    return_amount = sum(decimalize(row["amount_base"]) for row in rows if row["document_type"] == "退货单")
    sale_count = len([row for row in rows if row["document_type"] == "销售单"])
    return_count = len([row for row in rows if row["document_type"] == "退货单"])
    return {
        "summary": {
            "sale_amount": float(round_money(sale_amount)),
            "return_amount": float(round_money(return_amount)),
            "net_sale_amount": float(round_money(sale_amount - return_amount)),
            "order_count": sale_count,
            "return_rate": float(return_count / sale_count) if sale_count else 0,
        },
        "items": rows,
    }


def account_balance_report():
    rows = (
        VoucherEntry.query.with_entities(
            VoucherEntry.account_code,
            VoucherEntry.account_name,
            VoucherEntry.direction,
            func.sum(VoucherEntry.amount_base),
        )
        .group_by(VoucherEntry.account_code, VoucherEntry.account_name, VoucherEntry.direction)
        .all()
    )
    balances = defaultdict(lambda: {"debit": 0, "credit": 0})
    for code, name, direction, amount in rows:
        balances[(code, name)][direction] += float(amount or 0)
    return [
        {"account_code": code, "account_name": name, "debit": value["debit"], "credit": value["credit"]}
        for (code, name), value in balances.items()
    ]


def _money_pair(original, base):
    return {"original_currency": "USD", "original_amount": float(round_money(original)), "base_currency": "CNY", "base_amount": float(round_money(base))}


def _group_orders(orders, key):
    grouped = defaultdict(float)
    for order in orders:
        if order.document_type == "sale":
            grouped[str(getattr(order, key))] += float(order.base_amount)
    return [{"name": key, "value": value} for key, value in grouped.items()]


def _group_fees(fees):
    grouped = defaultdict(float)
    for fee in fees:
        grouped[fee.fee_type] += float(fee.amount_base)
    return [{"name": key, "value": value} for key, value in grouped.items()]


def _sales_30_days(orders):
    today = date.today()
    grouped = {(today - timedelta(days=i)).isoformat(): 0 for i in range(29, -1, -1)}
    for order in orders:
        key = order.business_date.isoformat()
        if key in grouped and order.document_type == "sale":
            grouped[key] += float(order.base_amount)
    return [{"date": key, "value": value} for key, value in grouped.items()]


def _sku_top10(lines):
    grouped = defaultdict(float)
    for line in lines:
        sku = Sku.query.get(line.sku_id)
        grouped[sku.sku_code] += float(line.quantity)
    return [{"sku": sku, "quantity": qty} for sku, qty in sorted(grouped.items(), key=lambda item: item[1], reverse=True)[:10]]
