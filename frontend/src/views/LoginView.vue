<template>
  <div class="auth-view">
    <div class="card-container auth-card">
      <h2 class="text-center mb-4">登录</h2>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="login-username">用户名或邮箱</label>
          <input
            id="login-username"
            type="text"
            v-model="form.username"
            placeholder="输入用户名或邮箱"
            required
          />
          <div v-if="errors.username" class="error">{{ errors.username }}</div>
        </div>

        <div class="form-group">
          <label for="login-password">密码</label>
          <input
            id="login-password"
            type="password"
            v-model="form.password"
            placeholder="输入密码"
            required
          />
          <div v-if="errors.password" class="error">{{ errors.password }}</div>
        </div>

        <div v-if="errors.general" class="form-group">
          <div class="error text-center">{{ errors.general }}</div>
        </div>

        <button
          type="submit"
          class="btn btn-primary w-full"
          :disabled="loading"
        >
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>

      <div class="auth-footer text-center mt-3">
        <p>
          还没有账户？
          <router-link to="/register" class="auth-link">立即注册</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})
const errors = reactive({
  username: '',
  password: '',
  general: ''
})

function clearErrors() {
  errors.username = ''
  errors.password = ''
  errors.general = ''
}

async function handleLogin() {
  clearErrors()
  
  if (!form.username.trim()) {
    errors.username = '请输入用户名或邮箱'
    return
  }
  
  if (!form.password) {
    errors.password = '请输入密码'
    return
  }

  loading.value = true
  
  try {
    await userStore.login(form.username.trim(), form.password)
    
    const redirect = route.query.redirect as string || '/'
    router.push(redirect)
  } catch (error: any) {
    const message = error.response?.data?.error || '登录失败，请检查您的凭据'
    
    if (message.includes('credentials') || message.includes('Invalid')) {
      errors.general = '用户名或密码错误'
    } else {
      errors.general = message
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-view {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 70vh;
}

.auth-card {
  width: 100%;
  max-width: 400px;
}

.w-full {
  width: 100%;
}

.auth-footer {
  color: #666;
}

.auth-link {
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
}

.auth-link:hover {
  text-decoration: underline;
}
</style>
