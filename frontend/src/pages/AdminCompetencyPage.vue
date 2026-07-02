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
              <q-icon name="admin_panel_settings" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Manajemen Domain Kompetensi
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Kelola rubrik, standar kelulusan, dan kriteria penilaian CADD
              </div>
            </div>
          </div>
          <div>
            <q-btn
              label="Tambah Domain Baru"
              color="primary"
              icon="add"
              no-caps
              unelevated
              class="action-btn text-weight-bold shadow-sm"
              @click="openDomainDialog"
            />
          </div>
        </div>
      </div>

      <!-- Domain list panel -->
      <div class="row q-col-gutter-lg">
        <div class="col-12">
          <q-card class="content-card" flat>
            <q-card-section class="q-pa-lg">
              <q-inner-loading :showing="loading">
                <q-spinner-orbit color="primary" size="40px" />
              </q-inner-loading>

              <q-list separator v-if="domains.length > 0" class="q-gutter-y-sm">
                <q-expansion-item
                  v-for="dom in domains"
                  :key="dom.id"
                  header-class="domain-expansion-header q-pa-md rounded-borders"
                  class="modern-expansion-item"
                  expand-icon-class="text-primary"
                >
                  <template v-slot:header>
                    <q-item-section>
                      <div class="row items-center q-gutter-sm">
                        <span class="domain-code-badge">{{ dom.code }}</span>
                        <span class="text-h6 text-weight-bold text-dark">{{ dom.name }}</span>
                      </div>
                      <q-item-label caption class="text-grey-6 q-mt-xs font-medium">{{ dom.description }}</q-item-label>
                    </q-item-section>
                    
                    <q-item-section side>
                      <q-chip
                        :label="`Target Level: ${dom.target_level || '-'}`"
                        color="blue-1"
                        text-color="primary"
                        class="text-weight-bold"
                        size="sm"
                      />
                    </q-item-section>
                  </template>

                  <div class="expansion-inner-content q-pa-lg">
                    <!-- Indicators Section -->
                    <div class="q-mb-xl">
                      <div class="row items-center justify-between q-mb-md">
                        <div class="section-title-box flex items-center">
                          <q-icon name="checklist" color="primary" size="20px" class="q-mr-xs" />
                          <span class="text-subtitle1 text-weight-bold text-dark">Indikator Kompetensi</span>
                        </div>
                        <q-btn
                          label="Tambah Indikator"
                          color="primary"
                          outline
                          no-caps
                          icon="add"
                          class="action-btn font-bold bg-white"
                          @click="openIndicatorDialog(dom)"
                        />
                      </div>
                      
                      <q-list separator class="indicators-list-box" v-if="dom.indicators && dom.indicators.length > 0">
                        <q-item v-for="ind in dom.indicators" :key="ind.id" class="q-py-md">
                          <q-item-section>
                            <div class="row items-center q-gutter-xs">
                              <span class="text-primary font-bold text-body2">{{ ind.code }}</span>
                              <span class="text-dark font-bold text-body2" v-if="ind.name">— {{ ind.name }}</span>
                            </div>
                            <q-item-label caption class="text-grey-7 font-medium q-mt-xs">{{ ind.description }}</q-item-label>
                          </q-item-section>
                        </q-item>
                      </q-list>
                      
                      <div class="text-caption text-grey-5 text-center q-pa-md border-dashed-box" v-else>
                        Belum ada indikator kompetensi untuk domain ini.
                      </div>
                    </div>

                    <!-- Rubrics Section -->
                    <div>
                      <div class="row items-center q-mb-md">
                        <div class="section-title-box flex items-center">
                          <q-icon name="format_list_bulleted" color="primary" size="20px" class="q-mr-xs" />
                          <span class="text-subtitle1 text-weight-bold text-dark">Rubrik Level Penilaian (Level 1-4)</span>
                        </div>
                      </div>
                      
                      <div class="row q-col-gutter-md" v-if="dom.rubrics && dom.rubrics.length > 0">
                        <div class="col-12 col-sm-3" v-for="rub in dom.rubrics" :key="rub.id">
                          <q-card flat class="rubric-level-card full-height">
                            <q-card-section class="q-pa-md">
                              <div class="text-subtitle2 text-primary text-weight-bolder">LEVEL {{ rub.level }}</div>
                              <p class="text-caption text-dark font-medium q-mt-sm leading-relaxed">{{ rub.description }}</p>
                            </q-card-section>
                          </q-card>
                        </div>
                      </div>
                      
                      <div class="text-caption text-grey-5 text-center q-pa-md border-dashed-box" v-else>
                        Belum ada rubrik level penilaian untuk domain ini.
                      </div>
                    </div>
                  </div>
                </q-expansion-item>
              </q-list>

              <div v-else class="text-center q-pa-xl">
                <q-avatar icon="verified" color="primary-1" text-color="primary" size="80px" class="q-mb-md" />
                <div class="text-h6 text-weight-bold text-dark">Belum ada domain kompetensi</div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>
    </div>

    <!-- Add Domain Dialog -->
    <q-dialog v-model="domainDialog" persistent>
      <q-card class="glass-card" style="width: 480px; max-width: 90vw; border-radius: 20px;">
        <q-card-section class="row items-center q-pb-none q-pa-lg">
          <div class="text-h5 text-dark text-weight-bold">Tambah Domain Baru</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-pa-lg q-pt-md q-gutter-y-md">
          <q-input v-model="domainForm.code" outlined label="Kode Domain (e.g. DK01)" color="primary" />
          <q-input v-model="domainForm.name" outlined label="Nama Domain" color="primary" />
          <q-input v-model="domainForm.description" type="textarea" outlined label="Deskripsi" color="primary" rows="3" />
          <q-input v-model.number="domainForm.target_level" type="number" outlined label="Target Level Kelulusan (1-4)" color="primary" />
        </q-card-section>

        <q-card-actions align="right" class="q-pa-lg q-pt-none">
          <q-btn flat label="Batal" color="grey-7" class="font-bold" v-close-popup />
          <q-btn label="Simpan Domain" color="primary" unelevated class="font-bold q-px-lg" style="border-radius: 8px;" :loading="saving" @click="saveDomain" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- Add Indicator Dialog -->
    <q-dialog v-model="indicatorDialog" persistent>
      <q-card class="glass-card" style="width: 480px; max-width: 90vw; border-radius: 20px;">
        <q-card-section class="row items-center q-pb-none q-pa-lg">
          <div class="text-h5 text-dark text-weight-bold">Tambah Indikator Kompetensi</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-pa-lg q-pt-md q-gutter-y-md">
          <div class="text-subtitle1 text-grey-7 font-medium q-mb-xs">Domain: <span class="text-dark font-bold">{{ selectedDomain?.name }}</span></div>
          <q-input v-model="indicatorForm.code" outlined label="Kode Indikator (e.g. IND01)" color="primary" />
          <q-input v-model="indicatorForm.name" outlined label="Nama Indikator" color="primary" />
          <q-input v-model="indicatorForm.description" type="textarea" outlined label="Deskripsi Indikator" color="primary" rows="3" />
        </q-card-section>

        <q-card-actions align="right" class="q-pa-lg q-pt-none">
          <q-btn flat label="Batal" color="grey-7" class="font-bold" v-close-popup />
          <q-btn label="Simpan Indikator" color="primary" unelevated class="font-bold q-px-lg" style="border-radius: 8px;" :loading="saving" @click="saveIndicator" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const domains = ref([])
