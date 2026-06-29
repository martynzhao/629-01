from datetime import datetime, date
from decimal import Decimal

from app.extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment="创建时间")
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class Company(db.Model, TimestampMixin):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), nullable=False, unique=True, comment="公司编码")
    name = db.Column(db.String(128), nullable=False, comment="公司名称")
    base_currency = db.Column(db.String(8), nullable=False, default="CNY", comment="本位币")
    tax_number = db.Column(db.String(64), comment="税号")
    address = db.Column(db.String(255), comment="地址")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class Platform(db.Model, TimestampMixin):
    __tablename__ = "platforms"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), nullable=False, unique=True, comment="平台编码")
    name = db.Column(db.String(128), nullable=False, comment="平台名称")
    default_currency = db.Column(db.String(8), nullable=False, default="USD", comment="默认原币")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class OverseasSite(db.Model, TimestampMixin):
    __tablename__ = "overseas_sites"

    id = db.Column(db.Integer, primary_key=True)
    platform_id = db.Column(db.Integer, db.ForeignKey("platforms.id"), nullable=False, comment="平台ID")
    code = db.Column(db.String(32), nullable=False, unique=True, comment="站点编码")
    name = db.Column(db.String(128), nullable=False, comment="站点名称")
    country = db.Column(db.String(64), comment="国家地区")
    currency = db.Column(db.String(8), nullable=False, default="USD", comment="站点币种")


class Warehouse(db.Model, TimestampMixin):
    __tablename__ = "warehouses"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), nullable=False, unique=True, comment="仓库编码")
    name = db.Column(db.String(128), nullable=False, comment="仓库名称")
    warehouse_type = db.Column(db.String(32), nullable=False, comment="仓库类型 domestic/fba")
    country = db.Column(db.String(64), comment="所在国家")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class Partner(db.Model, TimestampMixin):
    __tablename__ = "partners"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), nullable=False, unique=True, comment="往来单位编码")
    name = db.Column(db.String(128), nullable=False, comment="供应商或客商名称")
    partner_type = db.Column(db.String(32), nullable=False, comment="类型 supplier/customer/platform")
    currency = db.Column(db.String(8), nullable=False, default="CNY", comment="默认结算币种")
    contact = db.Column(db.String(64), comment="联系人")
    phone = db.Column(db.String(64), comment="联系电话")


class Sku(db.Model, TimestampMixin):
    __tablename__ = "skus"

    id = db.Column(db.Integer, primary_key=True)
    sku_code = db.Column(db.String(64), nullable=False, unique=True, comment="SKU编码")
    name = db.Column(db.String(128), nullable=False, comment="商品名称")
    category = db.Column(db.String(64), comment="商品分类")
    purchase_price = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="默认采购价")
    first_leg_rate = db.Column(db.Numeric(10, 4), nullable=False, default=0, comment="头程分摊比例")
    safety_stock = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="安全库存")
    currency = db.Column(db.String(8), nullable=False, default="CNY", comment="采购币种")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class AccountSubject(db.Model, TimestampMixin):
    __tablename__ = "account_subjects"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), nullable=False, unique=True, comment="科目编码")
    name = db.Column(db.String(128), nullable=False, comment="科目名称")
    subject_type = db.Column(db.String(32), nullable=False, comment="科目类型 asset/liability/equity/revenue/cost/expense")
    direction = db.Column(db.String(8), nullable=False, comment="余额方向 debit/credit")
    parent_code = db.Column(db.String(32), comment="父级科目编码")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class CurrencyRate(db.Model, TimestampMixin):
    __tablename__ = "currency_rates"
    __table_args__ = (db.UniqueConstraint("currency", "month", name="uq_currency_month"),)

    id = db.Column(db.Integer, primary_key=True)
    currency = db.Column(db.String(8), nullable=False, comment="外币币种")
    month = db.Column(db.String(7), nullable=False, comment="月份YYYY-MM")
    rate_to_cny = db.Column(db.Numeric(18, 6), nullable=False, comment="兑人民币汇率")
    source = db.Column(db.String(64), default="manual", comment="汇率来源")


class OrderDocument(db.Model, TimestampMixin):
    __tablename__ = "order_documents"
    __table_args__ = (db.UniqueConstraint("platform_id", "order_no", "document_type", name="uq_platform_order_type"),)

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    platform_id = db.Column(db.Integer, db.ForeignKey("platforms.id"), nullable=False, comment="平台ID")
    site_id = db.Column(db.Integer, db.ForeignKey("overseas_sites.id"), comment="海外站点ID")
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="出入库仓库ID")
    order_no = db.Column(db.String(128), nullable=False, comment="订单号")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    document_type = db.Column(db.String(32), nullable=False, comment="单据类型 sale/return")
    shipping_method = db.Column(db.String(64), comment="发货方式")
    currency = db.Column(db.String(8), nullable=False, default="USD", comment="原币币种")
    exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, comment="折算汇率")
    original_amount = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币金额")
    base_amount = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="人民币金额")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")
    raw_document_id = db.Column(db.Integer, db.ForeignKey("raw_documents.id"), comment="原始单据ID")


