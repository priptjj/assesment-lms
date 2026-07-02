<template>
  <q-page class="q-pa-lg" style="max-width: 800px; margin: 0 auto;">
    <div v-if="loading" class="flex flex-center q-py-xl">
      <q-spinner-dots size="50px" color="amber" />
    </div>

    <div v-else-if="result" class="animate-fade-in">
      <q-btn flat no-caps icon="arrow_back" label="Kembali" color="grey" @click="$router.push('/dashboard')" class="q-mb-md" />

      <!-- Score Card -->
      <div class="glass-card q-pa-xl text-center q-mb-xl" :style="{ borderColor: result.passed ? 'rgba(0,200,83,0.3)' : 'rgba(255,23,68,0.3)' }">
        <q-circular-progress :value="result.percentage" size="140px" :thickness="0.12" track-color="grey-9"
                             :color="result.passed ? 'green' : 'red'" show-value>
          <div>
            <span class="text-h3 text-weight-bold" :style="{ color: result.passed ? '#00c853' : '#ff1744' }">
              {{ result.percentage.toFixed(0) }}%
            </span>
          </div>
        </q-circular-progress>

        <h2 class="text-h5 text-weight-bold q-mt-lg" style="color: var(--text-primary);">
          {{ result.passed ? '🎉 Selamat, Anda Lulus!' : '😢 Belum Berhasil' }}
        </h2>
        <p class="text-body1" style="color: var(--text-secondary);">
          Skor: {{ result.score }} / {{ result.total_points }} poin
        </p>

        <div class="row justify-center q-gutter-lg q-mt-md">
          <div class="stat-card" style="min-width: 120px;">
            <p class="text-caption" style="color: var(--text-secondary);">Benar</p>
            <p class="text-h5 text-weight-bold" style="color: #00c853;">{{ correctCount }}</p>
          </div>
          <div class="stat-card" style="min-width: 120px;">
            <p class="text-caption" style="color: var(--text-secondary);">Salah</p>
            <p class="text-h5 text-weight-bold" style="color: #ff1744;">{{ wrongCount }}</p>
          </div>
        </div>
      </div>

      <!-- Detailed Answers -->
      <h3 class="text-h5 text-weight-bold q-mb-md" style="color: var(--text-primary);">
        <q-icon name="fact_check" class="q-mr-sm" color="amber" />
        Pembahasan
      </h3>

      <div class="q-gutter-md">
        <div v-for="(answer, i) in result.answers" :key="answer.id" class="glass-card q-pa-lg"
             :style="{ borderColor: answer.is_correct ? 'rgba(0,200,83,0.2)' : 'rgba(255,23,68,0.2)' }">
          <div class="row items-start q-mb-md">
            <q-avatar size="32px" :color="answer.is_correct ? 'green' : 'red'" text-color="white" class="q-mr-md">
              <q-icon :name="answer.is_correct ? 'check' : 'close'" size="18px" />
            </q-avatar>
            <div class="col">
              <p class="text-body1 text-weight-medium" style="color: var(--text-primary); line-height: 1.6;">
                {{ answer.question?.question_text }}
              </p>
            </div>
          </div>

          <div class="q-ml-xl q-gutter-sm">
            <div v-for="opt in (answer.question?.options || [])" :key="opt.id"
                 class="q-pa-sm q-px-md" style="border-radius: 8px;"
                 :style="{
                   background: opt.is_correct ? 'rgba(0,200,83,0.1)' : (opt.id === answer.selected_option_id && !opt.is_correct ? 'rgba(255,23,68,0.1)' : 'transparent'),
                   border: opt.is_correct ? '1px solid rgba(0,200,83,0.3)' : (opt.id === answer.selected_option_id && !opt.is_correct ? '1px solid rgba(255,23,68,0.3)' : '1px solid transparent')
                 }">
              <div class="row items-center q-gutter-sm">
                <q-icon v-if="opt.is_correct" name="check_circle" color="green" size="20px" />
                <q-icon v-else-if="opt.id === answer.selected_option_id" name="cancel" color="red" size="20px" />
                <q-icon v-else name="radio_button_unchecked" color="grey-7" size="20px" />
                <span :style="{ color: opt.is_correct ? '#00c853' : (opt.id === answer.selected_option_id ? '#ff5252' : 'var(--text-secondary)') }">
                  {{ opt.option_text }}
                </span>
                <q-badge v-if="opt.id === answer.selected_option_id" :color="opt.is_correct ? 'green' : 'red'" label="Jawaban Anda" class="q-ml-sm" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '@/boot/axios'

const route = useRoute()
const loading = ref(true)
const result = ref(null)

const correctCount = computed(() => result.value?.answers.filter(a => a.is_correct).length || 0)
const wrongCount = computed(() => result.value?.answers.filter(a => !a.is_correct).length || 0)

onMounted(async () => {
  try {
    const { data } = await api.get(`/api/attempts/${route.params.id}/result`)
    result.value = data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})
</script>
