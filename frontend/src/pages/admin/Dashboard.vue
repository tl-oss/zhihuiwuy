<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Card, Row, Col, Statistic, Progress, List, Tag } from 'ant-design-vue'
import {
  TeamOutlined,
  HomeOutlined,
  NotificationOutlined,
  ToolOutlined,
  MessageOutlined,
  CreditCardOutlined
} from '@ant-design/icons-vue'
import { statusMap } from '@/types'
import type { OverviewStats, Notice, Repair, Complaint } from '@/types'
import { statsApi, noticeApi, repairApi, complaintApi } from '@/api'

const loading = ref(false)
const stats = ref<OverviewStats | null>(null)
const latestNotices = ref<Notice[]>([])
const latestRepairs = ref<Repair[]>([])
const latestComplaints = ref<Complaint[]>([])

const repairTotal = computed(() => {
  if (!stats.value) return 0
  return stats.value.repairStats.pending + stats.value.repairStats.processing + stats.value.repairStats.completed
})

const complaintTotal = computed(() => {
  if (!stats.value) return 0
  return stats.value.complaintStats.pending + stats.value.complaintStats.processing + stats.value.complaintStats.replied
})

const paymentTotal = computed(() => {
  if (!stats.value) return 0
  return stats.value.paymentStats.unpaid + stats.value.paymentStats.paid
})

const repairPendingPercent = computed(() => {
  if (!stats.value || repairTotal.value === 0) return 0
  return Math.round(stats.value.repairStats.pending / repairTotal.value * 100)
})

const repairProcessingPercent = computed(() => {
  if (!stats.value || repairTotal.value === 0) return 0
  return Math.round(stats.value.repairStats.processing / repairTotal.value * 100)
})

const repairCompletedPercent = computed(() => {
  if (!stats.value || repairTotal.value === 0) return 0
  return Math.round(stats.value.repairStats.completed / repairTotal.value * 100)
})

const complaintPendingPercent = computed(() => {
  if (!stats.value || complaintTotal.value === 0) return 0
  return Math.round(stats.value.complaintStats.pending / complaintTotal.value * 100)
})

const complaintProcessingPercent = computed(() => {
  if (!stats.value || complaintTotal.value === 0) return 0
  return Math.round(stats.value.complaintStats.processing / complaintTotal.value * 100)
})

const complaintRepliedPercent = computed(() => {
  if (!stats.value || complaintTotal.value === 0) return 0
  return Math.round(stats.value.complaintStats.replied / complaintTotal.value * 100)
})

const paymentUnpaidPercent = computed(() => {
  if (!stats.value || paymentTotal.value === 0) return 0
  return Math.round(stats.value.paymentStats.unpaid / paymentTotal.value * 100)
})

const paymentPaidPercent = computed(() => {
  if (!stats.value || paymentTotal.value === 0) return 0
  return Math.round(stats.value.paymentStats.paid / paymentTotal.value * 100)
})

