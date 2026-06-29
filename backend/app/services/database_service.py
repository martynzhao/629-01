import os
import shutil
from datetime import datetime
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import (
    AccountSubject,
    BackupJob,
    Company,
    CurrencyRate,
    OverseasSite,
    Partner,
    Platform,
    Sku,
    SystemSetting,
    User,
    Warehouse,
)
from config import BACKUP_DIR, DATA_DIR


DEFAULT_ACCOUNTS = [
    ("1002", "银行存款", "asset", "debit"),
    ("1122", "应收账款-平台", "asset", "debit"),
    ("1405", "库存商品", "asset", "debit"),
    ("2202", "应付账款-供应商", "liability", "credit"),
    ("6001", "主营业务收入", "revenue", "credit"),
    ("6401", "主营业务成本", "cost", "debit"),
    ("6601", "销售费用", "expense", "debit"),
    ("6601.01", "平台佣金", "expense", "debit"),
    ("6601.02", "广告推广费", "expense", "debit"),
    ("6601.03", "平台月租", "expense", "debit"),
    ("6601.04", "提现手续费", "expense", "debit"),
    ("6603", "财务费用-汇兑损益", "expense", "debit"),
]


def init_database():
    db.create_all()
    seed_defaults()
    db.session.commit()


def seed_defaults():
    if not Company.query.first():
        db.session.add(Company(code="DEFAULT", name="默认公司", base_currency="CNY"))

    if not Platform.query.first():
        amazon = Platform(code="AMAZON", name="亚马逊", default_currency="USD")
        tiktok = Platform(code="TIKTOK", name="TikTok", default_currency="USD")
        db.session.add_all([amazon, tiktok])
        db.session.flush()
        db.session.add_all(
            [
                OverseasSite(platform_id=amazon.id, code="US", name="美国站", country="US", currency="USD"),
                OverseasSite(platform_id=tiktok.id, code="TK-US", name="TikTok美国", country="US", currency="USD"),
            ]
        )

    if not Warehouse.query.first():
        db.session.add_all(
            [
                Warehouse(code="CN-WH", name="国内仓", warehouse_type="domestic", country="CN"),
                Warehouse(code="FBA-US", name="FBA美国仓", warehouse_type="fba", country="US"),
            ]
        )

    if not Partner.query.first():
        db.session.add_all(
            [
                Partner(code="SUP-DEFAULT", name="默认供应商", partner_type="supplier", currency="CNY"),
                Partner(code="CUS-PLATFORM", name="平台客户", partner_type="platform", currency="USD"),
            ]
        )

    if not Sku.query.first():
        db.session.add_all(
            [
                Sku(sku_code="SKU-DEMO-001", name="演示商品A", purchase_price=20, first_leg_rate=0.5, safety_stock=10),
                Sku(sku_code="SKU-DEMO-002", name="演示商品B", purchase_price=35, first_leg_rate=0.5, safety_stock=8),
            ]
        )

    for code, name, subject_type, direction in DEFAULT_ACCOUNTS:
        if not AccountSubject.query.filter_by(code=code).first():
            db.session.add(
                AccountSubject(code=code, name=name, subject_type=subject_type, direction=direction)
            )

    if not CurrencyRate.query.filter_by(currency="USD", month=datetime.utcnow().strftime("%Y-%m")).first():
        db.session.add(CurrencyRate(currency="USD", month=datetime.utcnow().strftime("%Y-%m"), rate_to_cny=7.2))

    if not User.query.filter_by(username="admin").first():
        db.session.add(
            User(
                username="admin",
                password_hash=generate_password_hash("admin123"),
                role="admin",
                display_name="管理员",
            )
        )
    if not User.query.filter_by(username="finance").first():
        db.session.add(
            User(
                username="finance",
                password_hash=generate_password_hash("finance123"),
                role="finance",
                display_name="财务人员",
            )
        )

    if not SystemSetting.query.filter_by(setting_key="business_rules").first():
        db.session.add(
            SystemSetting(
                setting_key="business_rules",
                setting_value="月末一次加权平均；双币种记账；审核后红字冲销",
                remark="核心财务规则",
            )
        )


def backup_database():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    db_path = os.path.join(DATA_DIR, "erp.sqlite3")
    if not os.path.exists(db_path):
        raise FileNotFoundError("数据库文件不存在，请先初始化数据库")
    backup_no = "BK" + datetime.utcnow().strftime("%Y%m%d%H%M%S")
    target = os.path.join(BACKUP_DIR, f"{backup_no}.sqlite3")
    shutil.copy2(db_path, target)
    job = BackupJob(backup_no=backup_no, file_path=target, status="success", message="本地SQLite备份完成")
    db.session.add(job)
    db.session.commit()
    return job
