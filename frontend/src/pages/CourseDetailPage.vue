<template>
  <q-page class="q-pa-lg" style="max-width: 1000px; margin: 0 auto;">
    <div v-if="loading" class="flex flex-center q-py-xl">
      <q-spinner-dots size="50px" color="amber" />
    </div>

    <div v-else-if="course" class="animate-fade-in">
      <!-- Back Button -->
      <q-btn flat no-caps icon="arrow_back" label="Kembali" color="grey" @click="$router.back()" class="q-mb-md" />

      <!-- Course Header -->
      <div class="glass-card q-pa-lg q-mb-lg">
        <div class="row q-gutter-lg">
          <div class="col-12 col-md-4">
            <img :src="course.thumbnail || defaultImg" style="width: 100%; border-radius: 12px; height: 220px; object-fit: cover;" />
          </div>
          <div class="col-12 col-md">
            <div class="row items-center q-gutter-sm q-mb-sm">
              <span class="difficulty-badge" :class="`badge-${course.difficulty}`">{{ course.difficulty }}</span>
              <span v-if="course.category" class="text-caption" style="color: var(--text-secondary);">{{ course.category }}</span>
            </div>
            <h1 class="text-h4 text-weight-bold q-mb-sm" style="color: var(--text-primary);">{{ course.title }}</h1>
            <p class="text-body1 q-mb-md" style="color: var(--text-secondary); line-height: 1.6;">{{ course.description }}</p>

            <div class="row q-gutter-md q-mb-md">
              <div class="row items-center q-gutter-xs">
                <q-avatar size="28px" color="primary" text-color="white">
                  <span style="font-size: 11px;">{{ course.instructor?.full_name?.charAt(0) }}</span>
                </q-avatar>
                <span style="color: var(--text-primary);">{{ course.instructor?.full_name }}</span>
              </div>
              <q-chip icon="people" :label="`${course.enrolled_count} students`" dense color="dark" text-color="grey" />
              <q-chip icon="library_books" :label="`${course.module_count} modules`" dense color="dark" text-color="grey" />
            </div>

            <q-btn v-if="!isEnrolled && authStore.isLoggedIn" class="btn-gradient" no-caps icon="add"
                   label="Enroll Sekarang" @click="handleEnroll" :loading="enrolling" />
            <q-chip v-else-if="isEnrolled" color="green" text-color="white" icon="check_circle" label="Enrolled" />
            <q-btn v-else flat no-caps label="Login untuk Enroll" color="amber" to="/login" />
          </div>
        </div>
      </div>

      <!-- Modules -->
      <div class="q-mb-lg">
        <h2 class="text-h5 text-weight-bold q-mb-md" style="color: var(--text-primary);">
          <q-icon name="view_module" class="q-mr-sm" color="amber" />
          Modul Pembelajaran
        </h2>

        <q-list class="q-gutter-sm">
          <q-expansion-item v-for="(mod, i) in modules" :key="mod.id"
                            :label="mod.title"
                            :caption="`${mod.assessment_count} assessment(s)`"
                            icon="folder_open"
                            header-class="glass-card q-mb-xs"
                            style="border-radius: 12px; overflow: hidden;"
                            dark expand-icon-class="text-amber">
            <template v-slot:header>
              <q-item-section avatar>
                <q-avatar color="amber" text-color="dark" size="36px">{{ i + 1 }}</q-avatar>
              </q-item-section>
              <q-item-section>
                <q-item-label style="color: var(--text-primary); font-weight: 600;">{{ mod.title }}</q-item-label>
                <q-item-label caption style="color: var(--text-secondary);">{{ mod.assessment_count }} assessment(s)</q-item-label>
              </q-item-section>
            </template>

            <div class="q-pa-md" style="background: var(--surface-elevated); border-radius: 0 0 12px 12px;">
              <p v-if="mod.content" class="q-mb-md" style="color: var(--text-secondary); line-height: 1.6;">{{ mod.content }}</p>

              <!-- Assessments in module -->
              <div v-if="mod.assessments && mod.assessments.length > 0">
                <div v-for="assessment in mod.assessments" :key="assessment.id" class="glass-card q-pa-md q-mb-sm">
                  <div class="row items-center justify-between">
                    <div>
                      <div class="row items-center q-gutter-sm">
                        <q-icon name="quiz" color="amber" size="24px" />
                        <span class="text-weight-bold" style="color: var(--text-primary);">{{ assessment.title }}</span>
                      </div>
                      <div class="row q-gutter-md q-mt-xs">
                        <span class="text-caption" style="color: var(--text-secondary);">
                          <q-icon name="timer" size="14px" /> {{ assessment.time_limit_minutes }} menit
                        </span>
                        <span class="text-caption" style="color: var(--text-secondary);">
                          <q-icon name="emoji_events" size="14px" /> Passing: {{ assessment.passing_score }}%
                        </span>
                        <span class="text-caption" style="color: var(--text-secondary);">
                          <q-icon name="help" size="14px" /> {{ assessment.question_count }} soal
                        </span>
                      </div>
                    </div>
                    <q-btn v-if="isEnrolled" unelevated no-caps color="amber" text-color="dark" label="Mulai"
                           icon="play_arrow" size="sm" @click="startAssessment(assessment.id)" />
                  </div>
                </div>
              </div>
              <div v-else class="text-center q-py-md">
                <q-icon name="quiz" size="32px" color="grey-7" />
                <p class="text-caption q-mt-sm" style="color: var(--text-secondary);">Belum ada assessment</p>
              </div>
            </div>
          </q-expansion-item>
        </q-list>

        <div v-if="modules.length === 0" class="text-center q-py-xl glass-card">
          <q-icon name="folder_off" size="64px" color="grey-7" />
          <p class="text-h6 q-mt-md" style="color: var(--text-secondary);">Belum ada modul</p>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from '@/stores/auth'
import { api } from '@/boot/axios'

const route = useRoute()
const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()

const course = ref(null)
const modules = ref([])
const loading = ref(true)
const enrolling = ref(false)
const isEnrolled = ref(false)
const defaultImg = 'https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=400'

async function loadCourse() {
  try {
    const { data } = await api.get(`/api/courses/${route.params.id}`)
    course.value = data

    const modRes = await api.get(`/api/courses/${route.params.id}/modules`)
    // Load assessments for each module
    for (const mod of modRes.data) {
      try {
        const assRes = await api.get(`/api/modules/${mod.id}/assessments`)
        mod.assessments = assRes.data
      } catch {
        mod.assessments = []
      }
    }
    modules.value = modRes.data

    if (authStore.isLoggedIn) {
      try {
        const { data: enrollment } = await api.get(`/api/courses/${route.params.id}/enrollment-status`)
        isEnrolled.value = enrollment.enrolled
      } catch { /* ignore */ }
    }
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Failed to load course' })
  } finally {
    loading.value = false
  }
}

async function handleEnroll() {
  enrolling.value = true
  try {
    await api.post(`/api/courses/${route.params.id}/enroll`)
    isEnrolled.value = true
    $q.notify({ type: 'positive', message: 'Berhasil enroll!', icon: 'check_circle' })
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal enroll' })
  } finally {
    enrolling.value = false
  }
}

function startAssessment(assessmentId) {
  router.push(`/assessment/${assessmentId}`)
}

onMounted(loadCourse)
</script>
