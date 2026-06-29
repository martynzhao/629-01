<template>
  <section class="card">
    <div class="toolbar">
      <el-button type="primary" @click="runMonthCost">执行月末加权成本</el-button>
      <el-input v-model="month" style="width: 160px" placeholder="YYYY-MM" />
      <span class="danger-note">库存不足、负金额、无匹配 SKU 由后端 Service 拦截。</span>
    </div>
    <el-table :data="inventory" border>
      <el-table-column prop="company_id" label="公司" />
      <el-table-column prop="warehouse_id" label="仓库" />
      <el-table-column prop="sku_id" label="SKU" />
      <el-table-column prop="quantity" label="当前库存数量" />
      <el-table-column prop="amount_base" label="库存金额人民币" />
      <el-table-column prop="weighted_unit_cost" label="加权单位成本" />
    </el-table>
  </section>
  <section class="card mt">
    <h3>月末库存成本台账</h3>
    <el-table :data="costs" border>
      <el-table-column prop="month" label="月份" />
      <el-table-column prop="sku_id" label="SKU" />
      <el-table-column prop="opening_quantity" label="期初数量" />
      <el-table-column prop="opening_amount_base" label="期初金额" />
      <el-table-column prop="inbound_quantity" label="本期入库数量" />
      <el-table-column prop="inbound_amount_base" label="本期入库金额" />
      <el-table-column prop="weighted_unit_cost" label="月末加权单价" />
      <el-table-column prop="closing_quantity" label="期末数量" />
      <el-table-column prop="closing_amount_base" label="期末金额" />
    </el-table>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import http from '../api/http'

const inventory = ref([])
const costs = ref([])
const month = ref(new Date().toISOString().slice(0, 7))

async function loadData() {
  inventory.value = (await http.get('/masters/inventory')).items
  costs.value = (await http.get('/masters/monthly-costs')).items
}
async function runMonthCost() {
  await http.post('/month-end/weighted-cost', { company_id: 1, month: month.value })
  loadData()
}
onMounted(loadData)
</script>
