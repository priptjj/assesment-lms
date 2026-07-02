<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position animate-fade-in-up">
      <!-- Welcome Header -->
      <div class="page-header q-mb-xl">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <div class="header-icon-box bg-primary-1 text-primary animate-scale-in">
              <q-icon name="menu_book" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Kelola Modul Pembelajaran
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Buat materi belajar, bahan bacaan, template tugas, dan remedial untuk peserta CADD
              </div>
            </div>
          </div>
          <div>
            <q-btn
              label="Tambah Modul Baru"
              color="primary"
              icon="add"
              no-caps
              unelevated
              class="q-px-lg text-weight-bold shadow-2"
              style="border-radius: 10px; height: 46px;"
              @click="openModuleDialog"
            />
          </div>
        </div>
      </div>

      <!-- Search & Filters Toolbar -->
      <q-card class="content-card q-mb-xl q-pa-md" flat>
        <div class="row q-col-gutter-md items-center justify-between">
          <div class="col-12 col-md-5">
            <q-input
              v-model="searchQuery"
              dense
              outlined
              placeholder="Cari judul atau deskripsi modul..."
              bg-color="white"
              color="primary"
              class="modern-input"
            >
              <template #prepend>
                <q-icon name="search" color="grey-6" />
              </template>
              <template #append v-if="searchQuery">
                <q-icon name="close" @click="searchQuery = ''" class="cursor-pointer" color="grey-6" />
              </template>
            </q-input>
          </div>
          <div class="col-12 col-md-7">
            <div class="row q-col-gutter-sm justify-end">
              <div class="col-6 col-sm-4">
                <q-select
                  v-model="filterDomain"
                  dense
                  outlined
                  label="Filter Domain"
                  bg-color="white"
                  :options="['Semua Domain', ...domainOptions]"
                  color="primary"
                  class="modern-select"
                />
              </div>
              <div class="col-6 col-sm-4">
                <q-select
                  v-model="filterLevel"
                  dense
                  outlined
                  label="Filter Level"
                  bg-color="white"
                  :options="['Semua Level', 'Level 1', 'Level 2', 'Level 3', 'Level 4']"
                  color="primary"
                  class="modern-select"
                />
              </div>
            </div>
          </div>
        </div>
      </q-card>

      <!-- Modules Grid -->
      <div v-if="loading" class="flex flex-center" style="min-height: 35vh">
        <q-spinner-orbit color="primary" size="50px" />
      </div>

      <template v-else>
        <div class="row q-col-gutter-lg" v-if="filteredModules.length > 0">
          <div
            v-for="mod in filteredModules"
            :key="mod.id"
            class="col-12 col-sm-6 col-md-4"
          >
            <q-card class="module-grid-card h-100 flex flex-column justify-between" flat>
              <div>
                <!-- Gradient Header Decor -->
                <div class="module-card-header" :class="`bg-gradient-${(mod.target_level % 3) + 1}`">
                  <div class="level-indicator">Lvl {{ mod.target_level }}</div>
                  <q-chip
                    v-if="mod.is_remediation"
                    label="Remedial"
                    color="red-9"
                    text-color="white"
                    size="xs"
                    class="remediation-chip text-weight-bold"
                  />
                </div>

                <q-card-section class="q-pa-lg">
                  <div class="row items-center justify-between q-mb-xs">
                    <span class="module-domain-code">{{ getDomainCode(mod.domain_id) }}</span>
                  </div>
                  <div class="text-subtitle1 text-weight-bold text-dark q-mb-sm line-clamp-2" style="min-height: 48px; line-height: 1.35;">
                    {{ mod.title }}
                  </div>
                  <div class="text-caption text-grey-7 line-clamp-3" style="min-height: 54px;">
                    {{ mod.description || 'Tidak ada deskripsi singkat untuk modul pembelajaran ini.' }}
                  </div>
                </q-card-section>
              </div>

              <div>
                <q-separator class="q-mx-lg" style="opacity: 0.5;" />
                <q-card-actions class="q-pa-lg row items-center justify-between">
                  <div class="row items-center q-gutter-xs text-grey-6 text-caption font-semibold">
                    <q-icon name="video_library" size="16px" :color="mod.video_url ? 'primary' : 'grey-4'" />
                    <span>Video</span>
                    <span class="q-mx-xs">•</span>
                    <q-icon name="description" size="16px" :color="mod.reading_material ? 'primary' : 'grey-4'" />
                    <span>Materi</span>
                  </div>
                  <q-btn
                    label="Detail & Belajar"
                    :to="`/learning`"
                    flat
                    no-caps
                    color="primary"
                    class="text-weight-bold q-px-md hover-bg-primary-1"
                    style="border-radius: 8px;"
                    icon-right="chevron_right"
                  />
                </q-card-actions>
              </div>
            </q-card>
          </div>
        </div>

        <!-- Empty State -->
        <div class="text-center q-pa-xl content-card" flat v-else>
          <q-avatar icon="menu_book" color="primary-1" text-color="primary" size="80px" class="q-mb-md" />
          <div class="text-h6 text-weight-bold text-dark">Belum ada modul pembelajaran</div>
          <p class="text-caption text-grey-6 max-width-400 mx-auto q-mt-sm">
            Tidak ditemukan modul pembelajaran yang sesuai dengan kata kunci pencarian atau kriteria filter Anda.
          </p>
          <q-btn
            v-if="searchQuery || filterDomain !== 'Semua Domain' || filterLevel !== 'Semua Level'"
            label="Reset Filter"
            color="primary"
            flat
            no-caps
            class="q-mt-md font-bold"
            @click="resetFilters"
          />
        </div>
      </template>
    </div>

    <!-- Add Module Dialog -->
    <q-dialog v-model="moduleDialog" persistent transition-show="scale" transition-hide="scale">
      <q-card class="content-card dialog-card" style="width: 600px; max-width: 95vw;">
        <q-card-section class="row items-center q-pa-lg border-bottom-light">
          <div class="text-h6 text-dark text-weight-black flex items-center">
            <q-icon name="add_circle" color="primary" class="q-mr-sm" size="28px" />
            Tambah Modul Pembelajaran
          </div>
          <q-space />
          <q-btn icon="close" flat round dense color="grey-6" v-close-popup />
        </q-card-section>

        <q-card-section class="q-pa-lg scroll" style="max-height: 60vh;">
          <div class="row q-col-gutter-lg">
            <div class="col-12">
              <q-select
                v-model="moduleForm.domain_id"
                outlined
                label="Pilih Domain Kompetensi"
                :options="domains"
                option-value="id"
                option-label="name"
                emit-value
                map-options
                color="primary"
                class="modern-select"
              />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.title" outlined label="Judul Modul Pembelajaran" color="primary" class="modern-input" />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.description" type="textarea" outlined label="Deskripsi Singkat" color="primary" rows="2" class="modern-input" />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.video_url" outlined label="URL Video Pembelajaran (Youtube/Vimeo)" color="primary" class="modern-input" />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.reading_material" type="textarea" outlined label="Bahan Bacaan (Markdown/Teks)" color="primary" rows="4" class="modern-input" />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.task_template" type="textarea" outlined label="Template Tugas / Instruksi Evidence" color="primary" rows="3" class="modern-input" />
            </div>

            <div class="col-12">
              <q-input v-model="moduleForm.benchmark_evidence" type="textarea" outlined label="Contoh Benchmark Evidence (Acuan Level 3/4)" color="primary" rows="3" class="modern-input" />
            </div>
            
            <div class="col-12 col-sm-6">
              <q-input v-model.number="moduleForm.target_level" type="number" outlined label="Target Level (1-4)" color="primary" class="modern-input" />
            </div>

            <div class="col-12 col-sm-6 flex items-center">
              <q-checkbox v-model="moduleForm.is_remediation" label="Set sebagai Materi Remedial" color="primary" class="text-weight-bold text-dark" />
            </div>
          </div>
        </q-card-section>

        <q-card-actions align="right" class="q-pa-lg border-top-light">
          <q-btn flat label="Batal" color="grey-6" class="text-weight-bold" v-close-popup />
          <q-btn
            label="Simpan Modul"
            color="primary"
            class="text-weight-bold shadow-2 q-px-lg"
            style="border-radius: 8px;"
            :loading="saving"
            @click="saveModule"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const modules = ref([])
