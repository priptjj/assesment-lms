<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position animate-fade-in-up">
      <!-- Page Header -->
      <div class="page-header q-mb-xl">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <div class="header-icon-box bg-primary-1 text-primary animate-scale-in">
              <q-icon name="menu_book" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Modul Belajar
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Pilih modul pembelajaran berkualitas tinggi untuk meningkatkan kompetensi Anda
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Filters Panel -->
      <q-card class="filter-card q-mb-xl q-pa-lg" flat>
        <div class="row q-col-gutter-md items-center">
          <div class="col-12 col-sm-5 col-md-4">
            <label class="filter-label text-weight-bold text-dark q-mb-xs block">Domain Kompetensi</label>
            <q-select
              v-model="filterDomain"
              :options="domainOptions"
              emit-value
              map-options
              clearable
              placeholder="Semua Domain"
              outlined
              dense
              color="primary"
              class="modern-select"
              @update:model-value="loadModules"
            />
          </div>
          <div class="col-12 col-sm-4 col-md-4">
            <label class="filter-label text-weight-bold text-dark q-mb-xs block">Tingkat Level</label>
            <q-select
              v-model="filterLevel"
              :options="levelOptions"
              emit-value
              map-options
              clearable
              placeholder="Semua Level"
              outlined
              dense
              color="primary"
              class="modern-select"
              @update:model-value="loadModules"
            />
          </div>
          <div class="col-12 col-sm-3 col-md-4 flex items-center justify-start justify-sm-end q-pt-md q-pt-sm-none">
            <q-toggle
              v-model="showRemediation"
              label="Tampilkan Remediasi"
              color="primary"
              class="text-weight-bold text-dark"
            />
          </div>
        </div>
      </q-card>

      <!-- Skeletons Loader (Loading State) -->
      <div v-if="loading" class="row q-col-gutter-lg">
        <div class="col-12 col-sm-6 col-md-4" v-for="i in 6" :key="i">
          <q-card class="module-grid-card h-100 animate-pulse" flat>
            <q-skeleton height="160px" square />
            <q-card-section class="q-pa-lg">
              <q-skeleton type="text" class="q-mb-md" width="40%" />
              <q-skeleton type="text" class="q-mb-sm" />
              <q-skeleton type="text" width="70%" />
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Modules Grid -->
      <div v-else>
        <div class="row q-col-gutter-lg" v-if="filteredModules.length > 0">
          <div
            v-for="module in filteredModules"
            :key="module.id"
            class="col-12 col-sm-6 col-md-4"
          >
            <q-card
              class="module-grid-card h-100 flex flex-column justify-between cursor-pointer"
              :class="{ 'remediation-card-border': module.is_remediation }"
              flat
              @click="openModule(module)"
            >
              <div>
                <!-- Cover Banner with Modern Gradient -->
                <div class="module-thumb" :style="module.thumbnail ? `background-image: url(${module.thumbnail})` : ''" :class="`bg-gradient-lvl-${module.target_level || 1}`">
                  <div class="mesh-overlay"></div>
                  
                  <!-- Top Left/Right Badges -->
                  <div class="module-thumb-overlay">
                    <q-chip
                      v-if="module.is_remediation"
                      label="Remediasi"
                      color="orange-9"
                      text-color="white"
                      size="xs"
                      dense
                      class="text-weight-bold shadow-sm"
                    />
                    <q-chip
                      v-if="module.target_level"
                      :label="`Level ${module.target_level}`"
                      color="white"
                      text-color="dark"
                      size="xs"
                      dense
                      class="text-weight-bold shadow-sm"
                    />
                  </div>

                  <!-- Large Decorative Rotating Icon -->
                  <q-icon
                    v-if="!module.thumbnail"
                    name="menu_book"
                    size="72px"
                    color="white"
                    class="module-thumb-icon"
                  />
                </div>

                <!-- Card Body -->
                <q-card-section class="q-pa-lg">
                  <div class="row items-center q-mb-sm">
                    <span class="module-domain-code">{{ getDomainCode(module.domain_id) }}</span>
                  </div>
                  <div class="text-h6 text-weight-bold text-dark q-mb-xs line-clamp-2 leading-tight">
                    {{ module.title }}
                  </div>
                  <div class="text-caption text-grey-6 line-clamp-3 leading-relaxed">
                    {{ module.description || 'Tidak ada deskripsi singkat untuk modul pembelajaran ini.' }}
                  </div>
                </q-card-section>
              </div>

              <div>
                <!-- Content Tags (Pills) -->
                <q-card-section class="q-px-lg q-pt-none q-pb-md">
                  <div class="row items-center q-gutter-xs">
                    <span
                      v-for="ct in contentTypes(module.contents)"
                      :key="ct.type"
                      class="content-tag-pill bg-blue-1 text-primary row items-center q-px-sm q-py-xs"
                    >
                      <q-icon :name="ct.icon" size="13px" class="q-mr-xs" />
                      {{ ct.count }} {{ ct.label }}
                    </span>
                  </div>
                </q-card-section>

                <!-- User Progress -->
                <q-card-section v-if="getProgress(module.id)" class="q-px-lg q-pt-none q-pb-md">
                  <q-separator class="q-mb-md" style="opacity: 0.5;" />
                  <div class="row items-center justify-between text-caption text-grey-7 q-mb-xs font-semibold">
                    <span>Progres Belajar</span>
                    <span class="text-primary">{{ Math.round(getProgress(module.id).progress_percent) }}%</span>
                  </div>
                  <q-linear-progress
                    :value="getProgress(module.id).progress_percent / 100"
                    :color="getProgress(module.id).is_completed ? 'positive' : 'amber-9'"
                    track-color="grey-2"
                    size="6px"
                    rounded
                  />
                  <div v-if="getProgress(module.id).is_completed" class="q-mt-sm">
                    <q-chip label="Selesai" color="green-1" text-color="positive" size="xs" dense class="text-weight-bold" icon="check_circle" />
                  </div>
                </q-card-section>

                <q-separator class="q-mx-lg" style="opacity: 0.5;" v-else />

                <!-- Action Actions -->
                <q-card-actions class="q-px-lg q-py-md row items-center justify-between">
                  <span class="text-caption text-grey-5 font-semibold">Klik untuk belajar</span>
                  <q-btn
                    :label="getProgress(module.id) ? (getProgress(module.id).is_completed ? 'Pelajari Lagi' : 'Lanjutkan') : 'Mulai Belajar'"
                    :color="getProgress(module.id)?.is_completed ? 'positive' : 'primary'"
                    unelevated
                    no-caps
                    class="action-btn q-px-md font-bold shadow-sm"
                    style="border-radius: 8px;"
                    icon-right="arrow_forward"
                    :to="`/learning/modules/${module.id}`"
                  />
                </q-card-actions>
              </div>
            </q-card>
          </div>
        </div>

        <!-- Empty State -->
        <div class="text-center q-pa-xl content-card" flat v-else>
          <q-avatar icon="search_off" color="primary-1" text-color="primary" size="80px" class="q-mb-md" />
          <div class="text-h6 text-weight-bold text-dark">Tidak ada modul ditemukan</div>
          <p class="text-caption text-grey-6 max-width-400 mx-auto q-mt-sm">
            Silakan reset filter atau gunakan opsi lain untuk mencari modul pembelajaran.
          </p>
          <q-btn
            label="Reset Filter"
            color="primary"
            flat
            no-caps
            class="q-mt-md font-bold"
            @click="resetFilters"
          />
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/boot/axios'

