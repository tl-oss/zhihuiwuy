<script setup lang="ts">
import { ref, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Layout, Menu, Dropdown, Avatar } from 'ant-design-vue'
import {
  DashboardOutlined,
  TeamOutlined,
  HomeOutlined,
  NotificationOutlined,
  ToolOutlined,
  MessageOutlined,
  CreditCardOutlined,
  LogoutOutlined,
  UserOutlined
} from '@ant-design/icons-vue'
import { useUserStore } from '@/stores/user'

const { Header, Content, Sider } = Layout
const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const collapsed = ref(false)
const selectedKeys = ref([route.name as string])

const menuItems = [
  { key: 'AdminDashboard', icon: () => h(DashboardOutlined), label: '数据概览' },
  { key: 'AdminOwners', icon: () => h(TeamOutlined), label: '业主管理' },
  { key: 'AdminHouses', icon: () => h(HomeOutlined), label: '房屋管理' },
  { key: 'AdminNotices', icon: () => h(NotificationOutlined), label: '通知管理' },
  { key: 'AdminRepairs', icon: () => h(ToolOutlined), label: '报修管理' },
  { key: 'AdminComplaints', icon: () => h(MessageOutlined), label: '投诉管理' },
  { key: 'AdminPayments', icon: () => h(CreditCardOutlined), label: '缴费管理' }
]

const userItems = [
  { key: 'logout', icon: () => h(LogoutOutlined), label: '退出登录' }
]

function handleMenuClick({ key }: { key: string }) {
  selectedKeys.value = [key]
  router.push({ name: key })
}

function handleUserClick({ key }: { key: string }) {
  if (key === 'logout') {
    userStore.logout()
    router.push('/admin/login')
  }
}
</script>

<template>
  <Layout class="min-h-screen">
    <Sider v-model:collapsed="collapsed" collapsible theme="dark" width="220">
      <div class="h-16 flex items-center justify-center border-b border-gray-700">
        <span class="text-lg font-bold text-white">物业后台管理</span>
      </div>
      <Menu
        v-model:selectedKeys="selectedKeys"
        mode="inline"
        theme="dark"
        :items="menuItems"
        @click="handleMenuClick"
      />
    </Sider>
    <Layout>
      <Header class="bg-white px-6 flex items-center justify-between border-b border-gray-100 h-16">
        <div class="text-lg font-medium">
          {{ menuItems.find(m => m.key === selectedKeys[0])?.label }}
        </div>
        <Dropdown :menu="{ items: userItems, onClick: handleUserClick }" placement="bottomRight">
          <div class="flex items-center gap-2 cursor-pointer hover:bg-gray-50 px-3 py-2 rounded">
            <Avatar size="small" :icon="() => h(UserOutlined)" />
            <span>{{ userStore.user?.name }}</span>
          </div>
        </Dropdown>
      </Header>
      <Content class="p-6 bg-gray-50">
        <router-view />
      </Content>
    </Layout>
  </Layout>
</template>
