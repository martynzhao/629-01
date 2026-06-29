<template>
  <section class="card">
    <div class="toolbar">
      <el-select v-model="reportType" style="width: 260px" @change="loadData">
        <el-option label="分店铺月度利润明细表" value="profit" />
        <el-option label="SKU 库存成本台账（月末加权单价）" value="cost" />
        <el-option label="应收应付往来汇总" value="balance" />
        <el-option label="外币汇兑损益明细表" value="fx" />
        <el-option label="平台扣费拆分报表" value="fee" />
        <el-option label="资产负债表（科目余额自动取数）" value="bs" />
        <el-option label="月度 / 年度利润表" value="pl" />
        <el-option label="简易现金流量表" value="cash" />
      </el-select>
      <el-radio-group v-model="currency">
        <el-radio-button label="CNY">人民币</el-radio-button>
        <el-radio-button label="USD">美元原币</el-radio-button>
      </el-radio-group>
    </div>
    <el-table :data="rows" border>
      <el-table-column v-for="col in columns" :key="col" :prop="col" :label="labels[col] || col" />
    </el-table>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import http from '../api/http'

const reportType = ref('balance')
const currency = ref('CNY')
const rows = ref([])
const labels = { account_code: '科目编码', account_name: '科目名称', debit: '借方金额', credit: '贷方金额', month: '月份', sku_id: 'SKU', weighted_unit_cost: '月末加权单价', closing_amount_base: '期末库存金额' }
const columns = computed(() => rows.value[0] ? Object.keys(rows.value[0]) : [])

async function loadData() {
  if (reportType.value === 'cost') {
    rows.value = (await http.get('/masters/monthly-costs')).items
    return
  }
  const result = await http.get('/reports/account-balances')
  rows.value = decorateReport(result.items)
}

function decorateReport(items) {
  if (['profit', 'pl'].includes(reportType.value)) {
    return items.filter(item => ['6001', '6401', '6601', '6601.01', '6601.02', '6601.03', '6601.04', '6603'].includes(item.account_code))
  }
  if (reportType.value === 'bs') {
    return items.filter(item => ['1002', '1122', '1405', '2202'].includes(item.account_code))
  }
  return items
}
onMounted(loadData)
</script>
