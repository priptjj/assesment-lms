<template>
  <q-page class="lms-page">
    <div class="page-bg"></div>
    <div class="q-pa-md" v-if="submission">
      <!-- Breadcrumb -->
      <div class="row items-center q-mb-lg q-gutter-sm">
        <q-btn flat dense no-caps icon="arrow_back" label="Tugas" to="/tugas" color="grey-4" />
        <q-icon name="chevron_right" color="grey-6" />
        <span class="text-white">{{ submission.title }}</span>
      </div>

      <div class="row q-col-gutter-lg">
        <!-- Main Content -->
        <div class="col-12 col-md-8">
          <!-- Submission Header Card -->
          <q-card class="content-card q-mb-lg">
            <q-card-section>
              <div class="row items-start">
                <div class="col">
                  <div class="row q-gutter-xs q-mb-sm">
                    <q-chip :label="submission.domain?.code" color="primary" text-color="white" size="sm" dense />
                    <q-chip :label="statusLabel(submission.status)" :color="statusColor(submission.status)" text-color="white" size="sm" dense />
                    <q-chip :label="`Versi ${submission.version}`" color="grey-7" text-color="white" size="sm" dense />
                  </div>
                  <div class="text-h5 text-white text-weight-bold">{{ submission.title }}</div>
                  <div class="text-grey-4 q-mt-xs">{{ submission.domain?.name }}</div>
                </div>
                <q-icon :name="statusIcon(submission.status)" :color="statusColor(submission.status)" size="40px" />
              </div>

              <div v-if="submission.description" class="q-mt-md text-grey-3">
                {{ submission.description }}
              </div>

              <div class="row q-gutter-sm q-mt-md">
                <q-chip v-if="submission.claimed_level" icon="grade"
                  :label="`Klaim Level ${submission.claimed_level}`" color="amber-9" text-color="white" size="sm" />
                <q-chip v-if="submission.validated_level" icon="verified"
                  :label="`Tervalidasi Level ${submission.validated_level}`" color="positive" text-color="white" size="sm" />
              </div>
            </q-card-section>

            <!-- Actions for peserta -->
            <q-card-actions v-if="authStore.isPeserta && submission.status !== 'approved'">
              <q-btn flat no-caps icon="send" label="Kumpulkan Tugas" color="amber"
                v-if="submission.status === 'draft'"
                :disable="!submission.artifacts?.length"
                @click="submitSubmission" />
              <q-tooltip v-if="submission.status === 'draft' && !submission.artifacts?.length" anchor="top middle" self="bottom middle">
                Unggah minimal 1 lampiran sebelum mengumpulkan
              </q-tooltip>
            </q-card-actions>
          </q-card>

          <!-- Artifacts Upload -->
          <q-card class="content-card q-mb-lg">
            <q-card-section>
              <div class="section-title q-mb-md">
                <q-icon name="attach_file" class="q-mr-sm" color="amber" />
                Lampiran Tugas ({{ submission.artifacts?.length || 0 }})
              </div>

              <!-- Upload zone -->
              <div
                v-if="authStore.isPeserta && submission.status !== 'approved'"
                class="upload-zone q-mb-md"
                @dragover.prevent
                @drop.prevent="handleDrop"
                @click="$refs.fileInput.click()"
              >
                <q-icon name="cloud_upload" size="40px" color="amber" />
                <div class="text-white q-mt-sm">Klik atau seret file ke sini</div>
                <div class="text-grey-5 text-caption">PDF, DOC, JPG, PNG, MP4 (maks 50MB)</div>
                <input ref="fileInput" type="file" multiple hidden @change="handleFileSelect" />
              </div>

              <!-- Upload progress -->
              <div v-if="uploading" class="q-mb-md">
                <div class="text-grey-4 text-caption q-mb-xs">Mengunggah...</div>
                <q-linear-progress indeterminate color="amber" />
              </div>

              <!-- Artifacts List -->
              <div v-for="artifact in submission.artifacts" :key="artifact.id" class="artifact-item q-mb-sm">
                <div class="row items-center q-gutter-sm">
                  <q-icon :name="fileIcon(artifact.mime_type)" :color="fileColor(artifact.mime_type)" size="sm" />
                  <div class="col">
                    <div class="text-white text-caption text-weight-medium">{{ artifact.original_filename }}</div>
                    <div class="text-grey-5 text-caption">
                      v{{ artifact.version }} • {{ formatSize(artifact.file_size) }} • {{ formatDate(artifact.uploaded_at) }}
                    </div>
                  </div>
                  <q-btn flat dense round icon="download" color="grey-4" size="sm"
                    :href="artifact.file_path" target="_blank" />
                  <q-btn v-if="authStore.isPeserta && submission.status !== 'approved'"
                    flat dense round icon="delete" color="negative" size="sm"
                    @click="deleteArtifact(artifact.id)" />
                </div>
              </div>

              <div v-if="!submission.artifacts?.length" class="text-center text-grey-6 q-pa-lg">
                <q-icon name="attach_file" size="36px" />
                <div>Belum ada lampiran diunggah</div>
              </div>
            </q-card-section>
          </q-card>

          <!-- Comments -->
          <q-card class="content-card">
            <q-card-section>
              <div class="section-title q-mb-md">
                <q-icon name="comment" class="q-mr-sm" color="amber" />
                Umpan Balik ({{ submission.comments?.length || 0 }})
              </div>

              <div v-for="comment in submission.comments" :key="comment.id" class="comment-item q-mb-sm">
                <div class="row items-start q-gutter-sm">
                  <q-avatar size="32px" :color="roleColor(comment.author?.role)" text-color="white">
                    {{ comment.author?.full_name?.charAt(0) }}
                  </q-avatar>
                  <div class="col">
                    <div class="row items-center q-gutter-xs">
                      <span class="text-white text-caption text-weight-bold">{{ comment.author?.full_name }}</span>
                      <q-chip :label="roleLabel(comment.author?.role)" size="xs" color="grey-8" text-color="white" dense />
                      <q-chip :label="commentTypeLabel(comment.comment_type)" :color="commentTypeColor(comment.comment_type)"
                        text-color="white" size="xs" dense />
                    </div>
                    <div class="text-grey-3 text-caption q-mt-xs">{{ comment.comment }}</div>
                    <div class="text-grey-6 text-caption">{{ formatDate(comment.created_at) }}</div>
                  </div>
                </div>
              </div>

              <!-- Add comment -->
              <div class="q-mt-lg">
                <q-input
                  v-model="newComment.comment"
                  type="textarea" rows="3"
                  label="Tambah Komentar"
                  outlined dense dark
                  class="q-mb-sm"
                />
                <div class="row items-center q-gutter-sm">
                  <q-select
                    v-if="!authStore.isPeserta"
                    v-model="newComment.comment_type"
                    :options="commentTypeOptions"
                    emit-value map-options
                    label="Tipe Komentar"
                    outlined dense dark
                    style="min-width: 180px"
                  />
                  <q-btn unelevated no-caps color="amber" text-color="dark"
                    icon="send" label="Kirim" @click="addComment"
                    :disable="!newComment.comment" />
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>

        <!-- Sidebar -->
        <div class="col-12 col-md-4">
          <!-- Revision History -->
          <q-card class="content-card q-mb-lg">
            <q-card-section>
              <div class="section-title q-mb-md">
                <q-icon name="history" class="q-mr-sm" color="amber" />
                Riwayat Pengumpulan
              </div>
              <q-timeline color="amber" dark>
                <q-timeline-entry
                  v-for="rev in submission.revisions"
                  :key="rev.id"
                  :title="`Revisi #${rev.revision_number}`"
                  :subtitle="formatDate(rev.revised_at)"
                  icon="refresh"
                >
                  <div class="text-caption text-grey-4">
                    {{ statusLabel(rev.status_before) }} → {{ statusLabel(rev.status_after) }}
                  </div>
                  <div v-if="rev.notes" class="text-caption text-grey-5">{{ rev.notes }}</div>
                </q-timeline-entry>
                <q-timeline-entry title="Tugas Dibuat" icon="add_circle" color="blue">
                  <div class="text-caption text-grey-4">{{ formatDate(submission.created_at) }}</div>
                </q-timeline-entry>
              </q-timeline>
            </q-card-section>
          </q-card>

          <!-- Asesor Validation Panel -->
          <q-card v-if="authStore.isAsesor || authStore.isAdmin" class="content-card">
            <q-card-section>
              <div class="section-title q-mb-md">
                <q-icon name="fact_check" class="q-mr-sm" color="amber" />
                Panel Validasi Asesor
              </div>
              <div class="q-gutter-md">
                <q-select
                  v-model="validation.validated_level"
                  :options="[1,2,3,4].map(l => ({ label: `Level ${l}`, value: l }))"
                  emit-value map-options label="Level yang Divalidasi"
                  outlined dense dark
                />
                <q-input v-model="validation.notes" label="Catatan Validasi"
                  type="textarea" rows="3" outlined dense dark />
                <div class="row q-gutter-sm">
                  <q-btn unelevated no-caps color="positive" icon="check"
                    label="Setujui" @click="validateSubmission('approved')" />
                  <q-btn unelevated no-caps color="negative" icon="close"
                    label="Tolak" @click="validateSubmission('rejected')" />
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>
    </div>

    <div v-else-if="loading" class="flex flex-center" style="min-height: 80vh">
      <q-spinner-orbit size="80px" color="amber" />
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()
const loading = ref(false)
const uploading = ref(false)
const submission = ref(null)
const newComment = ref({ comment: '', comment_type: 'general' })
const validation = ref({ validated_level: null, notes: '' })
const fileInput = ref(null)

