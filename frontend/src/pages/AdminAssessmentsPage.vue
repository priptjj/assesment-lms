<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position">
      <!-- Welcome Header -->
      <div class="page-header q-mb-xl animate-fade-in-up">
        <div class="row items-center justify-between q-col-gutter-md">
          <div>
            <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
              Kelola Asesmen Kompetensi
            </div>
            <div class="text-subtitle1 text-grey-7 font-medium">
              Buat ujian adaptif (Diagnostic/Remedial/Summative) dan atur bank soal CADD
            </div>
          </div>
          <div>
            <q-btn
              label="Tambah Asesmen Baru"
              color="primary"
              icon="add"
              no-caps
              unelevated
              class="shadow-2 q-px-lg text-weight-bold"
              style="border-radius: 12px; height: 48px;"
              @click="openAssessmentDialog"
            />
          </div>
        </div>
      </div>

      <!-- Assessments list -->
      <div class="row q-col-gutter-lg animate-fade-in-up" style="animation-delay: 0.2s;">
        <div class="col-12">
          <q-card class="content-card" flat>
            <q-card-section class="q-pa-lg">
              <div class="row items-center q-mb-md">
                <q-icon name="quiz" color="primary" size="24px" class="q-mr-sm" />
                <span class="text-subtitle1 text-dark text-weight-bold">Daftar Ujian & Asesmen Aktif</span>
              </div>

              <q-inner-loading :showing="loading" style="background: transparent; z-index: 50;">
                <q-spinner-orbit color="primary" size="50px" />
                <div class="text-primary text-weight-bold q-mt-md">Memuat data asesmen...</div>
              </q-inner-loading>

              <q-list separator v-if="assessments.length > 0 && !loading">
                <q-expansion-item
                  v-for="a in assessments"
                  :key="a.id"
                  header-class="assessment-header q-py-md q-px-lg q-mb-sm rounded-borders"
                  expand-icon-class="text-primary"
                  class="assessment-item q-mb-md overflow-hidden"
                >
                  <template v-slot:header>
                    <q-item-section>
                      <q-item-label class="text-weight-bold text-dark text-subtitle1">{{ a.title }}</q-item-label>
                      <q-item-label caption class="text-grey-7 font-medium q-mt-xs">
                        <q-chip
                          :label="a.assessment_type.toUpperCase()"
                          :color="typeColor(a.assessment_type)"
                          text-color="white"
                          size="xs"
                          class="text-weight-bold q-mr-sm"
                        />
                        <span>Domain: <strong>{{ a.domain?.code || 'None' }}</strong></span>
                        <span class="q-mx-sm">•</span>
                        <span>Waktu: <strong>{{ a.time_limit_minutes }} menit</strong></span>
                        <span class="q-mx-sm">•</span>
                        <span>Lulus: <strong>{{ a.passing_percentage }}%</strong></span>
                      </q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <q-chip
                        :label="`${a.questions?.length || 0} Soal`"
                        color="purple-1"
                        text-color="purple"
                        class="text-weight-bold"
                        size="md"
                      />
                    </q-item-section>
                  </template>

                  <div class="q-pa-lg bg-grey-1 border-top-light">
                    <!-- Questions Section -->
                    <div>
                      <div class="row items-center justify-between q-mb-md">
                        <span class="text-subtitle2 text-dark text-weight-bold flex items-center">
                          <q-icon name="list_alt" color="purple" class="q-mr-xs" size="20px" />
                          BANK PERTANYAAN ASESMEN
                        </span>
                        <q-btn
                          label="Tambah Soal Baru"
                          color="purple"
                          size="sm"
                          no-caps
                          unelevated
                          icon="add"
                          class="text-weight-bold shadow-1 q-px-md"
                          style="border-radius: 8px;"
                          @click="openQuestionDialog(a)"
                        />
                      </div>

                      <q-list separator class="bg-white rounded-borders shadow-1 border-light overflow-hidden" v-if="a.questions && a.questions.length > 0">
                        <q-item v-for="(q, idx) in a.questions" :key="q.id" class="q-py-md">
                          <q-item-section avatar>
                            <q-avatar size="32px" color="purple-1" text-color="purple" class="text-weight-bold text-caption">
                              {{ idx + 1 }}
                            </q-avatar>
                          </q-item-section>
                          <q-item-section>
                            <q-item-label class="text-dark text-weight-bold">{{ q.question_text }}</q-item-label>
                            <q-item-label caption class="text-grey-7 q-mt-xs font-medium">
                              Target Level Soal: <span class="text-purple text-weight-bold">Level {{ q.difficulty_level }}</span>
                            </q-item-label>
                          </q-item-section>
                        </q-item>
                      </q-list>

                      <div class="text-center text-grey-6 q-pa-xl bg-white rounded-borders shadow-1 border-light" v-else>
                        <q-icon name="quiz" size="48px" color="grey-4" class="q-mb-sm" />
                        <div class="text-subtitle1 text-weight-medium">Belum ada pertanyaan</div>
                        <p class="text-caption text-grey-5 q-mb-none">Mulai dengan menambahkan soal baru ke asesmen ini.</p>
                      </div>
                    </div>
                  </div>
                </q-expansion-item>
              </q-list>

              <div class="text-center text-grey-6 q-pa-xl" v-else-if="!loading">
                <q-icon name="quiz" size="64px" color="grey-3" class="q-mb-md" />
                <div class="text-h6 text-grey-7">Belum ada asesmen</div>
                <p class="q-mt-sm max-width-400 mx-auto">Silakan buat asesmen baru untuk domain kompetensi tertentu menggunakan tombol di atas.</p>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Add Assessment Dialog -->
      <q-dialog v-model="assessmentDialog" persistent>
        <q-card class="content-card dialog-card" style="width: 500px; max-width: 90vw;">
          <q-card-section class="row items-center q-px-lg q-py-md border-bottom-light">
            <div class="text-h6 text-dark text-weight-bold flex items-center">
              <q-icon name="quiz" color="primary" class="q-mr-sm" size="24px" />
              Tambah Asesmen Baru
            </div>
            <q-space />
            <q-btn icon="close" flat round dense v-close-popup color="grey" />
          </q-card-section>

          <q-card-section class="q-pa-lg q-gutter-md">
            <div class="text-subtitle2 text-grey-7 font-medium">Domain & Judul</div>
            
            <q-select
              v-model="assessmentForm.domain_id"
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

            <q-input v-model="assessmentForm.title" outlined label="Judul Asesmen" color="primary" />
            <q-input v-model="assessmentForm.description" type="textarea" outlined label="Deskripsi" color="primary" rows="3" />
            
            <q-separator class="q-my-md" />
            <div class="text-subtitle2 text-grey-7 font-medium">Pengaturan Parameter</div>

            <q-select
              v-model="assessmentForm.assessment_type"
              outlined
              label="Tipe Asesmen"
              :options="[
                { label: 'Diagnostic (Pra-asesmen)', value: 'diagnostic' },
                { label: 'Formative (Latihan)', value: 'formative' },
                { label: 'Summative (Kelulusan)', value: 'summative' }
              ]"
              emit-value
              map-options
              color="primary"
              class="modern-select"
            />

            <div class="row q-col-gutter-md">
              <div class="col-6">
                <q-input v-model.number="assessmentForm.passing_percentage" type="number" outlined label="Batas Lulus %" color="primary" />
              </div>
              <div class="col-6">
                <q-input v-model.number="assessmentForm.time_limit_minutes" type="number" outlined label="Waktu (Menit)" color="primary" />
              </div>
            </div>
          </q-card-section>

          <q-card-actions align="right" class="q-px-lg q-pb-lg q-pt-none">
            <q-btn flat label="Batal" color="grey-7" class="q-px-md text-weight-bold" no-caps v-close-popup />
            <q-btn
              label="Simpan Asesmen"
              color="primary"
              class="q-px-lg text-weight-bold shadow-2"
              style="border-radius: 8px;"
              no-caps
              :loading="saving"
              @click="saveAssessment"
            />
          </q-card-actions>
        </q-card>
      </q-dialog>

      <!-- Add Question Dialog -->
      <q-dialog v-model="questionDialog" persistent>
        <q-card class="content-card dialog-card" style="width: 550px; max-width: 90vw;">
          <q-card-section class="row items-center q-px-lg q-py-md border-bottom-light">
            <div class="text-h6 text-dark text-weight-bold flex items-center">
              <q-icon name="list_alt" color="purple" class="q-mr-sm" size="24px" />
              Tambah Pertanyaan Soal
            </div>
            <q-space />
            <q-btn icon="close" flat round dense v-close-popup color="grey" />
          </q-card-section>

          <q-card-section class="q-pa-lg q-gutter-md">
            <div class="text-subtitle1 text-grey-8 font-medium">
              Asesmen: <strong class="text-dark">{{ selectedAssessment?.title }}</strong>
            </div>
            
            <q-input v-model="questionForm.question_text" type="textarea" outlined label="Teks Pertanyaan Soal" color="purple" rows="3" />
            <q-input v-model.number="questionForm.difficulty_level" type="number" outlined label="Tingkat Kesulitan / Target Level Soal (1-4)" color="purple" />
            
            <q-separator class="q-my-md" />
            
            <!-- Options -->
            <div class="text-caption text-purple text-weight-bold q-mb-sm letter-spacing-1">PILIHAN JAWABAN (A-D)</div>
            
            <div v-for="(opt, idx) in questionForm.options" :key="idx" class="row q-col-gutter-md items-center q-mb-sm">
              <div class="col-8">
                <q-input v-model="opt.option_text" outlined dense :label="`Pilihan ${String.fromCharCode(65 + idx)}`" color="purple" />
              </div>
              <div class="col-4 flex items-center justify-center">
                <q-radio v-model="correctIndex" :val="idx" label="Jawaban Benar" color="purple" />
              </div>
            </div>
          </q-card-section>

          <q-card-actions align="right" class="q-px-lg q-pb-lg q-pt-none">
            <q-btn flat label="Batal" color="grey-7" class="q-px-md text-weight-bold" no-caps v-close-popup />
            <q-btn
              label="Simpan Soal"
              color="purple"
              class="q-px-lg text-weight-bold shadow-2"
              style="border-radius: 8px;"
              no-caps
              :loading="saving"
              @click="saveQuestion"
            />
          </q-card-actions>
        </q-card>
      </q-dialog>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const assessments = ref([])
