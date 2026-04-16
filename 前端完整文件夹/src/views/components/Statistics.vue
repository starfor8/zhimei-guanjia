<template>
  <div class="page">
    <div class="card dash-card">
      <h3 class="dash-title">📊 草莓病害数据中心</h3>

      <!-- 模拟数据控制按钮 -->
      <div style="display:flex; gap:8px; margin-bottom:16px; flex-wrap:wrap;">
        <button class="btn mock-btn" @click="loadMock">✅ 加载1200条全年模拟数据</button>
        <button class="btn clear-mock-btn" @click="clearMock">🧹 关闭模拟（仅真实）</button>
        <button class="btn clear-all-btn" @click="clearAllData">🗑 清空所有数据</button>
      </div>

      <div class="stat-row">
        <div class="stat-item blue"><div class="num" id="stat-total">0</div><div class="label">总检测量</div></div>
        <div class="stat-item green"><div class="num" id="stat-healthy">0</div><div class="label">健康株数</div></div>
        <div class="stat-item red"><div class="num" id="stat-disease">0</div><div class="label">发病株数</div></div>
        <div class="stat-item orange"><div class="num" id="stat-rate">0%</div><div class="label">发病率</div></div>
        <div class="stat-item gray"><div class="num" id="stat-unknown">0</div><div class="label">未识别</div></div>
      </div>
      <div class="filter-bar">
        <input type="date" v-model="sDate" placeholder="开始日期">
        <input type="date" v-model="eDate" placeholder="结束日期">
        <select v-model="fLoc">
          <option value="">全部地点</option>
          <option v-for="l in locs" :key="l" :value="l">{{ l }}</option>
        </select>
        <button class="btn" @click="renderCharts">刷新统计</button>
        <button class="btn ai-btn" @click="openAdvice">📢 生成AI防控建议</button>
      </div>
      <div class="chart-row">
        <div class="chart-box" id="trend"></div>
        <div class="chart-box" id="pie"></div>
      </div>
      <div class="chart-row">
        <div class="chart-box" id="bar"></div>
        <div class="chart-box" id="level"></div>
      </div>
    </div>

    <div class="ai-mask" v-show="aiPanelOpen" @click="closeAdvice"></div>
    <div class="ai-panel" v-show="aiPanelOpen">
      <div class="ai-header">
        <h4>🌱 智能综合防控建议</h4>
        <button class="close-btn" @click="closeAdvice">×</button>
      </div>
      <div class="ai-body">
        <div class="ai-section">
          <h5>📋 系统标准方案</h5>
          <div class="sys-text">{{ systemAdvice }}</div>
        </div>
        <div class="ai-section">
          <h5>🤖 AI智能分析建议</h5>
          <div class="ai-text">{{ aiAdvice }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { getUser } from '../../store/user'
import { getHistory } from '../../store/history'
import { getLocs } from '../../store/location'
import * as echarts from 'echarts'

const user = getUser()
const history = ref([])
const locs = ref([])
const sDate = ref(''), eDate = ref(''), fLoc = ref('')
const aiPanelOpen = ref(false)
const systemAdvice = ref('')
const aiAdvice = ref('')

onMounted(async () => {
  await nextTick()
  refreshData()
  await nextTick()
  renderCharts()
})

function refreshData() {
  history.value = getHistory(user.username) || []
  locs.value = getLocs(user.username) || []
}

async function getAI() {
  return "AI综合建议：优先控制棚内湿度，加强通风透光；发病区域重点用药，健康区域预防保护；合理轮换药剂避免抗药性；增施磷钾肥提高植株抗病性。"
}

function renderCharts() {
  let list = JSON.parse(JSON.stringify(history.value)) || []

  if (sDate.value) list = list.filter(i => i.date && i.date >= sDate.value)
  if (eDate.value) list = list.filter(i => i.date && i.date <= eDate.value)
  if (fLoc.value) list = list.filter(i => i.loc && i.loc === fLoc.value)

  const total = list.length
  const healthy = list.filter(i =>
    i.disease &&
    (i.disease.includes("健康") || i.disease.includes("Healthy")) &&
    !i.disease.includes("未知") &&
    !i.disease.includes("未识别")
  ).length

  const disease = list.filter(i =>
    i.disease &&
    !i.disease.includes("健康") &&
    !i.disease.includes("Healthy") &&
    !i.disease.includes("未知") &&
    !i.disease.includes("未识别") &&
    !i.disease.includes("❌")
  ).length

  const unknown = list.filter(i =>
    !i.disease ||
    i.disease.includes("未知") ||
    i.disease.includes("未识别") ||
    i.disease.includes("❌")
  ).length

  const rate = total ? ((disease / total) * 100).toFixed(1) : 0

  document.getElementById("stat-total").innerText = total
  document.getElementById("stat-healthy").innerText = healthy
  document.getElementById("stat-disease").innerText = disease
  document.getElementById("stat-rate").innerText = rate + "%"
  document.getElementById("stat-unknown").innerText = unknown

  // 趋势图
  const trend = {}
  list.forEach(i => {
    if (i.date) trend[i.date] = (trend[i.date] || 0) + 1
  })
  const dates = Object.keys(trend).sort()
  echarts.init(document.getElementById("trend")).setOption({
    title: { text: "每日检测量趋势" },
    tooltip: { trigger: "axis" },
    xAxis: { data: dates },
    yAxis: {},
    series: [{ type: "line", data: dates.map(d => trend[d]), smooth: true }]
  })

  // 病害饼图
  const pie = {}
  list.forEach(i => {
    const name = i.disease || "未识别"
    pie[name] = (pie[name] || 0) + 1
  })
  echarts.init(document.getElementById("pie")).setOption({
    title: { text: "病害分布" },
    series: [{ type: "pie", radius: ["40%", "70%"], data: Object.entries(pie).map(([k, v]) => ({ name: k, value: v })) }]
  })

  // 地点柱状图
  const bar = {}
  list.forEach(i => {
    const key = i.loc || i.plot || "未设置"
    bar[key] = (bar[key] || 0) + 1
  })
  echarts.init(document.getElementById("bar")).setOption({
    title: { text: "地点/大棚统计" },
    xAxis: { data: Object.keys(bar), type: 'category' },
    yAxis: { type: 'value' },
    series: [{ type: "bar", data: Object.values(bar) }]
  })

  // 等级饼图
  const level = { 轻度: 0, 中度: 0, 重度: 0, 健康: 0, 未知: 0 }
  list.forEach(i => {
    if (!i.disease) return
    if (i.disease.includes("健康") || i.disease.includes("Healthy")) {
      level.健康++
    } else if (i.level === "轻度") {
      level.轻度++
    } else if (i.level === "中度") {
      level.中度++
    } else if (i.level === "重度") {
      level.重度++
    } else {
      level.未知++
    }
  })
  echarts.init(document.getElementById("level")).setOption({
    title: { text: "严重程度" },
    series: [{ type: "pie", radius: ["40%", "70%"], data: Object.entries(level).map(([k, v]) => ({ name: k, value: v })) }]
  })
}

async function openAdvice() {
  aiPanelOpen.value = true
  systemAdvice.value = `当前发病率：${document.getElementById('stat-rate').innerText}`
  aiAdvice.value = await getAI()
}

function closeAdvice() {
  aiPanelOpen.value = false
}

// ==============================================
// 模拟数据核心功能（1200条 2025年全年草莓基地数据）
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
      // 这里已改为 2025 年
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
  alert("✅ 加载完成：1200条 2025年草莓基地模拟数据已开启");
  refreshData();
  renderCharts();
}