const router = useRouter()
const loading = ref(false)
const modules = ref([])
const myProgress = ref([])
const domains = ref([])
const filterDomain = ref(null)
const filterLevel = ref(null)
const showRemediation = ref(false)

const domainOptions = computed(() =>
  domains.value.map(d => ({ label: d.name, value: d.id }))
)

const levelOptions = [1, 2, 3, 4].map(l => ({ label: `Level ${l}`, value: l }))

const filteredModules = computed(() => {
  return modules.value.filter(m => {
    if (!showRemediation.value && m.is_remediation) return false
    if (filterDomain.value && m.domain_id !== filterDomain.value) return false
    if (filterLevel.value && m.target_level !== filterLevel.value) return false
    return true
  })
})

function getDomainCode(domainId) {
  const domain = domains.value.find(d => d.id === domainId)
  return domain ? domain.code : 'None'
}

function getProgress(moduleId) {
  return myProgress.value.find(p => p.module_id === moduleId)
}

function contentTypes(contents) {
  if (!contents?.length) return []
  const counts = {}
  const icons = { video: 'videocam', reading: 'article', benchmark: 'star', task: 'assignment', forum: 'forum' }
  const labels = { video: 'Video', reading: 'Bacaan', benchmark: 'Benchmark', task: 'Tugas', forum: 'Forum' }
  contents.forEach(c => { counts[c.content_type] = (counts[c.content_type] || 0) + 1 })
  return Object.entries(counts).map(([type, count]) => ({
    type, count, icon: icons[type] || 'article', label: labels[type] || type
  }))
}

