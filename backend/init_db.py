from app import create_app
from app.services.database_service import init_database


app = create_app()


with app.app_context():
    init_database()
    print("SQLite数据库初始化完成：backend/data/erp.sqlite3")
