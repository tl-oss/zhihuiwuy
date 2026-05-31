<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Input, Table, Button, Modal, Form, InputNumber, Select, message, Popconfirm } from 'ant-design-vue'
import { SearchOutlined, PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons-vue'
import { houseApi, ownerApi } from '@/api'

import type { Complaint, House, Notice, Owner, Payment, Repair, TableProps } from '@/types'

const loading = ref(false)
const keyword = ref('')
const dataSource = ref<House[]>([])
const ownerOptions = ref<Owner[]>([])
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
  building: '',
  unit: '',
  room_number: '',
  area: 0,
  owner_id: null as number | null
})

const columns: TableProps['columns'] = [
  {
    title: '楼栋',
    dataIndex: 'building',
    key: 'building',
    width: 100
  },
  {
    title: '单元',
    dataIndex: 'unit',
    key: 'unit',
    width: 100
  },
  {
    title: '房间号',
    dataIndex: 'room_number',
    key: 'room_number',
    width: 100
  },
  {
    title: '面积(㎡)',
    dataIndex: 'area',
    key: 'area',
    width: 100
  },
  {
    title: '业主',
    dataIndex: 'owner_name',
    key: 'owner_name',
    width: 100,
    customRender: ({ text }: { text: string }) => text || '未分配'
  },
  {
    title: '业主电话',
    dataIndex: 'owner_phone',
    key: 'owner_phone',
    width: 120,
    customRender: ({ text }: { text: string }) => text || '-'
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
    const res = await houseApi.getHouses({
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

async function loadOwners() {
  const res = await ownerApi.getOwners({ page: 1, pageSize: 100 })
  ownerOptions.value = res.data.list
}

function handleSearch() {
  pagination.value.current = 1
  loadData()
}

function handleAdd() {
  editingId.value = null
  formData.value = {
    building: '',
    unit: '',
    room_number: '',
    area: 0,
    owner_id: null
  }
  loadOwners()
  modalVisible.value = true
}

function handleEdit(record: House) {
  editingId.value = record.id
  formData.value = {
    building: record.building,
    unit: record.unit,
    room_number: record.room_number,
    area: record.area,
    owner_id: record.owner_id || null
  }
  loadOwners()
  modalVisible.value = true
}

async function handleDelete(id: number) {
  await houseApi.deleteHouse(id)
  message.success('删除成功')
  loadData()
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
    if (editingId.value) {
      await houseApi.updateHouse(editingId.value, formData.value)
      message.success('更新成功')
    } else {
      await houseApi.createHouse(formData.value)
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
        placeholder="搜索楼栋/单元/房间号"
        style="width: 300px"
        @keyup.enter="handleSearch"
      >
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Button type="primary" @click="handleSearch">搜索</Button>
      <Button type="primary" :icon="PlusOutlined" @click="handleAdd">
        新增房屋
      </Button>
    </div>
    <Table
      :columns="columns"
      :dataSource="dataSource"
      :pagination="pagination"
      :loading="loading"
      rowKey="id"
      :scroll="{ x: 900 }"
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
            title="确定删除该房屋吗？"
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
      :title="editingId ? '编辑房屋' : '新增房屋'"
      :footer="null"
      width="500px"
    >
      <Form
        ref="formRef"
        :model="formData"
        layout="vertical"
        @finish="handleSubmit"
      >
        <div class="grid grid-cols-2 gap-4">
          <Form.Item
            label="楼栋"
            name="building"
            :rules="[{ required: true, message: '请输入楼栋' }]"
          >
            <Input v-model:value="formData.building" placeholder="如：1号楼" />
          </Form.Item>
          <Form.Item
            label="单元"
            name="unit"
            :rules="[{ required: true, message: '请输入单元' }]"
          >
            <Input v-model:value="formData.unit" placeholder="如：1单元" />
          </Form.Item>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <Form.Item
            label="房间号"
            name="room_number"
            :rules="[{ required: true, message: '请输入房间号' }]"
          >
            <Input v-model:value="formData.room_number" placeholder="如：101" />
          </Form.Item>
          <Form.Item
            label="面积(㎡)"
            name="area"
            :rules="[{ required: true, message: '请输入面积' }]"
          >
            <InputNumber
              v-model:value="formData.area"
              :min="0"
              ::precision="2"
              style="width: 100%"
              placeholder="请输入面积"
            />
          </Form.Item>
        </div>
        <Form.Item label="绑定业主" name="owner_id">
          <Select
            v-model:value="formData.owner_id"
            placeholder="请选择业主（可选）"
            :allowClear="true"
            showSearch
            :filterOption="(input, option) =>
              String(option?.children || "").toLowerCase().includes(input.toLowerCase())
            "
          >
            <Select.Option
              v-for="o in ownerOptions"
              :key="o.id"
              :value="o.id"
            >
              {{ o.name }} ({{ o.phone }})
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
