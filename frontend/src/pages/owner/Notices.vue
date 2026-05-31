<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Card, Input, Table, Button } from 'ant-design-vue'
import { SearchOutlined } from '@ant-design/icons-vue'
import { noticeApi } from '@/api'

import { statusMap } from '@/types'
import type { Complaint, House, Notice, Owner, Payment, Repair } from '@/types'

const router = useRouter()
const loading = ref(false)
const keyword = ref('')
const dataSource = ref<Notice[]>([])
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
    title: '发布人',
    dataIndex: 'publisher',
    key: 'publisher',
    width: 120
  },
  {
    title: '发布时间',
    dataIndex: 'publish_time',
    key: 'publish_time',
    width: 180
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    width: 100,
    customRender: ({ text }: { text: string }) => {
      const status = statusMap[text]
      return {
        children: `<span style="color: var(--ant-${status.color}-color)">${status.text}</span>`
      }
    }
  },
  {
    title: '操作',
    key: 'action',
    width: 100,
    customRender: ({ record }: { record: Notice }) => {
      return {
        children: `<a onclick="handleView(${record.id})">查看详情</a>`
      }
    }
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await noticeApi.getNotices({
      page: pagination.value.current,
      pageSize: pagination.value.pageSize,
      keyword: keyword.value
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

function handleView(id: number) {
  router.push(`/owner/notices/${id}`)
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
    <div class="mb-4 flex gap-4">
      <Input
        v-model:value="keyword"
        placeholder="搜索通知标题"
        style="width: 300px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Button type="primary" @click="handleSearch">搜索</Button>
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
          <a-tag :color="statusMap[record.status].color">
            {{ statusMap[record.status].text }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'action'">
          <a @click="handleView(record.id)">查看详情</a>
        </template>
      </template>
    </Table>
  </Card>
</template>
