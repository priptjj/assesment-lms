<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position">
      <!-- Welcome Header -->
      <div class="page-header q-mb-xl animate-fade-in-up">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <div class="header-icon-box bg-amber-1 text-amber">
              <q-icon name="quiz" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Asesmen Kompetensi
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Ikuti asesmen untuk mengukur dan meningkatkan level kompetensi Anda
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- My Recommendations -->
      <div v-if="recommendations.length" class="q-mb-xl animate-fade-in-up" style="animation-delay: 0.1s;">
        <div class="section-title text-dark q-mb-md">
          <q-icon name="lightbulb" class="q-mr-sm" color="amber" size="20px" />
          Rekomendasi untuk Anda
        </div>
        <div class="row q-col-gutter-lg">
          <div v-for="rec in recommendations.slice(0,3)" :key="rec.id" class="col-12 col-sm-4">
            <q-card class="rec-card content-card" :class="`rec-${rec.recommendation_type}`" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-start no-wrap q-gutter-md">
                  <div class="rec-icon-wrapper" :class="`bg-${recColor(rec.recommendation_type)}-1 text-${recColor(rec.recommendation_type)}`">
                    <q-icon :name="recIcon(rec.recommendation_type)" size="24px" />
                  </div>
                  <div class="col">
                    <div class="text-dark text-subtitle2 text-weight-bold q-mb-xs">{{ rec.title }}</div>
                    <div class="text-grey-7 text-caption font-medium">{{ rec.description?.slice(0, 80) }}...</div>
                  </div>
                </div>
              </q-card-section>
              <q-card-actions class="q-pt-none q-px-lg q-pb-lg justify-end">
                <q-btn v-if="rec.recommendation_type === 'reassessment' && rec.assessment_id"
                  unelevated no-caps size="sm" color="purple" text-color="white" label="Mulai Asesmen"
                  class="q-px-md text-weight-bold rounded-borders shadow-1"
                  @click="startAssessment(rec.assessment_id)" />
                <q-btn v-if="rec.recommendation_type === 'remediation' && rec.module_id"
                  unelevated no-caps size="sm" color="blue" text-color="white" label="Pelajari Modul"
                  class="q-px-md text-weight-bold rounded-borders shadow-1"
                  :to="`/learning/modules/${rec.module_id}`" />
                <q-btn flat no-caps size="sm" color="grey-6" label="Selesai"
                  class="q-ml-sm text-weight-bold"
                  @click="completeRec(rec.id)" />
              </q-card-actions>
            </q-card>
          </div>
        </div>
      </div>

      <!-- Domain Filter -->
      <div class="row q-col-gutter-lg q-mb-xl animate-fade-in-up" style="animation-delay: 0.2s;">
        <div class="col-12 col-sm-4">
          <q-select
            v-model="filterDomain"
            :options="domainOptions"
            emit-value
            map-options
            clearable
            label="Filter Domain"
            outlined
            dense
            bg-color="white"
            @update:model-value="loadAssessments"
            class="modern-select"
          />
        </div>
        <div class="col-12 col-sm-4">
          <q-select
            v-model="filterType"
            :options="typeOptions"
            emit-value
            map-options
            clearable
            label="Tipe Asesmen"
            outlined
            dense
            bg-color="white"
            @update:model-value="loadAssessments"
            class="modern-select"
          />
        </div>
      </div>

      <!-- Assessments -->
      <div v-if="loading" class="row q-col-gutter-lg animate-fade-in-up" style="animation-delay: 0.3s;">
        <div class="col-12 col-sm-6 col-md-4" v-for="i in 3" :key="i">
          <q-card class="content-card q-pa-md">
            <q-card-section>
              <q-skeleton type="text" height="24px" class="q-mb-md" />
              <q-skeleton type="text" width="60%" height="16px" class="q-mb-lg" />
              <q-skeleton type="rect" height="40px" style="border-radius: 8px;" />
            </q-card-section>
          </q-card>
        </div>
      </div>

      <div v-else class="row q-col-gutter-lg animate-fade-in-up" style="animation-delay: 0.3s;">
        <div v-for="assessment in assessments" :key="assessment.id" class="col-12 col-sm-6 col-md-4">
          <q-card class="assessment-card content-card" flat>
            <q-card-section class="q-pa-lg">
              <div class="row items-center q-gutter-xs q-mb-md">
                <q-chip
                  :label="assessmentTypeLabel(assessment.assessment_type)"
                  :color="assessmentTypeColor(assessment.assessment_type)"
                  text-color="white"
                  size="xs"
                  class="text-weight-bold"
                />
                <q-chip
                  v-if="assessment.target_level"
                  :label="`Target L${assessment.target_level}`"
                  color="amber"
                  text-color="dark"
                  size="xs"
                  class="text-weight-bold"
                />
              </div>
              <div class="text-subtitle1 text-weight-bold text-dark q-mb-sm leading-snug">{{ assessment.title }}</div>
              <div class="text-caption text-grey-7 font-medium line-clamp-2" style="min-height: 40px;">
                {{ assessment.description }}
              </div>
            </q-card-section>

            <q-card-section class="q-px-lg q-pb-md q-pt-none">
              <div class="row q-col-gutter-xs">
                <div class="col-auto">
                  <q-chip icon="help_outline" :label="`${assessment.question_count} Soal`"
                    color="grey-2" text-color="grey-8" size="sm" class="text-weight-medium" />
                </div>
                <div class="col-auto">
                  <q-chip icon="schedule" :label="`${assessment.time_limit_minutes} Menit`"
                    color="grey-2" text-color="grey-8" size="sm" class="text-weight-medium" />
                </div>
                <div class="col-auto">
                  <q-chip icon="score" :label="`KKM ${assessment.passing_score}%`"
                    color="grey-2" text-color="grey-8" size="sm" class="text-weight-medium" />
                </div>
              </div>
            </q-card-section>

            <!-- Last attempt result -->
            <q-card-section v-if="getLastAttempt(assessment.id)" class="q-px-lg q-pb-md q-pt-none">
              <div class="last-attempt q-pa-sm rounded-borders row items-center justify-between">
                <div class="text-grey-7 text-caption font-medium flex items-center">
                  <q-icon name="history" size="16px" class="q-mr-xs" color="grey-6" />
                  Percobaan terakhir:
                </div>
                <div>
                  <q-chip
                    :label="`${Math.round(getLastAttempt(assessment.id).percentage)}%`"
                    :color="getLastAttempt(assessment.id).passed ? 'positive' : 'negative'"
                    text-color="white"
                    size="xs"
                    class="text-weight-bold"
                  />
                  <span v-if="getLastAttempt(assessment.id).achieved_level" class="text-dark text-caption text-weight-bold q-ml-xs">
                    → L{{ getLastAttempt(assessment.id).achieved_level }}
                  </span>
                </div>
              </div>
            </q-card-section>

            <q-card-actions class="q-px-lg q-pb-lg q-pt-none">
              <q-btn
                unelevated
                no-caps
                color="amber"
                text-color="dark"
                :label="getLastAttempt(assessment.id) ? 'Coba Lagi' : 'Mulai Asesmen'"
                icon="play_arrow"
                class="full-width text-weight-bold shadow-2 q-py-sm"
                style="border-radius: 12px;"
                @click="startAssessment(assessment.id)"
              />
            </q-card-actions>
          </q-card>
        </div>

        <div v-if="!assessments.length" class="col-12 text-center q-pa-xl">
          <q-icon name="quiz" size="64px" color="grey-4" class="q-mb-md" />
          <div class="text-h6 text-grey-7">Tidak ada asesmen tersedia</div>
          <p class="text-grey-5 q-mt-sm">Saat ini belum ada modul ujian asesmen yang sesuai dengan filter Anda.</p>
        </div>
      </div>

      <!-- My Attempts History -->
      <div v-if="myAttempts.length" class="q-mt-xl animate-fade-in-up" style="animation-delay: 0.4s;">
        <div class="section-title text-dark q-mb-md">
          <q-icon name="history" class="q-mr-sm" color="amber" size="20px" />
          Riwayat Asesmen Saya
        </div>
        <q-card class="content-card table-card overflow-hidden" flat>
          <q-table
            :rows="myAttempts"
            :columns="attemptColumns"
            row-key="id"
            flat
            :rows-per-page-options="[10, 20]"
            class="modern-table"
            :grid="$q.screen.lt.sm"
          >
            <template #body-cell-passed="props">
              <q-td :props="props">
                <q-chip
                  :label="props.value ? 'Lulus' : 'Tidak Lulus'"
                  :color="props.value ? 'green-1' : 'red-1'"
                  :text-color="props.value ? 'green-8' : 'red-8'"
                  size="sm"
                  class="text-weight-bold"
                />
              </q-td>
            </template>
            <template #body-cell-percentage="props">
              <q-td :props="props">
                <div class="row items-center q-gutter-sm no-wrap">
                  <q-linear-progress
                    :value="props.value/100"
                    :color="props.row.passed ? 'positive' : 'negative'"
                    size="6px"
                    style="width: 80px"
                    rounded
                    class="level-progress"
                  />
                  <span class="text-weight-bold text-dark">{{ Math.round(props.value) }}%</span>
                </div>
              </q-td>
            </template>
            <template #body-cell-achieved_level="props">
              <q-td :props="props">
                <q-chip
                  v-if="props.value"
                  :label="`Level ${props.value}`"
                  :color="levelColor(props.value)"
                  text-color="white"
                  size="sm"
                  class="text-weight-bold"
                />
                <span v-else class="text-grey-5">-</span>
              </q-td>
            </template>

            <template v-slot:item="props">
              <div class="q-pa-sm col-xs-12 col-sm-6 grid-style-transition">
                <q-card class="content-card q-pa-md flat bordered" style="border-radius: 16px; border: 1px solid rgba(0, 0, 0, 0.06); box-shadow: 0 4px 15px rgba(0,0,0,0.02); background: white;">
                  <q-card-section class="q-pa-none">
                    <div class="row items-center justify-between q-mb-sm">
                      <span class="text-caption text-grey-7 text-weight-bold">ID Asesmen: {{ props.row.assessment_id }}</span>
                      <q-chip
                        :label="props.row.passed ? 'Lulus' : 'Tidak Lulus'"
                        :color="props.row.passed ? 'green-1' : 'red-1'"
                        :text-color="props.row.passed ? 'green-8' : 'red-8'"
                        size="xs"
                        class="text-weight-bold no-margin"
                      />
                    </div>
                    <q-separator class="q-mb-sm" style="opacity: 0.5;" />
                    <div class="row items-center justify-between q-mb-sm">
                      <span class="text-caption text-grey-6 font-medium">Skor:</span>
                      <div class="row items-center q-gutter-xs no-wrap">
                        <q-linear-progress
                          :value="props.row.percentage/100"
                          :color="props.row.passed ? 'positive' : 'negative'"
                          size="6px"
                          style="width: 70px"
                          rounded
                          class="level-progress"
                        />
                        <span class="text-weight-bold text-dark text-caption">{{ Math.round(props.row.percentage) }}%</span>
                      </div>
                    </div>
                    <div class="row items-center justify-between q-mb-sm">
                      <span class="text-caption text-grey-6 font-medium">Level Dicapai:</span>
                      <q-chip
                        v-if="props.row.achieved_level"
                        :label="`Level ${props.row.achieved_level}`"
                        :color="levelColor(props.row.achieved_level)"
                        text-color="white"
                        size="xs"
                        class="text-weight-bold no-margin"
                      />
                      <span v-else class="text-grey-5">-</span>
                    </div>
                    <div class="row items-center justify-between">
                      <span class="text-caption text-grey-6 font-medium">Tanggal:</span>
                      <span class="text-dark text-caption font-medium">
                        {{ props.row.completed_at ? new Date(props.row.completed_at).toLocaleDateString('id-ID') : '-' }}
                      </span>
                    </div>
                  </q-card-section>
                </q-card>
              </div>
            </template>
          </q-table>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'

