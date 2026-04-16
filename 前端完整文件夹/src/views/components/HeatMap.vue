<template>
  <div class="page-wrapper">
    <!-- 模糊蒙版 -->
    <div class="overlay"></div>

    <div class="page-container">
      <!-- 1）你原来的：南昌扬子洲地图热力图（完全不动） -->
      <div class="card heat-card">
        <h3>🗺️ 南昌扬子洲草莓基地 · 春季病害热力图</h3>
        <p class="tip">
          红色：炭疽病高发 | 橙色：叶斑病 | 黄色：病毒病 | 绿色：健康
        </p>

        <div class="map-wrap">
          <div id="map" class="map-box"></div>

          <!-- 👉 我只在这里加了审图号标注，其余完全没动！ -->
          <div class="map-attribution">
            地图来源：高德地图 审图号：GS(2021)6375号
          </div>

        </div>

        <div class="info-panel">
          <p><strong>季节模式：春季（3–4月）</strong></p>
          <p>主要病害：炭疽病、叶斑病、病毒病</p>
          <p>数据说明：基于南昌地区春季温湿度环境模拟生成</p>
        </div>
      </div>

      <!-- 2）大棚联动热力图 -->
      <div class="card heat-card" style="margin-top:24px;">
        <h3>🌡️ 大棚内部病害热力监测（联动检测数据）</h3>
        <p class="tip">绿色=健康 | 黄色=轻度 | 橙色=中度 | 红色=重度</p>

        <div class="mini-heat-container">
          <div class="mini-heat-item A" :class="getPlotClass('A')">
            <span>A区大棚</span>
            <small>{{ count.A }} 次病害</small>
          </div>
          <div class="mini-heat-item B" :class="getPlotClass('B')">
            <span>B区大棚</span>
            <small>{{ count.B }} 次病害</small>
          </div>
          <div class="mini-heat-item C" :class="getPlotClass('C')">
            <span>C区大棚</span>
            <small>{{ count.C }} 次病害</small>
          </div>
          <div class="mini-heat-item D" :class="getPlotClass('D')">
            <span>D区大棚</span>
            <small>{{ count.D }} 次病害</small>
          </div>
          <div class="mini-heat-item E" :class="getPlotClass('E')">
            <span>E育苗区</span>
            <small>{{ count.E }} 次病害</small>
          </div>
        </div>
      </div>

      <!-- 3）✅ 你要的：地块管理（直接加在这里） -->
      <div class="card heat-card" style="margin-top:24px;">
        <h3>🎯 大棚地块实时管理</h3>
        <div class="plot-list">
          <div class="plot-item" :class="getPlotClass(item.plot)" v-for="item in plotList" :key="item.plot">
            <div class="plot-left">
              <h4>{{ item.title }}</h4>
              <p>累计病害记录：{{ item.count }} 次</p>
            </div>
            <div class="plot-right">
              <span class="status">{{ item.status }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 地块弹窗（你原来的） -->
      <div class="popup-modal" v-show="showPopup" @click.self="showPopup = false">
        <div class="popup-box">
          <h4>{{ plotData.title }}</h4>
          <p><b>位置：</b>{{ plotData.position }}</p>
          <p><b>主要病害：</b>{{ plotData.disease }}</p>
          <p><b>病情等级：</b>{{ plotData.level }}</p>
          <p><b>建议措施：</b>{{ plotData.suggest }}</p>
          <button class="close-btn" @click="showPopup = false">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'

// ======================
// 地图原有代码
// ======================
const showPopup = ref(false)
const plotData = ref({ title: '', position: '', disease: '', level: '', suggest: '' })

const plots = [
  { lat:28.7135, lng:115.9330, title:'A区大棚', position:'基地东北侧', disease:'炭疽病', level:'重度', suggest:'加强通风，降低湿度，使用咪鲜胺、苯醚甲环唑喷雾防治' },
  { lat:28.7125, lng:115.9350, title:'B区大棚', position:'基地东侧', disease:'叶斑病', level:'中度', suggest:'清除病叶，合理密植，喷施代森锰锌' },
  { lat:28.7110, lng:115.9325, title:'C区大棚', position:'基地西北侧', disease:'病毒病', level:'轻度', suggest:'防治蚜虫传播，拔除严重病株，喷施宁南霉素' },
  { lat:28.7105, lng:115.9340, title:'D区大棚', position:'基地中心', disease:'无明显病害', level:'健康', suggest:'正常管理，保持通风透光，定期巡查' }
]

// ======================
// 大棚热力统计
// ======================
const count = ref({ A:0, B:0, C:0, D:0, E:0 })

// ======================
// ✅ 地块管理数据（新增）
// ======================
const plotList = ref([])

function loadPlotData() {
  const plotHistory = JSON.parse(localStorage.getItem('plotHistory') || '[]')
  count.value = { A:0, B:0, C:0, D:0, E:0 }
  plotHistory.forEach(item => {
    if (count.value[item.plot] !== undefined) {
      count.value[item.plot]++
    }
  })

  // 地块列表
  plotList.value = [
    { plot: 'A', title: 'A区大棚', count: count.value.A, status: count.value.A >=5 ? '高危' : count.value.A>=2 ? '注意' : '健康' },
    { plot: 'B', title: 'B区大棚', count: count.value.B, status: count.value.B >=5 ? '高危' : count.value.B>=2 ? '注意' : '健康' },
    { plot: 'C', title: 'C区大棚', count: count.value.C, status: count.value.C >=5 ? '高危' : count.value.C>=2 ? '注意' : '健康' },
    { plot: 'D', title: 'D区大棚', count: count.value.D, status: count.value.D >=5 ? '高危' : count.value.D>=2 ? '注意' : '健康' },
    { plot: 'E', title: 'E育苗区', count: count.value.E, status: count.value.E >=5 ? '高危' : count.value.E>=2 ? '注意' : '健康' },
  ]
}

function getPlotClass(p) {
  const c = count.value[p]
  if (c >= 5) return 'heat-high'
  if (c >= 2) return 'heat-middle'
  if (c >= 1) return 'heat-low'
  return 'heat-safe'
}

// ======================
// 地图初始化
// ======================
function initMap() {
  const centerLat = 28.712
  const centerLng = 115.934
  const mapContainer = document.getElementById('map')
  if (!mapContainer) return
  if (window.mapInstance) window.mapInstance.remove()

  const map = L.map('map', { zoomControl:true, attributionControl:true }).setView([centerLat, centerLng], 17)
  window.mapInstance = map

  L.tileLayer('https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}', {
    subdomains: ['1','2','3','4'], attribution:'© 高德地图'
  }).addTo(map)

  const heatData = [
    [centerLat+0.0015,centerLng-0.0010,0.95],[centerLat+0.0010,centerLng-0.0015,0.92],[centerLat+0.0005,centerLng-0.0008,0.88],
    [centerLat-0.0010,centerLng+0.0010,0.65],[centerLat-0.0015,centerLng+0.0005,0.60],
    [centerLat+0.0000,centerLng+0.0015,0.40],[centerLat+0.0020,centerLng+0.0000,0.35],
    [centerLat-0.0020,centerLng-0.0015,0.15],[centerLat-0.0005,centerLng-0.0020,0.10]
  ]

  L.heatLayer(heatData, { radius:32, blur:22, gradient:{0.1:'green',0.4:'yellow',0.6:'orange',0.8:'red'} }).addTo(map)

  plots.forEach(p => {
    const marker = L.marker([p.lat,p.lng]).addTo(map)
    marker.bindPopup(p.title)
    marker.on('click', () => { plotData.value = {...p}; showPopup.value = true })
  })

  setTimeout(()=>map.invalidateSize(),300)
}

onMounted(()=>{
  loadPlotData() // 同时加载热力 + 地块数据

  nextTick(()=>{
    if(window.L && window.L.heatLayer){ initMap(); return }
    const css = document.createElement('link')
    css.rel='stylesheet'
    css.href='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
    document.head.appendChild(css)

    const script = document.createElement('script')
    script.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'
    script.onload=()=>{
      const heatScript = document.createElement('script')
      heatScript.src='https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js'
      heatScript.onload=()=>{ initMap() }
      document.body.appendChild(heatScript)
    }
    document.body.appendChild(script)
  })
})
</script>

<style scoped>
/* ========== 统一背景 + 模糊蒙版 ========== */
.page-wrapper {
  width: 100%;
  min-height: 100vh;
  position: relative;
  background-image: url("./green.png");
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
  background: rgba(255,255,255,0.75);
  backdrop-filter: blur(10px);
  z-index: 1;
}
.page-container {
  position: relative;
  z-index: 2;
  padding: 24px;
}

/* ========== 你原来的样式 ========== */
.heat-card {
  max-width: 1000px;
  margin: 0 auto;
  background: rgba(255,255,255,0.92);
  padding: 24px;
  border-radius: 16px;
  box-shadow: 0 4px 15px rgba(0,80,40,0.08);
}
.tip {
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
}
.map-wrap {
  width: 100%;
  height: 550px;
  position: relative;
}
.map-box {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  border: 1px solid #eee;
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
}

/* 👉 只加了这个审图号样式，其余不动 */
.map-attribution {
  position: absolute;
  bottom: 8px;
  left: 8px;
  font-size: 12px;
  color: #333;
  background: rgba(255,255,255,0.85);
  padding: 3px 8px;
  border-radius: 4px;
  z-index: 999;
}

.info-panel {
  margin-top: 16px;
  padding: 14px;
  background: #f8fff9;
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.7;
}
.popup-modal {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}
.popup-box {
  background: #fff;
  width: 420px;
  padding: 24px;
  border-radius: 14px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.15);
}
.popup-box h4 {
  margin-top: 0;
  margin-bottom: 12px;
  color: #2d6a4f;
}
.popup-box p {
  margin: 6px 0;
  line-height: 1.6;
}
.close-btn {
  margin-top: 16px;
  padding: 8px 18px;
  background: #40916c;
  color: #fff;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

/* ========== 大棚热力样式 ========== */
.mini-heat-container {
  width: 100%;
  height: 480px;
  background: #f1f8e9;
  border-radius: 14px;
  position: relative;
  border: 1px solid #cdeecc;
}
.mini-heat-item {
  position: absolute;
  width: 130px;
  padding: 20px 14px;
  border-radius: 16px;
  text-align: center;
  color: #fff;
  font-weight: bold;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
  transition: all 0.3s;
}
.mini-heat-item span { display: block; font-size: 15px; }
.mini-heat-item small { display: block; margin-top: 6px; font-size: 12px; opacity: 0.9; }

.A { top: 80px; left: 120px; }
.B { top: 90px; right: 130px; }
.C { bottom: 160px; left: 140px; }
.D { bottom: 150px; right: 150px; }
.E { top: 220px; left: 50%; transform: translateX(-50%); }

.heat-safe { background: #52b788; }
.heat-low { background: #ffb300; }
.heat-middle { background: #ff8c42; }
.heat-high { background: #e63946; }

/* ========== ✅ 地块管理样式（新增） ========== */
.plot-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.plot-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-radius: 12px;
  background: #f9f9f9;
}
.plot-left h4 {
  margin: 0 0 4px 0;
  font-size: 16px;
  color: #222;
}
.plot-left p {
  margin: 0;
  font-size: 13px;
  color: #666;
}
.plot-right .status {
  padding: 6px 12px;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
  font-weight: bold;
}

/* 地块状态颜色（和热力统一） */
.heat-safe .status { background: #52b788; }
.heat-low .status { background: #ffb300; }
.heat-middle .status { background: #ff8c42; }
.heat-high .status { background: #e63946; }
</style>