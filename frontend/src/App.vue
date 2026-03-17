<template>
  <!-- 登录页面，不显示侧边栏和头部 -->
  <router-view v-if="isLoginPage" />
  
  <!-- 其他页面，显示完整布局 -->
  <el-container v-else>
    <el-header>
      <div class="header-content">
        <h1>生日祝福系统</h1>
        <div class="header-right" v-if="username">
          <span class="username">欢迎，{{ username }}</span>
          <el-button type="danger" size="small" @click="handleLogout">退出登录</el-button>
        </div>
      </div>
    </el-header>
    <el-container>
      <el-aside width="200px">
        <el-menu
          :default-active="activeMenu"
          router
          class="sidebar-menu"
        >
          <el-menu-item index="/dashboard">
            <el-icon><House /></el-icon>
            <span>仪表盘</span>
          </el-menu-item>
          <el-menu-item index="/email-config">
            <el-icon><Message /></el-icon>
            <span>邮件配置</span>
          </el-menu-item>
          <el-menu-item index="/image-config">
            <el-icon><Picture /></el-icon>
            <span>图片配置</span>
          </el-menu-item>
          <el-menu-item index="/staff-list">
            <el-icon><User /></el-icon>
            <span>员工列表</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { House, Message, Picture, Document, User } from '@element-plus/icons-vue'
import { checkLogin, logout } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const activeMenu = computed(() => route.path)
const username = ref('')
const isLoginPage = computed(() => route.path === '/login')

// 检查登录状态
const checkLoginStatus = async () => {
  try {
    const res = await checkLogin()
    if (res.data && res.data.logged_in) {
      username.value = res.data.username || ''
    } else {
      username.value = ''
    }
  } catch (error) {
    username.value = ''
  }
}

// 退出登录
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await logout()
    ElMessage.success('退出登录成功')
    username.value = ''
    router.push('/login')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('退出登录失败')
    }
  }
}

onMounted(() => {
  checkLoginStatus()
})
</script>

<style scoped>
.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.header-content h1 {
  margin: 0;
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  color: #606266;
  font-size: 14px;
}

.sidebar-menu {
  height: 100%;
}
</style>

<style>
body {
  margin: 0;
  padding: 0;
}

#app {
  height: 100vh;
}
</style>

