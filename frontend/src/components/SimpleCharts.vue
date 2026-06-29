<template>
  <div class="chart-grid">
    <div class="card">
      <h3>{{ pieTitle }}</h3>
      <div v-if="!pieData?.length" class="empty">暂无业务单据，导入订单后自动生成统计数据</div>
      <div v-else class="pie-list">
        <div v-for="item in pieData" :key="item.name" class="pie-row">
          <span>{{ item.name }}</span><strong>￥{{ format(item.value) }}</strong>
        </div>
      </div>
    </div>
    <div class="card">
      <h3>{{ barTitle }}</h3>
      <div v-if="!barData?.length" class="empty">暂无业务单据，导入订单后自动生成统计数据</div>
      <div v-else class="bars">
        <div v-for="item in barData" :key="item.sku || item.date" class="bar-row">
          <span>{{ item.sku || item.date }}</span>
          <div class="bar-track"><i :style="{ width: `${barWidth(item)}%` }" /></div>
          <strong>{{ format(item.quantity || item.value) }}</strong>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({ pieTitle: String, pieData: Array, barTitle: String, barData: Array })
const format = value => Number(value || 0).toLocaleString('zh-CN', { maximumFractionDigits: 2 })
const barWidth = item => {
  const max = Math.max(...(props.barData || []).map(row => Number(row.quantity || row.value || 0)), 1)
  return Math.max(4, (Number(item.quantity || item.value || 0) / max) * 100)
}
</script>
