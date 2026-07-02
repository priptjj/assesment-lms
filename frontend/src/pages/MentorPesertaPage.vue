<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="page-header q-mb-xl">
      <div class="row items-center justify-between">
        <div>
          <div class="text-h4 text-weight-bold text-white">Peserta Pendampingan Saya</div>
          <div class="text-subtitle1 text-grey-4">Halaman khusus Mentor untuk memantau progres, review tugas, dan memberi arahan coaching</div>
        </div>
      </div>
    </div>

    <!-- Main Grid -->
    <div class="row q-col-gutter-lg">
      <!-- Students List -->
      <div class="col-12 col-md-4">
        <q-card class="glass-card full-height-scroll">
          <q-card-section>
            <div class="section-title">
              <q-icon name="people" color="amber" class="q-mr-sm" size="sm" />
              Daftar Peserta ({{ students.length }})
            </div>
          </q-card-section>
          <q-card-section class="q-pt-none">
            <q-inner-loading :showing="loadingStudents">
              <q-spinner-orbit color="amber" size="40px" />
            </q-inner-loading>

            <q-list separator v-if="students.length > 0">
              <q-item
                v-for="student in students"
                :key="student.id"
                clickable
                :active="selectedStudent?.id === student.id"
                active-class="active-student-item"
                class="student-list-item q-mb-sm rounded-borders"
                @click="selectStudent(student)"
              >
                <q-item-section avatar>
                  <q-avatar color="amber" text-color="dark" class="text-weight-bold">
                    {{ student.full_name.charAt(0) }}
                  </q-avatar>
                </q-item-section>
                <q-item-section>
                  <q-item-label class="text-weight-bold text-white">{{ student.full_name }}</q-item-label>
                  <q-item-label class="text-grey-4 text-caption">{{ student.institution || 'Instansi tidak diset' }}</q-item-label>
                  
                  <!-- Intervention Flags based on CADD rules -->
                  <div class="row q-gutter-xs q-mt-xs" v-if="studentFlags[student.id]">
                    <q-chip
                      v-if="studentFlags[student.id].needsRemedial"
                      label="Wajib Remedial (Lvl 1)"
                      color="negative"
                      text-color="white"
                      size="xs"
                      dense
                    />
                    <q-chip
                      v-if="studentFlags[student.id].needsCoaching"
                      label="Coaching (Lvl 2)"
                      color="warning"
                      text-color="dark"
                      size="xs"
                      dense
                    />
                    <q-chip
                      v-if="studentFlags[student.id].readyForCert"
                      label="Siap Sertifikasi"
                      color="positive"
                      text-color="white"
                      size="xs"
                      dense
                    />
                  </div>
                </q-item-section>
              </q-item>
            </q-list>
            <div v-else-if="!loadingStudents" class="text-center q-pa-xl text-grey-5">
              <q-icon name="group_off" size="48px" class="q-mb-sm" />
              <div>Belum ada peserta yang ditugaskan ke Anda.</div>
            </div>
          </q-card-section>
        </q-card>
      </div>

      <!-- Student details / submission review panel -->
      <div class="col-12 col-md-8">
        <q-card class="glass-card" v-if="selectedStudent">
          <q-card-section class="q-pb-none">
            <div class="row items-center justify-between">
              <div>
                <div class="text-h5 text-white text-weight-bold">
                  Monitoring Progres: {{ selectedStudent.full_name }}
                </div>
                <div class="text-subtitle2 text-grey-4">
                  Email: {{ selectedStudent.email }} | Jabatan: {{ selectedStudent.position || '-' }}
                </div>
              </div>
              <q-btn
                label="Lihat Portofolio Lengkap"
                color="amber-9"
                no-caps
                unelevated
                icon="badge"
                size="sm"
                :to="`/portfolio/${selectedStudent.id}`"
              />
            </div>
            <q-separator dark class="q-my-md" />
          </q-card-section>

          <q-card-section class="q-pt-none">
            <!-- Student Competency Chart / Indicators -->
            <div class="q-mb-lg">
              <div class="text-subtitle1 text-white text-weight-bold q-mb-sm">
                <q-icon name="analytics" color="amber" class="q-mr-xs" />
                Matriks Level Kompetensi Peserta
              </div>
              <div v-if="loadingAnalytics" class="text-center q-pa-md">
                <q-spinner color="amber" size="30px" />
              </div>
              <div v-else-if="studentAnalytics" class="row q-col-gutter-sm">
                <div class="col-12 col-sm-6" v-for="domain in studentAnalytics.domain_analytics" :key="domain.domain_id">
                  <div class="domain-card q-pa-md rounded-borders bg-black-20">
                    <div class="row items-center justify-between q-mb-xs">
                      <span class="text-weight-bold text-white">{{ domain.domain_name }}</span>
                      <q-chip
                        :label="`Level ${domain.current_level}`"
                        :color="levelColor(domain.current_level)"
                        text-color="white"
                        size="xs"
                        dense
                      />
                    </div>
                    <q-linear-progress
                      :value="domain.current_level / 4"
                      :color="levelColor(domain.current_level)"
                      track-color="grey-9"
                      size="8px"
                      rounded
                    />
                    <div class="row justify-between text-caption text-grey-5 q-mt-xs">
                      <span>Tugas: {{ domain.approved_submission_count }} / {{ domain.submission_count }} disetujui</span>
                      <span v-if="domain.current_level === 1" class="text-negative text-weight-bold">Wajib Remedial!</span>
                      <span v-else-if="domain.current_level === 2" class="text-warning text-weight-bold">Coaching!</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Student Submissions requiring Review -->
            <div class="q-mb-lg">
              <div class="text-subtitle1 text-white text-weight-bold q-mb-sm">
                <q-icon name="rate_review" color="amber" class="q-mr-xs" />
                Tugas Peserta & Kebutuhan Umpan Balik / Review
              </div>

              <div v-if="loadingSubmissions" class="text-center q-pa-md">
                <q-spinner color="amber" size="30px" />
              </div>
              <q-list separator class="bg-black-20 rounded-borders" v-else-if="studentSubmissions.length > 0">
                <q-item v-for="ev in studentSubmissions" :key="ev.id" class="q-py-md">
                  <q-item-section>
                    <q-item-label class="text-weight-bold text-white">{{ ev.title }}</q-item-label>
                    <q-item-label class="text-grey-4 text-caption q-my-xs">
                      Bidang: {{ ev.domain?.code }} | Klaim Level: Level {{ ev.claimed_level }} | Versi: {{ ev.version }}
                    </q-item-label>
                    <p class="text-grey-4 text-caption q-mt-xs">{{ ev.description || 'Tidak ada deskripsi' }}</p>

                    <!-- Files -->
                    <div class="q-mt-sm">
                      <div class="text-caption text-amber text-weight-bold q-mb-xs">Lampiran Diunggah:</div>
                      <div class="row q-gutter-sm">
                        <q-btn
                          v-for="art in ev.artifacts"
                          :key="art.id"
                          dark
                          dense
                          no-caps
                          unelevated
                          color="grey-9"
                          icon="download"
                          size="xs"
                          :label="art.original_filename"
                          :href="`http://localhost:8000${art.file_path}`"
                          target="_blank"
                          class="q-px-sm"
                        />
                      </div>
                    </div>

                    <!-- Add Comment Section -->
                    <div class="comment-section q-mt-md q-pa-sm bg-black-10 rounded-borders border-accent-dashed">
                      <div class="text-caption text-white text-weight-bold q-mb-xs">Berikan Umpan Balik / Minta Revisi:</div>
                      <q-input
                        v-model="feedbackText[ev.id]"
                        type="textarea"
                        dark
                        filled
                        dense
                        label="Umpan balik mentor..."
                        color="amber"
                        rows="2"
                        class="q-mb-sm"
                      />
                      <div class="row justify-end q-gutter-sm">
                        <q-btn
                          label="Minta Revisi (Revision Required)"
                          color="warning"
                          text-color="dark"
                          no-caps
                          dense
                          unelevated
                          size="sm"
                          icon="edit"
                          :loading="sendingComment[ev.id]"
                          @click="submitComment(ev.id, 'revision_request')"
                        />
                        <q-btn
                          label="Kirim Komentar (General)"
                          color="amber-9"
                          no-caps
                          dense
                          unelevated
                          size="sm"
                          icon="send"
                          :loading="sendingComment[ev.id]"
                          @click="submitComment(ev.id, 'general')"
                        />
                      </div>
                    </div>
                  </q-item-section>
                  <q-item-section side top>
                    <q-chip :label="statusLabel(ev.status)" :color="statusColor(ev.status)" text-color="white" size="xs" />
                  </q-item-section>
                </q-item>
              </q-list>
              <div class="text-center text-grey-5 q-pa-md bg-black-20 rounded-borders" v-else>
                Peserta belum mengunggah tugas.
              </div>
            </div>
          </q-card-section>
        </q-card>
        <q-card class="glass-card text-center q-pa-xl text-grey-4" v-else>
          <q-icon name="people" size="64px" class="q-mb-md text-amber" />
          <div class="text-h6 text-weight-bold">Monitoring & Bimbingan Mentor</div>
          <div>Pilih salah satu peserta di sebelah kiri untuk melihat progres dan melakukan review.</div>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const students = ref([])
