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
              <q-icon name="folder_open" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Portofolio & Tugas
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Kelola, unggah, dan ajukan bukti tugas serta portofolio hasil belajar Anda
              </div>
            </div>
          </div>
          <div>
            <q-btn
              v-if="authStore.isPeserta"
              unelevated
              no-caps
              color="primary"
              icon="add"
              label="Tambah Tugas"
              class="action-btn text-weight-bold shadow-sm"
              @click="showCreateDialog = true"
            />
          </div>
        </div>
      </div>

      <!-- Status filter tabs -->
      <q-card class="content-card q-mb-xl" flat>
        <q-tabs
          v-model="statusFilter"
          active-color="primary"
          indicator-color="primary"
          align="left"
          class="text-grey-7 font-semibold"
          no-caps
        >
          <q-tab name="all" label="Semua" class="q-py-md" />
          <q-tab name="draft" label="Draft" class="q-py-md" />
          <q-tab name="submitted" label="Dikumpulkan" class="q-py-md" />
          <q-tab name="revision_needed" label="Perlu Revisi" class="q-py-md" />
          <q-tab name="approved" label="Disetujui" class="q-py-md" />
        </q-tabs>
      </q-card>

      <!-- Loading State -->
      <div v-if="loading" class="text-center q-pa-xl">
        <q-spinner-orbit size="64px" color="primary" />
      </div>

      <!-- Submissions Grid -->
      <div v-else>
        <div class="row q-col-gutter-lg" v-if="filteredSubmissions.length > 0">
          <div v-for="ev in filteredSubmissions" :key="ev.id" class="col-12 col-md-6">
            <q-card
              class="evidence-grid-card cursor-pointer flex flex-column justify-between"
              :class="`status-${ev.status}`"
              flat
              @click="router.push(`/tugas/${ev.id}`)"
            >
              <q-card-section class="q-pa-lg">
                <div class="row items-start justify-between no-wrap q-mb-md">
                  <div class="row items-center q-gutter-xs">
                    <q-chip
                      :label="ev.domain?.code || 'Bidang'"
                      color="blue-1"
                      text-color="primary"
                      size="xs"
                      dense
                      class="text-weight-bold"
                    />
                    <q-chip
                      :label="statusLabel(ev.status)"
                      :color="statusColor(ev.status)"
                      text-color="white"
                      size="xs"
                      dense
                      class="text-weight-bold"
                    />
                    <q-chip
                      v-if="ev.version > 1"
                      :label="`v${ev.version}`"
                      color="grey-2"
                      text-color="grey-8"
                      size="xs"
                      dense
                      class="text-weight-bold"
                    />
                  </div>
                  <q-avatar
                    :icon="statusIcon(ev.status)"
                    :color="statusBgColor(ev.status)"
                    :text-color="statusIconColor(ev.status)"
                    size="36px"
                  />
                </div>

                <div class="text-subtitle1 text-weight-bold text-dark q-mb-xs line-clamp-1">
                  {{ ev.title }}
                </div>
                <div class="text-caption text-grey-6 font-medium line-clamp-1">
                  {{ ev.domain?.name || 'Belum dihubungkan ke bidang penilaian' }}
                </div>
              </q-card-section>

              <div>
                <!-- Metadata Chips -->
                <q-card-section class="q-px-lg q-pt-none q-pb-md">
                  <div class="row q-col-gutter-xs">
                    <div class="col-auto">
                      <q-chip
                        icon="attach_file"
                        :label="`${ev.artifacts?.length || 0} Lampiran`"
                        color="grey-1"
                        text-color="grey-7"
                        size="xs"
                        dense
                        class="font-semibold"
                      />
                    </div>
                    <div class="col-auto" v-if="ev.claimed_level">
                      <q-chip
                        icon="grade"
                        :label="`Klaim Level ${ev.claimed_level}`"
                        color="amber-1"
                        text-color="amber-9"
                        size="xs"
                        dense
                        class="text-weight-bold"
                      />
                    </div>
                    <div class="col-auto" v-if="ev.validated_level">
                      <q-chip
                        icon="verified"
                        :label="`Validasi Level ${ev.validated_level}`"
                        color="green-1"
                        text-color="positive"
                        size="xs"
                        dense
                        class="text-weight-bold"
                      />
                    </div>
                    <div class="col-auto">
                      <q-chip
                        icon="comment"
                        :label="`${ev.comments?.length || 0} Umpan Balik`"
                        color="grey-1"
                        text-color="grey-7"
                        size="xs"
                        dense
                        class="font-semibold"
                      />
                    </div>
                  </div>

                  <!-- Last comment preview -->
                  <div v-if="ev.comments?.length" class="comment-preview q-mt-sm">
                    <div class="row items-center no-wrap text-caption text-grey-7 font-medium">
                      <q-icon name="chat" size="14px" color="primary" class="q-mr-xs" />
                      <span class="ellipsis">
                        {{ ev.comments[ev.comments.length - 1]?.comment }}
                      </span>
                    </div>
                  </div>
                </q-card-section>

                <q-separator class="q-mx-lg" style="opacity: 0.5;" />

                <q-card-actions class="q-px-lg q-py-md row items-center justify-between">
                  <div class="text-caption text-grey-5 font-semibold">
                    Diperbarui: {{ formatDate(ev.updated_at) }}
                  </div>
                  <div class="row q-gutter-xs">
                    <q-btn
                      v-if="ev.status === 'draft' && authStore.isPeserta"
                      unelevated
                      no-caps
                      icon="send"
                      label="Submit"
                      color="primary"
                      size="sm"
                      class="q-px-md font-bold"
                      style="border-radius: 8px;"
                      @click.stop="submitSubmission(ev.id)"
                    />
                  </div>
                </q-card-actions>
              </div>
            </q-card>
          </div>
        </div>

        <!-- Empty State -->
        <div class="text-center q-pa-xl content-card" flat v-else>
          <q-avatar icon="folder_open" color="primary-1" text-color="primary" size="80px" class="q-mb-md" />
          <div class="text-h6 text-weight-bold text-dark">
            {{ statusFilter === 'all' ? 'Belum ada tugas.' : 'Tidak ada tugas dengan status ini' }}
          </div>
          <p class="text-caption text-grey-6 max-width-400 mx-auto q-mt-sm" v-if="authStore.isPeserta && statusFilter === 'all'">
            Silakan unggah atau kumpulkan tugas pertama Anda untuk memulai proses penilaian portofolio kompetensi.
          </p>
          <q-btn
            v-if="authStore.isPeserta && statusFilter === 'all'"
            unelevated
            no-caps
            color="primary"
            label="Buat Tugas Baru"
            class="q-mt-md font-bold action-btn"
            @click="showCreateDialog = true"
          />
        </div>
      </div>
    </div>

    <!-- Create Submission Dialog -->
    <q-dialog v-model="showCreateDialog" persistent>
      <q-card style="width: 500px; max-width: 95vw; border-radius: 20px;" class="dialog-card shadow-5">
        <q-card-section class="q-px-lg q-pt-lg q-pb-md">
          <div class="row items-center justify-between">
            <div class="text-h6 text-weight-bolder text-dark letter-spacing-tight">Buat Tugas Baru</div>
            <q-btn icon="close" flat round dense v-close-popup color="grey-6" />
          </div>
        </q-card-section>
        
        <q-separator style="opacity: 0.5;" />

        <q-card-section class="q-pa-lg">
          <q-form @submit="createSubmission" class="q-gutter-y-md">
            <div>
              <label class="input-label text-weight-semibold text-dark q-mb-xs block">Bidang Penilaian *</label>
              <q-select
                v-model="newSubmission.domain_id"
                :options="domainOptions"
                emit-value
                map-options
                outlined
                dense
                color="primary"
                class="modern-select"
                :rules="[v => !!v || 'Pilih bidang penilaian']"
                hide-bottom-space
              />
            </div>

            <div>
              <label class="input-label text-weight-semibold text-dark q-mb-xs block">Judul Tugas *</label>
              <q-input
                v-model="newSubmission.title"
                placeholder="Masukkan judul tugas"
                outlined
                dense
                color="primary"
                class="modern-select"
                :rules="[v => !!v || 'Judul diperlukan']"
                hide-bottom-space
              />
            </div>

            <div>
              <label class="input-label text-weight-semibold text-dark q-mb-xs block">Deskripsi</label>
              <q-input
                v-model="newSubmission.description"
                placeholder="Jelaskan secara singkat rincian tugas ini"
                type="textarea"
                rows="3"
                outlined
                dense
                color="primary"
                class="modern-select"
              />
            </div>

            <div>
              <label class="input-label text-weight-semibold text-dark q-mb-xs block">Level yang Diklaim</label>
              <q-select
                v-model="newSubmission.claimed_level"
                :options="[1,2,3,4].map(l => ({ label: `Level ${l}`, value: l }))"
                emit-value
                map-options
                clearable
                outlined
                dense
                color="primary"
                class="modern-select"
                placeholder="Pilih level kompetensi yang diklaim"
              />
            </div>

            <q-separator class="q-my-md" style="opacity: 0.5;" />

            <div class="row justify-end q-gutter-sm">
              <q-btn flat no-caps label="Batal" v-close-popup class="q-px-md font-semibold text-grey-7" style="border-radius: 8px;" />
              <q-btn type="submit" unelevated no-caps color="primary" label="Buat Tugas" class="q-px-lg font-bold" style="border-radius: 8px;" />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()
