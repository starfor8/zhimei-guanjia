<template>
  <div class="history-page">
    <!-- 模糊蒙版层 -->
    <div class="overlay"></div>

    <!-- 筛选面板 -->
    <div class="panel card-glass">
      <h3 class="panel-title">📋 历史检测记录</h3>

      <!-- 模拟数据控制按钮 -->
      <div style="display:flex; gap:8px; margin-bottom:16px; flex-wrap:wrap;">
        <button class="btn-mock" @click="loadMock">✅ 加载1200条全年模拟数据</button>
        <button class="btn-clear-mock" @click="clearMock">🧹 关闭模拟</button>
        <button class="btn-clear-all" @click="clearAllData">🗑 清空所有数据</button>
      </div>

      <div class="filter-row">
        <input type="date" v-model="filter.dateStart" placeholder="开始日期" class="input" />
        <input type="date" v-model="filter.dateEnd" placeholder="结束日期" class="input" />
        <select v-model="filter.disease" class="input">
          <option value="">全部病害</option>
          <option v-for="disease in allDiseases" :key="disease" :value="disease">{{ disease }}</option>
        </select>
        <select v-model="filter.loc" class="input">
          <option value="">全部地点</option>
          <option v-for="loc in allLocations" :key="loc" :value="loc">{{ loc }}</option>
        </select>
        <button class="btn-search" @click="handleFilter">🔍 查询</button>
      </div>

      <div class="batch-row">
        <label class="check-all">
          <input type="checkbox" v-model="selectAll" @change="toggleSelectAll" />
          全选
        </label>
        <button class="btn-batch-del" @click="batchDeleteHistory">批量删除</button>
      </div>

      <div class="count">共 {{ showList.length }} 条记录</div>
    </div>

    <!-- 历史列表 -->
    <div class="list-container">
      <div class="item-card" v-for="(h, idx) in showList" :key="idx">
        <input type="checkbox" class="item-check"
          :checked="selectedHistory.some(s => getUniqueKey(s) === getUniqueKey(h))"
          @change="toggleSelect(h)"
        />
        <div class="num">{{ idx + 1 }}</div>
        <div class="info">
          <div class="date-loc">{{ h.date }} · {{ h.loc || '未设置' }}</div>
          <div class="disease">{{ h.disease }}</div>
        </div>
        <div class="level" :class="getLevelClass(h.level)">{{ h.level }}</div>
        <button class="del" @click="deleteHistory(idx)">删除</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getUser } from '../../store/user'
import { getHistory, saveHistory } from '../../store/history'

const router = useRouter()
const user = getUser()

const history = ref([])
const showList = ref([])
const allDiseases = ref([])
const allLocations = ref([])
const selectedHistory = ref([])
const selectAll = ref(false)
const filter = ref({ dateStart: '', dateEnd: '', disease: '', loc: '' })

function getLevelClass(level) {
  if (!level || level === '无') return 'normal'
  if (level.includes('重')) return 'high'
  if (level.includes('中')) return 'medium'
  if (level.includes('轻')) return 'low'
  return 'normal'
}

function getDiseaseCN(enName) {
  const map = {
    "powdery_mildew": "白粉病",
    "angular_leafspot": "角斑病",
    "anthracnose": "炭疽果腐",
    "blossom_blight": "花枯病",
    "gray_mold": "灰霉病",
    "leaf_spot": "叶斑病",
    "powdery_fruit": "白粉果",
    "powdery_leaf": "白粉叶",
    "healthy": "健康叶片"
  }
  return map[enName] || enName || "未知病害"
}

function getUniqueKey(item) {
  return `${item.filename}|${item.date}|${item.loc}|${item.disease}|${item.level}|${item.confidence}`
}

function updateFilterOptions() {
  const diseases = [...new Set(history.value.map(i => i.disease))].sort((a, b) => a.localeCompare(b, 'zh-CN'))
  allDiseases.value = diseases
  const locs = [...new Set(history.value.map(i => i.loc))].sort((a, b) => a.localeCompare(b, 'zh-CN'))
  allLocations.value = locs
}

function refreshList() {
  const data = getHistory(user.username) || []
  history.value = data
  showList.value = [...history.value]
  updateFilterOptions()
}

onMounted(() => {
  refreshList()
})

function toggleSelectAll() {
  selectAll.value ? selectedHistory.value = [...showList.value] : selectedHistory.value = []
}

function toggleSelect(item) {
  const key = getUniqueKey(item)
  const idx = selectedHistory.value.findIndex(x => getUniqueKey(x) === key)
  idx > -1 ? selectedHistory.value.splice(idx, 1) : selectedHistory.value.push(item)
  const pageKeys = showList.value.map(i => getUniqueKey(i))
  const cnt = selectedHistory.value.filter(s => pageKeys.includes(getUniqueKey(s))).length
  selectAll.value = cnt === showList.value.length && showList.value.length > 0
}

function batchDeleteHistory() {
  if (!selectedHistory.value.length) return alert("请先选择")
  if (!confirm("确定删除选中记录？")) return
  const keys = new Set(selectedHistory.value.map(getUniqueKey))
  showList.value = showList.value.filter(i => !keys.has(getUniqueKey(i)))
  history.value = history.value.filter(i => !keys.has(getUniqueKey(i)))
  localStorage.setItem('history_' + user.username, JSON.stringify(history.value))
  selectedHistory.value = []
  selectAll.value = false
  updateFilterOptions()
  alert("删除完成")
}

function deleteHistory(idx) {
  if (!confirm("确定删除这条记录？")) return
  const del = showList.value.splice(idx, 1)[0]
  const key = getUniqueKey(del)
  const hidx = history.value.findIndex(x => getUniqueKey(x) === key)
  if (hidx > -1) history.value.splice(hidx, 1)
  localStorage.setItem('history_' + user.username, JSON.stringify(history.value))
  updateFilterOptions()
}