const commentTypeOptions = [
  { label: 'Umum', value: 'general' },
  { label: 'Minta Revisi', value: 'revision_request' },
  { label: 'Persetujuan', value: 'approval' },
]

function statusLabel(s) {
  const l = { draft: 'Draft', submitted: 'Dikumpulkan', revision_needed: 'Perlu Revisi', approved: 'Disetujui', rejected: 'Ditolak' }
  return l[s] || s
}
function statusColor(s) {
  const c = { draft: 'grey', submitted: 'blue', revision_needed: 'orange', approved: 'positive', rejected: 'negative' }
  return c[s] || 'grey'
}
function statusIcon(s) {
  const i = { draft: 'edit_note', submitted: 'pending', revision_needed: 'refresh', approved: 'verified', rejected: 'cancel' }
  return i[s] || 'article'
}
function roleColor(r) {
  const c = { peserta: 'amber-9', mentor: 'blue', asesor: 'teal', admin: 'purple', sertifikasi: 'orange' }
  return c[r] || 'grey'
}
function roleLabel(r) {
  const l = { peserta: 'Peserta', mentor: 'Mentor', asesor: 'Asesor', admin: 'Admin', sertifikasi: 'Sertifikasi' }
  return l[r] || r
}
function commentTypeLabel(t) {
  const l = { general: 'Umum', revision_request: 'Revisi', approval: 'Persetujuan' }
  return l[t] || t
}
function commentTypeColor(t) {
  const c = { general: 'grey-7', revision_request: 'orange', approval: 'positive' }
  return c[t] || 'grey'
}
function fileIcon(mime) {
  if (!mime) return 'attach_file'
  if (mime.includes('image')) return 'image'
  if (mime.includes('video')) return 'videocam'
  if (mime.includes('pdf')) return 'picture_as_pdf'
  return 'description'
}
function fileColor(mime) {
  if (!mime) return 'grey'
  if (mime.includes('image')) return 'blue'
  if (mime.includes('video')) return 'purple'
  if (mime.includes('pdf')) return 'red'
  return 'grey'
}
function formatSize(bytes) {
  if (!bytes) return '-'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return Math.round(bytes / 1024) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '-'
}

