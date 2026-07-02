<template>
  <q-layout view="hHh LpR fFf">
    <!-- HEADER -->
    <q-header class="app-header" bordered>
      <q-toolbar class="q-px-md">
        <q-btn v-if="showSidebar" flat dense round icon="menu" @click="leftDrawerOpen = !leftDrawerOpen" class="lt-md text-white" />

        <q-toolbar-title class="row items-center no-wrap cursor-pointer" style="max-width: fit-content;" @click="$router.push('/')">
          <q-avatar size="32px" class="q-mr-sm" style="background: white; padding: 2px;">
            <img src="/logo_ut.svg" @error="handleLogoError" v-if="logoValid" />
            <q-icon name="school" color="primary" size="20px" v-else />
          </q-avatar>
          <div>
            <span class="brand-text text-weight-bold" style="color: var(--accent-gold) !important;">LMS</span>
            <span class="brand-sub text-weight-medium gt-xs" style="color: #ffffff !important;"> Universitas Terbuka</span>
            <span class="brand-sub text-weight-medium lt-sm" style="color: #ffffff !important;"> UT</span>
          </div>
        </q-toolbar-title>

        <!-- Udemy-like Category Dropdown & Search Bar for Landing Page -->
        <template v-if="route.path === '/'">


          <q-input
            dense
            outlined
            bg-color="transparent"
            placeholder="Cari kompetensi atau fitur belajar..."
            style="min-width: 250px; max-width: 450px;"
            class="gt-sm q-mx-md header-search-input col"
            v-model="searchQuery"
          >
            <template v-slot:prepend>
              <q-icon name="search" color="white" style="opacity: 0.7;" />
            </template>
          </q-input>

          <div class="gt-sm row items-center q-gutter-md q-mr-md">
            <q-btn flat no-caps label="Fitur" @click="scrollToSection('features')" class="nav-link" />
            <q-btn flat no-caps label="Peran" @click="scrollToSection('roles')" class="nav-link" />
            <q-btn v-if="authStore.isLoggedIn" flat no-caps label="Dashboard" to="/dashboard" class="nav-link text-amber text-weight-bold" />
          </div>
        </template>

        <q-space v-if="route.path !== '/'" />

        <!-- Desktop Nav based on role has been moved to Left Drawer for familiarity -->

        <q-space v-if="route.path !== '/'" />

        <!-- Auth Buttons -->
        <div v-if="!authStore.isLoggedIn" class="row q-gutter-sm">
          <q-btn flat no-caps label="Masuk" to="/login" class="nav-link" />
          <q-btn unelevated no-caps label="Daftar" to="/register" color="amber" text-color="dark" class="btn-signup" />
        </div>

        <div v-else class="row items-center q-gutter-md">
          <q-btn flat round dense icon="notifications" color="white">
            <q-badge color="red" floating>1</q-badge>
          </q-btn>
        </div>
      </q-toolbar>
    </q-header>

    <!-- LEFT DRAWER (Sidebar) -->
    <q-drawer v-if="showSidebar" v-model="leftDrawerOpen" show-if-above :width="280" :breakpoint="1023" bordered class="drawer-bg">
      <div class="drawer-header q-pa-md">
        <div class="row items-center q-mb-sm">
          <q-avatar size="32px" class="q-mr-sm" style="background: white; padding: 2px;">
            <img src="/logo_ut.svg" @error="handleLogoError" v-if="logoValid" />
            <q-icon name="school" color="primary" size="20px" v-else />
          </q-avatar>
          <div>
            <div class="text-weight-bold text-dark text-subtitle1">UT LMS</div>
            <div class="text-grey-7 text-caption" style="font-size: 0.75rem;">Universitas Terbuka</div>
          </div>
        </div>
        <div v-if="authStore.isLoggedIn" class="user-info q-pa-md q-mx-md q-mb-sm">
          <div class="row items-center no-wrap q-gutter-md">
            <q-avatar size="40px" color="amber" text-color="dark" class="shadow-1">
              <span class="text-weight-bold">{{ authStore.userName.charAt(0) }}</span>
            </q-avatar>
            <div class="col overflow-hidden">
              <div class="text-dark text-weight-bold text-subtitle2 ellipsis" style="line-height: 1.2;">{{ authStore.userName }}</div>
              <div class="text-grey-7 text-caption ellipsis q-mb-xs" style="font-size: 0.75rem;">{{ authStore.user?.email }}</div>
              <q-chip :label="authStore.roleLabel" color="primary" text-color="white" size="xs" dense class="text-weight-bold" />
            </div>
          </div>
        </div>
      </div>

      <q-separator />

      <q-list class="q-pa-sm">
        <nav-item icon="home" label="Beranda" to="/" />
        <nav-item v-if="authStore.isLoggedIn" icon="dashboard" label="Dashboard" to="/dashboard" />

        <template v-if="authStore.isPeserta">
          <q-item-label header class="nav-section-label">Pembelajaran</q-item-label>
          <nav-item icon="menu_book" label="Modul Belajar" to="/learning" />
          <nav-item icon="verified" label="Bidang Penilaian" to="/competency" />
          <nav-item icon="folder_open" label="Tugas" to="/tugas" />
          <nav-item icon="quiz" label="Penilaian" to="/assessment" />
          <nav-item icon="analytics" label="Analytics" to="/analytics" />
          <nav-item icon="workspace_premium" label="Sertifikasi" to="/certification" />
          <nav-item icon="badge" label="Portofolio" to="/portfolio" />
        </template>

        <template v-if="authStore.isMentor">
          <q-item-label header class="nav-section-label">Mentor Panel</q-item-label>
          <nav-item icon="people" label="Peserta Saya" to="/mentor/peserta" />
          <nav-item icon="menu_book" label="Kelola Modul" to="/admin/modules" />
          <nav-item icon="analytics" label="Analytics" to="/analytics" />
        </template>

        <template v-if="authStore.isAsesor">
          <q-item-label header class="nav-section-label">Asesor Panel</q-item-label>
          <nav-item icon="fact_check" label="Validasi Tugas" to="/asesor/validation" />
          <nav-item icon="quiz" label="Kelola Penilaian" to="/admin/assessments" />
          <nav-item icon="analytics" label="Analytics" to="/analytics" />
        </template>

        <template v-if="authStore.isSertifikasi">
          <q-item-label header class="nav-section-label">Sertifikasi Panel</q-item-label>
          <nav-item icon="workspace_premium" label="Panel Sertifikasi" to="/sertifikasi/panel" />
          <nav-item icon="analytics" label="Analytics" to="/analytics" />
        </template>

        <template v-if="authStore.isAdmin">
          <q-item-label header class="nav-section-label">Administrasi</q-item-label>
          <nav-item icon="admin_panel_settings" label="Dashboard Admin" to="/admin" />
          <nav-item icon="people" label="Manajemen User" to="/admin/users" />
          <nav-item icon="verified" label="Bidang Penilaian" to="/admin/competency" />
          <nav-item icon="menu_book" label="Modul Belajar" to="/admin/modules" />
          <nav-item icon="quiz" label="Kelola Penilaian" to="/admin/assessments" />
          <nav-item icon="workspace_premium" label="Panel Sertifikasi" to="/sertifikasi/panel" />
          <nav-item icon="analytics" label="Analytics" to="/analytics" />
        </template>

        <q-separator dark class="q-my-sm" v-if="authStore.isLoggedIn" />
        <q-item v-if="authStore.isLoggedIn" clickable @click="handleLogout" class="drawer-item text-negative">
          <q-item-section avatar><q-icon name="logout" color="negative" /></q-item-section>
          <q-item-section>Keluar</q-item-section>
        </q-item>
        <template v-else>
          <nav-item icon="login" label="Masuk" to="/login" />
          <nav-item icon="person_add" label="Daftar" to="/register" />
        </template>
      </q-list>
    </q-drawer>

    <!-- PAGE CONTAINER -->
    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { QItem, QItemSection, QIcon } from 'quasar'

