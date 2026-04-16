<template>
  <!-- 背景蒙版：不影响左侧工具栏 -->
  <div class="mask-bg"></div>

  <div class="prevention-page">
    <div class="container">
      <!-- 顶部查询 -->
      <div class="card plan-top-card">
        <h3 class="plan-title">🌿 草莓病害智能防控中心</h3>
        <p>选择病害与等级，获取系统方案 + AI联合建议</p>
        <div class="query-bar">
          <select v-model="qDisease" class="query-select">
            <option value="">选择病害</option>
            <option>角斑病</option>
            <option>炭疽果腐</option>
            <option>花枯病</option>
            <option>灰霉病</option>
            <option>叶斑病</option>
            <option>白粉病果</option>
            <option>白粉病叶</option>
          </select>
          <select v-model="qLevel" class="query-select">
            <option value="">选择等级</option>
            <option>轻度</option>
            <option>中度</option>
            <option>重度</option>
          </select>
          <button class="btn ai-query-btn" @click="queryPlan">🔍 查询防控建议</button>
        </div>
      </div>

      <!-- AI 自由提问 -->
      <div class="card chat-card">
        <h4>💬 自由向我提问</h4>
        <div class="chat-input-bar">
          <input
            v-model="userQuestion"
            class="chat-input"
            placeholder="例如：草莓白粉病用什么药？灰霉病怎么预防？"
            @keyup.enter="askAI"
          />
          <button class="btn chat-btn" @click="askAI" :disabled="loading">
            {{ loading ? "思考中..." : "发送" }}
          </button>
        </div>
      </div>

      <!-- 结果展示 -->
      <div class="result-card" v-if="resultShow">
        <div class="result-disease">{{ qDisease }} · {{ qLevel }}</div>
        <div class="result-section">
          <h5>📋 标准防控方案</h5>
          <div class="result-text">{{ resSys }}</div>
        </div>
        <div class="result-section">
          <h5>🤖 AI深度分析建议</h5>
          <div class="result-text ai-text" v-html="formatAI(resAI)"></div>
        </div>
      </div>

      <!-- 每种病害 → 轻度、中度、重度 三张卡片（各自配不同图） -->
      <div class="disease-group" v-for="(name, idx) in diseaseGroups" :key="idx">
        <h4 class="group-title">{{ name }}</h4>
        <div class="card-row">
          <div class="card-item" v-for="(item, i) in getLevels(name)" :key="i">
            <div class="card-pic">
              <!-- 核心：按「病害名+等级」取对应图片 -->
              <img :src="getImg(name, item.level)" alt="" @error="onImgErr($event)">
            </div>
            <div class="card-tag" :class="item.level">{{ item.level }}</div>
            <div class="card-text">{{ item.content }}</div>
            <button class="card-button" @click="openItem(item)">查看AI建议</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const qDisease = ref('')
const qLevel = ref('')
const resultShow = ref(false)
const resSys = ref('')
const resAI = ref('')
const userQuestion = ref('')
const loading = ref(false)

// 每种病 → 轻度、中度、重度 三条数据
const list = ref([
  { name: '角斑病', level: '轻度', content: '1.摘除下部病叶；2.加强通风降湿；3.春雷霉素800倍液喷雾' },
  { name: '角斑病', level: '中度', content: '1.摘除病叶病株；2.强制通风排湿；3.春雷霉素+氢氧化铜复配喷施' },
  { name: '角斑病', level: '重度', content: '1.拔除重病株；2.全园停止漫灌；3.噻唑锌+中生菌素喷雾+灌根' },

  { name: '炭疽果腐', level: '轻度', content: '1.摘除病果；2.垫高果实不触地；3.代森锰锌800倍液喷雾' },
  { name: '炭疽果腐', level: '中度', content: '1.清除病果病叶；2.加强通风排湿；3.代森锰锌+咪鲜胺复配' },
  { name: '炭疽果腐', level: '重度', content: '1.清除所有病果；2.强制降湿；3.咪鲜胺+苯醚甲环唑全园喷雾' },

  { name: '花枯病', level: '轻度', content: '1.摘除病花；2.通风降湿；3.百菌清600倍液轻喷花器' },
  { name: '花枯病', level: '中度', content: '1.清除落花；2.控湿75%；3.百菌清+腐霉利复配' },
  { name: '花枯病', level: '重度', content: '1.摘除病果病花；2.强制除湿；3.腐霉利+啶酰菌胺' },

  { name: '灰霉病', level: '轻度', content: '1.清除病花病果；2.通风降湿；3.腐霉利1000倍液喷雾' },
  { name: '灰霉病', level: '中度', content: '1.清理病残体；2.控湿75%；3.腐霉利+异菌脲复配' },
  { name: '灰霉病', level: '重度', content: '1.拔除重病株；2.强制除湿；3.啶酰菌胺+氟唑菌苯胺全园喷雾' },

  { name: '叶斑病', level: '轻度', content: '1.摘除下部病叶；2.增强透光；3.代森锌600倍液喷雾' },
  { name: '叶斑病', level: '中度', content: '1.摘除病叶；2.控湿；3.代森锌+苯醚甲环唑复配' },
  { name: '叶斑病', level: '重度', content: '1.清除重病叶；2.强制通风；3.苯醚甲环唑+吡唑醚菌酯' },

  { name: '白粉病果', level: '轻度', content: '1.摘除病果；2.通风控湿；3.醚菌酯1500倍液喷果面' },
  { name: '白粉病果', level: '中度', content: '1.清除病叶病果；2.降湿；3.醚菌酯+腈菌唑复配' },
  { name: '白粉病果', level: '重度', content: '1.清除病株；2.强制除湿；3.腈菌唑+氟硅唑全园喷雾' },

  { name: '白粉病叶', level: '轻度', content: '1.摘除下部病叶；2.通风控湿；3.肟菌酯2000倍液喷雾' },
  { name: '白粉病叶', level: '中度', content: '1.清除病叶；2.降湿；3.肟菌酯+戊唑醇复配' },
  { name: '白粉病叶', level: '重度', content: '1.清除重病叶；2.除湿；3.戊唑醇+醚菌酯全园喷雾' },
])