const loading = ref(false)
const saving = ref(false)

const domainDialog = ref(false)
const indicatorDialog = ref(false)
const selectedDomain = ref(null)

const domainForm = ref({
  code: '',
  name: '',
  description: '',
  target_level: 3
})

const indicatorForm = ref({
  code: '',
  name: '',
  description: ''
})

async function loadDomains() {
  loading.value = true
  try {
    const { data } = await api.get('/api/competency/domains')
    domains.value = data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function openDomainDialog() {
  domainForm.value = { code: '', name: '', description: '', target_level: 3 }
  domainDialog.value = true
}

async function saveDomain() {
  saving.value = true
  try {
    await api.post('/api/competency/domains', domainForm.value)
    $q.notify({ type: 'positive', message: 'Domain berhasil ditambahkan' })
    domainDialog.value = false
    await loadDomains()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal menambahkan domain' })
  } finally {
    saving.value = false
  }
}

function openIndicatorDialog(dom) {
  selectedDomain.value = dom
  indicatorForm.value = { code: '', name: '', description: '' }
  indicatorDialog.value = true
}

async function saveIndicator() {
  if (!selectedDomain.value) return
  saving.value = true
  try {
    await api.post(`/api/competency/domains/${selectedDomain.value.id}/indicators`, indicatorForm.value)
    $q.notify({ type: 'positive', message: 'Indikator berhasil ditambahkan' })
    indicatorDialog.value = false
    await loadDomains()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal menambahkan indikator' })
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadDomains()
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
  max-width: 1000px;
  margin: 0 auto;
}

.letter-spacing-tight { letter-spacing: -0.8px; }
.font-semibold { font-weight: 600; }
.font-medium { font-weight: 500; }
.leading-relaxed { line-height: 1.6; }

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

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

/* Modern Expansion Item */
.modern-expansion-item {
  border: 1px solid rgba(0,0,0,0.04);
  border-radius: 16px;
  overflow: hidden;
  background: #ffffff;
  box-shadow: 0 2px 10px rgba(0,0,0,0.01);
  transition: all 0.3s ease;
}

.modern-expansion-item:hover {
  border-color: rgba(0, 20, 137, 0.15);
  box-shadow: 0 8px 24px rgba(0, 20, 137, 0.04);
}

.domain-expansion-header {
  background: #f8fafc;
}

.domain-code-badge {
  background: rgba(0, 20, 137, 0.05);
  color: #002b9e;
  font-size: 0.725rem;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 8px;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.expansion-inner-content {
  background: #ffffff;
}

/* Indicators List */
.indicators-list-box {
  border: 1.5px solid rgba(0, 0, 0, 0.04);
  border-radius: 12px;
  overflow: hidden;
  background: #f8fafc;
}

.border-dashed-box {
  border: 1.5px dashed rgba(0,0,0,0.08);
  border-radius: 12px;
  background: #f8fafc;
}

/* Rubric Level Card */
.rubric-level-card {
  background: #f8fafc;
  border: 1.5px solid rgba(0, 0, 0, 0.04);
  border-radius: 14px;
  transition: all 0.25s ease;
}

.rubric-level-card:hover {
  background: #ffffff;
  border-color: rgba(0, 20, 137, 0.15);
  box-shadow: 0 4px 12px rgba(0, 20, 137, 0.04);
}

.action-btn {
  border-radius: 10px;
}
</style>
