<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position animate-fade-in-up">
      <!-- Welcome Header -->
      <div class="page-header q-mb-xl">
        <div class="row items-center q-gutter-md">
          <div class="header-icon-box bg-primary-1 text-primary">
            <q-icon name="analytics" size="32px" />
          </div>
          <div>
            <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
              Analytics Dashboard
            </div>
            <div class="text-subtitle1 text-grey-7 font-medium">
              Pantau progres belajar dan kesiapan sertifikasi Anda
            </div>
          </div>
        </div>
      </div>

      <div v-if="loading" class="flex flex-center" style="min-height: 50vh">
        <q-spinner-orbit size="60px" color="primary" />
      </div>

      <template v-else-if="analytics">
        <!-- Overview Stats -->
        <div class="row q-col-gutter-lg q-mb-xl">
          <div class="col-12 col-sm-6 col-md-3" v-for="stat in overviewStats" :key="stat.label">
            <q-card class="stat-card" flat>
              <div class="stat-accent-bar" :style="`background: ${stat.color}`"></div>
              <q-card-section class="q-pa-lg">
                <div class="stat-value font-bold" :style="`color: ${stat.color}`">{{ stat.value }}</div>
                <div class="stat-label q-mt-xs font-semibold">{{ stat.label }}</div>
                <q-linear-progress :value="stat.progress" :color="stat.qcolor"
                  size="6px" class="q-mt-md" rounded style="background: rgba(0,0,0,0.06);" />
              </q-card-section>
            </q-card>
          </div>
        </div>

        <!-- Domain Analytics Table -->
        <q-card class="content-card q-mb-xl" flat>
          <q-card-section class="q-pa-lg border-bottom-light">
            <div class="section-title text-dark flex items-center">
              <q-icon name="domain" class="q-mr-sm" color="primary" size="24px" />
              Analisis per Domain Kompetensi
            </div>
          </q-card-section>
          
          <q-card-section class="q-pa-lg">
            <div v-for="domain in analytics.domain_analytics" :key="domain.domain_id"
              class="domain-analytics-row q-mb-lg border-light">
              <div class="row items-center justify-between q-col-gutter-md q-mb-md">
                <div>
                  <div class="row items-center q-gutter-sm">
                    <span class="domain-code-badge">{{ domain.domain_code }}</span>
                    <span class="text-dark text-weight-bold text-subtitle1">{{ domain.domain_name }}</span>
                    <q-chip v-if="domain.is_weak" label="Perlu Peningkatan" color="red-1" text-color="red-8" size="xs" class="text-weight-bold" />
                  </div>
                </div>
                <div class="row items-center q-gutter-sm">
                  <q-chip :label="`Level ${domain.current_level}`" :color="levelColor(domain.current_level)"
                    text-color="white" size="sm" class="text-weight-bold" />
                  <span class="text-grey-7 text-caption font-semibold">Target: Level {{ domain.target_level }}</span>
                </div>
              </div>

              <!-- Level progress steps -->
              <div class="row q-col-gutter-md q-mb-md">
                <div class="col-3" v-for="l in 4" :key="l">
                  <div class="level-block font-bold" :class="{
                    'level-block--active': domain.current_level >= l,
                    'level-block--target': domain.target_level === l
                  }">
                    <span>L{{ l }}</span>
                  </div>
                </div>
              </div>

              <!-- Stats badges -->
              <div class="row q-col-gutter-sm">
                <div class="col-auto">
                  <q-chip icon="folder_open" :label="`${domain.evidence_count} Evidence`"
                    color="grey-2" text-color="grey-8" size="sm" class="text-weight-medium" />
                </div>
                <div class="col-auto">
                  <q-chip icon="verified" :label="`${domain.approved_evidence_count} Disetujui`"
                    color="green-1" text-color="green-8" size="sm" class="text-weight-bold" />
                </div>
                <div class="col-auto" v-if="domain.last_assessed_at">
                  <q-chip icon="schedule" :label="`Asesmen: ${formatDate(domain.last_assessed_at)}`"
                    color="blue-1" text-color="blue-8" size="sm" class="text-weight-bold" />
                </div>
              </div>
            </div>
          </q-card-section>
        </q-card>

        <!-- Weak Domains Alert -->
        <q-banner
          v-if="analytics.domain_analytics?.some(d => d.is_weak)"
          class="weak-banner q-mb-xl q-pa-lg"
          rounded
        >
          <template #avatar>
            <q-avatar icon="warning" color="amber-1" text-color="amber-9" size="44px" />
          </template>
          <div>
            <div class="text-subtitle1 text-dark text-weight-bold q-mb-xs">Domain yang Membutuhkan Perhatian</div>
            <div class="text-grey-7 font-medium q-mb-md">Beberapa domain kompetensi di bawah ini masih berada di bawah target kelulusan Anda:</div>
            <div class="row q-gutter-sm">
              <q-chip
                v-for="d in analytics.domain_analytics.filter(d => d.is_weak)"
                :key="d.domain_id"
                :label="d.domain_name"
                color="red-1" text-color="red-8" class="text-weight-bold" size="md"
              />
            </div>
          </div>
        </q-banner>

        <!-- Certification Readiness -->
        <q-card class="content-card cert-card" flat>
          <q-card-section class="q-pa-lg border-bottom-light">
            <div class="row items-center justify-between no-wrap">
              <div class="section-title text-dark flex items-center">
                <q-icon name="workspace_premium" class="q-mr-sm" color="primary" size="24px" />
                Kesiapan Sertifikasi
              </div>
              <q-chip
                :label="analytics.certification_ready ? '✓ Siap Sertifikasi' : 'Belum Siap'"
                :color="analytics.certification_ready ? 'green-1' : 'amber-1'"
                :text-color="analytics.certification_ready ? 'green-8' : 'amber-9'" 
                size="md"
                class="text-weight-bold"
              />
            </div>
          </q-card-section>
          
          <q-card-section class="q-pa-lg">
            <div class="row q-col-gutter-lg">
              <div class="col-12 col-sm-4">
                <div class="cert-metric border-light q-pa-lg">
                  <div class="cert-metric-value text-amber-9 font-black">{{ analytics.average_level.toFixed(1) }}</div>
                  <div class="cert-metric-label font-semibold text-grey-7 q-mt-xs">Rata-rata Level Kompetensi</div>
                  <q-linear-progress :value="analytics.average_level / 4"
                    color="amber-9" size="6px" rounded class="q-mt-md" style="background: rgba(0,0,0,0.06);" />
                </div>
              </div>
              <div class="col-12 col-sm-4">
                <div class="cert-metric border-light q-pa-lg">
                  <div class="cert-metric-value text-green font-black">{{ analytics.evidences_approved }}</div>
                  <div class="cert-metric-label font-semibold text-grey-7 q-mt-xs">Evidence Disetujui</div>
                  <q-linear-progress :value="analytics.evidences_approved / Math.max(analytics.evidences_submitted, 1)"
                    color="green" size="6px" rounded class="q-mt-md" style="background: rgba(0,0,0,0.06);" />
                </div>
              </div>
              <div class="col-12 col-sm-4">
                <div class="cert-metric border-light q-pa-lg">
                  <div class="cert-metric-value text-blue font-black">{{ analytics.modules_completed }}/{{ analytics.modules_total }}</div>
                  <div class="cert-metric-label font-semibold text-grey-7 q-mt-xs">Modul Diselesaikan</div>
                  <q-linear-progress :value="analytics.modules_completed / Math.max(analytics.modules_total,1)"
                    color="blue" size="6px" rounded class="q-mt-md" style="background: rgba(0,0,0,0.06);" />
                </div>
              </div>
            </div>
          </q-card-section>
          
          <q-card-actions v-if="analytics.certification_ready" class="q-px-lg q-pb-lg q-pt-none justify-end">
            <q-btn
              unelevated
              no-caps
              color="primary"
              icon="workspace_premium"
              label="Ajukan Sertifikasi Sekarang"
              class="q-px-lg text-weight-bold shadow-2 q-py-sm"
              style="border-radius: 10px;"
              to="/certification"
            />
          </q-card-actions>
        </q-card>
      </template>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'

