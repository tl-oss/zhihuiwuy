<script setup lang="ts">
import { ref, onMounted } from 'vue'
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
  Space,
  Descriptions
} from 'ant-design-vue'
import { statusMap } from '@/types'
import type { Repair } from '@/types'
import { SearchOutlined, EyeOutlined, CheckCircleOutlined } from '@ant-design/icons-vue'
import { repairApi } from '@/api'

const loading = ref(false)
const keyword = ref('')
const statusFilter = ref<string | undefined>(undefined)
const dataSource = ref<Repair[]>([])
const detailVisible = ref(false)
const processVisible = ref(false)
const currentRecord = ref<Repair | null>(null)
const processFormRef = ref()

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const processForm = ref({
  status: 'processing',
  result: ''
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
    width: 100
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
    const res = await repairApi.getRepairs({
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

function handleView(record: Repair) {
  currentRecord.value = record
  detailVisible.value = true
}

function handleProcess(record: Repair) {
  currentRecord.value = record
  processForm.value = {
    status: record.status === 'pending' ? 'processing' : 'completed',
    result: record.result || ''
  }
  processVisible.value = true
}

async function handleDelete(id: number) {
  await repairApi.deleteRepair(id)
  message.success('删除成功')
  loadData()
}

async function handleProcessSubmit() {
  try {
    await processFormRef.value.validate()
    if (currentRecord.value) {
      await repairApi.updateStatus(currentRecord.value.id, processForm.value)
      message.success('处理成功')
      processVisible.value = false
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
  { value: 'completed', label: '已完成' }
]

const typeMap: Record<string, { color: string; text: string }> = {
  electrical: { color: 'blue', text: '水电维修' },
  structure: { color: 'orange', text: '土建维修' },
  equipment: { color: 'purple', text: '设备维修' },
  public: { color: 'cyan', text: '公共设施' },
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
            v-if="record.status !== 'completed'"
            type="link"
            size="small"
            :icon="CheckCircleOutlined"
            @click="handleProcess(record)"
          >
            处理
          </Button>
          <Popconfirm
            title="确定删除该报修记录吗？"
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
      title="报修详情"
      :footer="null"
      width="600px"
    >
      <Descriptions v-if="currentRecord" :column="1" bordered size="small">
        <Descriptions.Item label="标题">{{ currentRecord.title }}</Descriptions.Item>
        <Descriptions.Item label="业主">{{ currentRecord.owner_name }}</Descriptions.Item>
        <Descriptions.Item label="联系电话">{{ currentRecord.owner_phone }}</Descriptions.Item>
        <Descriptions.Item label="报修类型">
          <Tag :color="typeMap[currentRecord.type]?.color || 'default'">
            {{ typeMap[currentRecord.type]?.text || currentRecord.type }}
          </Tag>
        </Descriptions.Item>
        <Descriptions.Item label="状态">
          <a-tag :color="statusMap[currentRecord.status].color">
            {{ statusMap[currentRecord.status].text }}
          </a-tag>
        </Descriptions.Item>
        <Descriptions.Item label="问题描述">
          <pre class="whitespace-pre-wrap bg-gray-50 p-3 rounded text-sm">{{ currentRecord.description }}</pre>
        </Descriptions.Item>
        <Descriptions.Item label="处理结果" v-if="currentRecord.result">
          <pre class="whitespace-pre-wrap bg-gray-50 p-3 rounded text-sm">{{ currentRecord.result }}</pre>
        </Descriptions.Item>
        <Descriptions.Item label="提交时间">{{ currentRecord.create_time }}</Descriptions.Item>
        <Descriptions.Item label="更新时间">{{ currentRecord.update_time || '-' }}</Descriptions.Item>
      </Descriptions>
      <div class="mt-4 text-right">
        <Button @click="detailVisible = false">关闭</Button>
      </div>
    </Modal>

    <Modal
      v-model:open="processVisible"
      title="处理报修"
      :footer="null"
      width="500px"
    >
      <Form
        ref="processFormRef"
        :model="processForm"
        layout="vertical"
        @finish="handleProcessSubmit"
      >
        <Form.Item
          label="处理状态"
          name="status"
          :rules="[{ required: true, message: '请选择状态' }]"
        >
          <Select v-model:value="processForm.status">
            <Select.Option value="processing">处理中</Select.Option>
            <Select.Option value="completed">已完成</Select.Option>
          </Select>
        </Form.Item>
        <Form.Item
          label="处理结果"
          name="result"
          :rules="[{ required: true, message: '请输入处理结果' }]"
        >
          <Input.TextArea
            v-model:value="processForm.result"
            placeholder="请输入处理结果"
            :rows="5"
          />
        </Form.Item>
        <Form.Item>
          <Button type="primary" html-type="submit">提交</Button>
          <Button style="margin-left: 12px" @click="processVisible = false">
            取消
          </Button>
        </Form.Item>
      </Form>
    </Modal>
  </Card>
</template>
