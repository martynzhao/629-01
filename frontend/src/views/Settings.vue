<template>
  <section class="card">
    <h3>月度汇率维护（美元兑人民币）</h3>
    <div class="form-grid">
      <el-input v-model="rate.month" placeholder="月份 YYYY-MM" />
      <el-input v-model="rate.currency" placeholder="币种 USD" />
      <el-input v-model="rate.rate_to_cny" placeholder="兑人民币汇率" />
    </div>
    <el-button class="mt" type="primary" @click="saveRate">保存汇率</el-button>
  </section>
  <section class="card mt">
    <h3>平台费用与广告推广费</h3>
    <div class="form-grid">
      <el-input v-model="fee.fee_no" placeholder="费用单号" />
      <el-input v-model="fee.company_id" placeholder="公司ID" />
      <el-input v-model="fee.platform_id" placeholder="平台ID" />
      <el-select v-model="fee.fee_type" placeholder="费用类型">
        <el-option label="平台佣金" value="commission" />
        <el-option label="平台月租" value="rent" />
        <el-option label="提现费" value="withdraw" />
        <el-option label="广告推广费" value="ad" />
      </el-select>
      <el-date-picker v-model="fee.business_date" value-format="YYYY-MM-DD" placeholder="业务日期" />
      <el-input v-model="fee.amount_original" placeholder="原币金额" />
      <el-input v-model="fee.currency" placeholder="币种" />
      <el-input v-model="fee.exchange_rate" placeholder="汇率" />
    </div>
    <el-button class="mt" type="primary" @click="saveFee">保存费用并审核生成凭证</el-button>
  </section>
  <section class="card mt">
    <h3>平台回款与汇兑损益</h3>
    <div class="form-grid">
      <el-input v-model="settlement.settlement_no" placeholder="回款单号" />
      <el-input v-model="settlement.company_id" placeholder="公司ID" />
      <el-input v-model="settlement.platform_id" placeholder="平台ID" />
      <el-date-picker v-model="settlement.business_date" value-format="YYYY-MM-DD" placeholder="业务日期" />
      <el-input v-model="settlement.amount_original" placeholder="原币金额" />
      <el-input v-model="settlement.book_exchange_rate" placeholder="记账汇率" />
      <el-input v-model="settlement.settlement_exchange_rate" placeholder="回款汇率" />
    </div>
    <el-button class="mt" type="primary" @click="saveSettlement">保存回款并审核生成凭证</el-button>
    <div class="form-grid mt">
      <el-input v-model="fx.month" placeholder="计提月份 YYYY-MM" />
      <el-input v-model="fx.closing_rate" placeholder="月末汇率" />
    </div>
    <el-button class="mt" @click="accrueFx">月末批量计提汇兑损益</el-button>
  </section>
  <section class="card mt">
    <h3>数据库一键备份</h3>
    <p>全部数据保存在本地 SQLite 文件，不上传云端。</p>
    <el-button type="primary" @click="backup">立即备份</el-button>
  </section>
</template>

<script setup>
import { reactive } from 'vue'
import { ElMessage } from 'element-plus'
import http from '../api/http'

const month = new Date().toISOString().slice(0, 7)
const rate = reactive({ month, currency: 'USD', rate_to_cny: 7.2 })
const fee = reactive({ company_id: 1, platform_id: 1, fee_type: 'commission', business_date: new Date().toISOString().slice(0, 10), currency: 'USD', exchange_rate: 7.2, amount_original: 0 })
const settlement = reactive({ company_id: 1, platform_id: 1, business_date: new Date().toISOString().slice(0, 10), currency: 'USD', amount_original: 0, book_exchange_rate: 7.2, settlement_exchange_rate: 7.2 })
const fx = reactive({ company_id: 1, month, currency: 'USD', closing_rate: 7.2 })

async function saveRate() {
  await http.post('/rates', { ...rate })
  ElMessage.success('汇率已保存')
}
async function saveFee() {
  const saved = await http.post('/fees', { ...fee })
  await http.post(`/fees/${saved.id}/audit`)
  ElMessage.success('平台费用凭证已生成')
}
async function saveSettlement() {
  const saved = await http.post('/settlements', { ...settlement })
  await http.post(`/settlements/${saved.id}/audit`)
  ElMessage.success('平台回款凭证已生成')
}
async function accrueFx() {
  await http.post('/month-end/exchange-gain-loss', { ...fx })
  ElMessage.success('汇兑损益计提完成')
}
async function backup() {
  await http.post('/backup')
  ElMessage.success('数据库备份完成')
}
</script>
