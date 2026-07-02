<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="max-width-container" v-if="loading">
      <div class="text-center q-pa-xl">
        <q-spinner-orbit color="amber" size="64px" />
        <div class="text-white q-mt-md">Memuat Modul Belajar...</div>
      </div>
    </div>

    <div class="max-width-container" v-else-if="module">
      <!-- Module Header Card -->
      <q-card class="glass-card q-mb-lg">
        <q-card-section>
          <div class="row items-center justify-between">
            <div>
              <div class="text-h4 text-weight-bold text-white">{{ module.title }}</div>
              <div class="text-subtitle1 text-grey-4 q-mt-xs">
                Domain Kompetensi: <span class="text-amber">{{ module.domain?.code }} - {{ module.domain?.name }}</span>
              </div>
            </div>
            <div class="row q-gutter-xs">
              <q-chip :label="`Target Level: ${module.target_level}`" color="amber-9" text-color="white" size="sm" />
              <q-chip label="Modul Remedial" color="negative" text-color="white" size="sm" v-if="module.is_remediation" />
            </div>
          </div>
          <q-separator dark class="q-my-md" />
          <p class="text-white text-body1 whitespace-pre-wrap">{{ module.description }}</p>
        </q-card-section>
      </q-card>

      <!-- Learning tabs -->
      <q-card class="glass-card q-mb-lg">
        <q-tabs
          v-model="tab"
          dense
          class="text-grey-4 bg-black-10"
          active-color="amber"
          indicator-color="amber"
          align="justify"
          narrow-indicator
        >
          <q-tab name="materials" label="Materi Belajar" icon="menu_book" />
          <q-tab name="video" label="Video Kuliah" icon="play_circle" />
          <q-tab name="template" label="Template Tugas & Benchmark" icon="assignment" />
          <q-tab name="forum" label="Forum Diskusi" icon="forum" />
        </q-tabs>

        <q-tab-panels v-model="tab" animated class="bg-transparent text-white">
          <!-- Materials Panel -->
          <q-tab-panel name="materials" class="q-pa-lg">
            <div class="text-h6 text-amber text-weight-bold q-mb-md">Bahan Bacaan & Referensi</div>
            <div class="reading-content q-pa-md bg-black-20 rounded-borders whitespace-pre-wrap">
              {{ module.reading_material || 'Tidak ada bahan bacaan tertulis. Silakan cek video kuliah atau tugas.' }}
            </div>
          </q-tab-panel>

          <!-- Video Panel -->
          <q-tab-panel name="video" class="q-pa-lg text-center">
            <div class="text-h6 text-amber text-weight-bold q-mb-md text-left">Video Kuliah & Presentasi</div>
            <div class="video-container bg-black-20 rounded-borders q-pa-xl" v-if="module.video_url">
              <q-icon name="video_library" size="64px" color="amber" class="q-mb-md" />
              <div class="text-white text-weight-bold q-mb-md">Video Pembelajaran Tersedia</div>
              <q-btn
                label="Buka Link Video"
                color="amber-9"
                icon="open_in_new"
                :href="module.video_url"
                target="_blank"
                no-caps
                unelevated
              />
            </div>
            <div class="text-grey-5 q-pa-xl" v-else>
              <q-icon name="videocam_off" size="64px" class="q-mb-sm" />
              <div>Tidak ada video kuliah terlampir untuk modul ini.</div>
            </div>
          </q-tab-panel>

          <!-- Template Task & Benchmark Panel -->
          <q-tab-panel name="template" class="q-pa-lg">
            <!-- Task template -->
            <div class="q-mb-lg">
              <div class="text-h6 text-amber text-weight-bold q-mb-xs">Instruksi Tugas / Template Artefak</div>
              <div class="q-pa-md bg-black-20 rounded-borders whitespace-pre-wrap text-grey-2">
                {{ module.task_template || 'Gunakan format bebas untuk mengunggah evidence sesuai indikator domain.' }}
              </div>
            </div>

            <!-- Benchmark evidence -->
            <div>
              <div class="text-h6 text-purple-4 text-weight-bold q-mb-xs">Contoh Benchmark Evidence (Acuan Level 3)</div>
              <div class="q-pa-md bg-black-20 rounded-borders whitespace-pre-wrap text-grey-2 border-purple-dashed">
                {{ module.benchmark_evidence || 'Gunakan standar kriteria rubrik Level 3 pada menu Profil Kompetensi.' }}
              </div>
            </div>
          </q-tab-panel>

          <!-- Discussion Forum Panel -->
          <q-tab-panel name="forum" class="q-pa-lg">
            <div class="text-h6 text-amber text-weight-bold q-mb-md">Forum Diskusi Modul</div>

            <!-- Add Comment Form -->
            <div class="q-pa-md rounded-borders bg-black-20 q-mb-lg border-accent">
              <div class="text-caption text-amber text-weight-bold q-mb-xs">Kirim Pertanyaan / Komentar Baru</div>
              <q-input
                v-model="commentText"
                type="textarea"
                dark
                filled
                dense
                label="Tulis sesuatu..."
                color="amber"
                rows="2"
                class="q-mb-sm"
              />
              <div class="row justify-end">
                <q-btn
                  label="Kirim Komentar"
                  color="amber-9"
                  no-caps
                  unelevated
                  size="sm"
                  icon="send"
                  :loading="submittingComment"
                  @click="submitComment"
                />
              </div>
            </div>

            <!-- Comments List -->
            <q-list separator class="bg-black-10 rounded-borders" v-if="comments.length > 0">
              <q-item v-for="c in comments" :key="c.id" class="q-py-md">
                <q-item-section avatar>
                  <q-avatar color="amber-9" text-color="white" size="36px" class="text-weight-bold">
                    {{ c.author?.full_name ? c.author.full_name.charAt(0) : 'U' }}
                  </q-avatar>
                </q-item-section>
                <q-item-section>
                  <q-item-label class="text-weight-bold text-white">{{ c.author?.full_name }}</q-item-label>
                  <p class="text-grey-3 text-caption q-mt-xs">{{ c.comment }}</p>
                </q-item-section>
                <q-item-section side top>
                  <div class="text-caption text-grey-5">{{ formatDate(c.created_at) }}</div>
                </q-item-section>
              </q-item>
            </q-list>
            <div class="text-center text-grey-5 q-pa-lg" v-else>
              <q-icon name="chat_bubble_outline" size="36px" class="q-mb-sm" />
              <div>Belum ada diskusi untuk modul ini. Mulai dengan mengirimkan komentar!</div>
            </div>
          </q-tab-panel>
        </q-tab-panels>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useRoute } from 'vue-router'
