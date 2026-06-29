from openpyxl import load_workbook


def read_order_excel(file_stream):
    workbook = load_workbook(file_stream, data_only=True)
    sheet = workbook.active
    headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
    rows = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        rows.append({headers[index]: value for index, value in enumerate(row)})
    return rows


def normalize_order_rows(rows):
    normalized = []
    seen = set()
    for row in rows:
        order_no = str(row.get("订单号") or row.get("order_no") or "").strip()
        sku_code = str(row.get("SKU") or row.get("sku") or "").strip()
        document_type = str(row.get("单据类型") or row.get("document_type") or "sale").strip()
        key = (order_no, sku_code, document_type)
        if not order_no or not sku_code or key in seen:
            continue
        seen.add(key)
        normalized.append(
            {
                "order_no": order_no,
                "sku_code": sku_code,
                "document_type": "return" if document_type in ("退货", "return") else "sale",
                "quantity": row.get("数量") or row.get("quantity") or 0,
                "unit_price_original": row.get("原币单价") or row.get("unit_price_original") or 0,
                "business_date": str(row.get("业务日期") or row.get("business_date")),
                "shipping_method": row.get("发货方式") or row.get("shipping_method") or "",
            }
        )
    return normalized
