<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Descriptions, Spin, Empty } from 'ant-design-vue'
import { ownerApi } from '@/api'
import { useUserStore } from '@/stores/user'

import type { Complaint, House, Notice, Owner, Payment, Repair, TableProps } from '@/types'

const userStore = useUserStore()
const loading = ref(false)
const house = ref<House | null>(null)

async function loadData() {
  loading.value = true
  try {
    const res = await ownerApi.getOwnerHouse()
    house.value = res.data
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <Card title="我的房屋" class="shadow-sm max-w-3xl mx-auto">
    <Spin :spinning="loading">
      <div v-if="house">
        <Descriptions bordered :column="2">
          <Descriptions.Item label="业主姓名">
            {{ userStore.user?.name }}
          </Descriptions.Item>
          <Descriptions.Item label="联系电话">
            {{ userStore.user?.phone }}
          </Descriptions.Item>
          <Descriptions.Item label="楼栋">
            {{ house.building }}
          </Descriptions.Item>
          <Descriptions.Item label="单元">
            {{ house.unit }}
          </Descriptions.Item>
          <Descriptions.Item label="房间号">
            {{ house.room_number }}
          </Descriptions.Item>
          <Descriptions.Item label="建筑面积">
            {{ house.area }} ㎡
          </Descriptions.Item>
          <Descriptions.Item label="房屋位置" :span="2">
            {{ house.building }}{{ house.unit }}{{ house.room_number }}
          </Descriptions.Item>
        </Descriptions>
      </div>
      <Empty v-else description="暂无房屋信息" />
    </Spin>
  </Card>
</template>
