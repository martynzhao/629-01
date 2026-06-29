<template>
  <aside class="sidebar">
    <div class="brand">本地财务ERP</div>
    <el-menu router :default-active="$route.path" class="menu">
      <el-menu-item index="/">经营驾驶舱（首页总览）</el-menu-item>
      <el-sub-menu index="base">
        <template #title>基础档案管理</template>
        <el-menu-item index="/masters">公司档案</el-menu-item>
        <el-menu-item index="/masters">SKU 商品档案</el-menu-item>
        <el-menu-item index="/masters">会计科目档案</el-menu-item>
        <el-menu-item index="/masters">电商平台档案</el-menu-item>
        <el-menu-item index="/masters">海外站点档案</el-menu-item>
        <el-menu-item index="/masters">仓储档案</el-menu-item>
        <el-menu-item index="/masters">订单类型、发货方式档案</el-menu-item>
        <el-menu-item index="/masters">供应商 / 客商档案</el-menu-item>
        <el-menu-item index="/masters">员工权限档案</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="orders">
        <template #title>订单 & 数据导入中心</template>
        <el-menu-item index="/orders">订单手动录入</el-menu-item>
        <el-menu-item index="/orders">Excel 批量导入多平台订单</el-menu-item>
        <el-menu-item index="/orders">订单数据清洗、去重、拆分销售单 / 退货单</el-menu-item>
        <el-menu-item index="/orders">原始单据存档</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="purchase">
        <template #title>采购入库管理</template>
        <el-menu-item index="/purchase">采购订单</el-menu-item>
        <el-menu-item index="/purchase">国内仓采购入库</el-menu-item>
        <el-menu-item index="/purchase">供应商对账单</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="warehouse">
        <template #title>仓储全流程管理</template>
        <el-menu-item index="/warehouse">国内仓→FBA 调拨出库</el-menu-item>
        <el-menu-item index="/warehouse">商品销售出库</el-menu-item>
        <el-menu-item index="/warehouse">售后退货回仓入库</el-menu-item>
        <el-menu-item index="/warehouse">月度库存盘点单</el-menu-item>
        <el-menu-item index="/warehouse">实时库存台账</el-menu-item>
        <el-menu-item index="/warehouse">库存低于阈值自动预警</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="finance">
        <template #title>财务凭证中心</template>
        <el-menu-item index="/vouchers">自动生成凭证列表</el-menu-item>
        <el-menu-item index="/vouchers">手动调整凭证</el-menu-item>
        <el-menu-item index="/vouchers">凭证审核、作废、红字冲销</el-menu-item>
        <el-menu-item index="/vouchers">凭证批量导出 Excel</el-menu-item>
      </el-sub-menu>
      <el-menu-item index="/sales-return">销售 & 退货明细看板</el-menu-item>
      <el-sub-menu index="reports">
        <template #title>经营分析报表中心</template>
        <el-menu-item index="/reports">分店铺月度利润明细表</el-menu-item>
        <el-menu-item index="/reports">SKU 库存成本台账</el-menu-item>
        <el-menu-item index="/reports">应收应付往来汇总</el-menu-item>
        <el-menu-item index="/reports">外币汇兑损益明细表</el-menu-item>
        <el-menu-item index="/reports">平台扣费拆分报表</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="statements">
        <template #title>标准财务三大报表</template>
        <el-menu-item index="/reports">资产负债表</el-menu-item>
        <el-menu-item index="/reports">月度 / 年度利润表</el-menu-item>
        <el-menu-item index="/reports">简易现金流量表</el-menu-item>
      </el-sub-menu>
      <el-sub-menu index="settings">
        <template #title>系统全局设置</template>
        <el-menu-item index="/settings">业务基础参数配置</el-menu-item>
        <el-menu-item index="/settings">自动凭证分录模板配置</el-menu-item>
        <el-menu-item index="/settings">月度汇率维护</el-menu-item>
        <el-menu-item index="/settings">用户权限分级配置</el-menu-item>
        <el-menu-item index="/settings">数据库一键备份功能</el-menu-item>
      </el-sub-menu>
    </el-menu>
  </aside>
</template>
