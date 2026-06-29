from datetime import date
from decimal import Decimal

from app.extensions import db
from app.models import PurchaseReceipt, PurchaseReceiptLine
from app.services.currency_service import convert_to_cny, decimalize, round_cost, round_money
from app.services.inventory_service import receive_stock
from app.services.voucher_service import purchase_receipt_voucher
from app.utils.validators import BusinessError, require_positive


def create_purchase_receipt(payload, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能修改采购入库业务单据")
    lines = payload.get("lines") or []
    if not lines:
        raise BusinessError("采购入库必须包含明细")
    business_date = date.fromisoformat(payload["business_date"])
    goods_original = sum(decimalize(line["quantity"]) * decimalize(line["unit_price_original"]) for line in lines)
    goods_base, rate = convert_to_cny(goods_original, payload.get("currency", "CNY"), business_date, payload.get("exchange_rate"))
    freight_base = decimalize(payload.get("freight_amount_base", 0))
    duty_base = decimalize(payload.get("duty_amount_base", 0))
    if freight_base < 0 or duty_base < 0:
        raise BusinessError("头程运费和进口关税不能为负数")

    receipt = PurchaseReceipt(
        company_id=payload["company_id"],
        supplier_id=payload["supplier_id"],
        warehouse_id=payload["warehouse_id"],
        receipt_no=payload["receipt_no"],
        business_date=business_date,
        currency=payload.get("currency", "CNY"),
        exchange_rate=rate,
        goods_amount_original=goods_original,
        goods_amount_base=goods_base,
        freight_amount_base=freight_base,
        duty_amount_base=duty_base,
        status="draft",
    )
    db.session.add(receipt)
    db.session.flush()
    _allocate_receipt_cost(receipt, lines)
    db.session.commit()
    return receipt


def _allocate_receipt_cost(receipt, lines):
    total_qty = sum(require_positive(line["quantity"], "采购数量") for line in lines)
    if total_qty <= 0:
        raise BusinessError("采购总数量必须大于0")
    freight_total = decimalize(receipt.freight_amount_base)
    duty_total = decimalize(receipt.duty_amount_base)
    for line in lines:
        qty = decimalize(line["quantity"])
        unit_original = decimalize(line["unit_price_original"])
        goods_original = qty * unit_original
        goods_base = round_money(goods_original * decimalize(receipt.exchange_rate))
        ratio = qty / total_qty
        allocated_freight = round_money(freight_total * ratio)
        allocated_duty = round_money(duty_total * ratio)
        total_cost = round_money(goods_base + allocated_freight + allocated_duty)
        unit_cost = round_cost(total_cost / qty)
        db.session.add(
            PurchaseReceiptLine(
                receipt_id=receipt.id,
                sku_id=line["sku_id"],
                quantity=qty,
                unit_price_original=unit_original,
                goods_amount_original=goods_original,
                goods_amount_base=goods_base,
                allocated_freight_base=allocated_freight,
                allocated_duty_base=allocated_duty,
                unit_cost_base=unit_cost,
                total_cost_base=total_cost,
            )
        )


def audit_purchase_receipt(receipt_id, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能审核采购入库业务单据")
    receipt = PurchaseReceipt.query.get_or_404(receipt_id)
    if receipt.status != "draft":
        raise BusinessError("仅草稿状态可审核")
    lines = PurchaseReceiptLine.query.filter_by(receipt_id=receipt.id).all()
    for line in lines:
        receive_stock(
            receipt.company_id,
            receipt.warehouse_id,
            line.sku_id,
            "purchase",
            receipt.id,
            receipt.business_date,
            line.quantity,
            line.unit_cost_base,
        )
    receipt.status = "audited"
    purchase_receipt_voucher(receipt, receipt.supplier_id)
    db.session.commit()
    return receipt