const studentFlags = ref({})
const loadingStudents = ref(false)
const selectedStudent = ref(null)

// Student details loaders
const loadingAnalytics = ref(false)
const loadingSubmissions = ref(false)
const studentAnalytics = ref(null)
const studentSubmissions = ref([])

// Feedback states
const feedbackText = ref({})
const sendingComment = ref({})

async function loadStudents() {
  loadingStudents.value = true
  try {
    const { data } = await api.get('/api/users/mentor-assignments/my-peserta')
    students.value = data
    // Fetch flags for each student
    for (const student of data) {
      fetchStudentFlags(student.id)
    }
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memuat daftar peserta'
    })
  } finally {
    loadingStudents.value = false
  }
}

async function fetchStudentFlags(studentId) {
  try {
    const { data } = await api.get(`/api/analytics/user/${studentId}`)
    const domainAnalytics = data.domain_analytics || []
    
    const levels = domainAnalytics.map(d => d.current_level)
    const hasLevel1 = levels.some(lvl => lvl === 1)
    const level2Count = levels.filter(lvl => lvl === 2).length
    const allL3Or4 = levels.length > 0 && levels.every(lvl => lvl >= 3)
    
    studentFlags.value[studentId] = {
      needsRemedial: hasLevel1,
      needsCoaching: level2Count >= 2,
      readyForCert: allL3Or4
    }
  } catch (e) {
    console.error(e)
  }
}

