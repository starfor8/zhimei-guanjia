<template>
  <div class="control-plan-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>📚 草莓病害标准化防控方案库</h2>
      <p class="sub-title">基于7种常见病害，提供农业、化学、生物综合防控方案</p>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-container">
      <div class="filter-item">
        <label>病害类型：</label>
        <select v-model="filterForm.disease" @change="handleFilter" class="filter-select">
          <option value="">全部病害</option>
          <option v-for="(disease, idx) in diseaseList" :key="idx" :value="disease">
            {{ disease }}
          </option>
        </select>
      </div>

      <div class="filter-item">
        <label>发病时期：</label>
        <select v-model="filterForm.period" @change="handleFilter" class="filter-select">
          <option value="">全部时期</option>
          <option value="苗期">苗期</option>
          <option value="花期">花期</option>
          <option value="结果期">结果期</option>
          <option value="采收期">采收期</option>
          <option value="全生育期">全生育期</option>
        </select>
      </div>

      <div class="filter-item">
        <label>防治类型：</label>
        <select v-model="filterForm.controlType" @change="handleFilter" class="filter-select">
          <option value="">全部防治类型</option>
          <option value="农业">农业防治</option>
          <option value="化学">化学防治</option>
          <option value="生物">生物防治</option>
        </select>
      </div>

      <div class="filter-action">
        <button @click="handleExport" class="btn export-btn">
          <i class="icon-export"></i> 导出方案（Excel）
        </button>
        <button @click="resetFilter" class="btn reset-btn">重置筛选</button>
      </div>
    </div>

    <!-- 方案列表 -->
    <div class="plan-list">
      <div class="plan-card" v-for="(plan, idx) in filteredPlans" :key="idx">
        <!-- 方案头部 -->
        <div class="plan-header">
          <h3 class="plan-title">{{ plan.disease }}</h3>
          <span class="period-tag">{{ plan.period }}</span>
          <button 
            class="collect-btn" 
            @click="handleCollect(plan)"
            :class="{ collected: isCollected(plan) }"
          >
            <i class="icon-star" :class="{ filled: isCollected(plan) }"></i>
            {{ isCollected(plan) ? "已收藏" : "收藏方案" }}
          </button>
        </div>

        <!-- 方案内容 -->
        <div class="plan-content">
          <!-- 症状识别 -->
          <div class="plan-section">
            <h4 class="section-title">
              <i class="icon-symptom"></i> 症状识别
            </h4>
            <p class="section-desc">{{ plan.symptom }}</p>
          </div>

          <!-- 农业防治 -->
          <div class="plan-section">
            <h4 class="section-title">
              <i class="icon-agri"></i> 农业防治
            </h4>
            <p class="section-desc">{{ plan.agricultural }}</p>
          </div>

          <!-- 化学防治 -->
          <div class="plan-section">
            <h4 class="section-title">
              <i class="icon-chemical"></i> 化学防治
            </h4>
            <p class="section-desc">{{ plan.chemical }}</p>
          </div>

          <!-- 生物防治 -->
          <div class="plan-section">
            <h4 class="section-title">
              <i class="icon-bio"></i> 生物防治
            </h4>
            <p class="section-desc">{{ plan.biological }}</p>
          </div>

          <!-- 注意事项 -->
          <div class="plan-section notice-section">
            <h4 class="section-title">
              <i class="icon-notice"></i> 注意事项
            </h4>
            <p class="section-desc">{{ plan.notice }}</p>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div class="empty-state" v-if="filteredPlans.length === 0">
        <i class="icon-empty"></i>
        <p>暂无符合条件的防控方案，请调整筛选条件</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import controlPlans from '@/data/controlPlans.json' // 引入JSON方案库
import * as XLSX from 'xlsx' // 导出Excel依赖（需安装：npm install xlsx）

// 1. 状态定义
// 筛选表单
const filterForm = ref({
  disease: '',
  period: '',
  controlType: ''
})
// 全部方案
const allPlans = ref([])
// 筛选后方案
const filteredPlans = ref([])
// 收藏的方案（本地存储）
const collectedPlans = ref([])
// 病害类型列表（自动从方案库提取）
const diseaseList = ref([])

// 2. 页面挂载初始化
onMounted(() => {
  // 加载全部方案
  allPlans.value = [...controlPlans]
  filteredPlans.value = [...allPlans.value]
  
  // 提取病害类型列表（去重）
  const diseases = [...new Set(allPlans.value.map(plan => plan.disease))]
  diseaseList.value = diseases
  
  // 加载本地收藏的方案
  const storedCollected = localStorage.getItem('strawberry_collected_plans')
  if (storedCollected) {
    collectedPlans.value = JSON.parse(storedCollected)
  }
})

