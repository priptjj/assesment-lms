<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position">
      <!-- Welcome Header -->
      <div class="page-header q-mb-xl animate-fade-in-up">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <div class="header-icon-box bg-primary-1 text-primary">
              <q-icon name="gavel" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Validasi Tugas
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Asesor Panel untuk Verifikasi Kompetensi dan Bukti Dukung (CADD)
              </div>
            </div>
          </div>
          <div>
            <q-btn-toggle
              v-model="filterStatus"
              unelevated
              no-caps
              toggle-color="primary"
              toggle-text-color="white"
              color="white"
              text-color="grey-7"
              class="modern-toggle border-light shadow-1"
              :options="[
                { label: 'Submitted', value: 'submitted' },
                { label: 'Approved', value: 'approved' },
                { label: 'Revision', value: 'revision_needed' },
                { label: 'Semua', value: 'all' }
              ]"
              @update:model-value="loadSubmissions"
            />
          </div>
        </div>
      </div>

      <!-- Main Content Grid -->
      <div class="row q-col-gutter-lg animate-fade-in-up" style="animation-delay: 0.1s;">
        <!-- Submission List -->
        <div class="col-12 col-md-5">
          <q-card class="content-card full-height-scroll" flat>
            <q-card-section class="q-pa-lg border-bottom-light">
              <div class="section-title text-dark flex items-center">
                <q-icon name="list" color="primary" class="q-mr-sm" size="24px" />
                Daftar Usulan Tugas
              </div>
            </q-card-section>
            
            <q-card-section class="q-pa-md">
              <q-inner-loading :showing="loadingList" style="background: transparent; z-index: 50;">
                <q-spinner-orbit color="primary" size="40px" />
              </q-inner-loading>

              <q-list separator v-if="submissions.length > 0 && !loadingList">
                <q-item
                  v-for="ev in filteredSubmissions"
                  :key="ev.id"
                  clickable
                  :active="selectedSubmission?.id === ev.id"
                  active-class="active-evidence-item"
                  class="evidence-list-item q-mb-sm rounded-borders border-light"
                  @click="selectSubmission(ev)"
                >
                  <q-item-section>
                    <q-item-label class="text-weight-bold text-dark text-subtitle2">{{ ev.title }}</q-item-label>
                    <q-item-label class="text-grey-7 text-caption font-medium q-mt-xs">
                      Oleh: <strong>{{ ev.user?.full_name || 'Peserta' }}</strong>
                    </q-item-label>
                    <q-item-label class="text-grey-7 text-caption font-medium">
                      Bidang: <q-chip :label="ev.domain?.code" color="purple-1" text-color="purple-8" size="xs" class="text-weight-bold" dense />
                    </q-item-label>
                  </q-item-section>
                  <q-item-section side class="items-end">
                    <q-chip :label="ev.status.toUpperCase()" :color="statusBgColor(ev.status)" :text-color="statusTextColor(ev.status)" size="xs" class="text-weight-bold" />
                    <div class="text-caption text-amber-9 text-weight-bold q-mt-xs">Klaim: Lvl {{ ev.claimed_level }}</div>
                  </q-item-section>
                </q-item>
              </q-list>
              <div v-else-if="!loadingList" class="text-center q-pa-xl text-grey-5">
                <q-icon name="folder_off" size="48px" color="grey-3" class="q-mb-sm" />
                <div class="text-subtitle1 text-weight-bold">Tidak ada tugas</div>
                <p class="text-caption q-mb-none">Tidak ada usulan tugas untuk kriteria filter ini.</p>
              </div>
            </q-card-section>
          </q-card>
        </div>

        <!-- Submission Validation Detail -->
        <div class="col-12 col-md-7">
          <q-card class="content-card" flat v-if="selectedSubmission">
            <q-card-section class="q-pa-lg border-bottom-light">
              <div class="row items-center justify-between no-wrap q-col-gutter-md">
                <div class="text-h5 text-dark text-weight-bold leading-snug">{{ selectedSubmission.title }}</div>
                <q-chip :label="`Versi ${selectedSubmission.version}`" color="amber-9" text-color="white" size="sm" class="text-weight-bold" />
              </div>
              <div class="text-subtitle2 text-grey-7 font-medium q-mt-sm">
                Diajukan oleh: <span class="text-primary text-weight-bold">{{ selectedSubmission.user?.full_name }}</span> | Instansi: {{ selectedSubmission.user?.institution || '-' }}
              </div>
            </q-card-section>

            <q-card-section class="q-pa-lg">
              <!-- Domain Details -->
              <div class="info-block q-mb-md">
                <div class="text-caption text-amber-9 text-weight-black letter-spacing-1">BIDANG PENILAIAN & KRITERIA PENILAIAN</div>
                <div class="text-dark text-subtitle1 text-weight-bold q-mt-xs">
                  {{ selectedSubmission.domain?.code }} - {{ selectedSubmission.domain?.name }}
                </div>
                <p class="text-grey-7 text-caption q-mt-xs font-medium q-mb-none">{{ selectedSubmission.domain?.description }}</p>
              </div>

              <!-- Description -->
              <div class="info-block q-mb-lg">
                <div class="text-caption text-amber-9 text-weight-black letter-spacing-1">DESKRIPSI TUGAS / BUKTI</div>
                <p class="text-dark q-mt-xs whitespace-pre-wrap font-medium q-mb-none">{{ selectedSubmission.description || 'Tidak ada deskripsi.' }}</p>
              </div>

              <!-- Artifact Files (Versions) -->
              <div class="q-mb-xl">
                <div class="text-caption text-primary text-weight-black q-mb-sm letter-spacing-1">FILE DOKUMEN LAMPIRAN (v{{ selectedSubmission.version }})</div>
                <q-list separator class="bg-grey-1 rounded-borders border-light overflow-hidden">
                  <q-item v-for="art in selectedSubmission.artifacts" :key="art.id" class="artifact-item">
                    <q-item-section avatar>
                      <q-icon :name="fileIcon(art.mime_type)" color="primary" size="md" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label class="text-dark text-weight-bold">{{ art.original_filename }}</q-item-label>
                      <q-item-label class="text-grey-7 text-caption font-medium q-mt-xs">
                        Versi: {{ art.version }} | Ukuran: {{ formatBytes(art.file_size) }}
                      </q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <q-btn
                        flat
                        round
                        color="primary"
                        icon="download"
                        :href="`http://localhost:8000${art.file_path}`"
                        target="_blank"
                      />
                    </q-item-section>
                  </q-item>
                </q-list>
              </div>

              <!-- Validation Action Form -->
              <div class="validation-form q-pa-lg rounded-borders bg-grey-1 border-accent">
                <div class="text-subtitle1 text-dark text-weight-bold q-mb-lg flex items-center">
                  <q-icon name="rate_review" color="primary" class="q-mr-sm" size="24px" />
                  Form Penilaian & Validasi Asesor
                </div>

                <div class="row q-col-gutter-md q-mb-md">
                  <div class="col-12 col-sm-6">
                    <q-select
                      v-model="validationDecision"
                      outlined
                      label="Keputusan Asesor"
                      bg-color="white"
                      :options="[
                        { label: 'Setujui (Approved)', value: 'approved' },
                        { label: 'Butuh Revisi (Revision Needed)', value: 'revision_needed' },
                        { label: 'Tolak (Rejected)', value: 'rejected' }
                      ]"
                      emit-value
                      map-options
                      color="primary"
                      class="modern-select"
                    />
                  </div>
                  <div class="col-12 col-sm-6" v-if="validationDecision === 'approved'">
                    <q-select
                      v-model="validatedLevel"
                      outlined
                      label="Tingkat Level Validasi"
                      bg-color="white"
                      :options="[
                        { label: 'Level 1: Pemula', value: 1 },
                        { label: 'Level 2: Dasar', value: 2 },
                        { label: 'Level 3: Mahir (Target Kelulusan)', value: 3 },
                        { label: 'Level 4: Ahli (Rekomendasi Mentor)', value: 4 }
                      ]"
                      emit-value
                      map-options
                      color="primary"
                      class="modern-select"
                    />
                  </div>
                </div>

                <q-input
                  v-model="validationNotes"
                  type="textarea"
                  outlined
                  bg-color="white"
                  label="Catatan Evaluasi / Umpan Balik Asesor"
                  class="q-mb-lg"
                  color="primary"
                  rows="3"
                />

                <div class="row justify-end">
                  <q-btn
                    label="Simpan Keputusan & Validasi"
                    color="primary"
                    text-color="white"
                    unelevated
                    no-caps
                    icon="check"
                    class="q-px-lg text-weight-bold shadow-2"
                    style="border-radius: 8px; height: 44px;"
                    :loading="submittingValidation"
                    @click="submitValidation"
                  />
                </div>
              </div>
            </q-card-section>
          </q-card>
          <q-card class="content-card text-center q-pa-xl text-grey-6" flat v-else>
            <q-icon name="touch_app" size="64px" class="q-mb-md text-primary" />
            <div class="text-h6 text-weight-bold text-dark">Detail Asesmen & Validasi</div>
            <p class="text-caption text-grey-5 max-width-400 mx-auto q-mt-sm">Pilih salah satu usulan tugas di sebelah kiri untuk memulai validasi dan memberikan evaluasi kompetensi.</p>
          </q-card>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const submissions = ref([])
