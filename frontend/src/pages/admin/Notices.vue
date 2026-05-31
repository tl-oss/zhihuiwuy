<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Input, Table, Button, Modal, Form, Select, message, Popconfirm } from 'ant-design-vue'
import { SearchOutlined, PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons-vue'
import { noticeApi } from '@/api'

import { statusMap } from '@/types'
import type { Complaint, House, Notice, Owner, Payment, Repair } from '@/types'

const loading = ref(false)
const keyword = ref('')
const dataSource = ref<Notice[]>([])
const modalVisible = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref()

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const formData = ref({
  title: '',
  content: '',
  publisher: '物业管理处',
  status: 'published'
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
    width: 100
  },
  {
    title: '操作',
    key: 'action',
    width: 200,
    fixed: 'right'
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

function handleAdd() {
  editingId.value = null
  formData.value = {
    title: '',
    content: '',
    publisher: '物业管理处',
    status: 'published'
  }
  modalVisible.value = true
}

function handleEdit(record: Notice) {
  editingId.value = record.id
  formData.value = {
    title: record.title,
    content: record.content,
    publisher: record.publisher,
    status: record.status
  }
  modalVisible.value = true
}

async function handleDelete(id: number) {
  await noticeApi.deleteNotice(id)
  message.success('删除成功')
  loadData()
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
    if (editingId.value) {
      await noticeApi.updateNotice(editingId.value, formData.value)
      message.success('更新成功')
    } else {
      await noticeApi.createNotice(formData.value)
      message.success('创建成功')
    }
    modalVisible.value = false
    loadData()
  } catch (e) {
    console.error(e)
  }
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
        placeholder="搜索通知标题"
        style="width: 300px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Button type="primary" @click="handleSearch">搜索</Button>
      <Button type="primary" :icon="PlusOutlined" @click="handleAdd">
        新增通知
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
          <a-tag :color="statusMap[record.status].color">
            {{ statusMap[record.status].text }}
          </a-tag>
        </template>
        <template v-else-if="column.key === 'action'">
          <Button
            type="link"
            size="small"
            :icon="EditOutlined"
            @click="handleEdit(record)"
          >
            编辑
          </Button>
          <Popconfirm
            title="确定删除该通知吗？"
            @confirm="handleDelete(record.id)"
          >
            <Button type="link" size="small" danger :icon="DeleteOutlined">
              删除
            </Button>
          </Popconfirm>
        </template>
      </template>
    </Table>

    <Modal
      v-model:open="modalVisible"
      :title="editingId ? '编辑通知' : '新增通知'"
      :footer="null"
      width="600px"
    >
      <Form
        ref="formRef"
        :model="formData"
        layout="vertical"
        @finish="handleSubmit"
      >
        <Form.Item
          label="标题"
          name="title"
          :rules="[{ required: true, message: '请输入标题' }]"
        >
          <Input v-model:value="formData.title" placeholder="请输入标题" />
        </Form.Item>
        <Form.Item
          label="内容"
          name="content"
          :rules="[{ required: true, message: '请输入内容' }]"
        >
          <Input.TextArea
            v-model:value="formData.content"
            placeholder="请输入内容"
            :rows="8"
          />
        </Form.Item>
        <div class="grid grid-cols-2 gap-4">
          <Form.Item
            label="发布人"
            name="publisher"
            :rules="[{ required: true, message: '请输入发布人' }]"
          >
            <Input v-model:value="formData.publisher" placeholder="请输入发布人" />
          </Form.Item>
          <Form.Item
            label="状态"
            name="status"
            :rules="[{ required: true, message: '请选择状态' }]"
          >
            <Select v-model:value="formData.status" placeholder="请选择状态">
              <Select.Option value="published">已发布</Select.Option>
              <Select.Option value="draft">草稿</Select.Option>
            </Select>
          </Form.Item>
        </div>
        <Form.Item>
          <Button type="primary" html-type="submit">
            {{ editingId ? '更新' : '发布' }}
          </Button>
          <Button style="margin-left: 12px" @click="modalVisible = false">
            取消
          </Button>
        </Form.Item>
      </Form>
    </Modal>
  </Card>
</template>