const domains = ref([])
const loading = ref(false)
const saving = ref(false)

const assessmentDialog = ref(false)
const questionDialog = ref(false)
const selectedAssessment = ref(null)
const correctIndex = ref(0)

const assessmentForm = ref({
  domain_id: null,
  title: '',
  description: '',
  assessment_type: 'diagnostic',
  passing_percentage: 80,
  time_limit_minutes: 30,
  is_published: true
})

const questionForm = ref({
  question_text: '',
  difficulty_level: 3,
  options: [
    { option_text: '', is_correct: false },
    { option_text: '', is_correct: false },
    { option_text: '', is_correct: false },
    { option_text: '', is_correct: false }
  ]
})

function typeColor(type) {
  const colors = {
    diagnostic: 'primary',
    formative: 'teal',
    summative: 'purple-8'
  }
  return colors[type] || 'grey-7'
}

async function loadData() {
  loading.value = true
  try {
    const resAss = await api.get('/api/assessment')
    assessments.value = resAss.data || []
    
    const resDom = await api.get('/api/competency/domains')
    domains.value = resDom.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function openAssessmentDialog() {
  assessmentForm.value = {
    domain_id: domains.value.length > 0 ? domains.value[0].id : null,
    title: '',
    description: '',
    assessment_type: 'diagnostic',
    passing_percentage: 80,
    time_limit_minutes: 30,
    is_published: true
  }
  assessmentDialog.value = true
}

async function saveAssessment() {
  saving.value = true
  try {
    await api.post('/api/assessment', assessmentForm.value)
    $q.notify({ type: 'positive', message: 'Asesmen berhasil ditambahkan' })
    assessmentDialog.value = false
    await loadData()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal menambahkan asesmen' })
  } finally {
    saving.value = false
  }
}

function openQuestionDialog(ass) {
  selectedAssessment.value = ass
  correctIndex.value = 0
  questionForm.value = {
    question_text: '',
    difficulty_level: 3,
    options: [
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false }
    ]
  }
  questionDialog.value = true
}

async function saveQuestion() {
  if (!selectedAssessment.value) return
  saving.value = true
  
  // Set is_correct flags
  questionForm.value.options.forEach((opt, idx) => {
    opt.is_correct = (idx === correctIndex.value)
  })

  try {
    await api.post(`/api/assessment/${selectedAssessment.value.id}/questions`, questionForm.value)
    $q.notify({ type: 'positive', message: 'Pertanyaan berhasil ditambahkan' })
    questionDialog.value = false
    await loadData()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal menambahkan pertanyaan' })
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
.letter-spacing-1 { letter-spacing: 1px; }
.font-medium { font-weight: 500; }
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

/* Content & Dialog Cards */
.content-card {
  background: #ffffff;
  border-radius: 24px;
  box-shadow: 0 6px 24px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.dialog-card {
  border-radius: 20px !important;
  box-shadow: 0 15px 45px rgba(0,0,0,0.1) !important;
}

.border-bottom-light {
  border-bottom: 1px solid rgba(0,0,0,0.06);
}

.border-top-light {
  border-top: 1px solid rgba(0,0,0,0.06);
}

.border-light {
  border: 1px solid rgba(0,0,0,0.06);
}

/* Assessment Accordion */
.assessment-item {
  border-radius: 16px;
  border: 1px solid rgba(0,0,0,0.05);
  background: #ffffff;
  box-shadow: 0 2px 10px rgba(0,0,0,0.01);
  transition: all 0.3s ease;
}

.assessment-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.05);
  border-color: rgba(0, 20, 137, 0.15);
}

.assessment-header {
  transition: background 0.3s;
}

.assessment-header:hover {
  background: rgba(0, 20, 137, 0.02);
}

/* Forms */
.modern-select :deep(.q-field__control) {
  border-radius: 8px;
}
</style>
