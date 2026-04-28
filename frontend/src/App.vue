<template>
  <div class="app-container">
    <nav class="navbar">
      <div class="nav-brand" @click="$router.push('/')">
        🎮 消消乐
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">游戏</router-link>
        <router-link to="/leaderboard" class="nav-link">排行榜</router-link>
        <template v-if="userStore.isLoggedIn">
          <router-link to="/vocabularies" class="nav-link">词库</router-link>
          <span class="nav-username">{{ userStore.user?.username }}</span>
          <button class="btn-logout" @click="handleLogout">退出</button>
        </template>
        <template v-else>
          <router-link to="/login" class="nav-link">登录</router-link>
          <router-link to="/register" class="nav-link">注册</router-link>
        </template>
      </div>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const handleLogout = () => {
  userStore.logout()
}
</script>

<style scoped>
.app-container {
  min-height: 100vh;
}

.navbar {
  background: rgba(255, 255, 255, 0.95);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-brand {
  font-size: 1.5rem;
  font-weight: bold;
  color: #667eea;
  cursor: pointer;
}

.nav-links {
  display: flex;
  gap: 1.5rem;
  align-items: center;
}

.nav-link {
  text-decoration: none;
  color: #555;
  font-weight: 500;
  transition: color 0.3s;
}

.nav-link:hover,
.nav-link.router-link-active {
  color: #667eea;
}

.nav-username {
  color: #667eea;
  font-weight: 600;
}

.btn-logout {
  background: #667eea;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.btn-logout:hover {
  background: #5561d8;
}

.main-content {
  padding: 2rem;
  min-height: calc(100vh - 80px);
}
</style>