const diseaseGroups = ref([...new Set(list.value.map(i => i.name))])

function getLevels(name) {
  return list.value.filter(i => i.name === name)
}

// ========== 核心升级：按「病害名+等级」配不同图 ==========
// 命名规范：病害名_等级.png（你可以按自己的习惯改）
function getImg(name, level) {
  const map = {
    // 角斑病：轻度/中度/重度 3张不同图
    '角斑病_轻度': '/1/角斑病/轻度/572703bb4637542f02da1830f7bf7782.jpg',
    '角斑病_中度': '/1/角斑病/中度/b06ccf5ab34b2f87dbc5bad692a8b652.jpg',
    '角斑病_重度': '/1/角斑病/重度/02ee689a39a010e7febbfa2b8b5f5a1e.jpg',

    // 炭疽果腐：3张不同图
    '炭疽果腐_轻度': '/1/炭疽果腐/轻度/54a086375a8cfa58cc303f4f5c0c5d62.jpg',
    '炭疽果腐_中度': '/1/炭疽果腐/中度/b3ae0b17b1f45204654d73185da69d33.jpg',
    '炭疽果腐_重度': '/1/炭疽果腐/重度/c69f2b27be4e48d3c59ce384a027c8c0.jpg',

    // 花枯病：3张不同图
    '花枯病_轻度': '/1/花枯病/轻度/613940851929bb7db8ee6057ef0a0942.jpg',
    '花枯病_中度': '/1/花枯病/中度/18a0823023bfc9e4b4960e3e67a5f0cc.jpg',
    '花枯病_重度': '/1/花枯病/重度/7ebec268c70f294fc5bebb5c9406c388.jpg',

    // 灰霉病：3张不同图
    '灰霉病_轻度': '/1/灰霉病/轻度/4bc6982db23d8d10c5a9d79dcb3e3b92.jpg',
    '灰霉病_中度': '/1/灰霉病/中度/3f2abf4853ea99a4e0334e19744ad819.jpg',
    '灰霉病_重度': '/1/灰霉病/重度/1c2356120419e0718722ae926eae19cc.jpg',

    // 叶斑病：3张不同图
    '叶斑病_轻度': '/1/叶斑病/轻度/be3cf106d713674fcda097614544224c.jpg',
    '叶斑病_中度': '/1/叶斑病/中度/f5502b2a90c6f24d6987ad6240f87a30.jpg',
    '叶斑病_重度': '/1/叶斑病/重度/0a71a3097d01203f938e5a6564ff3151.jpg',

    // 白粉病果：3张不同图
    '白粉病果_轻度': '/1/白粉病果实/轻度/106001beb9a0148ef7e89e2661b46b99.jpg',
    '白粉病果_中度': '/1/白粉病果实/中度/64bb3f880f9c251795220fa4978678f1.jpg',
    '白粉病果_重度': '/1/白粉病果实/重度/2ef73bcd8afb33e053b737c89826743d.jpg',

    // 白粉病叶：3张不同图
    '白粉病叶_轻度': '/1/白粉病叶子/轻度/98b088003061ba62e01a963f1d5f055e.jpg',
    '白粉病叶_中度': '/1/白粉病叶子/中度/dddf57bd3a75184874347c0636fe859f.jpg',
    '白粉病叶_重度': '/1/白粉病叶子/重度/8857e3597dc1caeaf772d0b4143e5ef8.jpg',
  }
  // 拼接key：病害名_等级
  const key = `${name}_${level}`
  // 兜底：如果没找到对应等级的图，用该病害的默认图；再找不到用全局默认图
  return map[key] || map[`${name}_轻度`] || '/src/assets/disease/default.png'
}

