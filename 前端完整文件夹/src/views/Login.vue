<template>
  <div class="login" :style="{ '--bg-url': `url(${bgUrl})` }">
    <div class="mask"></div>

    <div class="box">
      <div class="form-part">
        <h2>🍓 草莓检测管理系统</h2>
        <div class="tabs">
          <button @click="mode='login'" :class="mode==='login'?'on':''">账号登录</button>
          <button @click="mode='register'" :class="mode==='register'?'on':''">注册</button>
        </div>

        <div v-if="mode==='login'">
          <input v-model="username" placeholder="用户名" />
          <input v-model="password" type="password" placeholder="密码" />
          <button class="btn" @click="login">登录</button>
          <p class="tip">{{ msg }}</p>
        </div>

        <div v-if="mode==='register'">
          <input v-model="regUser" placeholder="用户名" />
          <input v-model="regPwd" type="password" placeholder="密码" />
          <button class="btn" @click="register">注册</button>
          <p class="tip">{{ msg }}</p>
        </div>
      </div>

      <div class="img-part">
        <img src="/straw.png" alt="草莓种植" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { loginUser } from '../store/user'

const router = useRouter()
const mode = ref('login')
const msg = ref('')
const username = ref('')
const password = ref('')
const regUser = ref('')
const regPwd = ref('')

const bgUrl = ref('/green.png')

// 登录
function login() {
  if (!username.value || !password.value) {
    msg.value = '请输入账号密码'
    return
  }
  const users = JSON.parse(localStorage.getItem('users') || '[]')
  const find = users.find(u => u.username === username.value && u.password === password.value)
  if (!find) {
    msg.value = '账号或密码错误'
    return
  }

  // ✅ 正确：保存当前登录状态
  loginUser(find)

  router.push('/system')
}

// 注册
function register() {
  if (!regUser.value || !regPwd.value) {
    msg.value = '账号密码不能为空'
    return
  }
  const users = JSON.parse(localStorage.getItem('users') || '[]')
  if (users.some(u => u.username === regUser.value)) {
    msg.value = '用户名已存在'
    return
  }

  // ✅ 自动给普通用户角色
  users.push({
    username: regUser.value,
    password: regPwd.value,
    role: 'user'
  })

  localStorage.setItem('users', JSON.stringify(users))
  msg.value = '注册成功，请登录'
  mode.value = 'login'
}
</script>

<style scoped>
.login {
  width: 100vw;
  height: 100vh;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 8%;
  position: relative;
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
}

.login::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: var(--bg-url);
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  filter: blur(8px);
  z-index: -1;
}

.mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.25);
  z-index: 1;
}

.box {
  width: 620px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.18);
  display: flex;
  overflow: hidden;
  position: relative;
  z-index: 2;
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.form-part {
  flex: 1;
  padding: 32px 28px;
}

.img-part {
  width: 220px;
  background: #f0f7f4;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.img-part img {
  width: 100%;
  border-radius: 12px;
  object-fit: cover;
}

h2 {
  text-align: center;
  margin-bottom: 20px;
  color: #2d6a4f;
  font-size: 22px;
  font-weight: 600;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 18px;
}

.tabs button {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 10px;
  background: #f0f7f4;
  cursor: pointer;
  font-size: 14px;
}

.tabs button.on {
  background: #40916c;
  color: white;
}

input {
  width: 100%;
  padding: 12px 14px;
  margin-bottom: 14px;
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  font-size: 14px;
  box-sizing: border-box;
}

.btn {
  width: 100%;
  padding: 12px;
  background: #40916c;
  color: white;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
}

.tip {
  color: #e63946;
  text-align: center;
  margin-top: 10px;
  font-size: 13px;
}
</style>