<template>
  <section class="card">
    <div class="toolbar">
      <el-button type="primary" @click="dialogVisible = true">国内仓采购入库</el-button>
      <span>系统按 SKU 采购数量加权，把头程运费、进口关税分摊到单品入库成本。</span>
    </div>
    <el-table :data="items" border>
      <el-table-column prop="receipt_no" label="入库单号" />
      <el-table-column prop="business_date" label="业务日期" />
      <el-table-column prop="goods_amount_base" label="货款人民币" />
      <el-table-column prop="freight_amount_base" label="头程运费" />
      <el-table-column prop="duty_amount_base" label="进口关税" />
      <el-table-column prop="status" label="状态" />
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button size="small" type="primary" :disabled="row.status !== 'draft'" @click="audit(row)">审核入库并生成凭证</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
  <el-dialog v-model="dialogVisible" title="采购入库" width="900px">
    <div class="form-grid">
      <el-input v-model="form.receipt_no" placeholder="入库单号" />
      <el-date-picker v-model="form.business_date" value-format="YYYY-MM-DD" placeholder="业务日期" />
      <el-input v-model="form.company_id" placeholder="公司ID" />
      <el-input v-model="form.supplier_id" placeholder="供应商ID" />
      <el-input v-model="form.warehouse_id" placeholder="仓库ID" />
      <el-input v-model="form.currency" placeholder="币种" />
      <el-input v-model="form.exchange_rate" placeholder="汇率" />
      <el-input v-model="form.freight_amount_base" placeholder="头程运费人民币" />
      <el-input v-model="form.duty_amount_base" placeholder="进口关税人民币" />
    </div>
    <h3 class="section-title">采购明细</h3>
    <el-table :data="form.lines" border>
      <el-table-column label="SKU ID"><template #default="{ row }"><el-input v-model="row.sku_id" /></template></el-table-column>
      <el-table-column label="数量"><template #default="{ row }"><el-input v-model="row.quantity" /></template></el-table-column>
      <el-table-column label="原币采购单价"><template #default="{ row }"><el-input v-model="row.unit_price_original" /></template></el-table-column>
    </el-table>
    <el-button class="mt" @click="form.lines.push({ sku_id: '', quantity: 1, unit_price_original: 0 })">增加明细</el-button>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="save">保存草稿</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessageBox } from 'element-plus'
import http from '../api/http'

const items = ref([])
const dialogVisible = ref(false)
const form = reactive({ company_id: 1, supplier_id: 1, warehouse_id: 1, currency: 'CNY', exchange_rate: 1, freight_amount_base: 0, duty_amount_base: 0, lines: [{ sku_id: 1, quantity: 10, unit_price_original: 20 }] })

async function loadData() {
  items.value = (await http.get('/purchase-receipts')).items
}
async function save() {
  await http.post('/purchase-receipts', { ...form })
  dialogVisible.value = false
  loadData()
}
async function audit(row) {
  await ElMessageBox.confirm('审核后将入库并生成采购凭证，是否继续？', '审核确认')
  await http.post(`/purchase-receipts/${row.id}/audit`)
  loadData()
}
onMounted(loadData)
</script>