const domains = ref([])
const loading = ref(false)
const saving = ref(false)

const moduleDialog = ref(false)

// Filter states
const searchQuery = ref('')
const filterDomain = ref('Semua Domain')
const filterLevel = ref('Semua Level')

const moduleForm = ref({
  domain_id: null,
  title: '',
  description: '',
  video_url: '',
  reading_material: '',
  task_template: '',
  benchmark_evidence: '',
  target_level: 3,
  is_remediation: false,
  is_published: true
})

// Helper to get domain code from domain_id
function getDomainCode(domainId) {
  const domain = domains.value.find(d => d.id === domainId)
  return domain ? domain.code : 'None'
}

// Options for dropdowns
const domainOptions = computed(() => {
  return domains.value.map(d => d.code)
})

const filteredModules = computed(() => {
  return modules.value.filter(mod => {
    // Title/Desc search filter
    const matchesSearch = searchQuery.value === '' || 
      mod.title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      (mod.description && mod.description.toLowerCase().includes(searchQuery.value.toLowerCase()))
    
    // Domain code filter
    const matchesDomain = filterDomain.value === 'Semua Domain' || 
      getDomainCode(mod.domain_id) === filterDomain.value

    // Level filter
    const levelNum = filterLevel.value !== 'Semua Level' ? parseInt(filterLevel.value.replace('Level ', '')) : null
    const matchesLevel = filterLevel.value === 'Semua Level' || 
      mod.target_level === levelNum

    return matchesSearch && matchesDomain && matchesLevel
  })
})

