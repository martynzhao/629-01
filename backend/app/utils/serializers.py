from datetime import date, datetime
from decimal import Decimal


def to_dict(model):
    data = {}
    for column in model.__table__.columns:
        value = getattr(model, column.name)
        if isinstance(value, Decimal):
            value = float(value)
        elif isinstance(value, (date, datetime)):
            value = value.isoformat()
        data[column.name] = value
    return data


def page_result(query, page=1, page_size=20):
    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 20), 1), 200)
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)
    return {
        "items": [to_dict(item) for item in pagination.items],
        "total": pagination.total,
        "page": page,
        "page_size": page_size,
    }
