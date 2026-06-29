from datetime import date
from decimal import Decimal

from app.extensions import db
from app.models import AccountSubject, PlatformSettlement, Voucher, VoucherEntry
from app.services.currency_service import decimalize, round_money
from app.utils.validators import BusinessError


ACCOUNT = {
    "bank": "1002",
    "receivable": "1122",
    "inventory": "1405",
    "payable": "2202",
    "revenue": "6001",
    "cost": "6401",
    "selling_expense": "6601",
    "commission": "6601.01",
    "ad": "6601.02",
    "rent": "6601.03",
    "withdraw": "6601.04",
    "fx": "6603",
}


def _account(code):
    subject = AccountSubject.query.filter_by(code=code).first()
    if not subject:
        raise BusinessError(f"缺少会计科目：{code}")
    return subject


def _voucher_no(source_type, source_id):
    return f"V-{source_type.upper()}-{source_id}"


def create_voucher(company_id, source_type, source_id, business_date, summary, entries, is_red=False):
    debit = sum(decimalize(item["amount_base"]) for item in entries if item["direction"] == "debit")
    credit = sum(decimalize(item["amount_base"]) for item in entries if item["direction"] == "credit")
    if round_money(debit) != round_money(credit):
        raise BusinessError(f"凭证借贷不平：借方{debit}，贷方{credit}")

    existing = Voucher.query.filter_by(source_type=source_type, source_id=source_id).first()
    if existing:
        return existing

    voucher = Voucher(
        company_id=company_id,
        voucher_no=_voucher_no(source_type, source_id),
        source_type=source_type,
        source_id=source_id,
        business_date=business_date,
        summary=summary,
        status="posted",
        is_red=is_red,
    )
    db.session.add(voucher)
    db.session.flush()
    for item in entries:
        subject = _account(item["account_code"])
        db.session.add(
            VoucherEntry(
                voucher_id=voucher.id,
                account_code=subject.code,
                account_name=subject.name,
                direction=item["direction"],
                currency=item.get("currency", "CNY"),
                exchange_rate=item.get("exchange_rate", 1),
                amount_original=item.get("amount_original", item["amount_base"]),
                amount_base=item["amount_base"],
                partner_id=item.get("partner_id"),
                sku_id=item.get("sku_id"),
            )
        )
    return voucher


def purchase_receipt_voucher(receipt, supplier_id):
    amount = decimalize(receipt.goods_amount_base) + decimalize(receipt.freight_amount_base) + decimalize(receipt.duty_amount_base)
    return create_voucher(
        receipt.company_id,
        "purchase_receipt",
        receipt.id,
        receipt.business_date,
        f"采购入库{receipt.receipt_no}",
        [
            {"account_code": ACCOUNT["inventory"], "direction": "debit", "amount_base": amount},
            {
                "account_code": ACCOUNT["payable"],
                "direction": "credit",
                "currency": receipt.currency,
                "exchange_rate": receipt.exchange_rate,
                "amount_original": receipt.goods_amount_original,
                "amount_base": amount,
                "partner_id": supplier_id,
            },
        ],
    )


def sale_voucher(order, revenue_base, cost_base):
    entries = [
        {
            "account_code": ACCOUNT["receivable"],
            "direction": "debit",
            "currency": order.currency,
            "exchange_rate": order.exchange_rate,
            "amount_original": order.original_amount,
            "amount_base": revenue_base,
        },
        {
            "account_code": ACCOUNT["revenue"],
            "direction": "credit",
            "currency": order.currency,
            "exchange_rate": order.exchange_rate,
            "amount_original": order.original_amount,
            "amount_base": revenue_base,
        },
    ]
    if decimalize(cost_base) > 0:
        entries.extend(
            [
                {"account_code": ACCOUNT["cost"], "direction": "debit", "amount_base": cost_base},
                {"account_code": ACCOUNT["inventory"], "direction": "credit", "amount_base": cost_base},
            ]
        )
    return create_voucher(order.company_id, "sale", order.id, order.business_date, f"销售确认收入并结转成本{order.order_no}", entries)


