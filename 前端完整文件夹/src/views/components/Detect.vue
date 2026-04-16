<template>
  <div class="detection-page">
    <!-- 模糊蒙版层 -->
    <div class="overlay"></div>

    <!-- 上传区域 -->
    <div class="panel card-glass">
      <h3 class="panel-title">🍓 批量病害检测</h3>

      <div class="form-row">
        <label>检测日期</label>
        <input type="date" v-model="date" class="input" />
      </div>

      <div class="form-row">
        <label>采样地点</label>
        <input
          v-model="loc"
          placeholder="手动输入地点"
          @blur="saveLocFromInput"
          class="input"
        />
        <select v-model="loc" @change="onLocSelect" class="input">
          <option value="">历史地点</option>
          <option v-for="l in locs" :key="l" :value="l">{{ l }}</option>
        </select>
      </div>

      <div class="form-row">
        <label>所属大棚</label>
        <select v-model="plot" class="input">
          <option value="A">A区大棚</option>
          <option value="B">B区大棚</option>
          <option value="C">C区大棚</option>
          <option value="D">D区大棚</option>
          <option value="E">E区育苗区</option>
        </select>
      </div>

      <!-- 拖拽上传区域 -->
      <div class="upload-area">
        <input type="file" multiple ref="fileRef" id="fileInput" />
        <label for="fileInput" class="upload-box">
          <div class="icon">📁</div>
          <p>点击或拖拽图片至此上传</p>
          <span>支持 JPG / PNG 批量上传</span>
        </label>
      </div>

      <button class="btn-start" @click="start">
        🔍 开始 YOLO 检测
      </button>
    </div>

    <!-- 检测结果 -->
    <div class="result-section" v-if="res.length > 0">
      <h4 class="section-title">✅ 检测结果（{{ res.length }} 张）</h4>

      <div class="result-list">
        <div class="result-card" v-for="(r, i) in res" :key="i">
          <div class="result-icon">
            {{ r.disease.includes('健康') ? '✅' : r.disease.includes('❌') ? '❌' : '⚠️' }}
          </div>
          <div class="result-info">
            <div class="filename">{{ r.filename }}</div>
            <div class="disease">{{ r.disease }}</div>
            <!-- 新增：显示所属大棚 -->
            <div class="plot-info">{{ r.plotName || r.plot }}</div>
          </div>
          <div class="result-extra">
            <span :class="getLevelClass(r.level)">{{ r.level }}</span>
            <span class="confidence">置信度 {{ r.confidence }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { getUser } from '../../store/user'
import { getHistory, saveHistory } from '../../store/history'
import { getLocs, saveLoc } from '../../store/location'
import axios from 'axios'

const router = useRouter()
const user = getUser()

const date = ref(new Date().toISOString().split('T')[0])
const loc = ref('')
const fileRef = ref(null)
const res = ref([])
const locs = ref(getLocs(user.username))
const plot = ref('A') // 绑定大棚选择框

// 大棚名称映射（用于显示）
const plotMap = {
  'A': 'A区大棚',
  'B': 'B区大棚',
  'C': 'C区大棚',
  'D': 'D区大棚',
  'E': 'E区育苗区'
}

function getDiseaseCN(enName) {
  const diseaseMap = {
    "powdery_mildew": "白粉病",
    "angular_leafspot": "角斑病",
    "anthracnose": "炭疽果腐",
    "blossom_blight": "花枯病",
    "gray_mold": "灰霉病",
    "leaf_spot": "叶斑病",
    "powdery_fruit": "白粉果",
    "powdery_leaf": "白粉叶",
    "healthy": "健康叶片",
    "Angular_LS": "角斑病",
    "Gray_Mold": "灰霉病",
    "Healthy": "健康",
    "Powdery_Mildew": "白粉病"
  };
  return diseaseMap[enName] || enName || "未知病害";
}

function getLevelClass(level) {
  if (level.includes('重度')) return 'badge high';
  if (level.includes('中度')) return 'badge medium';
  if (level.includes('轻度')) return 'badge low';
  return 'badge normal';
}

function saveLocFromInput() {
  const val = loc.value?.trim();
  if (!val) return;
  if (!locs.value.includes(val)) {
    locs.value.push(val);
    saveLoc(user.username, val);
  }
}

function onLocSelect() {}

// ✅ 完全匹配后端+大棚生效的start函数
async function start() {
  const fileInput = fileRef.value;
  if (!fileInput?.files?.length) {
    alert("请先选择图片");
    return;
  }

  const files = Array.from(fileInput.files);
  const baseUrl = "http://10.16.203.210:8888";
  const results = [];

  alert("开始识别，请稍候...");

  for (const file of files) {
    const fd = new FormData();
    fd.append("file", file);

    try {
      const { data } = await axios.post(`${baseUrl}/detect/strawberry`, fd, {
        timeout: 60000,
      });

      // 完全匹配后端返回格式
      const detectList = data.data || [];
      const best = detectList[0] || {};

      const diseaseEn = best.disease_type || "未识别";
      const confidence = best.confidence || 0.0;
      const level = best.level || "轻度";

      // ✅ 关键修复：把选中的大棚信息完整存入记录
      const item = {
        filename: file.name,
        disease: getDiseaseCN(diseaseEn),
        confidence: confidence.toFixed(2),
        level: level,
        date: date.value,
        loc: loc.value || "未设置",
        plot: plot.value, // 存大棚编码
        plotName: plotMap[plot.value], // 存大棚完整名称
      };

      results.push(item);

      // ✅ 保存历史（大棚信息完整存入，给数据分析/热力图用）
      if (user?.username) {
        saveHistory(user.username, item);
      }

    } catch (err) {
      console.error("识别失败：", err);
      results.push({
        filename: file.name,
        disease: "❌ 识别失败",
        confidence: "0.00",
        level: "无",
        date: date.value,
        loc: loc.value,
        plot: plot.value,
        plotName: plotMap[plot.value]
      });
    }
  }

  res.value = results;

  // ✅ 保存大棚统计数据（给热力图/数据分析用）
  const plotHistory = JSON.parse(localStorage.getItem('plotHistory') || '[]');
  results.forEach(item => {
    if (!item.disease.includes('❌') && !item.disease.includes('未识别')) {
      plotHistory.push({
        plot: item.plot,
        plotName: item.plotName,
        disease: item.disease,
        date: item.date,
        loc: item.loc
      });
    }
  });
  localStorage.setItem('plotHistory', JSON.stringify(plotHistory));

  alert(`识别完成：共 ${results.length} 张`);
}
</script>

<style scoped>
/* ======== ✅ 在这里换你的本地背景图 ======== */
.detection-page {
  width: 100%;
  min-height: 100vh;
  padding: 24px;
  position: relative;
  background-image: url("./green.png");
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
}

/* 模糊蒙版 */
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

/* 内容上浮 */
.panel, .result-section {
  position: relative;
  z-index: 2;
}

/* 面板 */
.panel {
  max-width: 820px;
  margin: 0 auto 30px;
  padding: 28px 32px 32px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 30px rgba(0, 80, 40, 0.08);
}

.panel-title {
  margin: 0 0 24px;
  font-size: 20px;
  color: #2d6a4f;
}

.form-row {
  margin-bottom: 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-row label {
  font-size: 14px;
  color: #444;
  font-weight: 500;
}

.input {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid #d1dbd5;
  font-size: 14px;
}

/* 上传区域 */
.upload-area {
  margin: 24px 0;
}

.upload-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 32px 16px;
  border: 2px dashed #a7c957;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  color: #555;
}

.upload-box .icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.upload-box p {
  margin: 0;
  font-weight: 500;
}

.upload-box span {
  font-size: 12px;
  color: #888;
}

#fileInput {
  display: none;
}