class OrderLine(db.Model, TimestampMixin):
    __tablename__ = "order_lines"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order_documents.id"), nullable=False, comment="订单主表ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    quantity = db.Column(db.Numeric(18, 4), nullable=False, comment="数量")
    unit_price_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币单价")
    amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币金额")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="人民币金额")
    weighted_unit_cost = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="月末加权单位成本")
    cost_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="人民币成本金额")


class PurchaseOrder(db.Model, TimestampMixin):
    __tablename__ = "purchase_orders"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    supplier_id = db.Column(db.Integer, db.ForeignKey("partners.id"), nullable=False, comment="供应商ID")
    order_no = db.Column(db.String(128), nullable=False, unique=True, comment="采购订单号")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    currency = db.Column(db.String(8), nullable=False, default="CNY", comment="原币币种")
    exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, default=1, comment="折算汇率")
    goods_amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款原币")
    goods_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款人民币")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class PurchaseReceipt(db.Model, TimestampMixin):
    __tablename__ = "purchase_receipts"

    id = db.Column(db.Integer, primary_key=True)
    purchase_order_id = db.Column(db.Integer, db.ForeignKey("purchase_orders.id"), comment="采购订单ID")
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    supplier_id = db.Column(db.Integer, db.ForeignKey("partners.id"), nullable=False, comment="供应商ID")
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="入库仓库ID")
    receipt_no = db.Column(db.String(128), nullable=False, unique=True, comment="入库单号")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    currency = db.Column(db.String(8), nullable=False, default="CNY", comment="原币币种")
    exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, default=1, comment="折算汇率")
    goods_amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款原币")
    goods_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款人民币")
    freight_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="头程运费人民币")
    duty_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="进口关税人民币")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class PurchaseReceiptLine(db.Model, TimestampMixin):
    __tablename__ = "purchase_receipt_lines"

    id = db.Column(db.Integer, primary_key=True)
    receipt_id = db.Column(db.Integer, db.ForeignKey("purchase_receipts.id"), nullable=False, comment="入库单ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    quantity = db.Column(db.Numeric(18, 4), nullable=False, comment="采购数量")
    unit_price_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币采购单价")
    goods_amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款原币")
    goods_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="货款人民币")
    allocated_freight_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="分摊头程运费人民币")
    allocated_duty_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="分摊进口关税人民币")
    unit_cost_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="入库单位成本人民币")
    total_cost_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="入库总成本人民币")


class InventoryMovement(db.Model, TimestampMixin):
    __tablename__ = "inventory_movements"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    movement_no = db.Column(db.String(128), nullable=False, unique=True, comment="库存流水号")
    source_type = db.Column(db.String(64), nullable=False, comment="来源类型 purchase/sale/return/transfer/count")
    source_id = db.Column(db.Integer, nullable=False, comment="来源单据ID")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    quantity_in = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="入库数量")
    quantity_out = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="出库数量")
    unit_cost_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="单位成本人民币")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="成本金额人民币")


class InventoryBalance(db.Model, TimestampMixin):
    __tablename__ = "inventory_balances"
    __table_args__ = (db.UniqueConstraint("company_id", "warehouse_id", "sku_id", name="uq_inventory_balance"),)

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="当前库存数量")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="库存金额人民币")
    weighted_unit_cost = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="当前加权单位成本")


class MonthlyInventoryCost(db.Model, TimestampMixin):
    __tablename__ = "monthly_inventory_costs"
    __table_args__ = (db.UniqueConstraint("company_id", "sku_id", "month", name="uq_monthly_sku_cost"),)

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    month = db.Column(db.String(7), nullable=False, comment="月份YYYY-MM")
    opening_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="期初数量")
    opening_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="期初金额人民币")
    inbound_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="本期入库数量")
    inbound_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="本期入库金额人民币")
    weighted_unit_cost = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="月末一次加权单位成本")
    closing_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="期末数量")
    closing_amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="期末金额人民币")


class TransferDocument(db.Model, TimestampMixin):
    __tablename__ = "transfer_documents"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    transfer_no = db.Column(db.String(128), nullable=False, unique=True, comment="调拨单号")
    from_warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="调出仓库ID")
    to_warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="调入仓库ID")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class TransferLine(db.Model, TimestampMixin):
    __tablename__ = "transfer_lines"

    id = db.Column(db.Integer, primary_key=True)
    transfer_id = db.Column(db.Integer, db.ForeignKey("transfer_documents.id"), nullable=False, comment="调拨单ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    quantity = db.Column(db.Numeric(18, 4), nullable=False, comment="调拨数量")
    unit_cost_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="单位成本人民币")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="成本金额人民币")


class Voucher(db.Model, TimestampMixin):
    __tablename__ = "vouchers"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    voucher_no = db.Column(db.String(128), nullable=False, unique=True, comment="凭证号")
    source_type = db.Column(db.String(64), nullable=False, comment="来源业务类型")
    source_id = db.Column(db.Integer, nullable=False, comment="来源单据ID")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    summary = db.Column(db.String(255), nullable=False, comment="摘要")
    status = db.Column(db.String(32), nullable=False, default="posted", comment="状态 posted/audited/voided/red")
    is_red = db.Column(db.Boolean, nullable=False, default=False, comment="是否红字凭证")