function openModule(module) {
  router.push(`/learning/modules/${module.id}`)
}

function resetFilters() {
  filterDomain.value = null
  filterLevel.value = null
  showRemediation.value = false
  loadModules()
}

async function loadModules() {
  loading.value = true
  try {
    const params = {}
    if (filterDomain.value) params.domain_id = filterDomain.value
    const [modulesRes, progressRes] = await Promise.all([
      api.get('/api/learning/modules', { params }),
      api.get('/api/learning/progress/me').catch(() => ({ data: [] }))
    ])
    modules.value = modulesRes.data || []
    myProgress.value = progressRes.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const { data } = await api.get('/api/competency/domains')
    domains.value = data || []
  } catch (e) {}
  await loadModules()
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
.font-semibold { font-weight: 600; }
.font-medium { font-weight: 500; }
.h-100 { height: 100%; }
.mx-auto { margin-left: auto; margin-right: auto; }
.max-width-400 { max-width: 400px; }
.leading-tight { line-height: 1.35; }
.leading-relaxed { line-height: 1.6; }

/* Line clamping */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-3 {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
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
  box-shadow: 0 4px 15px rgba(0, 20, 137, 0.1);
}

.bg-primary-1 { background: rgba(0, 20, 137, 0.06); }

/* Content & Filter Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.filter-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 25px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.filter-label {
  font-size: 0.825rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-secondary);
}

/* Module Grid Cards */
.module-grid-card {
  background: #ffffff;
  border-radius: 24px;
  border: 1px solid rgba(0,0,0,0.05);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.module-grid-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 36px rgba(0,20,137,0.08);
  border-color: rgba(0,20,137,0.15);
}

.remediation-card-border {
  border-left: 4px solid #ea580c !important;
}

.module-thumb {
  height: 150px;
  background-size: cover;
  background-position: center;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

/* Premium Level Gradients */
.bg-gradient-lvl-1 { background: linear-gradient(135deg, #001489 0%, #0056b3 100%); }
.bg-gradient-lvl-2 { background: linear-gradient(135deg, #0f9b0f 0%, #00c853 100%); }
.bg-gradient-lvl-3 { background: linear-gradient(135deg, #e65100 0%, #ff9800 100%); }
.bg-gradient-lvl-4 { background: linear-gradient(135deg, #4a148c 0%, #7b1fa2 100%); }

.mesh-overlay {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.15) 1px, transparent 1px);
  background-size: 16px 16px;
  opacity: 0.6;
}

.module-thumb-overlay {
  position: absolute;
  top: 14px; right: 14px;
  display: flex;
  gap: 6px;
  align-items: center;
  z-index: 2;
}

.module-thumb-icon {
  opacity: 0.15;
  transform: rotate(-15deg);
  position: absolute;
  bottom: -10px;
  right: -10px;
  transition: all 0.4s ease;
}

.module-grid-card:hover .module-thumb-icon {
  transform: rotate(0deg) scale(1.1);
  opacity: 0.25;
}

.module-domain-code {
  background: rgba(0, 20, 137, 0.05);
  color: #002b9e;
  font-size: 0.725rem;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 8px;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.content-tag-pill {
  font-size: 0.75rem;
  font-weight: 700;
  border-radius: 8px;
  letter-spacing: 0.2px;
}

.action-btn {
  border-radius: 8px;
  padding: 8px 16px;
}

.modern-select :deep(.q-field__control) {
  border-radius: 12px;
  background: #f8fafc;
}
</style>
