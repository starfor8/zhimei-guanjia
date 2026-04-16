// 存储当前登录用户
let currentUser = null

// 获取当前用户
export function getUser() {
  if (!currentUser) {
    const userStr = localStorage.getItem('currentUser')
    if (userStr) {
      currentUser = JSON.parse(userStr)
    }
  }
  return currentUser
}

// 登录：保存用户到本地
export function loginUser(user) {
  currentUser = user
  localStorage.setItem('currentUser', JSON.stringify(user))
}

// 登出：清除用户
export function logout() {
  currentUser = null
  localStorage.removeItem('currentUser')
}

// 🔥 必须导出的方法：保存/更新用户到用户列表
export function saveUser(user) {
  const users = JSON.parse(localStorage.getItem('users') || '[]')
  const index = users.findIndex(u => u.username === user.username)
  
  if (index > -1) {
    // 已存在：更新
    users[index] = user
  } else {
    // 新用户：添加
    users.push(user)
  }
  
  localStorage.setItem('users', JSON.stringify(users))
}

// 初始化默认管理员（第一次运行自动创建）
export function initAdmin() {
  const users = JSON.parse(localStorage.getItem('users') || '[]')
  if (!users.length) {
    const admin = {
      username: 'admin',
      password: '123456',
      role: 'admin',
      nickname: '管理员'
    }
    users.push(admin)
    localStorage.setItem('users', JSON.stringify(users))
  }
}