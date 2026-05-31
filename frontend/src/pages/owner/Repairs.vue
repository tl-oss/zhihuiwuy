<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Card, Input, Table, Button, Select, Tag, Modal } from 'ant-design-vue'
import { SearchOutlined, PlusOutlined } from '@ant-design/icons-vue'
import { repairApi } from '@/api'

import { statusMap } from '@/types'
import type { Complaint, House, Notice, Owner, Payment, Repair } from '@/types'

const router = useRouter()
const loading = ref(false)
const keyword = ref('')
const status = ref('')
const dataSource = ref<Repair[]>([])
const detailVisible = ref(false)
const currentRepair = ref<Repair | null>(null)

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const columns: TableProps['columns'] = [
  {
    title: '标题',
    dataIndex: 'title',
    key: 'title',
    ellipsis: true
  },
  {
    title: '类型',
    dataIndex: 'type',
    key: 'type',
    width: 120
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    width: 100
  },
  {
    title: '提交时间',
    dataIndex: 'create_time',
    key: 'create_time',
    width: 180
  },
  {
    title: '操作',
    key: 'action',
    width: 100
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await repairApi.getRepairs({
      page: pagination.value.current,
      pageSize: pagination.value.pageSize,
      keyword: keyword.value,
      status: status.value
    })
    dataSource.value = res.data.list
    pagination.value.total = res.data.total
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.value.current = 1
  loadData()
}

function handleView(record: Repair) {
  currentRepair.value = record
  detailVisible.value = true
}

function handlePageChange(p: { current: number; pageSize: number }) {
  pagination.value.current = p.current
  pagination.value.pageSize = p.pageSize
  loadData()
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <Card class="shadow-sm">
    <div class="mb-4 flex gap-4 flex-wrap">
      <Input
        v-model:value="keyword"
        placeholder="搜索标题"
        style="width: 240px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Select
        v-model:value="status"
        placeholder="选择状态"
        style="width: 160px"
        :allowClear="true"
        @change="handleSearch"
      >
        <Select.Option value="pending">待处理</Select.Option>
        <Select.Option value="processing">处理中</Select.Option>
        <Select.Option value="completed">已完成</Select.Option>
        <Select.Option value="cancelled">已取消</Select.Option>
      </Select>
      <Button type="primary" @click="handleSearch">搜索</Button>
      <Button type="primary" :icon="PlusOutlined" @click="router.push('/owner/repairs/add')">
        提交报修
      </Button>
    </div>
    <Table
      :columns="columns"
      :dataSource="dataSource"
      :pagination="pagination"
      :loading="loading"
      rowKey="id"
      @change="handlePageChange"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'status'">
          <Tag :color="statusMap[record.status].color">
            {{ statusMap[record.status].text }}
          </Tag>
        </template>
        <template v-else-if="column.key === 'action'">
          <a @click="handleView(record)">查看详情</a>
        </template>
      </template>
    </Table>

    <Modal
      v-model:open="detailVisible"
      title="报修详情"
      :footer="null"
      width="600px"
    >
      <div v-if="currentRepair" class="space-y-4">
        <div>
          <div class="text-gray-500 text-sm">标题</div>
          <div class="text-base">{{ currentRepair.title }}</div>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <div class="text-gray-500 text-sm">类型</div>
            <div>{{ currentRepair.type }}</div>
          </div>
          <div>
            <div class="text-gray-500 text-sm">状态</div>
            <Tag :color="statusMap[currentRepair.status].color">
              {{ statusMap[currentRepair.status].text }}
            </Tag>
          </div>
        </div>
        <div>
          <div class="text-gray-500 text-sm">问题描述</div>
          <div class="whitespace-pre-wrap">{{ currentRepair.description }}</div>
        </div>
        <div>
          <div class="text-gray-500 text-sm">提交时间</div>
          <div>{{ currentRepair.create_time }}</div>
        </div>
        <div v-if="currentRepair.result">
          <div class="text-gray-500 text-sm">处理结果</div>
          <div class="whitespace-pre-wrap">{{ currentRepair.result }}</div>
        </div>
        <div v-if="currentRepair.update_time">
          <div class="text-gray-500 text-sm">处理时间</div>
          <div>{{ currentRepair.update_time }}</div>
        </div>
      </div>
    </Modal>
  </Card>
</template>
