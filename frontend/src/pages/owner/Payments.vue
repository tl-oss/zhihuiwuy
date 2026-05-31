<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Table, Button, Select, Tag, Statistic, Row, Col } from 'ant-design-vue'
import { ownerApi } from '@/api'
import { statusMap } from '@/types'
import type { Payment, TableProps } from '@/types'

const loading = ref(false)
const status = ref('')
const dataSource = ref<Payment[]>([])
const totalUnpaid = ref(0)
const totalPaid = ref(0)

const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showTotal: (total: number) => `共 ${total} 条`
})

const columns: TableProps['columns'] = [
  {
    title: '费用类型',
    dataIndex: 'type',
    key: 'type',
    width: 120
  },
  {
    title: '金额',
    dataIndex: 'amount',
    key: 'amount',
    width: 120,
    customRender: ({ text }: { text: number }) => `¥ ${text.toFixed(2)}`
  },
  {
    title: '账期',
    key: 'period',
    width: 120,
    dataIndex: 'billing_month'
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
    title: '缴费时间',
    dataIndex: 'payment_time',
    key: 'payment_time',
    width: 180
  }
]

async function loadData() {
  loading.value = true
  try {
    const res = await ownerApi.getOwnerPayments({
      page: pagination.value.current,
      pageSize: pagination.value.pageSize,
      status: status.value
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
  } catch (e) {
    console.error('加载缴费记录失败:', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.value.current = 1
  loadData()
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
  <div class="space-y-4">
    <Row :gutter="[16, 16]">
      <Col :xs="12" :sm="8">
        <Card class="shadow-sm">
          <Statistic
            title="待缴费用"
            :value="totalUnpaid"
            :precision="2"
            prefix="¥"
            :valueStyle="{ color: '#f5222d' }"
          />
        </Card>
      </Col>
      <Col :xs="12" :sm="8">
        <Card class="shadow-sm">
          <Statistic
            title="已缴费用"
            :value="totalPaid"
            :precision="2"
            prefix="¥"
            :valueStyle="{ color: '#52c41a' }"
          />
        </Card>
      </Col>
      <Col :xs="12" :sm="8">
        <Card class="shadow-sm">
          <Statistic
            title="记录总数"
            :value="pagination.total"
            :valueStyle="{ color: '#1890ff' }"
          />
        </Card>
      </Col>
    </Row>

    <Card class="shadow-sm">
      <div class="mb-4 flex gap-4 flex-wrap">
        <Select
          v-model:value="status"
          placeholder="选择状态"
          style="width: 160px"
          :allowClear="true"
          @change="handleSearch"
        >
          <Select.Option value="unpaid">未缴费</Select.Option>
          <Select.Option value="paid">已缴费</Select.Option>
        </Select>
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
            <Tag :color="statusMap[record.status].color">
              {{ statusMap[record.status].text }}
            </Tag>
          </template>
          <template v-else-if="column.key === 'payment_time'">
            {{ record.payment_time || '-' }}
          </template>
        </template>
      </Table>
    </Card>
  </div>
</template>
