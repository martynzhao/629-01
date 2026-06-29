<template>
  <section class="card">
    <div class="toolbar">
      <el-select v-model="current" style="width: 240px" @change="loadData">
        <el-option v-for="item in types" :key="item.value" :label="item.label" :value="item.value" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true">新增档案</el-button>
    </div>
    <el-table :data="items" border>
      <el-table-column v-for="col in columns" :key="col" :prop="col" :label="labels[col] || col" />
    </el-table>
  </section>
  <el-dialog v-model="dialogVisible" title="新增档案" width="620px">
    <div class="form-grid">
      <el-input v-for="field in editableFields" :key="field" v-model="form[field]" :placeholder="labels[field] || field" />
    </div>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="save">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import http from '../api/http'

const types = [
  { label: '公司档案', value: 'companies', fields: ['code', 'name', 'base_currency'] },
  { label: 'SKU 商品档案', value: 'skus', fields: ['sku_code', 'name', 'purchase_price', 'first_leg_rate', 'safety_stock', 'currency'] },
  { label: '会计科目档案', value: 'accounts', fields: ['code', 'name', 'subject_type', 'direction'] },
  { label: '电商平台档案', value: 'platforms', fields: ['code', 'name', 'default_currency'] },
  { label: '仓储档案', value: 'warehouses', fields: ['code', 'name', 'warehouse_type', 'country'] },
  { label: '供应商 / 客商档案', value: 'partners', fields: ['code', 'name', 'partner_type', 'currency'] },
  { label: '员工权限档案', value: 'users', fields: ['username', 'password_hash', 'role', 'display_name'] }
]
const labels = { code: '编码', name: '名称', base_currency: '本位币', sku_code: 'SKU', purchase_price: '采购价', first_leg_rate: '头程分摊比例', safety_stock: '安全库存', currency: '币种', subject_type: '科目类型', direction: '余额方向', default_currency: '默认币种', warehouse_type: '仓库类型', country: '国家', partner_type: '往来类型', username: '用户名', password_hash: '密码哈希', role: '角色', display_name: '显示名称' }
const current = ref('companies')
const items = ref([])
const dialogVisible = ref(false)
const form = reactive({})
const config = computed(() => types.find(item => item.value === current.value))
const editableFields = computed(() => config.value.fields)
const columns = computed(() => ['id', ...editableFields.value])

async function loadData() {
  const result = await http.get(`/masters/${current.value}`)
  items.value = result.items
}
async function save() {
  await http.post(`/masters/${current.value}`, { ...form })
  dialogVisible.value = false
  Object.keys(form).forEach(key => delete form[key])
  loadData()
}
onMounted(loadData)
</script>
