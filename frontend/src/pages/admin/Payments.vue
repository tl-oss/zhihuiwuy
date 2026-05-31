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
  InputNumber,
  DatePicker,
  message,
  Popconfirm,
  Tag,
  Descriptions,
  Statistic,
  Row,
  Col
} from 'ant-design-vue'
import { statusMap } from '@/types'
import type { Payment, Owner } from '@/types'
import { SearchOutlined, PlusOutlined, EyeOutlined, CheckCircleOutlined } from '@ant-design/icons-vue'
import { paymentApi, ownerApi } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const keyword = ref('')
const statusFilter = ref<string | undefined>(undefined)
const dataSource = ref<Payment[]>([])
const ownerOptions = ref<Owner[]>([])
const detailVisible = ref(false)
const modalVisible = ref(false)
const editingId = ref<number | null>(null)
const currentRecord = ref<Payment | null>(null)
const formRef = ref()

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const totalUnpaid = ref(0)
const totalPaid = ref(0)

const formData = ref({
  owner_id: null as number | null,
  type: 'property',
  amount: 0,
  billing_month: dayjs().format('YYYY-MM'),
  status: 'unpaid' as const
})

const columns: TableProps['columns'] = [
  {
    title: '业主',
    dataIndex: 'owner_name',
    key: 'owner_name',
    width: 100
  },
  {
    title: '房屋',
    key: 'house',
    width: 140,
    customRender: ({ record }: { record: Payment }) => {
      if (record.building && record.unit && record.room_number) {
        return `${record.building}${record.unit}${record.room_number}`
      }
      return '-'
    }
  },
  {
    title: '费用类型',
    dataIndex: 'type',
    key: 'type',
    width: 120
  },
  {
    title: '金额(元)',
    dataIndex: 'amount',
    key: 'amount',
    width: 100
  },
  {
    title: '账期',
    dataIndex: 'billing_month',
    key: 'billing_month',
    width: 100
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    width: 100
  },
  {
    title: '生成时间',
    dataIndex: 'create_time',
    key: 'create_time',
    width: 180
  },
  {
    title: '操作',
    key: 'action',
    width: 240,
    fixed: 'right'
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await paymentApi.getPayments({
      page: pagination.value.current,
      pageSize: pagination.value.pageSize,
      keyword: keyword.value,
      status: statusFilter.value
    })
    dataSource.value = res.data.list
    pagination.value.total = res.data.total

    let unpaid = 0
    let paid = 0
    dataSource.value.forEach(item => {
      if (item.status === 'unpaid') {
        unpaid += item.amount
      } else {
        paid += item.amount
      }
    })
    totalUnpaid.value = unpaid
    totalPaid.value = paid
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

function handleStatusChange(value: string | undefined) {
  statusFilter.value = value
  handleSearch()
}

function handleAdd() {
  editingId.value = null
  formData.value = {
    owner_id: null,
    type: 'property',
    amount: 0,
    billing_month: dayjs().format('YYYY-MM'),
    status: 'unpaid' as const
  }
  loadOwners()
  modalVisible.value = true
}

function handleEdit(record: Payment) {
  editingId.value = record.id
  formData.value = {
    owner_id: record.owner_id,
    type: record.type,
    amount: record.amount,
    billing_month: record.billing_month,
    status: record.status
  }
  loadOwners()
  modalVisible.value = true
}

function handleView(record: Payment) {
  currentRecord.value = record
  detailVisible.value = true
}

async function handleMarkPaid(id: number) {
  await paymentApi.markPaid(id)
  message.success('已标记为已缴费')
  loadData()
}

async function handleDelete(id: number) {
  await paymentApi.deletePayment(id)
  message.success('删除成功')
  loadData()
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
    if (editingId.value) {
      await paymentApi.updatePayment(editingId.value, formData.value)
      message.success('更新成功')
    } else {
      await paymentApi.createPayment(formData.value)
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

const statusOptions = [
  { value: 'unpaid', label: '未缴费' },
  { value: 'paid', label: '已缴费' }
]

const typeMap: Record<string, { color: string; text: string }> = {
  property: { color: 'blue', text: '物业费' },
  water: { color: 'cyan', text: '水费' },
  electricity: { color: 'orange', text: '电费' },
  gas: { color: 'purple', text: '燃气费' },
  maintenance: { color: 'green', text: '维修费' },
  other: { color: 'default', text: '其他' }
}

const typeOptions = [
  { value: 'property', label: '物业费' },
  { value: 'water', label: '水费' },
  { value: 'electricity', label: '电费' },
  { value: 'gas', label: '燃气费' },
  { value: 'maintenance', label: '维修费' },
  { value: 'other', label: '其他' }
]

onMounted(() => {
  loadData()
})
</script>

<template>
  <Card class="shadow-sm">
    <Row :gutter="[16, 16]" class="mb-4">
      <Col :xs="12" :md="6">
        <Card size="small" class="shadow-sm">
          <Statistic
            title="待收金额"
            :value="totalUnpaid"
            :precision="2"
            prefix="¥"
            :valueStyle="{ color: '#f5222d' }"
          />
        </Card>
      </Col>
      <Col :xs="12" :md="6">
        <Card size="small" class="shadow-sm">
          <Statistic
            title="已收金额"
            :value="totalPaid"
            :precision="2"
            prefix="¥"
            :valueStyle="{ color: '#52c41a' }"
          />
        </Card>
      </Col>
    </Row>

    <div class="mb-4 flex gap-4 flex-wrap">
      <Input
        v-model:value="keyword"
        placeholder="搜索业主姓名"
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
      <Button type="primary" :icon="PlusOutlined" @click="handleAdd">
        新增账单
      </Button>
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
        <template v-else-if="column.key === 'amount'">
          ¥ {{ record.amount.toFixed(2) }}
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
            v-if="record.status === 'unpaid'"
            type="link"
            size="small"
            :icon="CheckCircleOutlined"
            @click="handleMarkPaid(record.id)"
          >
            标记已缴
          </Button>
          <Button
            type="link"
            size="small"
            @click="handleEdit(record)"
          >
            编辑
          </Button>
          <Popconfirm
            title="确定删除该缴费记录吗？"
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
      title="缴费详情"
      :footer="null"
      width="500px"
    >
      <Descriptions v-if="currentRecord" :column="1" bordered size="small">
        <Descriptions.Item label="业主">{{ currentRecord.owner_name }}</Descriptions.Item>
        <Descriptions.Item label="房屋">
          {{ currentRecord.building }}{{ currentRecord.unit }}{{ currentRecord.room_number }}
        </Descriptions.Item>
        <Descriptions.Item label="费用类型">
          <Tag :color="typeMap[currentRecord.type]?.color || 'default'">
            {{ typeMap[currentRecord.type]?.text || currentRecord.type }}
          </Tag>
        </Descriptions.Item>
        <Descriptions.Item label="金额">¥ {{ currentRecord.amount.toFixed(2) }}</Descriptions.Item>
        <Descriptions.Item label="账期">{{ currentRecord.billing_month }}</Descriptions.Item>
        <Descriptions.Item label="状态">
          <a-tag :color="statusMap[currentRecord.status].color">
            {{ statusMap[currentRecord.status].text }}
          </a-tag>
        </Descriptions.Item>
        <Descriptions.Item label="生成时间">{{ currentRecord.create_time }}</Descriptions.Item>
        <Descriptions.Item label="缴费时间" v-if="currentRecord.payment_time">
          {{ currentRecord.payment_time }}
        </Descriptions.Item>
      </Descriptions>
      <div class="mt-4 text-right">
        <Button @click="detailVisible = false">关闭</Button>
      </div>
    </Modal>

    <Modal
      v-model:open="modalVisible"
      :title="editingId ? '编辑账单' : '新增账单'"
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
          label="业主"
          name="owner_id"
          :rules="[{ required: true, message: '请选择业主' }]"
        >
          <Select
            v-model:value="formData.owner_id"
            placeholder="请选择业主"
            showSearch
            :filter-option="(input: string, option: any) => String(option?.children || '').toLowerCase().includes(input.toLowerCase())"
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
        <div class="grid grid-cols-2 gap-4">
          <Form.Item
            label="费用类型"
            name="type"
            :rules="[{ required: true, message: '请选择费用类型' }]"
          >
            <Select v-model:value="formData.type" placeholder="请选择">
              <Select.Option
                v-for="t in typeOptions"
                :key="t.value"
                :value="t.value"
              >
                {{ t.label }}
              </Select.Option>
            </Select>
          </Form.Item>
          <Form.Item
            label="金额(元)"
            name="amount"
            :rules="[{ required: true, message: '请输入金额' }]"
          >
            <InputNumber
              v-model:value="formData.amount"
              :min="0"
              ::precision="2"
              style="width: 100%"
              placeholder="请输入金额"
            />
          </Form.Item>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <Form.Item
            label="账期"
            name="billing_month"
            :rules="[{ required: true, message: '请选择账期' }]"
          >
            <DatePicker
              v-model:value="formData.billing_month"
              picker="month"
              style="width: 100%"
              valueFormat="YYYY-MM"
            />
          </Form.Item>
          <Form.Item
            label="状态"
            name="status"
            :rules="[{ required: true, message: '请选择状态' }]"
          >
            <Select v-model:value="formData.status" placeholder="请选择">
              <Select.Option value="unpaid">未缴费</Select.Option>
              <Select.Option value="paid">已缴费</Select.Option>
            </Select>
          </Form.Item>
        </div>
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
