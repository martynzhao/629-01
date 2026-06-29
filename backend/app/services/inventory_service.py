from decimal import Decimal

from app.extensions import db
from app.models import InventoryBalance, InventoryMovement, MonthlyInventoryCost, Sku
from app.services.currency_service import decimalize, get_month, round_cost, round_money
from app.utils.validators import BusinessError


def _movement_no(prefix, source_id, sku_id, warehouse_id):
    return f"{prefix}-{source_id}-{sku_id}-{warehouse_id}"


def get_or_create_balance(company_id, warehouse_id, sku_id):
    balance = InventoryBalance.query.filter_by(
        company_id=company_id, warehouse_id=warehouse_id, sku_id=sku_id
    ).first()
    if not balance:
        balance = InventoryBalance(company_id=company_id, warehouse_id=warehouse_id, sku_id=sku_id)
        db.session.add(balance)
        db.session.flush()
    return balance


def add_movement(company_id, warehouse_id, sku_id, source_type, source_id, business_date, quantity_in=0, quantity_out=0, unit_cost_base=0):
    quantity_in = decimalize(quantity_in)
    quantity_out = decimalize(quantity_out)
    unit_cost_base = decimalize(unit_cost_base)
    if quantity_in < 0 or quantity_out < 0:
        raise BusinessError("库存出入库数量不能为负数")
    amount_base = round_money((quantity_in - quantity_out) * unit_cost_base)
    movement = InventoryMovement(
        company_id=company_id,
        warehouse_id=warehouse_id,
        sku_id=sku_id,
        movement_no=_movement_no(source_type.upper(), source_id, sku_id, warehouse_id),
        source_type=source_type,
        source_id=source_id,
        business_date=business_date,
        quantity_in=quantity_in,
        quantity_out=quantity_out,
        unit_cost_base=unit_cost_base,
        amount_base=amount_base,
    )
    db.session.add(movement)

    balance = get_or_create_balance(company_id, warehouse_id, sku_id)
    new_quantity = decimalize(balance.quantity) + quantity_in - quantity_out
    new_amount = decimalize(balance.amount_base) + amount_base
    if new_quantity < 0:
        sku = Sku.query.get(sku_id)
        raise BusinessError(f"库存不足：{sku.sku_code if sku else sku_id}")
    balance.quantity = new_quantity
    balance.amount_base = round_money(new_amount)
    balance.weighted_unit_cost = round_cost(new_amount / new_quantity) if new_quantity else Decimal("0")
    return movement


def receive_stock(company_id, warehouse_id, sku_id, source_type, source_id, business_date, quantity, unit_cost_base):
    return add_movement(
        company_id, warehouse_id, sku_id, source_type, source_id, business_date, quantity_in=quantity, unit_cost_base=unit_cost_base
    )


def issue_stock(company_id, warehouse_id, sku_id, source_type, source_id, business_date, quantity, unit_cost_base=None):
    if unit_cost_base is None:
        unit_cost_base = current_unit_cost(company_id, warehouse_id, sku_id)
    return add_movement(
        company_id, warehouse_id, sku_id, source_type, source_id, business_date, quantity_out=quantity, unit_cost_base=unit_cost_base
    )


def current_unit_cost(company_id, warehouse_id, sku_id):
    balance = InventoryBalance.query.filter_by(
        company_id=company_id, warehouse_id=warehouse_id, sku_id=sku_id
    ).first()
    if not balance or decimalize(balance.quantity) <= 0:
        raise BusinessError("无可用库存成本，需先采购入库或完成月末成本计算")
    return decimalize(balance.weighted_unit_cost)


def month_end_weighted_cost(company_id, month):
    """月末一次加权平均：单品加权单价=(期初金额+本期入库金额)/(期初数量+本期入库数量)。"""
    sku_ids = [row[0] for row in db.session.query(InventoryMovement.sku_id).filter_by(company_id=company_id).distinct()]
    results = []
    for sku_id in sku_ids:
        movements = InventoryMovement.query.filter(
            InventoryMovement.company_id == company_id,
            InventoryMovement.sku_id == sku_id,
        ).all()
        opening_qty = Decimal("0")
        opening_amount = Decimal("0")
        inbound_qty = Decimal("0")
        inbound_amount = Decimal("0")
        closing_qty = Decimal("0")
        closing_amount = Decimal("0")
        for item in movements:
            qty_delta = decimalize(item.quantity_in) - decimalize(item.quantity_out)
            amount_delta = decimalize(item.amount_base)
            item_month = get_month(item.business_date)
            if item_month < month:
                opening_qty += qty_delta
                opening_amount += amount_delta
            if item_month == month and decimalize(item.quantity_in) > 0:
                inbound_qty += decimalize(item.quantity_in)
                inbound_amount += decimalize(item.amount_base)
            if item_month <= month:
                closing_qty += qty_delta
                closing_amount += amount_delta

        denominator = opening_qty + inbound_qty
        weighted = round_cost((opening_amount + inbound_amount) / denominator) if denominator else Decimal("0")
        record = MonthlyInventoryCost.query.filter_by(company_id=company_id, sku_id=sku_id, month=month).first()
        if not record:
            record = MonthlyInventoryCost(company_id=company_id, sku_id=sku_id, month=month)
            db.session.add(record)
        record.opening_quantity = opening_qty
        record.opening_amount_base = round_money(opening_amount)
        record.inbound_quantity = inbound_qty
        record.inbound_amount_base = round_money(inbound_amount)
        record.weighted_unit_cost = weighted
        record.closing_quantity = closing_qty
        record.closing_amount_base = round_money(closing_amount)
        _apply_month_cost_to_sales(company_id, sku_id, month, weighted)
        results.append(record)
    db.session.commit()
    return results


def _apply_month_cost_to_sales(company_id, sku_id, month, weighted_unit_cost):
    from app.models import OrderDocument, OrderLine

    lines = (
        OrderLine.query.join(OrderDocument, OrderLine.order_id == OrderDocument.id)
        .filter(OrderDocument.company_id == company_id, OrderLine.sku_id == sku_id)
        .filter(OrderDocument.business_date >= f"{month}-01", OrderDocument.business_date <= f"{month}-31")
        .all()
    )
    for line in lines:
        line.weighted_unit_cost = weighted_unit_cost
        line.cost_amount_base = round_money(decimalize(line.quantity) * weighted_unit_cost)
