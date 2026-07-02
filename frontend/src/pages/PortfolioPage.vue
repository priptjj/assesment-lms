<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="page-header q-mb-xl text-center">
      <q-icon name="badge" color="amber" size="56px" class="q-mb-sm" />
      <div class="text-h3 text-weight-bold text-white">Portofolio Hasil Belajar</div>
      <div class="text-subtitle1 text-grey-4">Kompilasi Tugas dan Tingkat Capaian Kompetensi Terverifikasi</div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center q-pa-xl">
      <q-spinner-orbit color="amber" size="64px" />
      <div class="text-grey-4 q-mt-md text-subtitle2">Memuat Portofolio...</div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center q-pa-xl text-grey-5">
      <q-icon name="error" size="64px" color="negative" class="q-mb-md" />
      <div class="text-h6 text-white text-weight-bold">Gagal memuat portofolio</div>
      <p class="q-mt-sm">{{ errorMessage }}</p>
      <q-btn label="Coba Lagi" color="amber-9" no-caps unelevated @click="loadPortfolio" />
    </div>

    <!-- Portfolio Content -->
    <div v-else-if="portfolio" class="max-width-container">
      <!-- Profile & Summary Card -->
      <q-card class="glass-card q-mb-xl card-glow border-gold">
        <q-card-section class="q-pa-lg">
          <div class="row items-center q-col-gutter-md justify-between">
            <!-- User Profile Details -->
            <div class="col-12 col-md-6 row items-center q-gutter-md">
              <q-avatar size="80px" color="amber-9" text-color="white" class="shadow-4">
                <span class="text-h4 text-weight-bold">{{ portfolio.user?.full_name.charAt(0) }}</span>
              </q-avatar>
              <div>
                <div class="text-h4 text-white text-weight-bold">{{ portfolio.user?.full_name }}</div>
                <div class="text-subtitle1 text-amber">{{ portfolio.user?.institution || 'Instansi tidak diset' }}</div>
                <div class="text-grey-4 text-caption">
                  Email: {{ portfolio.user?.email }} | Posisi: {{ portfolio.user?.position || '-' }}
                </div>
              </div>
            </div>

            <!-- Stats Badge Grid -->
            <div class="col-12 col-md-6 row q-col-gutter-sm justify-end">
              <div class="col-6 col-sm-4">
                <div class="summary-badge text-center q-pa-md rounded-borders bg-black-20">
                  <div class="text-h5 text-weight-bold text-amber">{{ portfolio.total_submissions }}</div>
                  <div class="text-caption text-grey-4">Total Tugas</div>
                </div>
              </div>
              <div class="col-6 col-sm-4">
                <div class="summary-badge text-center q-pa-md rounded-borders bg-black-20">
                  <div class="text-h5 text-weight-bold text-positive">{{ portfolio.approved_submissions }}</div>
                  <div class="text-caption text-grey-4">Disetujui Asesor</div>
                </div>
              </div>
              <div class="col-12 col-sm-4">
                <div class="summary-badge text-center q-pa-md rounded-borders bg-black-20">
                  <div class="text-h5 text-weight-bold text-purple-4">{{ averageLevel.toFixed(1) }}</div>
                  <div class="text-caption text-grey-4">Rata-rata Level</div>
                </div>
              </div>
            </div>
          </div>
        </q-card-section>
      </q-card>

      <!-- Competency Domains and Submissions -->
      <div class="text-h4 text-white text-weight-bold q-mb-md">
        <q-icon name="verified" color="amber" class="q-mr-xs" />
        Bukti Tugas per Bidang Penilaian
      </div>

      <div v-if="portfolio.by_domain?.length > 0">
        <q-card
          v-for="dom in portfolio.by_domain"
          :key="dom.domain_id"
          class="glass-card q-mb-lg domain-card"
        >
          <q-card-section class="q-pa-lg">
            <!-- Domain Header -->
            <div class="row items-center justify-between q-mb-md">
              <div>
                <div class="text-h5 text-white text-weight-bold">
                  {{ dom.domain_code }} - {{ dom.domain_name }}
                </div>
                <div class="text-caption text-grey-4 q-mt-xs">
                  Total Tugas: {{ dom.total_submissions }} | Disetujui: {{ dom.approved_submissions }}
                </div>
              </div>
              <!-- Badge of latest validated level -->
              <q-chip
                :label="`Level ${dom.latest_validated_level || 0}`"
                :color="levelColor(dom.latest_validated_level || 0)"
                text-color="white"
                size="md"
                class="text-weight-bold"
              />
            </div>
            <q-separator dark class="q-my-md" />

            <!-- Submissions List inside Domain -->
            <div v-if="dom.submissions?.length > 0">
              <q-expansion-item
                v-for="ev in dom.submissions"
                :key="ev.id"
                dark
                header-class="text-white text-weight-medium bg-black-10 rounded-borders q-mb-sm"
                expand-icon-class="text-amber"
              >
                <template v-slot:header>
                  <q-item-section>
                    <q-item-label class="text-weight-bold">{{ ev.title }}</q-item-label>
                    <q-item-label caption class="text-grey-4">
                      Versi: v{{ ev.version }} | Dikirim: {{ formatDate(ev.submitted_at) }}
                    </q-item-label>
                  </q-item-section>
                  <q-item-section side>
                    <q-chip :label="statusLabel(ev.status)" :color="statusColor(ev.status)" text-color="white" size="xs" />
                  </q-item-section>
                </template>

                <q-card class="bg-black-20 q-pa-md rounded-borders">
                  <!-- Description -->
                  <div class="q-mb-md">
                    <div class="text-caption text-amber text-weight-bold">DESKRIPSI</div>
                    <p class="text-white text-body2 q-mt-xs">{{ ev.description || 'Tidak ada deskripsi.' }}</p>
                  </div>

                  <!-- Artifacts -->
                  <div class="q-mb-md">
                    <div class="text-caption text-amber text-weight-bold q-mb-xs">FILE LAMPIRAN</div>
                    <div class="row q-col-gutter-sm">
                      <div class="col-12 col-sm-6" v-for="art in ev.artifacts" :key="art.id">
                        <q-card flat class="bg-black-10 text-white q-pa-sm rounded-borders flex items-center justify-between border-card">
                          <div class="row items-center q-gutter-sm">
                            <q-icon :name="fileIcon(art.mime_type)" color="amber" size="sm" />
                            <div>
                              <div class="text-caption text-weight-medium text-ellipsis" style="max-width: 150px;">
                                {{ art.original_filename }}
                              </div>
                              <div class="text-caption text-grey-5" style="font-size: 0.7rem;">
                                v{{ art.version }} | {{ formatBytes(art.file_size) }}
                              </div>
                            </div>
                          </div>
                          <q-btn
                            flat
                            round
                            color="amber"
                            icon="download"
                            size="sm"
                            :href="`http://localhost:8000${art.file_path}`"
                            target="_blank"
                          />
                        </q-card>
                      </div>
                    </div>
                  </div>

                  <!-- Comments & Revisions -->
                  <div class="row q-col-gutter-md">
                    <!-- Comments -->
                    <div class="col-12 col-md-6" v-if="ev.comments?.length > 0">
                      <div class="text-caption text-amber text-weight-bold q-mb-xs">CATATAN & KOMENTAR</div>
                      <div class="q-pa-sm bg-black-10 rounded-borders max-height-200">
                        <div v-for="c in ev.comments" :key="c.id" class="q-mb-sm q-pb-xs border-bottom-dashed">
                          <div class="row justify-between text-caption text-weight-bold text-amber">
                            <span>{{ c.author?.full_name || 'User' }}</span>
                            <span class="text-grey-5">{{ formatDate(c.created_at) }}</span>
                          </div>
                          <p class="text-caption text-white q-mt-xs">{{ c.comment }}</p>
                        </div>
                      </div>
                    </div>

                    <!-- Revisions -->
                    <div class="col-12 col-md-6" v-if="ev.revisions?.length > 0">
                      <div class="text-caption text-amber text-weight-bold q-mb-xs">RIWAYAT PENGUMPULAN</div>
                      <div class="q-pa-sm bg-black-10 rounded-borders max-height-200">
                        <div v-for="r in ev.revisions" :key="r.id" class="q-mb-xs">
                          <q-icon name="history" color="amber" class="q-mr-xs" />
                          <span class="text-caption text-white">
                            v{{ r.revision_number }}: {{ statusLabel(r.status_before) || 'Draft' }} → <span class="text-amber">{{ statusLabel(r.status_after) }}</span>
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </q-card>
              </q-expansion-item>
            </div>
            <div class="text-center text-grey-5 q-pa-md bg-black-20 rounded-borders" v-else>
              Belum ada tugas untuk bidang penilaian ini.
            </div>
          </q-card-section>
        </q-card>
      </div>
      <div v-else class="text-center q-pa-xl text-grey-5">
        <q-icon name="folder_open" size="64px" class="q-mb-md" />
        <div class="text-h6 text-white text-weight-bold">Portofolio Kosong</div>
        <div>Peserta belum menyelesaikan tugas apapun.</div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const authStore = useAuthStore()