const loadingList = ref(false)
const selectedSubmission = ref(null)
const filterStatus = ref('submitted')

// Validation Form
const validationDecision = ref('approved')
const validatedLevel = ref(3)
const validationNotes = ref('')
const submittingValidation = ref(false)

const filteredSubmissions = computed(() => {
  if (filterStatus.value === 'all') return submissions.value
  return submissions.value.filter(ev => ev.status === filterStatus.value)
})

async function loadSubmissions() {
  loadingList.value = true
  try {
    const { data } = await api.get('/api/submissions')
    submissions.value = data
    if (selectedSubmission.value) {
      // Refresh current selected if any
      const updated = data.find(x => x.id === selectedSubmission.value.id)
      if (updated) {
        selectedSubmission.value = updated
      }
    }
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memuat daftar usulan tugas'
    })
  } finally {
    loadingList.value = false
  }
}

function selectSubmission(ev) {
  selectedSubmission.value = ev
  validationDecision.value = ev.status === 'submitted' ? 'approved' : ev.status
  validatedLevel.value = ev.validated_level || ev.claimed_level || 3
  validationNotes.value = ''
}

async function submitValidation() {
  if (!selectedSubmission.value) return

  submittingValidation.value = true
  try {
    if (validationDecision.value === 'approved') {
      // Validate endpoint
      await api.post(`/api/submissions/${selectedSubmission.value.id}/validate`, null, {
        params: {
          decision: 'approved',
          validated_level: validatedLevel.value,
          notes: validationNotes.value
        }
      })
    } else {
      // Request revision or reject
      const commentType = validationDecision.value === 'revision_needed' ? 'revision_request' : 'general'
      await api.post(`/api/submissions/${selectedSubmission.value.id}/comments`, {
        comment: validationNotes.value || `Status diubah ke ${validationDecision.value}`,
        comment_type: commentType
      })
      // Update status manually
      await api.put(`/api/submissions/${selectedSubmission.value.id}`, {
        status: validationDecision.value
      })
    }

    $q.notify({
      type: 'positive',
      message: 'Berhasil menyimpan keputusan validasi'
    })
    
    // Refresh
    await loadSubmissions()
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal mengirim keputusan validasi'
    })
  } finally {
    submittingValidation.value = false
  }
}

