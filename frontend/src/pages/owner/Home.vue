<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { useRouter } from 'vue-router'
import { Card, Row, Col, Button, List, Tag } from 'ant-design-vue'
import {
  NotificationOutlined,
  ToolOutlined,
  MessageOutlined,
  HomeFilled,
  CreditCardOutlined
} from '@ant-design/icons-vue'
import { statusMap } from '@/types'
import type { Notice, Repair, Complaint } from '@/types'
import { noticeApi, repairApi, complaintApi } from '@/api'

const router = useRouter()
const notices = ref<Notice[]>([])
const myRepairs = ref<Repair[]>([])
const myComplaints = ref<Complaint[]>([])

const quickActions = [
  { icon: ToolOutlined, label: '在线报修', path: '/owner/repairs/add', color: 'bg-blue-500' },
  { icon: MessageOutlined, label: '投诉建议', path: '/owner/complaints/add', color: 'bg-orange-500' },
  { icon: HomeFilled, label: '房屋信息', path: '/owner/house', color: 'bg-green-500' },
  { icon: CreditCardOutlined, label: '缴费记录', path: '/owner/payments', color: 'bg-purple-500' }
]

async function loadData() {
  try {
    const [noticeRes, repairRes, complaintRes] = await Promise.all([
      noticeApi.getNotices({ page: 1, pageSize: 5 }),
      repairApi.getRepairs({ page: 1, pageSize: 3 }),
      complaintApi.getComplaints({ page: 1, pageSize: 3 })
    ])
    notices.value = noticeRes.data.list
    myRepairs.value = repairRes.data.list
    myComplaints.value = complaintRes.data.list
  } catch (e) {
    console.error('加载数据失败:', e)
  }
}

function goToNotice(id: number) {
  router.push(`/owner/notices/${id}`)
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <div class="space-y-6">
    <Card title="快捷功能" class="shadow-sm">
      <Row :gutter="[16, 16]">
        <Col v-for="item in quickActions" :key="item.label" :xs="12" :sm="6">
          <div
            class="p-6 rounded-lg cursor-pointer hover:shadow-md transition-shadow text-center"
            :class="item.color + ' text-white'"
            @click="router.push(item.path)"
          >
            <component :is="() => h(item.icon)" class="text-4xl mb-2" />
            <div class="text-lg font-medium">{{ item.label }}</div>
          </div>
        </Col>
      </Row>
    </Card>

    <Row :gutter="[16, 16]">
      <Col :xs="24" :lg="12">
        <Card title="最新通知" class="shadow-sm h-full">
          <template #extra>
            <Button type="link" @click="router.push('/owner/notices')">查看更多</Button>
          </template>
          <List :dataSource="notices">
            <template #renderItem="{ item }: { item: Notice }">
              <List.Item class="cursor-pointer hover:bg-gray-50 px-2 py-3" @click="goToNotice(item.id)">
                <List.Item.Meta
                  :title="item.title"
                  :description="item.publish_time"
                />
                <Tag color="green">已发布</Tag>
              </List.Item>
            </template>
          </List>
        </Card>
      </Col>
      <Col :xs="24" :lg="12">
        <Card title="我的报修" class="shadow-sm">
          <template #extra>
            <Button type="link" @click="router.push('/owner/repairs')">查看更多</Button>
          </template>
          <List :dataSource="myRepairs">
            <template #renderItem="{ item }: { item: Repair }">
              <List.Item class="px-2 py-3">
                <List.Item.Meta
                  :title="item.title"
                  :description="item.create_time"
                />
                <Tag :color="statusMap[item.status].color">
                  {{ statusMap[item.status].text }}
                </Tag>
              </List.Item>
            </template>
          </List>
        </Card>
        <Card title="我的投诉" class="shadow-sm mt-4">
          <template #extra>
            <Button type="link" @click="router.push('/owner/complaints')">查看更多</Button>
          </template>
          <List :dataSource="myComplaints">
            <template #renderItem="{ item }: { item: Complaint }">
              <List.Item class="px-2 py-3">
                <List.Item.Meta
                  :title="item.title"
                  :description="item.create_time"
                />
                <Tag :color="statusMap[item.status].color">
                  {{ statusMap[item.status].text }}
                </Tag>
              </List.Item>
            </template>
          </List>
        </Card>
      </Col>
    </Row>
  </div>
</template>