const portfolio = ref(null)
const loading = ref(false)
const error = ref(false)
const errorMessage = ref('')

const averageLevel = computed(() => {
  if (!portfolio.value || !portfolio.value.by_domain) return 0
  const levels = portfolio.value.by_domain.map(d => d.latest_validated_level || 0)
  return levels.length > 0 ? levels.reduce((a, b) => a + b, 0) / levels.length : 0
})

async function loadPortfolio() {
  loading.value = true
  error.value = false
  
  // Determine user ID
  const targetId = route.params.userId || authStore.userId
  if (!targetId) {
    error.value = true
    errorMessage.value = 'User ID tidak ditemukan'
    loading.value = false
    return
  }

  try {
    const { data } = await api.get(`/api/submissions/portfolio/${targetId}`)
    portfolio.value = data
  } catch (e) {
    console.error(e)
    error.value = true
    errorMessage.value = 'Gagal mengambil data portofolio dari server'
  } finally {
    loading.value = false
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

function formatDate(dateStr) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('id-ID', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

onMounted(() => {
  loadPortfolio()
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
  max-width: 1000px;
  margin: 0 auto;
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
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.1);
}

.domain-card {
  border-left: 4px solid #ffd700;
}

.bg-black-10 {
  background: rgba(0, 0, 0, 0.15);
}

.bg-black-20 {
  background: rgba(0, 0, 0, 0.3);
}

.border-card {
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.border-bottom-dashed {
  border-bottom: 1px dashed rgba(255, 255, 255, 0.08);
}

.text-ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.max-height-200 {
  max-height: 200px;
  overflow-y: auto;
}
</style>
