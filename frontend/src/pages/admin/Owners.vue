<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Input, Table, Button, Modal, Form, Select, message, Popconfirm } from 'ant-design-vue'
import { SearchOutlined, PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons-vue'
import { ownerApi, houseApi } from '@/api'

import type { Complaint, House, Notice, Owner, Payment, Repair, TableProps } from '@/types'

const loading = ref(false)
const keyword = ref('')
const dataSource = ref<Owner[]>([])
const houseOptions = ref<House[]>([])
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
  username: '',
  password: '',
  name: '',
  phone: '',
  id_card: '',
  house_id: null as number | null
})

const columns: TableProps['columns'] = [
  {
    title: '用户名',
    dataIndex: 'username',
    key: 'username',
    width: 120
  },
  {
    title: '姓名',
    dataIndex: 'name',
    key: 'name',
    width: 100
  },
  {
    title: '手机号',
    dataIndex: 'phone',
    key: 'phone',
    width: 120
  },
  {
    title: '身份证号',
    dataIndex: 'id_card',
    key: 'id_card',
    width: 180,
    ellipsis: true
  },
  {
    title: '房屋信息',
    key: 'house',
    width: 180,
    customRender: ({ record }: { record: Owner }) => {
      if (record.building && record.unit && record.room_number) {
        return `${record.building}${record.unit}${record.room_number}`
      }
      return '未分配'
    }
  },
  {
    title: '注册时间',
    dataIndex: 'create_time',
    key: 'create_time',
    width: 180
  },
  {
    title: '操作',
    key: 'action',
    width: 160,
    fixed: 'right'
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await ownerApi.getOwners({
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

async function loadHouses() {
  const res = await houseApi.getHouses({ page: 1, pageSize: 100, unassigned: '1' })
  houseOptions.value = res.data.list
}

function handleSearch() {
  pagination.value.current = 1
  loadData()
}

function handleAdd() {
  editingId.value = null
  formData.value = {
    username: '',
    password: '111111',
    name: '',
    phone: '',
    id_card: '',
    house_id: null
  }
  loadHouses()
  modalVisible.value = true
}

function handleEdit(record: Owner) {
  editingId.value = record.id
  formData.value = {
    username: record.username,
    password: '',
    name: record.name,
    phone: record.phone,
    id_card: record.id_card || '',
    house_id: record.house_id || null
  }
  loadHouses()
  modalVisible.value = true
}

async function handleDelete(id: number) {
  await ownerApi.deleteOwner(id)
  message.success('删除成功')
  loadData()
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
    if (editingId.value) {
      await ownerApi.updateOwner(editingId.value, formData.value)
      message.success('更新成功')
    } else {
      await ownerApi.createOwner(formData.value)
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
        placeholder="搜索姓名/用户名/手机号"
        style="width: 300px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Button type="primary" @click="handleSearch">搜索</Button>
      <Button type="primary" :icon="PlusOutlined" @click="handleAdd">
        新增业主
      </Button>
    </div>
    <Table
      :columns="columns"
      :dataSource="dataSource"
      :pagination="pagination"
      :loading="loading"
      rowKey="id"
      :scroll="{ x: 1000 }"
      @change="handlePageChange"
    >
      <template #bodyCell="{ column, record }">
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
            title="确定删除该业主吗？"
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
      :title="editingId ? '编辑业主' : '新增业主'"
      :footer="null"
      width="500px"
    >
      <Form
        ref="formRef"
        :model="formData"
        layout="vertical"
        @finish="handleSubmit"
      >
        <Form.Item
          label="用户名"
          name="username"
          :rules="[{ required: true, message: '请输入用户名' }]"
        >
          <Input v-model:value="formData.username" placeholder="请输入用户名" />
        </Form.Item>
        <Form.Item
          label="密码"
          name="password"
          :rules="editingId ? [] : [{ required: true, message: '请输入密码' }]"
        >
          <Input.Password
            v-model:value="formData.password"
            :placeholder="editingId ? '不修改请留空' : '请输入密码'"
          />
        </Form.Item>
        <Form.Item
          label="姓名"
          name="name"
          :rules="[{ required: true, message: '请输入姓名' }]"
        >
          <Input v-model:value="formData.name" placeholder="请输入姓名" />
        </Form.Item>
        <Form.Item
          label="手机号"
          name="phone"
          :rules="[{ required: true, message: '请输入手机号' }]"
        >
          <Input v-model:value="formData.phone" placeholder="请输入手机号" />
        </Form.Item>
        <Form.Item label="身份证号" name="id_card">
          <Input v-model:value="formData.id_card" placeholder="请输入身份证号" />
        </Form.Item>
        <Form.Item label="绑定房屋" name="house_id">
          <Select
            v-model:value="formData.house_id"
            placeholder="请选择房屋（可选）"
            :allowClear="true"
          >
            <Select.Option
              v-for="h in houseOptions"
              :key="h.id"
              :value="h.id"
            >
              {{ h.building }}{{ h.unit }}{{ h.room_number }} ({{ h.area }}㎡)
            </Select.Option>
          </Select>
        </Form.Item>
        <Form.Item>
          <Button type="primary" html-type="submit">
            {{ editingId ? '更新' : '创建' }}
          </Button>
          <Button style="margin-left: 12px" @click="modalVisible = false">
            取消
          </Button>
        </Form.Item>
      </Form>
    </Modal>
  </Card>
</template>
