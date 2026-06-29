<template>
  <div class="metric card">
    <div class="metric-title">{{ title }}</div>
    <div class="metric-value" :class="tone">￥{{ format(data?.base_amount || data?.value || 0) }}</div>
    <div v-if="data?.original_amount !== undefined" class="metric-sub">USD {{ format(data.original_amount) }}</div>
  </div>
</template>

<script setup>
defineProps({ title: String, data: Object, tone: String })
const format = value => Number(value || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
</script>
