<template>
  <section class="card">
    <div class="toolbar">
      <el-button type="primary" @click="dialogVisible = true">订单手动录入</el-button>
      <el-upload action="/api/orders/import-excel" :show-file-list="false" :on-success="onImportSuccess">
        <el-button>Excel 批量导入多平台订单</el-button>
      </el-upload>
      <span class="danger-note">退货单审核后自动冲减营收、退回库存、生成红字凭证。</span>
    </div>
    <el-table :data="orders" border>
      <el-table-column prop="business_date" label="业务日期" />
      <el-table-column prop="order_no" label="订单号" />
      <el-table-column prop="document_type" label="单据类型" />
      <el-table-column prop="original_amount" label="外币金额" />
      <el-table-column prop="base_amount" label="人民币金额" />
      <el-table-column prop="status" label="状态" />
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button size="small" type="primary" :disabled="row.status !== 'draft'" @click="audit(row)">审核联动库存账务</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
  <el-dialog v-model="dialogVisible" title="订单手动录入" width="900px">
    <div class="form-grid">
      <el-input v-model="form.order_no" placeholder="订单号" />
      <el-date-picker v-model="form.business_date" value-format="YYYY-MM-DD" placeholder="业务日期" />
      <el-select v-model="form.document_type" placeholder="单据类型"><el-option label="销售单" value="sale" /><el-option label="退货单" value="return" /></el-select>
      <el-input v-model="form.company_id" placeholder="公司ID" />
      <el-input v-model="form.platform_id" placeholder="平台ID" />
      <el-input v-model="form.warehouse_id" placeholder="仓库ID" />
      <el-input v-model="form.currency" placeholder="币种USD" />
      <el-input v-model="form.exchange_rate" placeholder="汇率" />
      <el-input v-model="form.shipping_method" placeholder="发货方式" />
    </div>
    <h3 class="section-title">明细</h3>
    <el-table :data="form.lines" border>
      <el-table-column label="SKU ID"><template #default="{ row }"><el-input v-model="row.sku_id" /></template></el-table-column>
      <el-table-column label="数量"><template #default="{ row }"><el-input v-model="row.quantity" /></template></el-table-column>
      <el-table-column label="原币单价"><template #default="{ row }"><el-input v-model="row.unit_price_original" /></template></el-table-column>
    </el-table>
    <el-button class="mt" @click="form.lines.push({ sku_id: '', quantity: 1, unit_price_original: 0 })">增加明细</el-button>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="save">保存草稿</el-button>
    </template>
  </el-dialog>
  <el-dialog v-model="importVisible" title="订单数据清洗结果" width="900px">
    <el-table :data="importRows" border>
      <el-table-column prop="order_no" label="订单号" />
      <el-table-column prop="sku_code" label="SKU" />
      <el-table-column prop="document_type" label="拆分类型" />
      <el-table-column prop="quantity" label="数量" />
      <el-table-column prop="unit_price_original" label="原币单价" />
    </el-table>
  </el-dialog>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessageBox } from 'element-plus'
import http from '../api/http'

const orders = ref([])
const dialogVisible = ref(false)
const importVisible = ref(false)
const importRows = ref([])
const form = reactive({ company_id: 1, platform_id: 1, warehouse_id: 2, document_type: 'sale', currency: 'USD', exchange_rate: 7.2, lines: [{ sku_id: 1, quantity: 1, unit_price_original: 10 }] })

async function loadData() {
  orders.value = (await http.get('/orders')).items
}
async function save() {
  await http.post('/orders', { ...form })
  dialogVisible.value = false
  loadData()
}
async function audit(row) {
  await ElMessageBox.confirm('审核后禁止修改，只能红字冲销，是否继续？', '审核确认')
  await http.post(`/orders/${row.id}/audit`)
  loadData()
}
function onImportSuccess(response) {
  importRows.value = response.items
  importVisible.value = true
}
onMounted(loadData)
</script>