const loading = ref(false)
const submissions = ref([])
const domains = ref([])
const statusFilter = ref('all')
const showCreateDialog = ref(false)
const newSubmission = ref({ domain_id: null, title: '', description: '', claimed_level: null })

const domainOptions = computed(() => domains.value.map(d => ({ label: d.name, value: d.id })))

const filteredSubmissions = computed(() => {
  if (statusFilter.value === 'all') return submissions.value
  return submissions.value.filter(e => e.status === statusFilter.value)
})

function statusLabel(s) {
  const labels = { draft: 'Draft', submitted: 'Dikumpulkan', revision_needed: 'Perlu Revisi', approved: 'Disetujui', rejected: 'Ditolak' }
  return labels[s] || s
}
function statusColor(s) {
  const colors = { draft: 'grey-7', submitted: 'blue-8', revision_needed: 'orange-8', approved: 'positive', rejected: 'negative' }
  return colors[s] || 'grey'
}
function statusBgColor(s) {
  const colors = { draft: 'grey-1', submitted: 'blue-1', revision_needed: 'orange-1', approved: 'green-1', rejected: 'red-1' }
  return colors[s] || 'grey-1'
}
function statusIconColor(s) {
  const colors = { draft: 'grey-7', submitted: 'primary', revision_needed: 'orange-9', approved: 'positive', rejected: 'negative' }
  return colors[s] || 'grey-7'
}
function statusIcon(s) {
  const icons = { draft: 'edit_note', submitted: 'pending', revision_needed: 'refresh', approved: 'verified', rejected: 'cancel' }
  return icons[s] || 'article'
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' }) : '-'
}