function onImgErr(e) {
  e.target.src = '/src/assets/disease/default.png'
}

// AI 接口
async function getAI(disease, level) {
  try {
    const { data } = await axios.post('http://127.0.0.1:5000/ai_advice', { disease, level })
    return data.advice
  } catch {
    return 'AI服务未启动'
  }
}

async function queryPlan() {
  if (!qDisease.value || !qLevel.value) return
  resultShow.value = true
  const item = list.value.find(x => x.name === qDisease.value && x.level === qLevel.value)
  resSys.value = item?.content || '无方案'
  resAI.value = '加载中...'
  resAI.value = await getAI(qDisease.value, qLevel.value)
}

async function openItem(item) {
  qDisease.value = item.name
  qLevel.value = item.level
  resultShow.value = true
  resSys.value = item.content
  resAI.value = '加载中...'
  resAI.value = await getAI(item.name, item.level)
}

async function askAI() {
  if (!userQuestion.value) return
  loading.value = true
  resultShow.value = true
  qDisease.value = '自由提问'
  qLevel.value = ''
  resSys.value = userQuestion.value
  try {
    const { data } = await axios.post('http://127.0.0.1:5000/ai_advice', {
      question: userQuestion.value
    })
    resAI.value = data.advice
  } catch {
    resAI.value = '请求失败'
  }
  loading.value = false
}

function formatAI(t) {
  if (!t) return ''
  return t.replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/([^\n]+：)/g, '<b style="color:#0e6b3d">$1</b>').replace(/\n/g, '<br>')
}
</script>

<style scoped>
/* 右侧模糊背景蒙版：不影响左侧 */
.mask-bg {
  position: fixed;
  top: 0;
  left: 230px;
  width: calc(100vw - 230px);
  height: 100vh;
  background: url('/green.png') center/cover no-repeat;
  z-index: -10;
}
.mask-bg::before {
  content: "";
  position: absolute;
  inset: 0;
  background: rgba(255,255,255,0.8);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
}

/* 页面容器 */
.prevention-page {
  position: relative;
  z-index: 1;
  width: 100%;
  min-height: 100vh;
  padding: 30px 24px;
}
.container {
  max-width: 1200px;
  margin: 0 auto;
}

/* 卡片 */
.card {
  background: rgba(255,255,255,0.95);
  padding: 24px;
  border-radius: 16px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.plan-top-card .plan-title {
  font-size: 20px;
  margin-bottom: 6px;
  color: #185935;
}
.plan-top-card p {
  color: #666;
  margin-bottom: 16px;
}
.query-bar {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.query-select {
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 8px;
  min-width: 140px;
}
.ai-query-btn {
  background: #27ae60;
  color: #fff;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
}

/* 聊天 */
.chat-card h4 {
  margin-bottom: 12px;
  font-size: 16px;
}
.chat-input-bar {
  display: flex;
  gap: 10px;
}
.chat-input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #ddd;
  border-radius: 8px;
}
.chat-btn {
  background: #3498db;
  color: #fff;
  border: none;
  padding: 0 22px;
  border-radius: 8px;
  cursor: pointer;
}
.chat-btn:disabled {
  background: #999;
}

/* 结果 */
.result-card {
  background: #fff;
  padding: 22px;
  border-radius: 16px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.result-disease {
  font-size: 18px;
  font-weight: bold;
  color: #27ae60;
  margin-bottom: 16px;
}
.result-section {
  margin-bottom: 16px;
}
.result-section h5 {
  margin-bottom: 8px;
  font-size: 15px;
}
.result-text {
  background: #f7f9fa;
  padding: 14px;
  border-radius: 8px;
  line-height: 1.6;
}
.ai-text {
  background: #eef7ff;
  border-left: 3px solid #3498db;
}

/* 病害分组：每组 轻度 中度 重度 三张 */
.disease-group {
  margin-bottom: 40px;
}
.group-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 14px;
  padding-left: 10px;
  border-left: 4px solid #27ae60;
}
.card-row {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
}
.card-item {
  width: 260px;
  background: #fff;
  border-radius: 14px;
  padding: 16px;
  box-shadow: 0 3px 10px rgba(0,0,0,0.05);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.card-pic {
  width: 100%;
  height: 150px;
  border-radius: 10px;
  overflow: hidden;
  background: #f5f7fa;
}
.card-pic img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.card-tag {
  align-self: flex-start;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}
.card-tag.轻度 { background: #e6f7e6; color: #079107; }
.card-tag.中度 { background: #fff4e6; color: #ff8c00; }
.card-tag.重度 { background: #ffe6e6; color: #e53935; }
.card-text {
  flex: 1;
  font-size: 14px;
  color: #333;
  line-height: 1.6;
}
.card-button {
  width: 100%;
  background: #27ae60;
  color: #fff;
  border: none;
  padding: 10px;
  border-radius: 8px;
  cursor: pointer;
}
</style>