const router = useRouter()
const route = useRoute()
const $q = useQuasar()
const loading = ref(false)
const assessments = ref([])
const myAttempts = ref([])
const recommendations = ref([])
const domains = ref([])
const filterDomain = ref(route.query.domain ? parseInt(route.query.domain) : null)
const filterType = ref(null)

const domainOptions = computed(() => domains.value.map(d => ({ label: d.name, value: d.id })))
const typeOptions = [
  { label: 'Diagnostik', value: 'diagnostic' },
  { label: 'Formatif', value: 'formative' },
  { label: 'Sumatif', value: 'summative' }
]

const attemptColumns = [
  { name: 'assessment_id', label: 'ID Asesmen', field: 'assessment_id', align: 'left' },
  { name: 'percentage', label: 'Skor', field: 'percentage', align: 'left' },
  { name: 'passed', label: 'Status', field: 'passed', align: 'center' },
  { name: 'achieved_level', label: 'Level Dicapai', field: 'achieved_level', align: 'center' },
  { name: 'completed_at', label: 'Tanggal', field: 'completed_at', format: v => v ? new Date(v).toLocaleDateString('id-ID') : '-', align: 'left' },
]

function assessmentTypeLabel(t) {
  return { diagnostic: 'Diagnostik', formative: 'Formatif', summative: 'Sumatif' }[t] || t
}
function assessmentTypeColor(t) {
  return { diagnostic: 'purple-8', formative: 'blue-8', summative: 'teal-7' }[t] || 'grey'
}
function levelColor(l) {
  return ['', 'blue', 'teal', 'orange', 'positive'][l] || 'grey'
}
function recIcon(t) {
  return { remediation: 'refresh', reassessment: 'quiz', evidence_revision: 'edit', module_study: 'menu_book' }[t] || 'lightbulb'
}
function recColor(t) {
  return { remediation: 'red', reassessment: 'purple', evidence_revision: 'warning', module_study: 'green' }[t] || 'blue'
}