async function submitSubmission(id) {
  try {
    await api.post(`/api/submissions/${id}/submit`)
    $q.notify({ type: 'positive', message: 'Tugas berhasil dikumpulkan' })
    await loadSubmissions()
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal mengumpulkan tugas' })
  }
}

async function createSubmission() {
  try {
    const { data } = await api.post('/api/submissions/', newSubmission.value)
    showCreateDialog.value = false
    newSubmission.value = { domain_id: null, title: '', description: '', claimed_level: null }
    router.push(`/tugas/${data.id}`)
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal membuat tugas' })
  }
}

async function loadSubmissions() {
  loading.value = true
  try {
    const { data } = await api.get('/api/submissions/')
    submissions.value = data || []
  } catch (e) {} finally { loading.value = false }
}

onMounted(async () => {
  try {
    const { data } = await api.get('/api/competency/domains')
    domains.value = data || []
  } catch (e) {}
  await loadSubmissions()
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

/* Line clamping */
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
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

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
  overflow: hidden;
}

/* Evidence Cards */
.evidence-grid-card {
  background: #ffffff;
  border-radius: 20px;
  border: 1px solid rgba(0,0,0,0.05);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
  border-left: 4px solid transparent;
}

.evidence-grid-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(0,20,137,0.06);
  border-color: rgba(0,20,137,0.12);
}

.evidence-grid-card.status-approved { border-left-color: #2e7d32; }
.evidence-grid-card.status-revision_needed { border-left-color: #f59e0b; }
.evidence-grid-card.status-submitted { border-left-color: #001489; }
.evidence-grid-card.status-rejected { border-left-color: #d32f2f; }

.comment-preview {
  background: rgba(0, 20, 137, 0.03);
  border-radius: 10px;
  padding: 10px 12px;
  border: 1px solid rgba(0, 20, 137, 0.05);
}

/* Action & Dialog Button overrides */
.action-btn {
  border-radius: 12px;
  padding: 10px 20px;
}

.dialog-card {
  background: #ffffff;
  border: 1px solid rgba(0,0,0,0.05);
  overflow: hidden;
}

.input-label {
  font-size: 0.85rem;
  margin-bottom: 4px;
}

.modern-select :deep(.q-field__control) {
  border-radius: 10px;
}
</style>