const leftDrawerOpen = ref(false)
const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const searchQuery = ref('')

const showSidebar = computed(() => {
  return authStore.isLoggedIn && !['/', '/login', '/register'].includes(route.path)
})

const logoValid = ref(true)
function handleLogoError() {
  logoValid.value = false
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

function scrollToSection(id) {
  const el = document.getElementById(id)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth' })
  }
}

// NavItem component helper using render function to avoid runtime compilation errors
const NavItem = {
  props: ['icon', 'label', 'to'],
  setup(props) {
    return () => h(
      QItem,
      {
        clickable: true,
        to: props.to,
        exact: true,
        class: 'drawer-item',
        'active-class': 'drawer-item--active'
      },
      {
        default: () => [
          h(QItemSection, { avatar: true }, { default: () => [h(QIcon, { name: props.icon })] }),
          h(QItemSection, null, { default: () => props.label })
        ]
      }
    )
  }
}
</script>

<style scoped>
.app-header {
  background: linear-gradient(90deg, #001489 0%, #000f6b 100%);
  backdrop-filter: blur(20px);
  border-bottom: 1.5px solid rgba(255, 255, 255, 0.08) !important;
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.brand-text {
  font-size: 1.25rem;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #ffd100 0%, #ffa000 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 2px 10px rgba(255, 209, 0, 0.15);
}

.brand-sub {
  font-size: 0.95rem;
  color: #ffffff;
  opacity: 0.9;
  letter-spacing: -0.2px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.9);
  font-weight: 600;
  font-size: 0.9rem;
  letter-spacing: 0.2px;
  border-radius: 10px;
  padding: 6px 14px;
  transition: all 0.25s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.nav-link:hover {
  color: #ffd100;
  background: rgba(255, 209, 0, 0.08);
  transform: translateY(-1px);
}

.btn-signup {
  border-radius: 12px;
  font-weight: 700;
  font-size: 0.9rem;
  padding: 6px 20px;
  background: linear-gradient(135deg, #ffd100 0%, #ffb300 100%) !important;
  color: #001489 !important;
  box-shadow: 0 4px 15px rgba(255, 209, 0, 0.3);
  transition: all 0.25s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.btn-signup:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(255, 209, 0, 0.45);
}

.drawer-bg {
  background: #ffffff;
}

.drawer-header {
  background: #f8fafc;
}

.user-info {
  background: #f8fafc;
  border: 1px solid rgba(0, 20, 137, 0.08);
  border-radius: 12px;
}

.drawer-bg :deep(.drawer-item) {
  color: var(--text-primary);
  border-radius: 12px;
  margin: 4px 12px;
  font-weight: 500;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.drawer-bg :deep(.drawer-item:hover) {
  background: rgba(0, 20, 137, 0.04);
  color: var(--primary-mid);
  transform: translateX(4px);
}

.drawer-bg :deep(.drawer-item--active) {
  background: var(--primary-mid);
  color: #ffffff !important;
  box-shadow: 0 4px 12px rgba(0, 20, 137, 0.2);
}

.drawer-bg :deep(.drawer-item--active .q-icon) {
  color: #ffffff !important;
}

.nav-section-label {
  color: var(--text-secondary) !important;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  padding-top: 16px;
}

/* Udemy-like Search Styling */
.header-search-input :deep(.q-field__control) {
  border-radius: 30px;
  background: rgba(255, 255, 255, 0.12) !important;
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
  transition: all 0.3s ease;
  padding: 0 16px;
}
.header-search-input :deep(.q-field__control:hover) {
  background: rgba(255, 255, 255, 0.2) !important;
  border-color: rgba(255, 255, 255, 0.4);
}
.header-search-input :deep(.q-field__control--focused) {
  background: rgba(255, 255, 255, 0.25) !important;
  border-color: #ffffff;
}
.header-search-input :deep(.q-field__native) {
  color: white !important;
}
.header-search-input :deep(.q-placeholder) {
  color: rgba(255, 255, 255, 0.6) !important;
}
</style>