async function loadData() {
  loading.value = true
  try {
    const resMod = await api.get('/api/learning/modules')
    modules.value = resMod.data || []
    
    const resDom = await api.get('/api/competency/domains')
    domains.value = resDom.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  searchQuery.value = ''
  filterDomain.value = 'Semua Domain'
  filterLevel.value = 'Semua Level'
}

function openModuleDialog() {
  moduleForm.value = {
    domain_id: domains.value.length > 0 ? domains.value[0].id : null,
    title: '',
    description: '',
    video_url: '',
    reading_material: '',
    task_template: '',
    benchmark_evidence: '',
    target_level: 3,
    is_remediation: false,
    is_published: true
  }
  moduleDialog.value = true
}

async function saveModule() {
  saving.value = true
  try {
    await api.post('/api/learning/modules', moduleForm.value)
    $q.notify({ type: 'positive', message: 'Modul berhasil ditambahkan' })
    moduleDialog.value = false
    await loadData()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal menambahkan modul' })
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadData()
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
.font-bold { font-weight: 700; }
.h-100 { height: 100%; }
.mx-auto { margin-left: auto; margin-right: auto; }
.max-width-400 { max-width: 400px; }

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
.border-bottom-light { border-bottom: 1px solid rgba(0, 0, 0, 0.06); }
.border-top-light { border-top: 1px solid rgba(0, 0, 0, 0.06); }
.border-light { border: 1px solid rgba(0, 0, 0, 0.06); }

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

/* Module Grid Cards */
.module-grid-card {
  background: #ffffff;
  border-radius: 20px;
  border: 1px solid rgba(0,0,0,0.05);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.module-grid-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 30px rgba(0,20,137,0.06);
  border-color: rgba(0,20,137,0.15);
}

.module-card-header {
  height: 12px;
  position: relative;
}

/* Gradients for module headers */
.bg-gradient-1 { background: linear-gradient(90deg, #8b5cf6, #3b82f6); }
.bg-gradient-2 { background: linear-gradient(90deg, #10b981, #059669); }
.bg-gradient-3 { background: linear-gradient(90deg, #f59e0b, #d97706); }

.level-indicator {
  position: absolute;
  top: 12px; left: 20px;
  background: #001489;
  color: #ffffff;
  font-size: 0.75rem;
  font-weight: 800;
  padding: 4px 10px;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0, 20, 137, 0.15);
}

.remediation-chip {
  position: absolute;
  top: 12px; right: 20px;
}

.module-domain-code {
  background: rgba(0, 20, 137, 0.05);
  color: #002b9e;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 6px;
  letter-spacing: 0.5px;
  margin-top: 12px;
}

.hover-bg-primary-1:hover {
  background: rgba(0, 20, 137, 0.04) !important;
}

/* Forms & Dialog */
.modern-input :deep(.q-field__control),
.modern-select :deep(.q-field__control) {
  border-radius: 10px;
}

.dialog-card {
  border-radius: 24px !important;
  overflow: hidden;
}
</style>
