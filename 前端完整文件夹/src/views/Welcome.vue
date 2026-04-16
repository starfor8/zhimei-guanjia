<template>
  <div class="welcome" :style="{ backgroundImage: `url(${bgUrl})` }">
    <div class="mask"></div>

    <nav class="navbar">
      <div class="nav-logo">🍓 智莓管家</div>
      <div class="nav-links">
        <a href="/">首页</a>
        <a href="/system">检测系统</a>
        <a href="/news">农业资讯</a>
        <a href="/login">登录</a>
      </div>
    </nav>

    <div class="container">
      <div class="title-group">
        <h1>草莓病害智能检测系统</h1>
        <p>AI 识别 · 数据分析 · 防治方案 · 智能管理</p>
        <button class="start-btn" @click="$router.push('/login')">开始使用</button>
      </div>

      <div class="card-group">
        <div class="feature-card">
          <div class="card-icon">📷</div>
          <h3>批量图片检测</h3>
          <p>支持多图上传，AI自动识别草莓病害类型与严重等级</p>
        </div>
        <div class="feature-card">
          <div class="card-icon">📊</div>
          <h3>数据统计分析</h3>
          <p>发病趋势、病害占比、地点分布，可视化图表直观展示</p>
        </div>
        <div class="feature-card">
          <div class="card-icon">💊</div>
          <h3>智能防治方案</h3>
          <p>提供专业防治措施、用药指导与AI智能分析建议</p>
        </div>
      </div>

      <div class="news-section">
        <h2 class="news-title">🌾 农业新闻资讯</h2>
        <div class="news-scroll-container">
          <div class="news-list" :style="{ transform: `translateY(-${scrollY}px)` }">
            <div v-for="(item, index) in newsList" :key="index" class="news-item">
              <h4>{{ item.title }}</h4>
              <p>{{ item.desc }}</p>
              <span class="news-time">{{ item.time }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const bgUrl = ref('/green.png')
const newsList = ref([]) // 初始为空
const scrollY = ref(0)
let timer = null

// 配置后端地址（如果端口变了，改这里就行！）
const API_BASE = "http://127.0.0.1:8888"

async function loadNews() {
  try {
    // 显示加载中
    newsList.value = [{ title: "正在获取最新农业资讯...", desc: "请稍候", time: "2026-04-14" }]
    
    const res = await axios.get(`${API_BASE}/api/news`)
    
    if (res.data.code === 200 && res.data.data.length > 0) {
      // 格式化数据
      newsList.value = res.data.data.slice(0, 6).map(item => ({
        title: item.title || "暂无标题",
        desc: item.desc || "最新农业技术、政策、市场动态实时更新",
        time: item.time || "2026-04-14"
      }))
    } else {
      // 后端返回空，用默认
      loadDefaultNews()
    }
  } catch (e) {
    console.log("请求失败，使用本地默认新闻", e)
    loadDefaultNews() // 出错直接加载默认
  }
}

// 加载默认新闻的函数
function loadDefaultNews() {
  newsList.value = [
    {
      title: "江西推进草莓智慧种植，智能检测系统助力农户增收",
      desc: "江西省农业农村厅大力推广智慧农业技术，草莓病害智能检测、精准水肥管理等设备逐步普及，有效提升种植效益与果实品质。",
      time: "2026-04-14"
    },
    {
      title: "草莓白粉病、灰霉病进入高发期，专家提醒科学防控",
      desc: "春季温湿度适宜，草莓病害易爆发，农业专家建议早监测、早识别、精准施药，减少农药使用，保障果品安全。",
      time: "2026-04-13"
    },
    {
      title: "智能温室技术广泛应用，草莓产量提升30%以上",
      desc: "智能温控、自动通风、水肥一体化等技术让草莓种植更高效、更稳定，全国多地大棚实现高产稳产。",
      time: "2026-04-12"
    },
    {
      title: "AI病害识别技术落地草莓产区，识别准确率超92%",
      desc: "基于YOLO深度学习模型的病害检测系统可快速识别白粉病、灰霉病、炭疽病等常见病害，助力精准植保。",
      time: "2026-04-11"
    },
    {
      title: "绿色防控成草莓种植主流，生物农药使用量持续上升",
      desc: "随着绿色农业发展，生物防治、物理防治、生态调控等技术广泛应用，草莓农残达标率持续提高。",
      time: "2026-04-10"
    },
    {
      title: "南昌草莓种植基地数字化升级，空地协同监测投入使用",
      desc: "本地园区采用无人机巡检、环境监测、AI识别一体化方案，实现草莓全生命周期智能化管理。",
      time: "2026-04-09"
    },
    {
      title: "春季草莓管理技术指南：控温、降湿、防病、提质",
      desc: "农业技术部门发布春季大棚草莓管理要点，重点强调通风降湿、早期病害监测与科学施肥。",
      time: "2026-04-08"
    },
    {
      title: "智慧农业赋能乡村振兴，小草莓成为大产业",
      desc: "各地依托特色草莓产业，发展智慧种植、采摘观光、电商直播，带动村民就业增收，推动乡村产业发展。",
      time: "2026-04-07"
    }
  ]
}

onMounted(() => {
  loadNews()

  timer = setInterval(() => {
    const listHeight = document.querySelector('.news-list')?.scrollHeight || 0
    const containerHeight = document.querySelector('.news-scroll-container')?.clientHeight || 0
    if (scrollY.value >= listHeight - containerHeight) { // 修正判断条件
      scrollY.value = 0
    } else {
      scrollY.value += 1
    }
  }, 30)
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<style scoped>
.welcome {
  width: 100vw;
  min-height: 100vh;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  position: relative;
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
  overflow-x: hidden;
}

.mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.88);
  z-index: 1;
}

.navbar {
  position: relative;
  z-index: 3;
  width: 100%;
  height: 60px;
  background: rgba(255, 255, 255, 0.95);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 40px;
  box-sizing: border-box;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.nav-logo {
  font-size: 22px;
  font-weight: 600;
  color: #2d6a4f;
}

.nav-links {
  display: flex;
  gap: 30px;
}

.nav-links a {
  text-decoration: none;
  color: #333;
  font-size: 15px;
  transition: color 0.3s;
}

.nav-links a:hover {
  color: #40916c;
}

.container {
  position: relative;
  z-index: 2;
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

.title-group {
  text-align: center;
  margin-bottom: 50px;
}

.title-group h1 {
  font-size: 36px;
  color: #2d6a4f;
  margin-bottom: 12px;
  font-weight: 600;
}

.title-group p {
  font-size: 16px;
    color: #666;
  margin-bottom: 30px;
}

.start-btn {
  padding: 14px 40px;
  background: #40916c;
  color: white;
  border: none;
  border-radius: 30px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.start-btn:hover {
  background: #2d6a4f;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(64, 145, 108, 0.3);
}

.card-group {
  display: flex;
  gap: 30px;
  justify-content: center;
  margin-bottom: 60px;
  flex-wrap: wrap;
}

.feature-card {
  width: 280px;
  background: white;
  padding: 35px 25px;
  border-radius: 16px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
  text-align: center;
  transition: all 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.1);
}

.card-icon {
  font-size: 42px;
  margin-bottom: 16px;
  color: #40916c;
}

.feature-card h3 {
  font-size: 20px;
  color: #333;
  margin-bottom: 10px;
  font-weight: 600;
}

.feature-card p {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
}

.news-section {
  background: white;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
  max-width: 900px;
  margin: 0 auto;
}

.news-title {
  text-align: center;
  font-size: 24px;
  color: #2d6a4f;
  margin-bottom: 25px;
  font-weight: 600;
}

.news-scroll-container {
  height: 320px;
  overflow: hidden;
  position: relative;
}

.news-list {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  transition: transform 0.03s linear;
}

.news-item {
  padding: 20px 0;
  border-bottom: 1px solid #f0f0f0;
}

.news-item:last-child {
  border-bottom: none;
}

.news-item h4 {
  font-size: 18px;
  color: #333;
  margin-bottom: 8px;
  font-weight: 600;
}

.news-item p {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
  margin-bottom: 8px;
}

.news-time {
  font-size: 12px;
  color: #999;
}
</style>