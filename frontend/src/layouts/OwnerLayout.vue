<script setup lang="ts">
import { ref, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Layout, Menu, Dropdown, Avatar } from 'ant-design-vue'
import {
  HomeOutlined,
  NotificationOutlined,
  ToolOutlined,
  MessageOutlined,
  HomeFilled,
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
  { key: 'OwnerHome', icon: () => h(HomeOutlined), label: '首页' },
  { key: 'OwnerNotices', icon: () => h(NotificationOutlined), label: '通知公告' },
  { key: 'OwnerRepairs', icon: () => h(ToolOutlined), label: '报修管理' },
  { key: 'OwnerComplaints', icon: () => h(MessageOutlined), label: '投诉建议' },
  { key: 'OwnerHouse', icon: () => h(HomeFilled), label: '房屋信息' },
  { key: 'OwnerPayments', icon: () => h(CreditCardOutlined), label: '缴费记录' }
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
    router.push('/login')
  }
}
</script>

<template>
  <Layout class="min-h-screen">
    <Sider v-model:collapsed="collapsed" collapsible theme="light" width="220">
      <div class="h-16 flex items-center justify-center border-b border-gray-100">
        <span class="text-lg font-bold text-blue-600">智慧物业</span>
      </div>
      <Menu
        v-model:selectedKeys="selectedKeys"
        mode="inline"
        theme="light"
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
