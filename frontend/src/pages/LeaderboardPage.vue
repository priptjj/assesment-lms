<template>
  <q-page class="q-pa-lg" style="max-width: 800px; margin: 0 auto;">
    <div class="animate-fade-in">
      <h1 class="section-title">🏆 Leaderboard</h1>
      <p class="section-subtitle">Peringkat berdasarkan total skor assessment</p>
    </div>

    <div v-if="loading" class="flex flex-center q-py-xl">
      <q-spinner-dots size="50px" color="amber" />
    </div>

    <div v-else>
      <!-- Top 3 -->
      <div v-if="entries.length >= 3" class="row q-gutter-md justify-center q-mb-xl">
        <div v-for="(entry, i) in entries.slice(0, 3)" :key="entry.user_id"
             class="col-12 col-sm-3 text-center animate-fade-in" :style="{ animationDelay: `${i * 0.15}s` }">
          <div class="glass-card q-pa-lg" :class="{ 'top-1': entry.rank === 1 }"
               :style="{ transform: entry.rank === 1 ? 'scale(1.05)' : '' }">
            <div class="rank-medal q-mb-sm">
              {{ entry.rank === 1 ? '🥇' : entry.rank === 2 ? '🥈' : '🥉' }}
            </div>
            <q-avatar size="56px" :color="entry.rank === 1 ? 'amber' : entry.rank === 2 ? 'blue-grey' : 'brown-6'" text-color="white">
              <span class="text-h6 text-weight-bold">{{ entry.full_name.charAt(0) }}</span>
            </q-avatar>
            <p class="text-weight-bold q-mt-sm q-mb-none" style="color: var(--text-primary);">{{ entry.full_name }}</p>
            <p class="text-h5 text-weight-bold q-mb-none" style="color: #ffd700;">{{ entry.total_score }}</p>
            <p class="text-caption" style="color: var(--text-secondary);">{{ entry.average_percentage.toFixed(0) }}% avg</p>
          </div>
        </div>
      </div>

      <!-- Full List -->
      <div class="glass-card">
        <q-list separator>
          <q-item v-for="entry in entries" :key="entry.user_id" class="q-py-md">
            <q-item-section avatar style="min-width: 48px;">
              <span class="text-weight-bold text-center" :style="{ fontSize: '1.1rem', color: entry.rank <= 3 ? '#ffd700' : 'var(--text-secondary)' }">
                #{{ entry.rank }}
              </span>
            </q-item-section>
            <q-item-section avatar>
              <q-avatar size="40px" color="primary" text-color="white">
                <span class="text-weight-bold">{{ entry.full_name.charAt(0) }}</span>
              </q-avatar>
            </q-item-section>
            <q-item-section>
              <q-item-label style="color: var(--text-primary); font-weight: 600;">{{ entry.full_name }}</q-item-label>
              <q-item-label caption style="color: var(--text-secondary);">{{ entry.assessments_completed }} assessments completed</q-item-label>
            </q-item-section>
            <q-item-section side>
              <div class="text-right">
                <div class="text-weight-bold" style="color: #ffd700; font-size: 1.1rem;">{{ entry.total_score }}</div>
                <div class="text-caption" style="color: var(--text-secondary);">{{ entry.average_percentage.toFixed(0) }}% avg</div>
              </div>
            </q-item-section>
          </q-item>

          <q-item v-if="entries.length === 0" class="text-center q-py-xl">
            <q-item-section>
              <q-icon name="leaderboard" size="48px" color="grey-7" />
              <p class="q-mt-sm" style="color: var(--text-secondary);">Belum ada data leaderboard</p>
            </q-item-section>
          </q-item>
        </q-list>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'

const loading = ref(true)
const entries = ref([])

onMounted(async () => {
  try {
    const { data } = await api.get('/api/leaderboard')
    entries.value = data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.rank-medal {
  font-size: 2rem;
}

.top-1 {
  border-color: rgba(255, 215, 0, 0.3) !important;
  animation: pulse-glow 3s ease-in-out infinite;
}
</style>
