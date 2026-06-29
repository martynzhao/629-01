from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import (
    AccountSubject,
    Company,
    CurrencyRate,
    InventoryBalance,
    MonthlyInventoryCost,
    OrderDocument,
    Partner,
    Platform,
    PlatformFee,
    PlatformSettlement,
    PurchaseReceipt,
    Sku,
    User,
    Voucher,
    Warehouse,
)
from app.services.database_service import backup_database, init_database
from app.services.finance_service import (
    accrue_month_end_fx,
    audit_platform_fee,
    audit_settlement,
    create_platform_fee,
    create_settlement,
    save_rate,
)
from app.services.inventory_service import month_end_weighted_cost
from app.services.order_service import audit_order, create_order
from app.services.purchase_service import audit_purchase_receipt, create_purchase_receipt
from app.services.report_service import account_balance_report, dashboard_summary, sales_return_detail
from app.utils.excel_importer import normalize_order_rows, read_order_excel
from app.utils.serializers import page_result, to_dict
from app.utils.validators import BusinessError

api_bp = Blueprint("api", __name__)


MODEL_MAP = {
    "companies": Company,
    "platforms": Platform,
    "warehouses": Warehouse,
    "partners": Partner,
    "skus": Sku,
    "accounts": AccountSubject,
    "rates": CurrencyRate,
    "users": User,
    "vouchers": Voucher,
    "inventory": InventoryBalance,
    "monthly-costs": MonthlyInventoryCost,
}


@api_bp.errorhandler(BusinessError)
def handle_business_error(error):
    return jsonify({"message": str(error)}), 400


@api_bp.errorhandler(404)
def handle_not_found(_error):
    return jsonify({"message": "数据不存在"}), 404


@api_bp.get("/init")
def init():
    init_database()
    return jsonify({"message": "数据库初始化完成"})


@api_bp.route("/masters/<name>", methods=["GET", "POST"])
def masters(name):
    model = MODEL_MAP.get(name)
    if not model:
        raise BusinessError("未知档案类型")
    if request.method == "GET":
        return jsonify(page_result(model.query.order_by(model.id.desc()), request.args.get("page"), request.args.get("page_size")))
    _require_admin()
    item = model(**request.json)
    db.session.add(item)
    db.session.commit()
    return jsonify(to_dict(item))


@api_bp.route("/purchase-receipts", methods=["GET", "POST"])
def purchase_receipts():
    if request.method == "GET":
        return jsonify(page_result(PurchaseReceipt.query.order_by(PurchaseReceipt.id.desc()), request.args.get("page"), request.args.get("page_size")))
    receipt = create_purchase_receipt(request.json, _role())
    return jsonify(to_dict(receipt))


@api_bp.post("/purchase-receipts/<int:receipt_id>/audit")
def audit_receipt(receipt_id):
    return jsonify(to_dict(audit_purchase_receipt(receipt_id, _role())))


@api_bp.route("/orders", methods=["GET", "POST"])
def orders():
    if request.method == "GET":
        return jsonify(page_result(OrderDocument.query.order_by(OrderDocument.id.desc()), request.args.get("page"), request.args.get("page_size")))
    order = create_order(request.json, _role())
    return jsonify(to_dict(order))


@api_bp.post("/orders/<int:order_id>/audit")
def audit_order_route(order_id):
    return jsonify(to_dict(audit_order(order_id, _role())))


@api_bp.post("/orders/import-excel")
def import_orders():
    file = request.files.get("file")
    if not file:
        raise BusinessError("请上传Excel文件")
    rows = normalize_order_rows(read_order_excel(file))
    return jsonify({"items": rows, "message": "订单清洗完成，请确认后保存为销售单或退货单"})


@api_bp.route("/fees", methods=["GET", "POST"])
def fees():
    if request.method == "GET":
        return jsonify(page_result(PlatformFee.query.order_by(PlatformFee.id.desc()), request.args.get("page"), request.args.get("page_size")))
    return jsonify(to_dict(create_platform_fee(request.json, _role())))


@api_bp.post("/fees/<int:fee_id>/audit")
def audit_fee(fee_id):
    return jsonify(to_dict(audit_platform_fee(fee_id, _role())))


@api_bp.route("/settlements", methods=["GET", "POST"])
def settlements():
    if request.method == "GET":
        return jsonify(page_result(PlatformSettlement.query.order_by(PlatformSettlement.id.desc()), request.args.get("page"), request.args.get("page_size")))
    return jsonify(to_dict(create_settlement(request.json, _role())))


@api_bp.post("/settlements/<int:settlement_id>/audit")
def audit_settlement_route(settlement_id):
    return jsonify(to_dict(audit_settlement(settlement_id, _role())))


@api_bp.post("/rates")
def rates():
    return jsonify(to_dict(save_rate(request.json)))


@api_bp.post("/month-end/weighted-cost")
def weighted_cost():
    records = month_end_weighted_cost(request.json["company_id"], request.json["month"])
    return jsonify({"items": [to_dict(item) for item in records]})


@api_bp.post("/month-end/exchange-gain-loss")
def exchange_gain_loss():
    voucher = accrue_month_end_fx(request.json, _role())
    return jsonify(to_dict(voucher) if voucher else {"message": "本月无汇兑损益"})


@api_bp.get("/reports/dashboard")
def dashboard():
    return jsonify(
        dashboard_summary(
            company_id=request.args.get("company_id", type=int),
            platform_id=request.args.get("platform_id", type=int),
            start_date=request.args.get("start_date"),
            end_date=request.args.get("end_date"),
        )
    )


@api_bp.get("/reports/sales-return")
def sales_return():
    return jsonify(sales_return_detail(request.args.to_dict()))


@api_bp.get("/reports/account-balances")
def account_balances():
    return jsonify({"items": account_balance_report()})


@api_bp.post("/backup")
def backup():
    _require_admin()
    return jsonify(to_dict(backup_database()))


def _role():
    return request.headers.get("X-User-Role", "admin")


def _require_admin():
    if _role() != "admin":
        raise BusinessError("当前角色无权执行该操作")
