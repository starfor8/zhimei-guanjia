<template>
  <div class="page-wrapper">
    <!-- 模糊蒙版 -->
    <div class="blur-mask"></div>

    <!-- 内容区 -->
    <div class="page-content">
      <div class="card profile-card">
        <h3>👤 个人中心</h3>

        <div class="avatar-section">
          <div class="avatar-box">
            <img :src="avatarUrl" alt="头像" class="avatar" />
            <label class="change-avatar">
              <input type="file" accept="image/*" @change="handleAvatarChange" />
              更换头像
            </label>
          </div>
        </div>

        <div class="form-item">
          <label>昵称</label>
          <input v-model="profile.nickname" placeholder="请输入昵称" />
        </div>
        <div class="form-item">
          <label>用户名</label>
          <input v-model="profile.username" disabled />
        </div>
        <div class="form-item">
          <label>当前密码</label>
          <input v-model="pwd.old" type="password" placeholder="请输入当前密码" />
        </div>
        <div class="form-item">
          <label>新密码</label>
          <input v-model="pwd.new" type="password" placeholder="不少于6位" />
        </div>
        <div class="form-item">
          <label>确认新密码</label>
          <input v-model="pwd.confirm" type="password" placeholder="再次输入新密码" />
        </div>

        <div class="btn-row">
          <button class="btn save-btn" @click="saveProfile">保存修改</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getUser } from '../../store/user'

const user = getUser()
const avatarUrl = ref('/src/assets/default-avatar.png')
const profile = ref({
  nickname: user.nickname || user.username,
  username: user.username
})
const pwd = ref({ old: '', new: '', confirm: '' })

onMounted(() => {
  const savedAvatar = localStorage.getItem('avatar_' + user.username)
  if (savedAvatar) avatarUrl.value = savedAvatar
})

function handleAvatarChange(e) {
  const file = e.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    avatarUrl.value = reader.result
    localStorage.setItem('avatar_' + user.username, reader.result)
  }
  reader.readAsDataURL(file)
}

function saveProfile() {
  localStorage.setItem('nickname_' + user.username, profile.value.nickname)
  if (pwd.value.old || pwd.value.new || pwd.value.confirm) {
    if (pwd.value.old !== user.password) {
      alert('当前密码错误')
      return
    }
    if (pwd.value.new !== pwd.value.confirm) {
      alert('两次新密码不一致')
      return
    }
    if (pwd.value.new.length < 6) {
      alert('密码至少6位')
      return
    }
    user.password = pwd.value.new
    const users = JSON.parse(localStorage.getItem('users') || '[]')
    const u = users.find(x => x.username === user.username)
    if (u) u.password = pwd.value.new
    localStorage.setItem('users', JSON.stringify(users))
    alert('密码修改成功')
  }
  alert('保存成功！')
}
</script>

<style scoped>
/* 全屏铺满，无缝延伸 */
.page-wrapper {
  position: fixed;
  top: 60px;
  left: 230px;
  width: calc(100vw - 230px);
  height: calc(100vh - 60px);
  background: url("/green.png") center/cover no-repeat;
  z-index: 0;
}

/* 模糊蒙版全屏延伸 */
.blur-mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  z-index: 1;
}

/* 内容正常显示在蒙版上方 */
.page-content {
  position: relative;
  z-index: 2;
  padding: 30px;
  width: 100%;
  height: 100%;
  overflow-y: auto;
}

.profile-card {
  max-width: 600px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.92);
  padding: 30px;
  border-radius: 16px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
}

.avatar-section {
  display: flex;
  justify-content: center;
  margin: 10px 0 30px;
}
.avatar-box {
  text-align: center;
}
.avatar {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid #38b483;
}
.change-avatar {
  display: inline-block;
  margin-top: 10px;
  padding: 6px 12px;
  background: #f0f7ff;
  color: #409eff;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}
.change-avatar input {
  display: none;
}

.form-item {
  margin-bottom: 18px;
}
.form-item label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  color: #333;
}
.form-item input {
  width: 100%;
  box-sizing: border-box;
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 15px;
}
.form-item input:disabled {
  background: #f5f5f5;
  color: #888;
}

.btn-row {
  margin-top: 24px;
  text-align: right;
}
.save-btn {
  background: #38b483;
  color: #fff;
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 15px;
}
</style>