const loading = ref(false)
const analytics = ref(null)

const overviewStats = computed(() => {
  if (!analytics.value) return []
  const a = analytics.value
  return [
    { label: 'Modul Selesai', value: `${a.modules_completed}/${a.modules_total}`,
      progress: a.modules_completed / Math.max(a.modules_total, 1),
      color: '#8b5cf6', qcolor: 'purple' },
    { label: 'Evidence Submitted', value: a.evidences_submitted,
      progress: a.evidences_submitted / Math.max(a.total_domains * 2, 1),
      color: '#3b82f6', qcolor: 'blue' },
    { label: 'Evidence Disetujui', value: a.evidences_approved,
      progress: a.evidences_approved / Math.max(a.evidences_submitted, 1),
      color: '#10b981', qcolor: 'positive' },
    { label: 'Rata-rata Level', value: a.average_level.toFixed(1) + '/4',
      progress: a.average_level / 4,
      color: '#f59e0b', qcolor: 'amber' },
  ]
})

function levelColor(l) {
  return ['', 'blue', 'teal', 'orange', 'positive'][l] || 'grey'
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' }) : '-'
}

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await api.get('/api/analytics/me')
    analytics.value = data
  } catch (e) {} finally { loading.value = false }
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
.font-medium { font-weight: 500; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.font-black { font-weight: 900; }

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
.border-bottom-light { border-bottom: 1px solid rgba(0, 0, 0, 0.06); }
.border-light { border: 1px solid rgba(0, 0, 0, 0.06); }

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

/* Stat Cards */
.stat-card {
  background: #ffffff;
  border-radius: 18px;
  border: 1px solid rgba(0,0,0,0.05);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  overflow: hidden;
  position: relative;
}

.stat-accent-bar {
  position: absolute;
  top: 0; left: 0; right: 0; height: 4px;
}

.stat-value { font-size: 2.2rem; line-height: 1; }
.stat-label { font-size: 0.85rem; color: #64748b; }

/* Domain rows */
.domain-analytics-row {
  padding: 20px;
  background: #ffffff;
  border-radius: 16px;
  transition: all 0.3s ease;
}

.domain-analytics-row:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.04);
}

.domain-code-badge {
  background: rgba(0, 20, 137, 0.06);
  color: #002b9e;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 6px;
  letter-spacing: 0.5px;
}

.level-block {
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.85rem;
  color: #64748b;
  background: #f1f5f9;
  border: 1px solid rgba(0,0,0,0.03);
  transition: all 0.3s;
}

.level-block--active {
  background: #d1fae5;
  border-color: #34d399;
  color: #065f46;
}

.level-block--target {
  background: #fef3c7;
  border-color: #fbbf24;
  color: #92400e;
  box-shadow: 0 0 12px rgba(245,158,11,0.15);
}

/* Cert metric & banners */
.cert-card {
  border-top: 4px solid var(--accent-amber);
}

.cert-metric {
  border-radius: 16px;
  background: #f8fafc;
}

.cert-metric-value { font-size: 2.4rem; line-height: 1; }
.cert-metric-label { font-size: 0.85rem; }

.weak-banner {
  background: #fef2f2;
  border: 1px solid rgba(239, 68, 68, 0.15);
  border-radius: 16px;
}

.text-green { color: #10b981; }
</style>
