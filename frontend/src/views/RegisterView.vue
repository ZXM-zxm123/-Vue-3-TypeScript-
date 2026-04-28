<template>
  <div class="auth-view">
    <div class="card-container auth-card">
      <h2 class="text-center mb-4">注册</h2>

      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label for="register-username">用户名</label>
          <input
            id="register-username"
            type="text"
            v-model="form.username"
            placeholder="输入用户名（至少3个字符）"
            required
          />
          <div v-if="errors.username" class="error">{{ errors.username }}</div>
        </div>

        <div class="form-group">
          <label for="register-email">邮箱</label>
          <input
            id="register-email"
            type="email"
            v-model="form.email"
            placeholder="输入邮箱地址"
            required
          />
          <div v-if="errors.email" class="error">{{ errors.email }}</div>
        </div>

        <div class="form-group">
          <label for="register-password">密码</label>
          <input
            id="register-password"
            type="password"
            v-model="form.password"
            placeholder="输入密码（至少6个字符）"
            required
          />
          <div v-if="errors.password" class="error">{{ errors.password }}</div>
        </div>

        <div class="form-group">
          <label for="register-confirm-password">确认密码</label>
          <input
            id="register-confirm-password"
            type="password"
            v-model="form.confirmPassword"
            placeholder="再次输入密码"
            required
          />
          <div v-if="errors.confirmPassword" class="error">{{ errors.confirmPassword }}</div>
        </div>

        <div v-if="errors.general" class="form-group">
          <div class="error text-center">{{ errors.general }}</div>
        </div>

        <button
          type="submit"
          class="btn btn-primary w-full"
          :disabled="loading"
        >
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>

      <div class="auth-footer text-center mt-3">
        <p>
          已有账户？
          <router-link to="/login" class="auth-link">立即登录</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
})
const errors = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  general: ''
})

function clearErrors() {
  errors.username = ''
  errors.email = ''
  errors.password = ''
  errors.confirmPassword = ''
  errors.general = ''
}

function validateForm(): boolean {
  clearErrors()
  let isValid = true

  if (!form.username.trim()) {
    errors.username = '请输入用户名'
    isValid = false
  } else if (form.username.trim().length < 3) {
    errors.username = '用户名至少需要3个字符'
    isValid = false
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!form.email.trim()) {
    errors.email = '请输入邮箱'
    isValid = false
  } else if (!emailRegex.test(form.email)) {
    errors.email = '请输入有效的邮箱地址'
    isValid = false
  }

  if (!form.password) {
    errors.password = '请输入密码'
    isValid = false
  } else if (form.password.length < 6) {
    errors.password = '密码至少需要6个字符'
    isValid = false
  }

  if (form.password !== form.confirmPassword) {
    errors.confirmPassword = '两次输入的密码不一致'
    isValid = false
  }

  return isValid
}

async function handleRegister() {
  if (!validateForm()) return

  loading.value = true
  
  try {
    await userStore.register(
      form.username.trim(),
      form.email.trim(),
      form.password
    )
    
    router.push('/')
  } catch (error: any) {
    const message = error.response?.data?.error || '注册失败，请重试'
    
    if (message.includes('already exists')) {
      errors.general = '用户名或邮箱已存在'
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
