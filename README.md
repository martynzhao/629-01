# 跨境电商财务进销存 ERP

本项目为本地单机运行的跨境电商财务进销存 ERP，技术栈固定为：

- 前端：Vue3 + Vite + Element Plus
- 后端：Python Flask + Flask-SQLAlchemy
- 数据库：本地 SQLite，文件位于 `backend/data/erp.sqlite3`

## 第 1 阶段：项目架构与数据库

```plaintext
erp-project/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   └── utils/
│   ├── config.py
│   ├── init_db.py
│   ├── run.py
│   ├── schema.sql
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── router/
│   │   ├── styles/
│   │   └── views/
│   └── vite.config.js
└── start.bat
```

主要数据表：公司、平台、海外站点、仓库、供应商/客商、SKU、会计科目、月度汇率、订单、订单明细、采购入库、采购入库明细、库存流水、库存余额、月末库存成本、FBA 调拨、凭证、凭证明细、平台费用、平台回款、盘点、原始单据、用户权限、系统设置、数据库备份。

ORM 模型位于 `backend/app/models/entities.py`，所有字段使用英文命名并带中文注释；建表 SQL 位于 `backend/schema.sql`。

## 第 2 阶段：后端接口与 Service

业务逻辑全部位于 `backend/app/services/`：

- `purchase_service.py`：采购入库成本分摊，货款、头程运费、进口关税按 SKU 数量加权分摊。
- `inventory_service.py`：库存流水、库存余额、月末一次加权平均成本。
- `order_service.py`：销售审核扣减库存并结转成本；退货审核回仓并触发红字冲销。
- `voucher_service.py`：自动财务凭证、双币种金额、红字退货分录、汇兑损益分录。
- `finance_service.py`：汇率、平台费用、广告费、平台回款、月末汇兑损益计提。
- `report_service.py`：驾驶舱、销售退货明细、科目余额和报表数据。

## 第 3 阶段：前端页面

前端菜单严格按业务结构生成，浅灰白商务财务风格，圆角白色卡片，无动画，全中文页面：

- 经营驾驶舱：首页 8 个核心指标、营收/费用结构、近 30 日销售、SKU TOP10。
- 基础档案管理：公司、SKU、科目、平台、仓库、往来单位、权限用户。
- 订单 & 数据导入中心：手动录入、Excel 清洗去重、销售/退货拆分。
- 采购入库管理：采购入库、头程运费和关税分摊。
- 仓储全流程管理：实时库存台账、月末加权成本。
- 财务凭证中心：自动凭证、红字凭证展示。
- 销售 & 退货明细看板：按公司、平台、日期、发货方式、SKU 筛选。
- 报表中心：经营分析、库存成本、往来、汇兑损益、三大报表入口。
- 系统设置：汇率维护、费用、平台回款、汇兑损益、数据库备份。

## 第 4 阶段：启动与操作

### Windows 一键启动

双击：

```bat
start.bat
```

脚本会自动：

1. 探测 5000-5099 可用后端端口；
2. 创建后端虚拟环境并安装 `requirements.txt`；
3. 初始化 SQLite 数据库；
4. 安装前端依赖；
5. 启动后端和前端；
6. 打开浏览器。

### 手动启动

后端：

```bash
cd backend
pip install -r requirements.txt
python init_db.py
python run.py
```

前端：

```bash
cd frontend
npm install
npm run dev
```

本地访问地址：

- 前端：http://127.0.0.1:5173
- 后端：http://127.0.0.1:5000 或脚本提示的可用端口

默认账号：

- 管理员：admin / admin123
- 财务人员：finance / finance123

### 极简操作流程

1. 在系统设置维护当月 USD 兑人民币汇率。
2. 在基础档案确认 SKU、仓库、供应商、平台资料。
3. 新增采购入库单，录入货款、头程运费、关税，审核后自动增加库存并生成采购凭证。
4. 新增销售单，审核后自动扣库存、确认收入并结转主营业务成本。
5. 新增退货单，审核后自动回仓并生成红字冲销凭证。
6. 录入平台费用、广告费、平台回款，系统自动生成费用和汇兑损益凭证。
7. 月末执行库存加权成本和汇兑损益计提。
8. 在驾驶舱、明细看板和报表中心查看经营与财务数据。
