from decimal import Decimal


class BusinessError(ValueError):
    pass


def require_positive(value, field_name):
    amount = Decimal(str(value or 0))
    if amount <= 0:
        raise BusinessError(f"{field_name}必须大于0")
    return amount


def require_non_negative(value, field_name):
    amount = Decimal(str(value or 0))
    if amount < 0:
        raise BusinessError(f"{field_name}不能为负数")
    return amount


def require_status_editable(status):
    if status != "draft":
        raise BusinessError("单据审核后禁止修改，请通过红字冲销处理")


def require_role(user_role, allowed_roles):
    if user_role not in allowed_roles:
        raise BusinessError("当前角色无权执行该操作")
