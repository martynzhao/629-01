<template>
  <FilterBar @search="loadData" @refresh="loadData(lastFilter)" />
  <div class="metric-grid">
    <MetricCard title="总营收" :data="cards.total_revenue" tone="green" />
    <MetricCard title="订单总数" :data="cards.order_count" tone="black" />
    <MetricCard title="退款总额" :data="cards.refund_amount" tone="red" />
    <MetricCard title="出库总成本" :data="cards.outbound_cost" tone="red" />
    <MetricCard title="推广费用" :data="cards.ad_fee" tone="red" />
    <MetricCard title="平台扣费" :data="cards.platform_fee" tone="red" />
    <MetricCard title="库存资产" :data="cards.inventory_asset" tone="black" />
    <MetricCard title="预估毛利" :data="cards.gross_profit" tone="green" />
  </div>
  <SimpleCharts pie-title="营收占比饼图" :pie-data="data.revenue_pie" bar-title="近 30 日销售额折线图" :bar-data="data.sales_30_days" />
  <SimpleCharts pie-title="费用结构饼图" :pie-data="data.fee_pie" bar-title="SKU 销量 TOP10 柱状图" :bar-data="data.sku_top10" />
</template>

<script setup>
import { reactive, ref } from 'vue'
import http from '../api/http'
import FilterBar from '../components/FilterBar.vue'
import MetricCard from '../components/MetricCard.vue'
import SimpleCharts from '../components/SimpleCharts.vue'

const data = reactive({ revenue_pie: [], fee_pie: [], sales_30_days: [], sku_top10: [] })
const cards = reactive({})
const lastFilter = ref({})

async function loadData(filter = {}) {
  lastFilter.value = filter
  const result = await http.get('/reports/dashboard', { params: filter })
  Object.assign(cards, result.cards)
  Object.assign(data, result)
}
</script>
