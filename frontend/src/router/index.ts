import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { message } from 'ant-design-vue'

const OwnerLayout = () => import('@/layouts/OwnerLayout.vue')
const AdminLayout = () => import('@/layouts/AdminLayout.vue')
const Login = () => import('@/pages/Login.vue')
const AdminLogin = () => import('@/pages/AdminLogin.vue')

const OwnerHome = () => import('@/pages/owner/Home.vue')
const OwnerNotices = () => import('@/pages/owner/Notices.vue')
const OwnerNoticeDetail = () => import('@/pages/owner/NoticeDetail.vue')
const OwnerRepairs = () => import('@/pages/owner/Repairs.vue')
const OwnerRepairAdd = () => import('@/pages/owner/RepairAdd.vue')
const OwnerComplaints = () => import('@/pages/owner/Complaints.vue')
const OwnerComplaintAdd = () => import('@/pages/owner/ComplaintAdd.vue')
const OwnerHouse = () => import('@/pages/owner/House.vue')
const OwnerPayments = () => import('@/pages/owner/Payments.vue')

const AdminDashboard = () => import('@/pages/admin/Dashboard.vue')
const AdminOwners = () => import('@/pages/admin/Owners.vue')
const AdminHouses = () => import('@/pages/admin/Houses.vue')
const AdminNotices = () => import('@/pages/admin/Notices.vue')
const AdminRepairs = () => import('@/pages/admin/Repairs.vue')
const AdminComplaints = () => import('@/pages/admin/Complaints.vue')
const AdminPayments = () => import('@/pages/admin/Payments.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: AdminLogin
  },
  {
    path: '/owner',
    component: OwnerLayout,
    meta: { role: 'owner' },
    children: [
      { path: '', redirect: '/owner/home' },
      { path: 'home', name: 'OwnerHome', component: OwnerHome },
      { path: 'notices', name: 'OwnerNotices', component: OwnerNotices },
      { path: 'notices/:id', name: 'OwnerNoticeDetail', component: OwnerNoticeDetail },
      { path: 'repairs', name: 'OwnerRepairs', component: OwnerRepairs },
      { path: 'repairs/add', name: 'OwnerRepairAdd', component: OwnerRepairAdd },
      { path: 'complaints', name: 'OwnerComplaints', component: OwnerComplaints },
      { path: 'complaints/add', name: 'OwnerComplaintAdd', component: OwnerComplaintAdd },
      { path: 'house', name: 'OwnerHouse', component: OwnerHouse },
      { path: 'payments', name: 'OwnerPayments', component: OwnerPayments }
    ]
  },
  {
    path: '/admin',
    component: AdminLayout,
    meta: { role: 'admin' },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', name: 'AdminDashboard', component: AdminDashboard },
      { path: 'owners', name: 'AdminOwners', component: AdminOwners },
      { path: 'houses', name: 'AdminHouses', component: AdminHouses },
      { path: 'notices', name: 'AdminNotices', component: AdminNotices },
      { path: 'repairs', name: 'AdminRepairs', component: AdminRepairs },
      { path: 'complaints', name: 'AdminComplaints', component: AdminComplaints },
      { path: 'payments', name: 'AdminPayments', component: AdminPayments }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const token = userStore.token
  const user = userStore.user

  if (to.path === '/login' || to.path === '/admin/login') {
    if (token && user) {
      if (user.role === 'owner') {
        next('/owner/home')
      } else if (user.role === 'admin') {
        next('/admin/dashboard')
      } else {
        next()
      }
    } else {
      next()
    }
  } else {
    if (!token || !user) {
      message.warning('请先登录')
      if (to.path.startsWith('/admin')) {
        next('/admin/login')
      } else {
        next('/login')
      }
    } else {
      const requiredRole = to.meta.role as string
      if (requiredRole && user.role !== requiredRole) {
        message.error('无权限访问')
        next('/login')
      } else {
        next()
      }
    }
  }
})

export default router
