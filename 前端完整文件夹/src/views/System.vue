<template>
  <div class="layout">
    <div class="top-bar">
      <div class="top-user">
        <img :src="avatarUrl" class="top-avatar" />
        <span class="top-name">{{ nickname }}</span>
        <span class="role-tag" :class="user.role">{{ roleText }}</span>
      </div>
    </div>

    <div 
      class="sidebar"
      :style="{
        backgroundImage: sidebarBg ? `url(${sidebarBg})` : 'none',
        backgroundColor: sidebarBg ? 'transparent' : '#2a3a34'
      }"
    >
      <h3>🍓 病害检测系统</h3>
      <label class="bg-upload-btn">
        <input type="file" accept="image/*" @change="handleSidebarBgChange" />
        更换侧边栏背景
      </label>

      <ul class="menu-top">
        <li @click="active = 0" :class="active === 0 ? 'cur' : ''">
          <i class="fa-regular fa-user"></i> 个人中心
        </li>
        <li @click="active = 1" :class="active === 1 ? 'cur' : ''">
          <i class="fa-regular fa-camera"></i> 图片检测
        </li>
        <li @click="active = 2" :class="active === 2 ? 'cur' : ''">
          <i class="fa-regular fa-clock"></i> 历史记录
        </li>
        <li @click="active = 3" :class="active === 3 ? 'cur' : ''">
          <i class="fa-regular fa-chart-bar"></i> 数据统计
        </li>
        <li @click="active = 4" :class="active === 4 ? 'cur' : ''">
          <i class="fa-regular fa-lightbulb"></i> 防治方案
        </li>
        <li @click="active = 5" :class="active === 5 ? 'cur' : ''">
           <i class="fa-regular fa-map"></i> 病害热力监测
        </li>
      </ul>

      <ul class="menu-bottom">
        <li @click="toContact">
          <i class="fa-regular fa-comment"></i> 联系我们
        </li>
        <li class="exit" @click="handleLogout">
          <i class="fa-solid fa-right-from-bracket"></i> 退出登录
        </li>
      </ul>
    </div>

    <div class="content">
      <UserProfile v-if="active === 0" />
      <Detect v-if="active === 1" />
      <History v-if="active === 2" />
      <Statistics v-if="active === 3" />
      <Prevention v-if="active === 4" />
      <HeatMap v-if="active === 5" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getUser, logout } from '../store/user'

// ✅ 修正路径：从 ./components/ 导入
import UserProfile from './components/UserProfile.vue'
import Detect from './components/Detect.vue'
import History from './components/History.vue'
import Statistics from './components/Statistics.vue'
import Prevention from './components/Prevention.vue'
import HeatMap from './components/HeatMap.vue'

const router = useRouter()
const user = getUser()
if (!user) router.push('/login')

const active = ref(0)
const avatarUrl = ref('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIwIiBoZWlnaHQ9IjEyMCIgdmlld0JveD0iMCAwIDEyMCAxMjAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGNpcmNsZSBjeD0iNjAiIGN5PSI2MCIgcj0iNjAiIGZpbGw9IiNlNWY1ZjYiLz48cGF0aCBkPSJNNzAgNDBhMTAgMTAgMCAxIDEtMjAgMCAxMCAxMCAwIDAgMSAyMCAwIiBmaWxsPSIjOWNjNiIvPgo8cGF0aCBkPSJNODUgNzVjMCAxNi43LTE3LjkgMzAtMzUgMzBTMTUgOTEuNyAxNSA3NSIgc3Ryb2tlPSIjOWNjNiIgc3Ryb2tlLXdpZHRoPSI4Ii8+PC9zdmc+')
const nickname = ref(user.username)
const roleText = ref(user.role === 'admin' ? '管理员' : '用户')
const sidebarBg = ref('')

onMounted(() => {
  const saved = localStorage.getItem('sidebar_bg')
  if (saved) sidebarBg.value = saved

  const savedAvatar = localStorage.getItem('avatar_' + user.username)
  const savedNickname = localStorage.getItem('nickname_' + user.username)
  if (savedAvatar) avatarUrl.value = savedAvatar
  if (savedNickname) nickname.value = savedNickname
})

function handleSidebarBgChange(e) {
  const file = e.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    sidebarBg.value = reader.result
    localStorage.setItem('sidebar_bg', reader.result)
  }
  reader.readAsDataURL(file)
}

function toContact() {
  alert('客服微信：183-9791-6935\n技术支持：400-123-4567\n邮箱：starnight11078@gmail.com')
}

function handleLogout() {
  logout()
  router.push('/')
}
</script>

<style scoped>
.top-bar {
  position: fixed;
  top: 0;
  left: 230px;
  right: 0;
  height: 60px;
  background: #fff;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 24px;
  z-index: 10;
}
.top-user {
  display: flex;
  align-items: center;
  gap: 10px;
}
.top-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #38b483;
}
.top-name {
  font-weight: 500;
  color: #333;
}
.role-tag {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
}
.role-tag.admin {
  background: #e6f7e6;
  color: #38b483;
}
.role-tag.user {
  background: #f0f0f0;
  color: #666;
}

.layout { display: flex; height: 100vh; overflow: hidden; }
.sidebar {
  width: 230px;
  color: white;
  padding: 24px;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  isolation: isolate;
}
.bg-upload-btn {
  display: block;
  text-align: center;
  padding: 6px 10px;
  margin-bottom: 16px;
  background: rgba(255,255,255,0.2);
  border-radius: 8px;
  font-size: 12px;
  cursor: pointer;
}
.bg-upload-btn input {
  display: none;
}
.sidebar h3 { 
  margin-bottom: 12px; 
  font-size: 17px; 
  text-align: center;
}
.sidebar ul { list-style: none; padding: 0; margin: 0; }
.sidebar li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 13px 16px;
  border-radius: 10px;
  margin-bottom: 8px;
  cursor: pointer;
  background: rgba(0,0,0,0.3);
  transition: all 0.2s ease;
}
.sidebar li:hover {
  background: rgba(0,0,0,0.5);
}
.sidebar li.cur { 
  background: #38b483 !important; 
  transform: scale(1.02);
}
.sidebar li i { font-size: 16px; width: 16px; text-align: center; }
.menu-top { flex: 1; }
.menu-bottom { margin-top: auto; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.1); }
.exit { background: #f56c6c !important; justify-content: center; }

.content {
  flex: 1;
  padding: 28px;
  background: #f5f9fa;
  overflow-y: auto;
  padding-top: 80px;
}
</style>