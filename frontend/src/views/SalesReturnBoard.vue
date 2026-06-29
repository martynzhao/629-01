<template>
  <FilterBar @search="loadData" />
  <section class="card filter-bar">
    <el-input v-model="filters.shipping_method" placeholder="发货方式" />
    <el-input v-model="filters.sku" placeholder="SKU 模糊检索" />
    <el-button type="primary" @click="loadData(filters)">查询明细</el-button>
  </section>
  <div class="metric-grid">
    <MetricCard title="销售额" :data="{ base_amount: summary.sale_amount }" tone="green" />
    <MetricCard title="退货金额" :data="{ base_amount: summary.return_amount }" tone="red" />
    <MetricCard title="销售净额" :data="{ base_amount: summary.net_sale_amount }" tone="green" />
    <MetricCard title="订单总数" :data="{ value: summary.order_count }" tone="black" />
  </div>
  <section class="card mt">
    <h3>退货率：{{ ((summary.return_rate || 0) * 100).toFixed(2) }}%</h3>
    <el-table :data="items" border>
      <el-table-column prop="business_date" label="业务日期" />
      <el-table-column prop="company_id" label="公司" />
      <el-table-column prop="platform_id" label="平台" />
      <el-table-column prop="sku" label="SKU" />
      <el-table-column prop="order_no" label="订单号" />
      <el-table-column prop="document_type" label="单据类型" />
      <el-table-column prop="quantity" label="数量" />
      <el-table-column prop="amount_original" label="外币金额" />
      <el-table-column prop="amount_base" label="人民币金额" />
      <el-table-column prop="warehouse_id" label="仓库" />
    </el-table>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import http from '../api/http'
import FilterBar from '../components/FilterBar.vue'
import MetricCard from '../components/MetricCard.vue'

const filters = reactive({})
const summary = reactive({})
const items = ref([])

async function loadData(filter = {}) {
  Object.assign(filters, filter)
  const result = await http.get('/reports/sales-return', { params: filters })
  Object.assign(summary, result.summary)
  items.value = result.items
}
</script>