function getLastAttempt(assessmentId) {
  return myAttempts.value.find(a => a.assessment_id === assessmentId && a.status === 'completed')
}

async function startAssessment(assessmentId) {
  try {
    const { data } = await api.post(`/api/assessment/${assessmentId}/start`)
    router.push(`/assessment/${assessmentId}/take?attempt=${data.attempt_id}`)
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Gagal memulai asesmen' })
  }
}

async function completeRec(recId) {
  try {
    await api.put(`/api/assessment/recommendations/${recId}/complete`)
    recommendations.value = recommendations.value.filter(r => r.id !== recId)
  } catch (e) {}
}

async function loadAssessments() {
  loading.value = true
  try {
    const params = {}
    if (filterDomain.value) params.domain_id = filterDomain.value
    if (filterType.value) params.assessment_type = filterType.value
    const { data } = await api.get('/api/assessment/', { params })
    assessments.value = data
  } catch (e) {} finally { loading.value = false }
}

onMounted(async () => {
  try {
    const [domainsRes, attemptsRes, recsRes] = await Promise.all([
      api.get('/api/competency/domains'),
      api.get('/api/assessment/attempts/me').catch(() => ({ data: [] })),
      api.get('/api/assessment/recommendations/me').catch(() => ({ data: [] }))
    ])
    domains.value = domainsRes.data
    myAttempts.value = attemptsRes.data
    recommendations.value = recsRes.data
  } catch (e) {}
  await loadAssessments()
})
</script>