async function loadEvidence() {
  loading.value = true
  try {
    const { data } = await api.get(`/api/submissions/${route.params.id}`)
    submission.value = data
  } catch (e) { router.push('/tugas') } finally { loading.value = false }
}

async function submitSubmission() {
  try {
    await api.post(`/api/submissions/${submission.value.id}/submit`)
    $q.notify({ type: 'positive', message: 'Tugas berhasil dikumpulkan untuk direview' })
    await loadEvidence()
  } catch (e) { $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal mengumpulkan tugas' }) }
}

async function handleDrop(e) {
  const files = Array.from(e.dataTransfer.files)
  for (const file of files) await uploadFile(file)
}

async function handleFileSelect(e) {
  const files = Array.from(e.target.files)
  for (const file of files) await uploadFile(file)
}

async function uploadFile(file) {
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', file)
    await api.post(`/api/submissions/${submission.value.id}/artifacts`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    $q.notify({ type: 'positive', message: `${file.name} berhasil diunggah` })
    await loadEvidence()
  } catch (e) {
    $q.notify({ type: 'negative', message: `Gagal mengunggah ${file.name}` })
  } finally { uploading.value = false }
}

async function deleteArtifact(artifactId) {
  try {
    await api.delete(`/api/submissions/${submission.value.id}/artifacts/${artifactId}`)
    await loadEvidence()
  } catch (e) { $q.notify({ type: 'negative', message: 'Gagal menghapus lampiran' }) }
}

async function addComment() {
  try {
    await api.post(`/api/submissions/${submission.value.id}/comments`, newComment.value)
    newComment.value.comment = ''
    await loadEvidence()
  } catch (e) { $q.notify({ type: 'negative', message: 'Gagal menambah komentar' }) }
}

async function validateSubmission(decision) {
  try {
    await api.post(`/api/submissions/${submission.value.id}/validate`, null, {
      params: { decision, validated_level: validation.value.validated_level, notes: validation.value.notes }
    })
    $q.notify({ type: decision === 'approved' ? 'positive' : 'negative',
      message: `Tugas ${decision === 'approved' ? 'disetujui' : 'ditolak'}` })
    await loadEvidence()
  } catch (e) { $q.notify({ type: 'negative', message: 'Gagal validasi' }) }
}

onMounted(loadEvidence)
</script>

<style scoped>
.lms-page {
  background: linear-gradient(135deg, #0f0c29 0%, #1a1040 50%, #24243e 100%);
  min-height: 100vh;
}
.page-bg {
  position: fixed; inset: 0;
  background: radial-gradient(circle at 20% 50%, rgba(124, 58, 237, 0.1) 0%, transparent 50%);
  pointer-events: none;
}
.content-card {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
  color: white;
}
.section-title { font-size: 1rem; font-weight: 700; color: white; display: flex; align-items: center; }
.upload-zone {
  border: 2px dashed rgba(255,215,0,0.3);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  background: rgba(255,215,0,0.03);
}
.upload-zone:hover {
  border-color: rgba(255,215,0,0.6);
  background: rgba(255,215,0,0.06);
}
.artifact-item {
  background: rgba(255,255,255,0.04);
  border-radius: 8px;
  padding: 10px 12px;
  border: 1px solid rgba(255,255,255,0.08);
}
.comment-item {
  background: rgba(255,255,255,0.04);
  border-radius: 10px;
  padding: 12px;
}
</style>
