<template>
  <q-page class="lms-page flex flex-center" v-if="!assessmentData">
    <q-spinner-orbit size="80px" color="primary" />
  </q-page>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position" v-else>
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position animate-fade-in-up">
      <!-- Header Card: Timer & Progress -->
      <q-card class="assessment-header-card q-mb-lg" flat>
        <q-card-section class="q-pa-lg">
          <div class="row items-center justify-between q-col-gutter-md">
            <div class="col-12 col-md-8">
              <div class="row items-center q-gutter-sm q-mb-xs">
                <q-chip
                  label="Diagnostic Assessment"
                  color="blue-1"
                  text-color="primary"
                  size="sm"
                  dense
                  class="text-weight-bold"
                />
                <q-chip
                  :label="`${currentIndex + 1} dari ${questions.length} Soal`"
                  color="grey-1"
                  text-color="grey-7"
                  size="sm"
                  dense
                  class="font-semibold"
                />
              </div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight">
                {{ assessmentData.assessment.title }}
              </div>
            </div>
            
            <div class="col-12 col-md-4 flex justify-end">
              <div class="timer-box" :class="{ 'timer-warning': timeLeft < 300 }">
                <div class="row items-center no-wrap">
                  <q-icon name="schedule" size="24px" class="q-mr-sm" />
                  <div>
                    <div class="timer-label">Sisa Waktu</div>
                    <div class="timer-value">{{ formatTime(timeLeft) }}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="progress-container q-mt-lg">
            <div class="row items-center justify-between q-mb-xs text-caption text-grey-6 font-semibold">
              <span>Kemajuan Ujian</span>
              <span>{{ Math.round(((currentIndex + 1) / questions.length) * 100) }}%</span>
            </div>
            <q-linear-progress
              :value="(currentIndex + 1) / questions.length"
              color="primary"
              track-color="grey-2"
              size="8px"
              rounded
            />
          </div>
        </q-card-section>
      </q-card>

      <!-- Question & Options Card -->
      <q-card class="question-card q-mb-lg" flat v-if="currentQuestion">
        <q-card-section class="q-pa-xl">
          <!-- Question Text -->
          <div class="question-header row no-wrap items-start q-mb-xl">
            <div class="question-number bg-primary-1 text-primary text-weight-bolder q-mr-md">
              {{ currentIndex + 1 }}
            </div>
            <div class="text-h5 text-weight-bold text-dark q-pt-xs leading-relaxed">
              {{ currentQuestion.question_text }}
            </div>
          </div>

          <!-- Options List -->
          <div class="options-container q-gutter-y-md">
            <div
              v-for="opt in currentQuestion.options"
              :key="opt.id"
              class="option-item row items-center no-wrap q-pa-lg cursor-pointer transition-all"
              :class="{ 'option-item-selected': answers[currentQuestion.id] === opt.id }"
              @click="answers[currentQuestion.id] = opt.id"
            >
              <q-radio
                v-model="answers[currentQuestion.id]"
                :val="opt.id"
                color="primary"
                class="q-mr-md"
              />
              <div class="text-body1 text-dark option-text font-medium leading-normal">
                {{ opt.option_text }}
              </div>
            </div>
          </div>
        </q-card-section>
      </q-card>

      <!-- Bottom Action Navigation -->
      <div class="row items-center justify-between q-mb-xl">
        <q-btn
          outline
          no-caps
          icon="chevron_left"
          label="Sebelumnya"
          color="primary"
          class="nav-action-btn font-bold bg-white"
          :disable="currentIndex === 0"
          @click="currentIndex--"
        />
        
        <q-btn
          v-if="currentIndex < questions.length - 1"
          unelevated
          no-caps
          color="primary"
          label="Berikutnya"
          icon-right="chevron_right"
          class="nav-action-btn font-bold shadow-sm"
          @click="currentIndex++"
        />
        
        <q-btn
          v-else
          unelevated
          no-caps
          color="positive"
          icon="check"
          label="Submit Asesmen"
          class="nav-action-btn font-bold shadow-sm"
          :loading="submitting"
          @click="submitAssessment"
        />
      </div>

      <!-- Question Navigator Panel -->
      <q-card class="navigator-card q-pa-lg" flat>
        <div class="text-subtitle1 text-weight-bold text-dark q-mb-md flex items-center">
          <q-icon name="grid_view" color="primary" class="q-mr-sm" size="20px" />
          Navigasi Soal
        </div>
        
        <div class="row q-gutter-sm">
          <q-btn
            v-for="(q, i) in questions"
            :key="q.id"
            :label="String(i + 1)"
            dense
            flat
            class="navigator-btn font-bold"
            :class="{
              'nav-current': i === currentIndex,
              'nav-answered': answers[q.id] && i !== currentIndex,
              'nav-unanswered': !answers[q.id] && i !== currentIndex
            }"
            @click="currentIndex = i"
          />
        </div>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'

