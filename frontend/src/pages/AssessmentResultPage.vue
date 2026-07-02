<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="max-width-container" v-if="loading">
      <div class="text-center q-pa-xl">
        <q-spinner-orbit color="amber" size="64px" />
        <div class="text-white q-mt-md">Memproses Hasil Asesmen...</div>
      </div>
    </div>

    <div class="max-width-container" v-else-if="attempt">
      <!-- Main Result Card -->
      <q-card class="glass-card card-glow border-gold text-center q-pa-xl q-mb-xl">
        <q-card-section>
          <q-icon name="check_circle" color="positive" size="64px" class="q-mb-md" />
          <div class="text-h3 text-weight-bold text-white">Hasil Asesmen Anda</div>
          <div class="text-subtitle1 text-grey-4 q-mt-xs">Asesmen Kompetensi: {{ attempt.assessment?.title }}</div>
          <q-separator dark class="q-my-lg" />
        </q-card-section>

        <!-- Score Meter -->
        <q-card-section class="flex flex-center q-py-lg">
          <q-circular-progress
            show-value
            class="text-white text-weight-bold"
            :value="attempt.score_percentage"
            size="180px"
            :thickness="0.15"
            color="amber"
            track-color="grey-9"
          >
            <div class="score-text">
              <span class="value">{{ attempt.score_percentage.toFixed(0) }}%</span>
              <span class="label">SCORE</span>
            </div>
          </q-circular-progress>
        </q-card-section>

        <!-- Competency Levels Details -->
        <q-card-section>
          <div class="row q-col-gutter-md justify-center">
            <div class="col-12 col-sm-6">
              <div class="result-stat-box q-pa-md rounded-borders bg-black-20">
                <div class="text-caption text-grey-4">Level Kompetensi Tercapai</div>
                <div class="text-h4 text-weight-bold text-amber q-mt-xs">Level {{ achievedLevel }} / 4</div>
                <q-chip :label="levelLabel(achievedLevel)" :color="levelColor(achievedLevel)" text-color="white" size="sm" class="q-mt-xs" />
              </div>
            </div>
            <div class="col-12 col-sm-6">
              <div class="result-stat-box q-pa-md rounded-borders bg-black-20">
                <div class="text-caption text-grey-4">Statistik Jawaban</div>
                <div class="text-h4 text-weight-bold text-white q-mt-xs">{{ attempt.correct_answers_count }} / {{ attempt.total_questions_count }}</div>
                <div class="text-caption text-grey-5 q-mt-xs">Jawaban Benar</div>
              </div>
            </div>
          </div>
        </q-card-section>

        <!-- CADD Recommendation Feedback -->
        <q-card-section class="q-px-xl" v-if="recommendation">
          <div class="cadd-feedback-alert q-pa-md rounded-borders text-left bg-black-10 border-accent">
            <div class="row items-center q-gutter-sm q-mb-xs">
              <q-icon :name="recIcon(recommendation.type)" :color="recColor(recommendation.type)" size="md" />
              <span class="text-subtitle1 text-white text-weight-bold">{{ recommendation.title }}</span>
            </div>
            <p class="text-grey-4 text-caption q-pl-xl">{{ recommendation.description }}</p>
          </div>
        </q-card-section>

        <!-- Actions -->
        <q-card-actions align="center" class="q-mt-lg">
          <q-btn label="Ke Dashboard" color="grey-9" text-color="white" no-caps unelevated size="lg" to="/dashboard" class="q-px-lg" />
          <q-btn label="Belajar Materi" color="amber-9" text-color="white" no-caps unelevated size="lg" to="/learning" class="q-px-lg q-ml-sm" />
        </q-card-actions>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useRoute } from 'vue-router'

const route = useRoute()
const attempt = ref(null)
const loading = ref(false)

const score = computed(() => attempt.value?.score_percentage || 0)
const achievedLevel = computed(() => {
  if (score.value >= 90) return 4
  if (score.value >= 75) return 3
  if (score.value >= 60) return 2
  if (score.value >= 40) return 1
  return 0
})

const recommendation = computed(() => {
  if (achievedLevel.value === 1) {
    return {
      type: 'remediation',
      title: 'Wajib Remedial & Resit',
      description: 'Domain kompetensi Anda berada di Level 1. Sistem mewajibkan Anda untuk mempelajari materi remedial dan mengikuti ujian asesmen ulang (resit).'
    }
  } else if (achievedLevel.value === 2) {
    return {
      type: 'coaching',
      title: 'Disarankan Studi Modul & Pendampingan',
      description: 'Domain kompetensi Anda berada di Level 2. Anda mendapatkan modul rekomendasi Level 3 dan disarankan berkonsultasi dengan mentor/fasilitator.'
    }
  } else if (achievedLevel.value >= 3) {
    return {
      type: 'certification_ready',
      title: 'Siap Mengajukan Sertifikasi!',
      description: 'Selamat! Level kompetensi Anda telah mencapai minimal Level 3. Anda siap untuk mengajukan review kelayakan ke dewan panelis.'
    }
  }
  return null
})

async function loadAttempt() {
  loading.value = true
  try {
    const { data } = await api.get(`/api/assessment/attempts/${route.params.attemptId}`)
    attempt.value = data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function levelLabel(lvl) {
  const labels = { 0: 'Belum Lulus', 1: 'Pemula (Level 1)', 2: 'Dasar (Level 2)', 3: 'Mahir (Level 3)', 4: 'Ahli (Level 4)' }
  return labels[lvl] || 'None'
}

function levelColor(lvl) {
  const colors = { 0: 'grey', 1: 'red', 2: 'orange', 3: 'blue', 4: 'positive' }
  return colors[lvl] || 'grey'
}

function recIcon(type) {
  return type === 'remediation' ? 'refresh' : (type === 'coaching' ? 'school' : 'workspace_premium')
}

function recColor(type) {
  return type === 'remediation' ? 'negative' : (type === 'coaching' ? 'warning' : 'amber')
}

onMounted(() => {
  loadAttempt()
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

.max-width-container {
  max-width: 750px;
  margin: 80px auto;
}

.glass-card {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  color: white;
}

.border-gold {
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.card-glow {
  box-shadow: 0 0 30px rgba(255, 215, 0, 0.15);
}

.score-text {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.score-text .value {
  font-size: 2.8rem;
  font-weight: 800;
  color: #ffd700;
}

.score-text .label {
  font-size: 0.8rem;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 2px;
}

.bg-black-10 {
  background: rgba(0, 0, 0, 0.15);
}

.bg-black-20 {
  background: rgba(0, 0, 0, 0.3);
}

.border-accent {
  border: 1px solid rgba(255, 215, 0, 0.2);
}
</style>