async function loadData() {
  loading.value = true
  try {
    const [statsRes, noticeRes, repairRes, complaintRes] = await Promise.all([
      statsApi.getOverview(),
      noticeApi.getNotices({ page: 1, pageSize: 5 }),
      repairApi.getRepairs({ page: 1, pageSize: 5 }),
      complaintApi.getComplaints({ page: 1, pageSize: 5 })
    ])
    stats.value = statsRes.data
    latestNotices.value = noticeRes.data.list
    latestRepairs.value = repairRes.data.list
    latestComplaints.value = complaintRes.data.list
  } catch (e) {
    console.error('加载统计数据失败:', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <div class="space-y-6">
    <Row :gutter="[16, 16]">
      <Col :xs="12" :sm="6">
        <Card class="shadow-sm">
          <div class="flex items-center justify-between">
            <Statistic
              title="业主总数"
              :value="stats?.ownerCount || 0"
              :valueStyle="{ color: '#1890ff' }"
            />
            <TeamOutlined class="text-4xl text-blue-500 opacity-50" />
          </div>
        </Card>
      </Col>
      <Col :xs="12" :sm="6">
        <Card class="shadow-sm">
          <div class="flex items-center justify-between">
            <Statistic
              title="房屋总数"
              :value="stats?.houseCount || 0"
              :valueStyle="{ color: '#52c41a' }"
            />
            <HomeOutlined class="text-4xl text-green-500 opacity-50" />
          </div>
        </Card>
      </Col>
      <Col :xs="12" :sm="6">
        <Card class="shadow-sm">
          <div class="flex items-center justify-between">
            <Statistic
              title="通知总数"
              :value="stats?.noticeCount || 0"
              :valueStyle="{ color: '#722ed1' }"
            />
            <NotificationOutlined class="text-4xl text-purple-500 opacity-50" />
          </div>
        </Card>
      </Col>
      <Col :xs="12" :sm="6">
        <Card class="shadow-sm">
          <div class="flex items-center justify-between">
            <Statistic
              title="待收金额"
              :value="stats?.paymentStats.unpaidAmount || 0"
              :precision="2"
              prefix="¥"
              :valueStyle="{ color: '#f5222d' }"
            />
            <CreditCardOutlined class="text-4xl text-red-500 opacity-50" />
          </div>
        </Card>
      </Col>
    </Row>

    <Row :gutter="[16, 16]">
      <Col :xs="24" :md="8">
        <Card title="报修统计" class="shadow-sm h-full">
          <template #extra>
            <div class="text-sm text-gray-500">共 {{ repairTotal }} 条</div>
          </template>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">待处理</span>
                <span class="text-sm font-medium">{{ stats?.repairStats.pending }}</span>
              </div>
              <Progress
                :percent="repairPendingPercent"
                strokeColor="#fa8c16"
                :show-info="false"
              />
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">处理中</span>
                <span class="text-sm font-medium">{{ stats?.repairStats.processing }}</span>
              </div>
              <Progress
                :percent="repairProcessingPercent"
                strokeColor="#1890ff"
                :show-info="false"
              />
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">已完成</span>
                <span class="text-sm font-medium">{{ stats?.repairStats.completed }}</span>
              </div>
              <Progress
                :percent="repairCompletedPercent"
                strokeColor="#52c41a"
                :show-info="false"
              />
            </div>
          </div>
        </Card>
      </Col>
      <Col :xs="24" :md="8">
        <Card title="投诉统计" class="shadow-sm h-full">
          <template #extra>
            <div class="text-sm text-gray-500">共 {{ complaintTotal }} 条</div>
          </template>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">待处理</span>
                <span class="text-sm font-medium">{{ stats?.complaintStats.pending }}</span>
              </div>
              <Progress
                :percent="complaintPendingPercent"
                strokeColor="#fa8c16"
                :show-info="false"
              />
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">处理中</span>
                <span class="text-sm font-medium">{{ stats?.complaintStats.processing }}</span>
              </div>
              <Progress
                :percent="complaintProcessingPercent"
                strokeColor="#1890ff"
                :show-info="false"
              />
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">已回复</span>
                <span class="text-sm font-medium">{{ stats?.complaintStats.replied }}</span>
              </div>
              <Progress
                :percent="complaintRepliedPercent"
                strokeColor="#13c2c2"
                :show-info="false"
              />
            </div>
          </div>
        </Card>
      </Col>
      <Col :xs="24" :md="8">
        <Card title="缴费统计" class="shadow-sm h-full">
          <template #extra>
            <div class="text-sm text-gray-500">共 {{ paymentTotal }} 条</div>
          </template>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">未缴费</span>
                <span class="text-sm font-medium">{{ stats?.paymentStats.unpaid }} 笔</span>
              </div>
              <Progress
                :percent="paymentUnpaidPercent"
                strokeColor="#f5222d"
                :show-info="false"
              />
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-sm">已缴费</span>
                <span class="text-sm font-medium">{{ stats?.paymentStats.paid }} 笔</span>
              </div>
              <Progress
                :percent="paymentPaidPercent"
                strokeColor="#52c41a"
                :show-info="false"
              />
            </div>
            <div class="pt-4 border-t border-gray-100">
              <div class="flex justify-between">
                <span class="text-gray-500">已收金额</span>
                <span class="text-lg font-bold text-green-600">¥ {{ stats?.paymentStats.paidAmount?.toFixed(2) || '0.00' }}</span>
              </div>
            </div>
          </div>
        </Card>
      </Col>
    </Row>

    <Row :gutter="[16, 16]">
      <Col :xs="24" :lg="8">
        <Card title="最新通知" class="shadow-sm">
          <List :dataSource="latestNotices" size="small">
            <template #renderItem="{ item }: { item: Notice }">
              <List.Item class="px-0">
                <List.Item.Meta
                  :title="item.title"
                  :description="item.publish_time"
                />
              </List.Item>
            </template>
          </List>
        </Card>
      </Col>
      <Col :xs="24" :lg="8">
        <Card title="最新报修" class="shadow-sm">
          <List :dataSource="latestRepairs" size="small">
            <template #renderItem="{ item }: { item: Repair }">
              <List.Item class="px-0">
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
      <Col :xs="24" :lg="8">
        <Card title="最新投诉" class="shadow-sm">
          <List :dataSource="latestComplaints" size="small">
            <template #renderItem="{ item }: { item: Complaint }">
              <List.Item class="px-0">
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