const route = useRoute()
const router = useRouter()
const $q = useQuasar()

const assessmentData = ref(null)
const currentIndex = ref(0)
const answers = ref({})
const timeLeft = ref(0)
const submitting = ref(false)
let timer = null

const questions = computed(() => assessmentData.value?.assessment?.questions || [])
const currentQuestion = computed(() => questions.value[currentIndex.value])

function formatTime(s) {
  const m = Math.floor(s / 60)
  const sec = s % 60
  return `${String(m).padStart(2,'0')}:${String(sec).padStart(2,'0')}`
}

async function submitAssessment() {
  submitting.value = true
  try {
    const submitAnswers = Object.entries(answers.value).map(([qId, optId]) => ({
      question_id: parseInt(qId),
      selected_option_id: optId
    }))
    await api.post(`/api/assessment/attempts/${route.query.attempt}/submit`, { answers: submitAnswers })
    router.push(`/assessment/result/${route.query.attempt}`)
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Gagal submit asesmen' })
  } finally { submitting.value = false }
}

onMounted(async () => {
  try {
    const { data } = await api.get(`/api/assessment/attempts/${route.query.attempt}`)
    if (data.status === 'completed') {
      router.push(`/assessment/result/${route.query.attempt}`)
      return
    }
  } catch (e) {}

  try {
    const { data } = await api.post(`/api/assessment/${route.params.id}/start`)
    assessmentData.value = data
    timeLeft.value = data.assessment.time_limit_minutes * 60
    timer = setInterval(() => {
      if (timeLeft.value > 0) {
        timeLeft.value--
      } else {
        clearInterval(timer)
        submitAssessment()
      }
    }, 1000)
  } catch (e) {
    router.push('/assessment')
  }
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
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
  max-width: 900px;
  margin: 0 auto;
}

.letter-spacing-tight { letter-spacing: -0.8px; }
.font-semibold { font-weight: 600; }
.font-medium { font-weight: 500; }
.leading-relaxed { line-height: 1.625; }
.leading-normal { line-height: 1.5; }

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

/* Header & Cards */
.assessment-header-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

/* Timer Box */
.timer-box {
  background: rgba(0, 20, 137, 0.05);
  border: 1px solid rgba(0, 20, 137, 0.08);
  padding: 10px 20px;
  border-radius: 12px;
  color: var(--primary-dark);
  min-width: 170px;
}

.timer-box.timer-warning {
  background: rgba(239, 68, 68, 0.08);
  border-color: rgba(239, 68, 68, 0.15);
  color: #dc2626;
}

.timer-label {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  opacity: 0.8;
}

.timer-value {
  font-size: 1.35rem;
  font-weight: 800;
}

/* Question Container */
.question-card {
  background: #ffffff;
  border-radius: 24px;
  box-shadow: 0 4px 25px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.03);
}

.question-number {
  width: 44px; height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  flex-shrink: 0;
}

.bg-primary-1 {
  background: rgba(0, 20, 137, 0.06);
}

/* Premium Options Selection Grid */
.option-item {
  border: 1.5px solid rgba(0,0,0,0.06);
  border-radius: 16px;
  background: #ffffff;
  transition: all 0.25s ease;
}

.option-item:hover {
  background: #f8fafc;
  border-color: rgba(0, 20, 137, 0.15);
}

.option-item-selected {
  background: rgba(0, 20, 137, 0.04);
  border-color: var(--primary-dark);
  box-shadow: 0 4px 15px rgba(0, 20, 137, 0.04);
}

.option-text {
  font-size: 1.05rem;
}

/* Navigation Buttons */
.nav-action-btn {
  border-radius: 12px;
  padding: 12px 24px;
}

/* Navigator Card & Buttons */
.navigator-card {
  background: #ffffff;
  border-radius: 20px;
  border: 1px solid rgba(0,0,0,0.02);
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
}

.navigator-btn {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.nav-current {
  background: var(--primary-dark) !important;
  color: #ffffff !important;
  box-shadow: 0 4px 10px rgba(0, 20, 137, 0.3);
}

.nav-answered {
  background: #fff8e1 !important;
  color: #f57f17 !important;
  border: 1.5px solid #ffe082 !important;
}

.nav-unanswered {
  background: #f1f5f9 !important;
  color: #475569 !important;
  border: 1.5px solid rgba(0,0,0,0.03) !important;
}

.navigator-btn:hover:not(.nav-current) {
  filter: brightness(0.95);
  transform: translateY(-1px);
}
</style>