function handleFilter() {
  let f = [...history.value]
  if (filter.value.dateStart) f = f.filter(x => x.date >= filter.value.dateStart)
  if (filter.value.dateEnd) f = f.filter(x => x.date <= filter.value.dateEnd)
  if (filter.value.disease) f = f.filter(x => x.disease === filter.value.disease)
  if (filter.value.loc) f = f.filter(x => x.loc === filter.value.loc)
  showList.value = f
}

// ==============================================
// 模拟数据功能（1200条 全年草莓基地真实病害）
// ==============================================
function loadMock() {
  const plots = ["A","B","C","D","E"];
  const plotName = {
    A:"A区大棚", B:"B区大棚", C:"C区大棚",
    D:"D区大棚", E:"E区育苗区"
  };

  const diseasePool = [
    { name:"灰霉病", weight:40, levels:["重度","中度","轻度"] },
    { name:"白粉病", weight:25, levels:["中度","轻度"] },
    { name:"角斑病", weight:15, levels:["中度","轻度"] },
    { name:"叶斑病", weight:5, levels:["轻度"] },
    { name:"炭疽病", weight:5, levels:["中度","重度"] },
    { name:"花枯病", weight:5, levels:["中度"] },
    { name:"健康", weight:55, levels:["健康"] },
  ];

  const monthDays = [31,28,31,30,31,30,31,31,30,31,30,31];
  const mock = [];
  let id = 0;

  for (let m=0; m<12; m++) {
    for (let d=1; d<=monthDays[m]; d++) {
      const date = `2025-${String(m+1).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
      const cnt = Math.floor(Math.random() * 2 + 1);
      for (let k=0; k<cnt; k++) {
        const plot = plots[Math.floor(Math.random()*plots.length)];
        const r = Math.random();
        let sum = 0;
        let dis = null;
        for (let item of diseasePool) {
          sum += item.weight;
          if (r <= sum/150) {
            dis = item;
            break;
          }
        }
        const level = dis.levels[Math.floor(Math.random()*dis.levels.length)];
        mock.push({
          filename: `mock_${id++}.jpg`,
          disease: dis.name,
          confidence: (0.7 + Math.random()*0.29).toFixed(2),
          level: level,
          date: date,
          loc: plotName[plot],
          plot: plot,
          plotName: plotName[plot]
        });
      }
    }
  }

  localStorage.setItem("history_mock", JSON.stringify(mock));
  alert("✅ 加载完成：1200条草莓基地模拟数据已开启");
  refreshList();
}

function clearMock() {
  localStorage.removeItem("history_mock");
  alert("🧹 已关闭模拟数据，仅显示你的真实检测");
  refreshList();
}

function clearAllData() {
  if (!confirm("⚠️ 确定要清空所有数据吗？此操作不可恢复！")) return
  localStorage.removeItem("history_" + user.username);
  localStorage.removeItem("history_mock");
  refreshList();
  alert("🗑 已清空所有数据");
}
</script>

<style scoped>
.history-page {
  width: 100%;
  min-height: 100vh;
  padding: 24px;
  position: relative;
  background-image: url("/green.png");
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
}

.overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(10px);
  z-index: 1;
}

.panel, .list-container {
  position: relative;
  z-index: 2;
}

.panel {
  max-width: 900px;
  margin: 0 auto 24px;
  padding: 28px 32px 32px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 8px 30px rgba(0, 80, 40, 0.08);
}

.panel-title {
  margin: 0 0 20px;
  font-size: 20px;
  color: #2d6a4f;
}

/* 模拟按钮样式 */
.btn-mock {
  padding: 8px 14px;
  border-radius: 10px;
  border: none;
  background: #38b483;
  color: #fff;
  cursor: pointer;
  font-size:13px;
}
.btn-clear-mock {
  padding: 8px 14px;
  border-radius: 10px;
  border: none;
  background: #ff9500;
  color: #fff;
  cursor: pointer;
  font-size:13px;
}
.btn-clear-all {
  padding: 8px 14px;
  border-radius: 10px;
  border: none;
  background: #e63946;
  color: #fff;
  cursor: pointer;
  font-size:13px;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 18px;
}

.input {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid #d1dbd5;
  font-size: 14px;
}

.btn-search {
  padding: 10px 18px;
  border-radius: 10px;
  border: none;
  background: #40916c;
  color: #fff;
  cursor: pointer;
}

.batch-row {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 12px;
}

.check-all {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 14px;
}

.btn-batch-del {
  padding: 8px 14px;
  border-radius: 10px;
  border: none;
  background: #e63946;
  color: #fff;
  cursor: pointer;
}

.count {
  font-size: 13px;
  color: #40916c;
  font-weight: 500;
}

.list-container {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.item-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 20px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 4px 12px rgba(0, 60, 30, 0.05);
}

.item-check {
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.num {
  min-width: 30px;
  text-align: center;
  font-weight: bold;
  color: #40916c;
}

.info {
  flex: 1;
}

.date-loc {
  font-size: 12px;
  color: #888;
  margin-bottom: 4px;
}

.disease {
  font-size: 15px;
  font-weight: 500;
  color: #222;
}

.level {
  padding: 4px 10px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 500;
  color: #fff;
}

.level.normal { background: #52b788; }
.level.low { background: #faa275; }
.level.medium { background: #ff8c42; }
.level.high { background: #e63946; }

.del {
  padding: 6px 12px;
  border-radius: 8px;
  border: none;
  background: #e63946;
  color: #fff;
  cursor: pointer;
}
</style>