import { useQuasar } from 'quasar'

const route = useRoute()
const $q = useQuasar()

const module = ref(null)
const loading = ref(false)
const tab = ref('materials')

// Forum comments states
const comments = ref([])
const commentText = ref('')
const submittingComment = ref(false)

async function loadModule() {
  loading.value = true
  try {
    const { data } = await api.get(`/api/learning/modules/${route.params.id}`)
    module.value = data
    await loadComments()
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function loadComments() {
  try {
    const { data } = await api.get(`/api/learning/modules/${route.params.id}/comments`)
    comments.value = data || []
  } catch (e) {
    console.error('Comments load error:', e)
  }
}

async function submitComment() {
  if (!commentText.value) return
  submittingComment.value = true
  try {
    await api.post(`/api/learning/modules/${route.params.id}/comments`, {
      comment: commentText.value
    })
    $q.notify({ type: 'positive', message: 'Komentar terkirim' })
    commentText.value = ''
    await loadComments()
  } catch (e) {
    console.error(e)
    $q.notify({ type: 'negative', message: 'Gagal mengirim komentar' })
  } finally {
    submittingComment.value = false
  }
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('id-ID', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadModule()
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
  max-width: 900px;
  margin: 0 auto;
}

.glass-card {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  color: white;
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

.border-purple-dashed {
  border: 1px dashed rgba(156, 39, 176, 0.3);
}

.whitespace-pre-wrap {
  white-space: pre-wrap;
}

.reading-content {
  font-family: inherit;
  line-height: 1.6;
}

.video-container {
  max-width: 500px;
  margin: 0 auto;
}
</style>