def return_voucher(order, revenue_base, cost_base):
    red_revenue = abs(decimalize(revenue_base))
    red_cost = abs(decimalize(cost_base))
    entries = [
        {
            "account_code": ACCOUNT["revenue"],
            "direction": "debit",
            "currency": order.currency,
            "exchange_rate": order.exchange_rate,
            "amount_original": abs(decimalize(order.original_amount)),
            "amount_base": red_revenue,
        },
        {
            "account_code": ACCOUNT["receivable"],
            "direction": "credit",
            "currency": order.currency,
            "exchange_rate": order.exchange_rate,
            "amount_original": abs(decimalize(order.original_amount)),
            "amount_base": red_revenue,
        },
    ]
    if red_cost > 0:
        entries.extend(
            [
                {"account_code": ACCOUNT["inventory"], "direction": "debit", "amount_base": red_cost},
                {"account_code": ACCOUNT["cost"], "direction": "credit", "amount_base": red_cost},
            ]
        )
    return create_voucher(order.company_id, "return", order.id, order.business_date, f"售后退货红字冲销{order.order_no}", entries, is_red=True)


def fee_voucher(fee):
    code = ACCOUNT.get(fee.fee_type, ACCOUNT["selling_expense"])
    return create_voucher(
        fee.company_id,
        "platform_fee",
        fee.id,
        fee.business_date,
        f"平台费用{fee.fee_no}",
        [
            {
                "account_code": code,
                "direction": "debit",
                "currency": fee.currency,
                "exchange_rate": fee.exchange_rate,
                "amount_original": fee.amount_original,
                "amount_base": fee.amount_base,
            },
            {
                "account_code": ACCOUNT["receivable"],
                "direction": "credit",
                "currency": fee.currency,
                "exchange_rate": fee.exchange_rate,
                "amount_original": fee.amount_original,
                "amount_base": fee.amount_base,
            },
        ],
    )


def settlement_voucher(settlement):
    gain_loss = decimalize(settlement.exchange_gain_loss_base)
    entries = [
        {
            "account_code": ACCOUNT["bank"],
            "direction": "debit",
            "currency": settlement.currency,
            "exchange_rate": settlement.settlement_exchange_rate,
            "amount_original": settlement.amount_original,
            "amount_base": settlement.received_base,
        },
        {
            "account_code": ACCOUNT["receivable"],
            "direction": "credit",
            "currency": settlement.currency,
            "exchange_rate": settlement.book_exchange_rate,
            "amount_original": settlement.amount_original,
            "amount_base": settlement.receivable_base,
        },
    ]
    if gain_loss > 0:
        entries.append({"account_code": ACCOUNT["fx"], "direction": "credit", "amount_base": gain_loss})
    elif gain_loss < 0:
        entries.append({"account_code": ACCOUNT["fx"], "direction": "debit", "amount_base": abs(gain_loss)})
    return create_voucher(settlement.company_id, "platform_settlement", settlement.id, settlement.business_date, f"平台回款{settlement.settlement_no}", entries)


def accrue_exchange_gain_loss(company_id, month, currency, closing_rate):
    settlements = PlatformSettlement.query.filter_by(company_id=company_id, currency=currency, status="audited").all()
    total = Decimal("0")
    for item in settlements:
        revalued = decimalize(item.amount_original) * decimalize(closing_rate)
        total += revalued - decimalize(item.receivable_base)
    if total == 0:
        return None
    amount = round_money(abs(total))
    entries = (
        [
            {"account_code": ACCOUNT["receivable"], "direction": "debit", "amount_base": amount},
            {"account_code": ACCOUNT["fx"], "direction": "credit", "amount_base": amount},
        ]
        if total > 0
        else [
            {"account_code": ACCOUNT["fx"], "direction": "debit", "amount_base": amount},
            {"account_code": ACCOUNT["receivable"], "direction": "credit", "amount_base": amount},
        ]
    )
    return create_voucher(company_id, f"exchange_gain_loss_{month}", 0, date.today(), f"{month}月末汇兑损益计提", entries)
