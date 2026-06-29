<template>
  <section class="card filter-bar">
    <el-select v-model="local.company_id" placeholder="公司" clearable>
      <el-option v-for="item in companies" :key="item.id" :label="item.name" :value="item.id" />
    </el-select>
    <el-select v-model="local.platform_id" placeholder="电商平台" clearable>
      <el-option v-for="item in platforms" :key="item.id" :label="item.name" :value="item.id" />
    </el-select>
    <el-select v-model="rangeType" placeholder="时间区间">
      <el-option label="今日" value="today" />
      <el-option label="本周" value="week" />
      <el-option label="本月" value="month" />
      <el-option label="自定义日期" value="custom" />
    </el-select>
    <el-date-picker v-if="rangeType === 'custom'" v-model="dates" type="daterange" start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" />
    <el-button type="primary" @click="emitSearch">查询</el-button>
    <el-button @click="emitRefresh">刷新</el-button>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import http from '../api/http'

const emit = defineEmits(['search', 'refresh'])
const companies = ref([])
const platforms = ref([])
const rangeType = ref('month')
const dates = ref([])
const local = reactive({ company_id: undefined, platform_id: undefined, start_date: undefined, end_date: undefined })

function calcDates() {
  const now = new Date()
  const pad = value => String(value).padStart(2, '0')
  const format = value => `${value.getFullYear()}-${pad(value.getMonth() + 1)}-${pad(value.getDate())}`
  if (rangeType.value === 'today') return [format(now), format(now)]
  if (rangeType.value === 'week') {
    const start = new Date(now)
    start.setDate(now.getDate() - now.getDay() + 1)
    return [format(start), format(now)]
  }
  if (rangeType.value === 'month') return [`${now.getFullYear()}-${pad(now.getMonth() + 1)}-01`, format(now)]
  return dates.value || []
}

function emitSearch() {
  const [start, end] = calcDates()
  emit('search', { ...local, start_date: start, end_date: end })
}

function emitRefresh() {
  emit('refresh')
  emitSearch()
}

onMounted(async () => {
  companies.value = (await http.get('/masters/companies')).items
  platforms.value = (await http.get('/masters/platforms')).items
  emitSearch()
})
</script>
