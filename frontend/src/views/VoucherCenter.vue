<template>
  <section class="card">
    <div class="toolbar">
      <el-button @click="loadData">刷新凭证</el-button>
      <span>凭证由后端自动生成；审核、作废、红字冲销保留业务口径。</span>
    </div>
    <el-table :data="items" border>
      <el-table-column prop="voucher_no" label="凭证号" />
      <el-table-column prop="business_date" label="业务日期" />
      <el-table-column prop="source_type" label="来源业务" />
      <el-table-column prop="summary" label="摘要" />
      <el-table-column prop="status" label="状态" />
      <el-table-column prop="is_red" label="红字凭证" />
    </el-table>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import http from '../api/http'

const items = ref([])
async function loadData() {
  items.value = (await http.get('/masters/vouchers')).items
}
onMounted(loadData)
</script>
