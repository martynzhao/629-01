from datetime import date

from app.extensions import db
from app.models import OrderDocument, OrderLine, RawDocument
from app.services.currency_service import convert_to_cny, decimalize, round_money
from app.services.inventory_service import current_unit_cost, issue_stock, receive_stock
from app.services.voucher_service import return_voucher, sale_voucher
from app.utils.validators import BusinessError, require_positive


def create_order(payload, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能修改订单业务单据")
    document_type = payload.get("document_type", "sale")
    if document_type not in ("sale", "return"):
        raise BusinessError("订单类型必须为sale或return")
    lines = payload.get("lines") or []
    if not lines:
        raise BusinessError("订单必须包含明细")
    business_date = date.fromisoformat(payload["business_date"])
    original_amount = sum(decimalize(line["quantity"]) * decimalize(line["unit_price_original"]) for line in lines)
    base_amount, rate = convert_to_cny(original_amount, payload.get("currency", "USD"), business_date, payload.get("exchange_rate"))
    order = OrderDocument(
        company_id=payload["company_id"],
        platform_id=payload["platform_id"],
        site_id=payload.get("site_id"),
        warehouse_id=payload["warehouse_id"],
        order_no=payload["order_no"],
        business_date=business_date,
        document_type=document_type,
        shipping_method=payload.get("shipping_method"),
        currency=payload.get("currency", "USD"),
        exchange_rate=rate,
        original_amount=original_amount,
        base_amount=base_amount,
        status="draft",
        raw_document_id=payload.get("raw_document_id"),
    )
    db.session.add(order)
    db.session.flush()
    for line in lines:
        qty = require_positive(line["quantity"], "订单数量")
        unit_price = decimalize(line["unit_price_original"])
        amount_original = qty * unit_price
        amount_base = round_money(amount_original * rate)
        db.session.add(
            OrderLine(
                order_id=order.id,
                sku_id=line["sku_id"],
                quantity=qty,
                unit_price_original=unit_price,
                amount_original=amount_original,
                amount_base=amount_base,
            )
        )
    db.session.commit()
    return order


def audit_order(order_id, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能审核业务单据")
    order = OrderDocument.query.get_or_404(order_id)
    if order.status != "draft":
        raise BusinessError("仅草稿状态可审核")
    lines = OrderLine.query.filter_by(order_id=order.id).all()
    total_cost = decimalize(0)
    if order.document_type == "sale":
        for line in lines:
            unit_cost = current_unit_cost(order.company_id, order.warehouse_id, line.sku_id)
            line.weighted_unit_cost = unit_cost
            line.cost_amount_base = round_money(decimalize(line.quantity) * unit_cost)
            issue_stock(
                order.company_id,
                order.warehouse_id,
                line.sku_id,
                "sale",
                line.id,
                order.business_date,
                line.quantity,
                unit_cost,
            )
            total_cost += decimalize(line.cost_amount_base)
        order.status = "audited"
        sale_voucher(order, order.base_amount, total_cost)
    else:
        for line in lines:
            unit_cost = decimalize(line.weighted_unit_cost) or current_unit_cost(
                order.company_id, order.warehouse_id, line.sku_id
            )
            line.weighted_unit_cost = unit_cost
            line.cost_amount_base = round_money(decimalize(line.quantity) * unit_cost)
            receive_stock(
                order.company_id,
                order.warehouse_id,
                line.sku_id,
                "return",
                line.id,
                order.business_date,
                line.quantity,
                unit_cost,
            )
            total_cost += decimalize(line.cost_amount_base)
        order.status = "audited"
        return_voucher(order, order.base_amount, total_cost)
    db.session.commit()
    return order


def import_clean_orders(rows, source_name="Excel导入"):
    raw = RawDocument(source_name=source_name, source_type="excel", content_json=str(rows), import_status="success")
    db.session.add(raw)
    db.session.commit()
    return raw