function clearMock() {
  localStorage.removeItem("history_mock");
  alert("🧹 已关闭模拟数据，仅显示你的真实检测");
  refreshData();
  renderCharts();
}

function clearAllData() {
  if (!confirm("⚠️ 确定清空所有数据？不可恢复！")) return
  localStorage.removeItem("history_" + user.username);
  localStorage.removeItem("history_mock");
  refreshData();
  renderCharts();
  alert("🗑 已清空所有数据");
}
</script>

<style scoped>
.page { display: block; }
.card { background: white; padding: 24px; border-radius: 14px; margin-bottom: 16px; }
.dash-card { border-radius: 16px; box-shadow: 0 6px 20px rgba(0,0,0,0.06); }
.dash-title { font-size: 18px; margin-bottom: 16px; }
.stat-row { display: flex; gap: 14px; margin-bottom: 20px; flex-wrap: wrap; }
.stat-item { flex: 1; min-width: 130px; padding: 16px; border-radius: 12px; color: #fff; }
.stat-item.blue { background: #409eff; }
.stat-item.green { background: #38b483; }
.stat-item.red { background: #ff4d4f; }
.stat-item.orange { background: #ff9500; }
.stat-item.gray { background: #909399; }
.stat-item .num { font-size: 22px; font-weight: bold; }

/* 模拟按钮样式 */
.mock-btn { background: #38b483; }
.clear-mock-btn { background: #ff9500; }
.clear-all-btn { background: #e63946; }

.chart-row { display: flex; gap: 16px; margin-top: 16px; flex-wrap: wrap; }
.chart-box { flex: 1; min-width: 380px; height: 310px; border-radius: 12px; background: #fafbfc; }
.filter-bar { display: flex; gap: 10px; flex-wrap: wrap; margin: 12px 0; align-items: center; }
.ai-btn { background: linear-gradient(90deg, #38b483, #409eff); font-weight: bold; }
input, select { padding: 8px 12px; border: 1px solid #ddd; border-radius: 8px; }
.btn { background: #38b483; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }

.ai-mask { position: fixed; top:0;left:0;right:0;bottom:0; background:rgba(0,0,0,0.5); z-index:99; }
.ai-panel { position: fixed; top:50%;left:50%; transform:translate(-50%,-50%); width:650px; background:#fff; border-radius:16px; z-index:100; }
.ai-header { padding:16px 20px; background:#38b483; color:#fff; display:flex; justify-content:space-between; }
.close-btn { background:none; border:none; color:#fff; font-size:20px; cursor:pointer; }
.ai-body { padding:20px; }
.ai-section { margin-bottom:16px; }
.sys-text { background:#f8fffa; padding:12px; border-left:3px solid #38b483; border-radius:8px; line-height:1.6; }
.ai-text { background:#f0f7ff; padding:12px; border-left:3px solid #409eff; border-radius:8px; line-height:1.6; }
</style>