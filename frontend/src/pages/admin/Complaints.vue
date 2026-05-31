<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { statusMap } from '@/types'
import type { Complaint } from '@/types'
import {
  Card,
  Input,
  Table,
  Button,
  Modal,
  Form,
  Select,
  message,
  Popconfirm,
  Tag,
  Descriptions
} from 'ant-design-vue'
import { SearchOutlined, EyeOutlined, MessageOutlined } from '@ant-design/icons-vue'
import { complaintApi } from '@/api'

const loading = ref(false)
const keyword = ref('')
const statusFilter = ref<string | undefined>(undefined)
const dataSource = ref<Complaint[]>([])
const detailVisible = ref(false)
const replyVisible = ref(false)
const currentRecord = ref<Complaint | null>(null)
const replyFormRef = ref()

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const replyForm = ref({
  status: 'processing',
  reply: ''
})

const columns: TableProps['columns'] = [
  {
    title: '标题',
    dataIndex: 'title',
    key: 'title',
    width: 180,
    ellipsis: true
  },
  {
    title: '业主',
    dataIndex: 'owner_name',
    key: 'owner_name',
    width: 100
  },
  {
    title: '联系电话',
    dataIndex: 'owner_phone',
    key: 'owner_phone',
    width: 120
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
    width: 220,
    fixed: 'right'
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await complaintApi.getComplaints({
      page: pagination.value.current,
      pageSize: pagination.value.pageSize,
      keyword: keyword.value,
      status: statusFilter.value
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

function handleStatusChange(value: string | undefined) {
  statusFilter.value = value
  handleSearch()
}

function handleView(record: Complaint) {
  currentRecord.value = record
  detailVisible.value = true
}

function handleReply(record: Complaint) {
  currentRecord.value = record
  replyForm.value = {
    status: record.status === 'pending' ? 'processing' : 'replied',
    reply: record.reply || ''
  }
  replyVisible.value = true
}

async function handleDelete(id: number) {
  await complaintApi.deleteComplaint(id)
  message.success('删除成功')
  loadData()
}

async function handleReplySubmit() {
  try {
    await replyFormRef.value.validate()
    if (currentRecord.value) {
      await complaintApi.updateStatus(currentRecord.value.id, replyForm.value)
      message.success('回复成功')
      replyVisible.value = false
      loadData()
    }
  } catch (e) {
    console.error(e)
  }
}

function handlePageChange(p: { current: number; pageSize: number }) {
  pagination.value.current = p.current
  pagination.value.pageSize = p.pageSize
  loadData()
}

const statusOptions = [
  { value: 'pending', label: '待处理' },
  { value: 'processing', label: '处理中' },
  { value: 'replied', label: '已回复' }
]

const typeMap: Record<string, { color: string; text: string }> = {
  service: { color: 'blue', text: '服务态度' },
  environment: { color: 'green', text: '环境卫生' },
  security: { color: 'red', text: '治安管理' },
  noise: { color: 'orange', text: '噪音扰民' },
  facility: { color: 'purple', text: '设施问题' },
  other: { color: 'default', text: '其他' }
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
        placeholder="搜索标题/业主姓名"
        style="width: 250px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Select
        v-model:value="statusFilter"
        placeholder="全部状态"
        style="width: 150px"
        :allowClear="true"
        @change="handleStatusChange"
      >
        <Select.Option v-for="s in statusOptions" :key="s.value" :value="s.value">
          {{ s.label }}
        </Select.Option>
      </Select>
      <Button type="primary" @click="handleSearch">搜索</Button>
    </div>
    <Table
      :columns="columns"
      :dataSource="dataSource"
      :pagination="pagination"
      :loading="loading"
      rowKey="id"
      :scroll="{ x: 1100 }"
      @change="handlePageChange"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'type'">
          <Tag :color="typeMap[record.type]?.color || 'default'">
            {{ typeMap[record.type]?.text || record.type }}
          </Tag>
        </template>
        <template v-else-if="column.key === 'status'">
          <a-tag :color="statusMap[record.status].color">
            {{ statusMap[record.status].text }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'action'">
          <Button
            type="link"
            size="small"
            :icon="EyeOutlined"
            @click="handleView(record)"
          >
            详情
          </Button>
          <Button
            v-if="record.status !== 'replied'"
            type="link"
            size="small"
            :icon="MessageOutlined"
            @click="handleReply(record)"
          >
            回复
          </Button>
          <Popconfirm
            title="确定删除该投诉记录吗？"
            @confirm="handleDelete(record.id)"
          >
            <Button type="link" size="small" danger>
              删除
            </Button>
          </Popconfirm>
        </template>
      </template>
    </Table>

    <Modal
      v-model:open="detailVisible"
      title="投诉详情"
      :footer="null"
      width="600px"
    >
      <Descriptions v-if="currentRecord" :column="1" bordered size="small">
        <Descriptions.Item label="标题">{{ currentRecord.title }}</Descriptions.Item>
        <Descriptions.Item label="业主">{{ currentRecord.owner_name }}</Descriptions.Item>
        <Descriptions.Item label="联系电话">{{ currentRecord.owner_phone }}</Descriptions.Item>
        <Descriptions.Item label="投诉类型">
          <Tag :color="typeMap[currentRecord.type]?.color || 'default'">
            {{ typeMap[currentRecord.type]?.text || currentRecord.type }}
          </Tag>
        </Descriptions.Item>
        <Descriptions.Item label="状态">
          <a-tag :color="statusMap[currentRecord.status].color">
            {{ statusMap[currentRecord.status].text }}
          </a-tag>
        </Descriptions.Item>
        <Descriptions.Item label="投诉内容">
          <pre class="whitespace-pre-wrap bg-gray-50 p-3 rounded text-sm">{{ currentRecord.content }}</pre>
        </Descriptions.Item>
        <Descriptions.Item label="回复内容" v-if="currentRecord.reply">
          <pre class="whitespace-pre-wrap bg-green-50 p-3 rounded text-sm">{{ currentRecord.reply }}</pre>
        </Descriptions.Item>
        <Descriptions.Item label="提交时间">{{ currentRecord.create_time }}</Descriptions.Item>
        <Descriptions.Item label="回复时间">{{ currentRecord.reply_time || '-' }}</Descriptions.Item>
      </Descriptions>
      <div class="mt-4 text-right">
        <Button @click="detailVisible = false">关闭</Button>
      </div>
    </Modal>

    <Modal
      v-model:open="replyVisible"
      title="回复投诉"
      :footer="null"
      width="500px"
    >
      <Form
        ref="replyFormRef"
        :model="replyForm"
        layout="vertical"
        @finish="handleReplySubmit"
      >
        <Form.Item
          label="处理状态"
          name="status"
          :rules="[{ required: true, message: '请选择状态' }]"
        >
          <Select v-model:value="replyForm.status">
            <Select.Option value="processing">处理中</Select.Option>
            <Select.Option value="replied">已回复</Select.Option>
          </Select>
        </Form.Item>
        <Form.Item
          label="回复内容"
          name="reply"
          :rules="[{ required: true, message: '请输入回复内容' }]"
        >
          <Input.TextArea
            v-model:value="replyForm.reply"
            placeholder="请输入回复内容"
            :rows="5"
          />
        </Form.Item>
        <Form.Item>
          <Button type="primary" html-type="submit">提交</Button>
          <Button style="margin-left: 12px" @click="replyVisible = false">
            取消
          </Button>
        </Form.Item>
      </Form>
    </Modal>
  </Card>
</template>