.btn-start {
  width: 100%;
  padding: 14px;
  border-radius: 12px;
  border: none;
  background: #40916c;
  color: #fff;
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  margin-top: 8px;
}

/* 结果 */
.section-title {
  max-width: 820px;
  margin: 0 auto 16px;
  font-size: 16px;
  color: #2d6a4f;
}

.result-list {
  max-width: 820px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 20px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 14px;
  box-shadow: 0 4px 12px rgba(0, 60, 30, 0.05);
}

.result-icon {
  font-size: 22px;
  width: 32px;
  text-align: center;
}

.result-info {
  flex: 1;
}

.filename {
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}

.disease {
  font-size: 15px;
  font-weight: 500;
  color: #222;
  margin-bottom: 4px;
}

/* 新增：大棚信息样式 */
.plot-info {
  font-size: 12px;
  color: #40916c;
  font-weight: 500;
}

.result-extra {
  text-align: right;
  font-size: 13px;
}

.badge {
  display: inline-block;
  padding: 3px 8px;
  border-radius: 8px;
  font-size: 12px;
  margin-bottom: 4px;
}

.badge.high {
  background: #fde2e2;
  color: #c52233;
}

.badge.medium {
  background: #fff3e0;
  color: #ef6c00;
}

.badge.low {
  background: #fff8e1;
  color: #ffb300;
}

.badge.normal {
  background: #e8f5e9;
  color: #2e7d32;
}

.confidence {
  color: #666;
  font-size: 12px;
}
</style>