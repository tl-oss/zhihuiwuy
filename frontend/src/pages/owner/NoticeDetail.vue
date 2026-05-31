<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Card, Button, Spin } from 'ant-design-vue'
import { ArrowLeftOutlined } from '@ant-design/icons-vue'
import { noticeApi } from '@/api'

import type { Complaint, House, Notice, Owner, Payment, Repair, TableProps } from '@/types'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const notice = ref<Notice | null>(null)

async function loadData() {
  loading.value = true
  try {
    const id = parseInt(route.params.id as string)
    const res = await noticeApi.getNotice(id)
    notice.value = res.data
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <Card class="shadow-sm">
    <template #title>
      <div class="flex items-center gap-3">
        <Button type="text" :icon="ArrowLeftOutlined" @click="router.back()" />
        <span>通知详情</span>
      </div>
    </template>
    <Spin :spinning="loading">
      <div v-if="notice" class="py-4">
        <h1 class="text-2xl font-bold mb-4">{{ notice.title }}</h1>
        <div class="text-gray-500 mb-6 flex gap-4">
          <span>发布人：{{ notice.publisher }}</span>
          <span>发布时间：{{ notice.publish_time }}</span>
        </div>
        <div class="prose max-w-none" style="white-space: pre-wrap; line-height: 2;">
          {{ notice.content }}
        </div>
      </div>
    </Spin>
  </Card>
</template>
