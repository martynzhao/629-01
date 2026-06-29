from decimal import Decimal, ROUND_HALF_UP

from app.models import CurrencyRate
from app.utils.validators import BusinessError


TWOPLACES = Decimal("0.01")
FOURPLACES = Decimal("0.0001")


def decimalize(value):
    return Decimal(str(value or 0))


def round_money(value):
    return decimalize(value).quantize(TWOPLACES, rounding=ROUND_HALF_UP)


def round_cost(value):
    return decimalize(value).quantize(FOURPLACES, rounding=ROUND_HALF_UP)


def get_month(value):
    if isinstance(value, str):
        return value[:7]
    return value.strftime("%Y-%m")


def get_rate(currency, business_date):
    if currency == "CNY":
        return Decimal("1")
    month = get_month(business_date)
    rate = CurrencyRate.query.filter_by(currency=currency, month=month).first()
    if not rate:
        raise BusinessError(f"缺少{month}月份{currency}兑人民币汇率")
    return decimalize(rate.rate_to_cny)


def convert_to_cny(amount_original, currency, business_date, exchange_rate=None):
    rate = decimalize(exchange_rate) if exchange_rate else get_rate(currency, business_date)
    return round_money(decimalize(amount_original) * rate), rate
