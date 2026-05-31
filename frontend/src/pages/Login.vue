<script setup lang="ts">
import { ref, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { Form, Input, Button, Card, message, Alert } from 'ant-design-vue'
import { UserOutlined, LockOutlined, LogoutOutlined } from '@ant-design/icons-vue'
import { authApi } from '@/api'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)

const isLoggedIn = computed(() => userStore.token && userStore.user)

const formData = ref({
  username: '',
  password: ''
})

async function handleSubmit() {
  try {
    loading.value = true
    const res = await authApi.ownerLogin(formData.value.username, formData.value.password)
    userStore.setToken(res.data.token)
    userStore.setUser(res.data.user)
    message.success('登录成功')
    router.push('/owner/home')
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function handleLogout() {
  userStore.logout()
  message.success('已退出登录')
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100">
    <Card class="w-96 shadow-lg">
      <div class="text-center mb-8">
        <h1 class="text-2xl font-bold text-blue-600 mb-2">智慧物业管理系统</h1>
        <p class="text-gray-500">业主登录</p>
      </div>
      
      <Alert
        v-if="isLoggedIn"
        message="当前已登录"
        :description="`当前用户：${userStore.user?.name}`"
        type="info"
        show-icon
        class="mb-4"
      >
        <template #action>
          <Button size="small" type="primary" :icon="() => h(LogoutOutlined)" @click="handleLogout">
            退出登录
          </Button>
        </template>
      </Alert>
      
      <Form ref="formRef" :model="formData" layout="vertical" @finish="handleSubmit">
        <Form.Item
          label="用户名"
          name="username"
          :rules="[{ required: true, message: '请输入用户名' }]"
        >
          <Input
            v-model:value="formData.username"
            size="large"
            placeholder="请输入用户名"
          >
            <template #prefix>
              <UserOutlined />
            </template>
          </Input>
        </Form.Item>
        <Form.Item
          label="密码"
          name="password"
          :rules="[{ required: true, message: '请输入密码' }]"
        >
          <Input.Password
            v-model:value="formData.password"
            size="large"
            placeholder="请输入密码"
          >
            <template #prefix>
              <LockOutlined />
            </template>
          </Input.Password>
        </Form.Item>
        <Form.Item>
          <Button type="primary" size="large" block :loading="loading" html-type="submit">
            登录
          </Button>
        </Form.Item>
        <div class="text-center text-gray-500 text-sm mb-3">
          测试账号：zhangsan / 111111
        </div>
        <div class="text-center">
          <Button type="link" @click="router.push('/admin/login')">
            管理员登录入口 →
          </Button>
        </div>
      </Form>
    </Card>
  </div>
</template>