function statusBgColor(status) {
  const colors = {
    draft: 'grey-2',
    submitted: 'purple-1',
    revision_needed: 'orange-1',
    approved: 'green-1',
    rejected: 'red-1'
  }
  return colors[status] || 'grey'
}

function statusTextColor(status) {
  const colors = {
    draft: 'grey-7',
    submitted: 'purple-8',
    revision_needed: 'orange-9',
    approved: 'green-8',
    rejected: 'red-8'
  }
  return colors[status] || 'grey'
}

function fileIcon(mime) {
  if (!mime) return 'insert_drive_file'
  if (mime.includes('image')) return 'image'
  if (mime.includes('pdf')) return 'picture_as_pdf'
  if (mime.includes('word') || mime.includes('officedocument')) return 'description'
  if (mime.includes('video')) return 'movie'
  return 'insert_drive_file'
}

function formatBytes(bytes, decimals = 2) {
  if (!bytes) return '0 Bytes'
  const k = 1024
  const dm = decimals < 0 ? 0 : decimals
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i]
}

onMounted(() => {
  loadSubmissions()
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
.letter-spacing-1 { letter-spacing: 1px; }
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
  box-shadow: 0 4px 15px rgba(0, 20, 137, 0.1);
}

.bg-primary-1 { background: rgba(0, 20, 137, 0.06); }
.border-bottom-light { border-bottom: 1px solid rgba(0, 0, 0, 0.06); }
.border-light { border: 1px solid rgba(0, 0, 0, 0.06); }

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.full-height-scroll {
  max-height: 75vh;
  overflow-y: auto;
}

.section-title {
  font-size: 1.15rem;
  font-weight: 700;
}

/* List Items */
.evidence-list-item {
  background: #ffffff;
  transition: all 0.3s ease;
}

.evidence-list-item:hover {
  background: rgba(0, 20, 137, 0.02);
  border-color: rgba(0, 20, 137, 0.15) !important;
}

.active-evidence-item {
  background: rgba(0, 20, 137, 0.04) !important;
  border-color: var(--primary-mid) !important;
}

.info-block {
  background: #f8fafc;
  border-left: 4px solid var(--primary-mid);
  padding: 16px;
  border-radius: 0 12px 12px 0;
}

.border-accent {
  border: 1px solid rgba(0, 20, 137, 0.1);
}

.whitespace-pre-wrap {
  white-space: pre-wrap;
}

.artifact-item {
  background: #ffffff;
}

/* Forms & Toggles */
.modern-toggle {
  border-radius: 10px;
  overflow: hidden;
}

.modern-select :deep(.q-field__control) {
  border-radius: 8px;
}
</style>