async function selectStudent(student) {
  selectedStudent.value = student
  loadingAnalytics.value = true
  loadingSubmissions.value = true
  feedbackText.value = {}
  
  try {
    // 1. Get analytics
    const resAnal = await api.get(`/api/analytics/user/${student.id}`)
    studentAnalytics.value = resAnal.data
    
    // 2. Get submissions
    const resEv = await api.get(`/api/submissions`, {
      params: { user_id: student.id }
    })
    studentSubmissions.value = resEv.data
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memuat detail peserta'
    })
  } finally {
    loadingAnalytics.value = false
    loadingSubmissions.value = false
  }
}

async function submitComment(submissionId, commentType) {
  const text = feedbackText.value[submissionId]
  if (!text) {
    $q.notify({
      type: 'warning',
      message: 'Tulis komentar atau revisi terlebih dahulu'
    })
    return
  }

  sendingComment.value[submissionId] = true
  try {
    await api.post(`/api/submissions/${submissionId}/comments`, {
      comment: text,
      comment_type: commentType
    })

    $q.notify({
      type: 'positive',
      message: 'Feedback berhasil dikirim'
    })
    
    // Clear and refresh
    feedbackText.value[submissionId] = ''
    if (selectedStudent.value) {
      const resEv = await api.get(`/api/submissions`, {
        params: { user_id: selectedStudent.value.id }
      })
      studentSubmissions.value = resEv.data
    }
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal mengirim komentar'
    })
  } finally {
    sendingComment.value[submissionId] = false
  }
}

function statusColor(status) {
  const colors = {
    draft: 'grey-7',
    submitted: 'purple',
    revision_needed: 'warning',
    approved: 'positive',
    rejected: 'negative'
  }
  return colors[status] || 'grey'
}

function statusLabel(status) {
  const l = { draft: 'Draft', submitted: 'Dikumpulkan', revision_needed: 'Perlu Revisi', approved: 'Disetujui', rejected: 'Ditolak' }
  return l[status] || status
}

function levelColor(level) {
  const colors = { 0: 'grey', 1: 'red', 2: 'orange', 3: 'blue', 4: 'positive' }
  return colors[level] || 'grey'
}

onMounted(() => {
  loadStudents()
})
</script>

<style scoped>
.lms-page {
  background: linear-gradient(135deg, #0f0c29 0%, #1a1040 50%, #24243e 100%);
  min-height: 100vh;
  position: relative;
}

.page-bg {
  position: fixed;
  inset: 0;
  background:
    radial-gradient(circle at 20% 50%, rgba(124, 58, 237, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255, 215, 0, 0.05) 0%, transparent 50%);
  pointer-events: none;
}

.glass-card {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  color: white;
}

.full-height-scroll {
  max-height: 75vh;
  overflow-y: auto;
}

.section-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: white;
  display: flex;
  align-items: center;
}

.student-list-item {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.student-list-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.2);
}

.active-student-item {
  background: rgba(255, 215, 0, 0.12) !important;
  border-color: #ffd700 !important;
}

.domain-card {
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.bg-black-10 {
  background: rgba(0, 0, 0, 0.15);
}

.bg-black-20 {
  background: rgba(0, 0, 0, 0.3);
}

.border-accent-dashed {
  border: 1px dashed rgba(255, 215, 0, 0.2);
}
</style>
