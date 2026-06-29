from datetime import date

from app.extensions import db
from app.models import CurrencyRate, PlatformFee, PlatformSettlement
from app.services.currency_service import convert_to_cny, decimalize, round_money
from app.services.voucher_service import accrue_exchange_gain_loss, fee_voucher, settlement_voucher
from app.utils.validators import BusinessError, require_positive


def save_rate(payload):
    rate = CurrencyRate.query.filter_by(currency=payload["currency"], month=payload["month"]).first()
    if not rate:
        rate = CurrencyRate(currency=payload["currency"], month=payload["month"])
        db.session.add(rate)
    rate.rate_to_cny = require_positive(payload["rate_to_cny"], "汇率")
    rate.source = payload.get("source", "manual")
    db.session.commit()
    return rate


def create_platform_fee(payload, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能修改费用单据")
    business_date = date.fromisoformat(payload["business_date"])
    amount_original = require_positive(payload["amount_original"], "费用金额")
    amount_base, rate = convert_to_cny(amount_original, payload.get("currency", "USD"), business_date, payload.get("exchange_rate"))
    fee = PlatformFee(
        company_id=payload["company_id"],
        platform_id=payload["platform_id"],
        fee_no=payload["fee_no"],
        fee_type=payload["fee_type"],
        business_date=business_date,
        currency=payload.get("currency", "USD"),
        exchange_rate=rate,
        amount_original=amount_original,
        amount_base=amount_base,
        status="draft",
    )
    db.session.add(fee)
    db.session.commit()
    return fee


def audit_platform_fee(fee_id, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能审核费用单据")
    fee = PlatformFee.query.get_or_404(fee_id)
    if fee.status != "draft":
        raise BusinessError("仅草稿状态可审核")
    fee.status = "audited"
    fee_voucher(fee)
    db.session.commit()
    return fee


def create_settlement(payload, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能修改平台回款")
    business_date = date.fromisoformat(payload["business_date"])
    amount_original = require_positive(payload["amount_original"], "回款原币金额")
    book_rate = decimalize(payload["book_exchange_rate"])
    settlement_rate = decimalize(payload["settlement_exchange_rate"])
    receivable_base = round_money(amount_original * book_rate)
    received_base = round_money(amount_original * settlement_rate)
    settlement = PlatformSettlement(
        company_id=payload["company_id"],
        platform_id=payload["platform_id"],
        settlement_no=payload["settlement_no"],
        business_date=business_date,
        currency=payload.get("currency", "USD"),
        book_exchange_rate=book_rate,
        settlement_exchange_rate=settlement_rate,
        amount_original=amount_original,
        receivable_base=receivable_base,
        received_base=received_base,
        exchange_gain_loss_base=round_money(received_base - receivable_base),
        status="draft",
    )
    db.session.add(settlement)
    db.session.commit()
    return settlement


def audit_settlement(settlement_id, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能审核平台回款")
    settlement = PlatformSettlement.query.get_or_404(settlement_id)
    if settlement.status != "draft":
        raise BusinessError("仅草稿状态可审核")
    settlement.status = "audited"
    settlement_voucher(settlement)
    db.session.commit()
    return settlement


def accrue_month_end_fx(payload, user_role="admin"):
    if user_role != "admin":
        raise BusinessError("财务人员不能计提汇兑损益")
    voucher = accrue_exchange_gain_loss(
        payload["company_id"], payload["month"], payload.get("currency", "USD"), payload["closing_rate"]
    )
    db.session.commit()
    return voucher