<style scoped>
/* Typography & Base */
.lms-page {
  background: #f4f7fe;
  min-height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.page-container {
  max-width: 1200px;
  margin: 0 auto;
}

.letter-spacing-tight { letter-spacing: -0.8px; }
.font-medium { font-weight: 500; }
.leading-snug { line-height: 1.35; }
.mx-auto { margin-left: auto; margin-right: auto; }
.max-width-400 { max-width: 400px; }

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  opacity: 0;
}

/* Background Decoration */
.bg-decoration {
  position: absolute;
  top: 0; left: 0; right: 0; height: 350px;
  background: linear-gradient(180deg, rgba(0, 20, 137, 0.03) 0%, transparent 100%);
  pointer-events: none;
  z-index: 0;
}

/* Header Box */
.header-icon-box {
  width: 56px; height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(245, 158, 11, 0.15);
}

.section-title {
  font-size: 1.15rem;
  font-weight: 700;
}

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.assessment-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(0,0,0,0.06);
  border-color: rgba(0, 20, 137, 0.1);
}

/* Recommendations */
.rec-card {
  border-left: 4px solid #3b82f6;
}
.rec-remediation { border-left-color: #ef4444; }
.rec-reassessment { border-left-color: #8b5cf6; }
.rec-module_study { border-left-color: #10b981; }

.rec-icon-wrapper {
  width: 44px; height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

/* Colors Utilities */
.bg-red-1 { background: #fef2f2; }
.bg-purple-1 { background: #f5f3ff; }
.bg-green-1 { background: #f0fdf4; }
.text-red { color: #ef4444; }
.text-purple { color: #8b5cf6; }
.text-green { color: #10b981; }

/* Last Attempt Box */
.last-attempt {
  background: #f8fafc;
  border: 1px solid rgba(0,0,0,0.04);
}

/* Table Card */
.table-card {
  border-radius: 24px;
}

.modern-table :deep(thead tr th) {
  font-weight: 700;
  color: #334155;
  background-color: #f8fafc;
  font-size: 0.85rem;
  letter-spacing: 0.5px;
  padding: 16px;
}

.modern-table :deep(tbody tr td) {
  padding: 16px;
  font-size: 0.9rem;
  color: #334155;
}

.modern-table :deep(.q-table__card) {
  box-shadow: none;
}

.level-progress {
  border-radius: 4px;
}

/* Forms */
.modern-select :deep(.q-field__control) {
  border-radius: 10px;
  background-color: #ffffff;
}
</style>