class VoucherEntry(db.Model, TimestampMixin):
    __tablename__ = "voucher_entries"

    id = db.Column(db.Integer, primary_key=True)
    voucher_id = db.Column(db.Integer, db.ForeignKey("vouchers.id"), nullable=False, comment="凭证ID")
    account_code = db.Column(db.String(32), nullable=False, comment="会计科目编码")
    account_name = db.Column(db.String(128), nullable=False, comment="会计科目名称")
    direction = db.Column(db.String(8), nullable=False, comment="借贷方向 debit/credit")
    currency = db.Column(db.String(8), nullable=False, default="CNY", comment="原币币种")
    exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, default=1, comment="折算汇率")
    amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币金额")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="人民币金额")
    partner_id = db.Column(db.Integer, db.ForeignKey("partners.id"), comment="往来单位ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), comment="SKU ID")


class PlatformFee(db.Model, TimestampMixin):
    __tablename__ = "platform_fees"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    platform_id = db.Column(db.Integer, db.ForeignKey("platforms.id"), nullable=False, comment="平台ID")
    fee_no = db.Column(db.String(128), nullable=False, unique=True, comment="费用单号")
    fee_type = db.Column(db.String(64), nullable=False, comment="费用类型 commission/rent/withdraw/ad")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    currency = db.Column(db.String(8), nullable=False, default="USD", comment="原币币种")
    exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, comment="折算汇率")
    amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币金额")
    amount_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="人民币金额")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class PlatformSettlement(db.Model, TimestampMixin):
    __tablename__ = "platform_settlements"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    platform_id = db.Column(db.Integer, db.ForeignKey("platforms.id"), nullable=False, comment="平台ID")
    settlement_no = db.Column(db.String(128), nullable=False, unique=True, comment="回款单号")
    business_date = db.Column(db.Date, nullable=False, default=date.today, comment="业务日期")
    currency = db.Column(db.String(8), nullable=False, default="USD", comment="原币币种")
    book_exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, comment="记账汇率")
    settlement_exchange_rate = db.Column(db.Numeric(18, 6), nullable=False, comment="回款汇率")
    amount_original = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="原币金额")
    receivable_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="应收人民币金额")
    received_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="实收人民币金额")
    exchange_gain_loss_base = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="汇兑损益人民币")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class StockCount(db.Model, TimestampMixin):
    __tablename__ = "stock_counts"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, comment="公司ID")
    warehouse_id = db.Column(db.Integer, db.ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    count_no = db.Column(db.String(128), nullable=False, unique=True, comment="盘点单号")
    month = db.Column(db.String(7), nullable=False, comment="盘点月份")
    status = db.Column(db.String(32), nullable=False, default="draft", comment="状态 draft/audited/voided")


class StockCountLine(db.Model, TimestampMixin):
    __tablename__ = "stock_count_lines"

    id = db.Column(db.Integer, primary_key=True)
    stock_count_id = db.Column(db.Integer, db.ForeignKey("stock_counts.id"), nullable=False, comment="盘点单ID")
    sku_id = db.Column(db.Integer, db.ForeignKey("skus.id"), nullable=False, comment="SKU ID")
    book_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="账面数量")
    actual_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="实盘数量")
    difference_quantity = db.Column(db.Numeric(18, 4), nullable=False, default=0, comment="差异数量")


class RawDocument(db.Model, TimestampMixin):
    __tablename__ = "raw_documents"

    id = db.Column(db.Integer, primary_key=True)
    source_name = db.Column(db.String(128), nullable=False, comment="来源文件名")
    source_type = db.Column(db.String(64), nullable=False, comment="来源类型 excel/manual")
    content_json = db.Column(db.Text, nullable=False, comment="原始单据JSON")
    import_status = db.Column(db.String(32), nullable=False, default="pending", comment="导入状态")
    error_message = db.Column(db.Text, comment="错误信息")


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), nullable=False, unique=True, comment="用户名")
    password_hash = db.Column(db.String(255), nullable=False, comment="密码哈希")
    role = db.Column(db.String(32), nullable=False, default="finance", comment="角色 admin/finance")
    display_name = db.Column(db.String(64), nullable=False, comment="显示名称")
    is_active = db.Column(db.Boolean, nullable=False, default=True, comment="是否启用")


class SystemSetting(db.Model, TimestampMixin):
    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(128), nullable=False, unique=True, comment="配置键")
    setting_value = db.Column(db.Text, nullable=False, comment="配置值")
    remark = db.Column(db.String(255), comment="备注")


class BackupJob(db.Model, TimestampMixin):
    __tablename__ = "backup_jobs"

    id = db.Column(db.Integer, primary_key=True)
    backup_no = db.Column(db.String(128), nullable=False, unique=True, comment="备份编号")
    file_path = db.Column(db.String(255), nullable=False, comment="备份文件路径")
    status = db.Column(db.String(32), nullable=False, default="success", comment="备份状态")
    message = db.Column(db.Text, comment="备份信息")


def money(value):
    return Decimal(str(value or 0))