// 3. 筛选逻辑
const handleFilter = () => {
  let result = [...allPlans.value]
  
  // 按病害类型筛选
  if (filterForm.value.disease) {
    result = result.filter(plan => plan.disease === filterForm.value.disease)
  }
  
  // 按发病时期筛选（包含匹配）
  if (filterForm.value.period) {
    result = result.filter(plan => plan.period.includes(filterForm.value.period))
  }
  
  // 按防治类型筛选（判断对应防治内容是否非空）
  if (filterForm.value.controlType) {
    const typeKey = {
      '农业': 'agricultural',
      '化学': 'chemical',
      '生物': 'biological'
    }[filterForm.value.controlType]
    result = result.filter(plan => plan[typeKey].trim() !== '')
  }
  
  filteredPlans.value = result
}

// 4. 重置筛选
const resetFilter = () => {
  filterForm.value = {
    disease: '',
    period: '',
    controlType: ''
  }
  filteredPlans.value = [...allPlans.value]
}

// 5. 收藏方案
const handleCollect = (plan) => {
  const isExist = collectedPlans.value.some(item => item.disease === plan.disease)
  if (isExist) {
    // 取消收藏
    collectedPlans.value = collectedPlans.value.filter(item => item.disease !== plan.disease)
    alert('已取消收藏该方案')
  } else {
    // 新增收藏
    collectedPlans.value.push(plan)
    alert('该方案已添加到收藏')
  }
  // 保存到本地存储
  localStorage.setItem('strawberry_collected_plans', JSON.stringify(collectedPlans.value))
}

// 6. 判断是否已收藏
const isCollected = (plan) => {
  return collectedPlans.value.some(item => item.disease === plan.disease)
}

// 7. 导出方案为Excel
const handleExport = () => {
  if (filteredPlans.value.length === 0) {
    alert('暂无方案可导出，请先筛选出需要的方案')
    return
  }
  
  // 格式化导出数据（调整字段名，更易读）
  const exportData = filteredPlans.value.map(plan => ({
    '病害名称': plan.disease,
    '发病时期': plan.period,
    '症状识别': plan.symptom,
    '农业防治措施': plan.agricultural,
    '化学防治措施': plan.chemical,
    '生物防治措施': plan.biological,
    '注意事项': plan.notice
  }))
  
  // 创建Excel工作簿
  const ws = XLSX.utils.json_to_sheet(exportData)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, '草莓病害防控方案')
  
  // 下载Excel文件
  const fileName = `草莓病害防控方案_${new Date().toLocaleDateString()}.xlsx`
  XLSX.writeFile(wb, fileName)
}
</script>

<style scoped>
/* 页面基础样式 */
.control-plan-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 24px;
  color: #333;
  margin-bottom: 8px;
}

.sub-title {
  font-size: 14px;
  color: #666;
}

/* 筛选栏样式 */
.filter-container {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;
  background: #fff;
  padding: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  margin-bottom: 24px;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-item label {
  font-size: 14px;
  color: #666;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  min-width: 160px;
}

.filter-action {
  margin-left: auto;
  display: flex;
  gap: 12px;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
}

.export-btn {
  background: #409eff;
  color: #fff;
}

.reset-btn {
  background: #fff;
  color: #666;
  border: 1px solid #ddd;
}

/* 方案列表样式 */
.plan-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(600px, 1fr));
  gap: 20px;
}

.plan-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.plan-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: #f8f9fa;
  border-bottom: 1px solid #eee;
}

.plan-title {
  font-size: 18px;
  color: #333;
  margin: 0;
}

.period-tag {
  font-size: 12px;
  color: #409eff;
  background: #e6f7ff;
  padding: 4px 8px;
  border-radius: 12px;
  margin-right: auto;
  margin-left: 12px;
}

.collect-btn {
  background: transparent;
  border: none;
  font-size: 14px;
  color: #666;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
}

.collect-btn.collected {
  color: #e6a23c;
}

.icon-star {
  font-size: 16px;
}

.icon-star.filled {
  color: #e6a23c;
}

/* 方案内容样式 */
.plan-content {
  padding: 16px;
}

.plan-section {
  margin-bottom: 16px;
}

.section-title {
  font-size: 16px;
  color: #333;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-desc {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
  margin: 0;
}

.notice-section {
  background: #fff2f0;
  padding: 12px;
  border-radius: 4px;
}

.notice-section .section-title {
  color: #f56c6c;
}

/* 空状态样式 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.icon-empty {
  font-size: 48px;
  color: #ccc;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 14px;
  color: #999;
}

/* 图标样式（可替换为实际图标库） */
.icon-export, .icon-symptom, .icon-agri, .icon-chemical, .icon-bio, .icon-notice {
  font-size: 16px;
}

.icon-export {
  margin-right: 4px;
}

.icon-symptom {
  color: #f56c6c;
}

.icon-agri {
  color: #67c23a;
}

.icon-chemical {
  color: #409eff;
}

.icon-bio {
  color: #e6a23c;
}

.icon-notice {
  color: #f56c6c;
}
</style>