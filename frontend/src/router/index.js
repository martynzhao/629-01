import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import MasterData from '../views/MasterData.vue'
import OrderImport from '../views/OrderImport.vue'
import PurchaseReceipt from '../views/PurchaseReceipt.vue'
import WarehouseFlow from '../views/WarehouseFlow.vue'
import VoucherCenter from '../views/VoucherCenter.vue'
import SalesReturnBoard from '../views/SalesReturnBoard.vue'
import Reports from '../views/Reports.vue'
import Settings from '../views/Settings.vue'

const routes = [
  { path: '/', name: 'dashboard', component: Dashboard },
  { path: '/masters', name: 'masters', component: MasterData },
  { path: '/orders', name: 'orders', component: OrderImport },
  { path: '/purchase', name: 'purchase', component: PurchaseReceipt },
  { path: '/warehouse', name: 'warehouse', component: WarehouseFlow },
  { path: '/vouchers', name: 'vouchers', component: VoucherCenter },
  { path: '/sales-return', name: 'sales-return', component: SalesReturnBoard },
  { path: '/reports', name: 'reports', component: Reports },
  { path: '/settings', name: 'settings', component: Settings }
]

export default createRouter({
  history: createWebHistory(),
  routes
})
