<template>
  <div class="app-shell">
    <SideBar />
    <main class="main">
      <div class="topbar">
        <div>
          <h1>跨境电商财务进销存 ERP</h1>
          <p>本地 SQLite 单机运行，财务计算全部由后端 Service 完成</p>
        </div>
        <el-select v-model="role" style="width: 140px" @change="changeRole">
          <el-option label="管理员" value="admin" />
          <el-option label="财务人员" value="finance" />
        </el-select>
      </div>
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import SideBar from './components/SideBar.vue'

const role = ref(localStorage.getItem('erpRole') || 'admin')
function changeRole() {
  localStorage.setItem('erpRole', role.value)
  location.reload()
}
</script>
