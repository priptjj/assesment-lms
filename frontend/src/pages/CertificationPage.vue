<template>
  <q-page class="lms-page">
    <div class="page-bg"></div>
    <div class="q-pa-md">
      <div class="page-header q-mb-lg">
        <div class="text-h4 text-weight-bold text-white">
          <q-icon name="workspace_premium" size="40px" color="amber" class="q-mr-sm" />
          Sertifikasi
        </div>
        <div class="text-grey-4">Ajukan dan pantau status sertifikasi kompetensi Anda</div>
      </div>

      <!-- Eligibility Check -->
      <q-card class="content-card q-mb-lg" v-if="eligibility">
        <q-card-section>
          <div class="section-title q-mb-md">
            <q-icon name="fact_check" class="q-mr-sm" color="amber" />
            Cek Kelayakan Sertifikasi
          </div>
          <div class="row items-center q-mb-md">
            <div class="col">
              <div class="text-subtitle1 text-white">
                {{ eligibility.eligible ? '✓ Anda memenuhi syarat untuk sertifikasi!' : 'Anda belum memenuhi semua syarat' }}
              </div>
              <div class="text-grey-4 text-caption">Kelengkapan Evidence: {{ eligibility.evidence_completeness }}%</div>
            </div>
            <q-chip
              :label="eligibility.eligible ? 'Layak' : 'Belum Layak'"
              :color="eligibility.eligible ? 'positive' : 'warning'"
              text-color="white" size="md"
            />
          </div>
          <div class="row q-col-gutter-sm">
            <div v-for="ds in eligibility.domain_statuses" :key="ds.domain_id" class="col-12 col-sm-6 col-md-4">
              <div class="domain-status-item" :class="{ met: ds.met }">
                <div class="row items-center">
                  <q-icon :name="ds.met ? 'check_circle' : 'cancel'"
                    :color="ds.met ? 'positive' : 'negative'" size="sm" class="q-mr-sm" />
                  <div class="col">
                    <div class="text-white text-caption text-weight-medium">{{ ds.domain_name }}</div>
                    <div class="text-grey-5 text-caption">
                      Level {{ ds.current_level }}/{{ ds.required_level }} diperlukan •
                      {{ ds.approved_evidences }} evidence disetujui
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </q-card-section>
        <q-card-actions v-if="eligibility.eligible && !hasPendingCert">
          <q-btn unelevated no-caps color="amber" text-color="dark"
            icon="send" label="Ajukan Sertifikasi"
            @click="applyCertification" :loading="applying" />
        </q-card-actions>
      </q-card>

      <!-- My Certifications -->
      <div class="section-title q-mb-md">
        <q-icon name="badge" class="q-mr-sm" color="amber" />
        Sertifikasi Saya
      </div>

      <div v-if="loading" class="text-center q-pa-xl">
        <q-spinner-orbit size="64px" color="amber" />
      </div>

      <div v-else-if="certifications.length" class="row q-col-gutter-md">
        <div v-for="cert in certifications" :key="cert.id" class="col-12 col-md-6">
          <q-card class="cert-card" :class="`cert-${cert.status}`">
            <q-card-section>
              <div class="row items-start">
                <div class="col">
                  <q-chip :label="certStatusLabel(cert.status)" :color="certStatusColor(cert.status)"
                    text-color="white" size="sm" />
                  <div class="text-subtitle1 text-white text-weight-bold q-mt-sm">
                    Sertifikat Kompetensi
                  </div>
                  <div class="text-caption text-grey-4">
                    Diajukan: {{ formatDate(cert.application_date) }}
                  </div>
                  <div v-if="cert.certificate_number" class="text-caption text-amber q-mt-xs">
                    No: {{ cert.certificate_number }}
                  </div>
                </div>
                <q-icon
                  :name="cert.status === 'issued' ? 'workspace_premium' : 'pending'"
                  :color="cert.status === 'issued' ? 'amber' : 'grey'"
                  size="48px"
                />
              </div>
            </q-card-section>

            <q-card-section v-if="cert.status === 'issued'" class="q-pt-none">
              <div class="cert-issued-info">
                <div class="row q-col-gutter-sm">
                  <div class="col-6">
                    <div class="text-caption text-grey-5">Diterbitkan</div>
                    <div class="text-white text-caption text-weight-medium">{{ formatDate(cert.issue_date) }}</div>
                  </div>
                  <div class="col-6">
                    <div class="text-caption text-grey-5">Berlaku Hingga</div>
                    <div class="text-white text-caption text-weight-medium">{{ formatDate(cert.expiry_date) }}</div>
                  </div>
                </div>
              </div>
            </q-card-section>

            <!-- Panel decisions -->
            <q-card-section v-if="cert.panel_decisions?.length" class="q-pt-none">
              <div class="text-caption text-grey-5 q-mb-xs">Keputusan Panel:</div>
              <div v-for="decision in cert.panel_decisions" :key="decision.id" class="decision-item q-mb-xs">
                <q-chip :label="decision.panelist?.full_name || 'Panelist'" color="grey-8" text-color="white" size="xs" dense />
                <q-chip :label="decision.decision" :color="decision.decision === 'approved' ? 'positive' : 'negative'"
                  text-color="white" size="xs" dense class="q-ml-xs" />
              </div>
            </q-card-section>

            <q-card-actions v-if="cert.status === 'issued'">
              <q-btn flat no-caps dense color="amber" icon="download" label="Unduh Sertifikat"
                :href="cert.certificate_url" target="_blank" />
              <q-btn flat no-caps dense color="blue" icon="badge" label="Digital Badge"
                :href="cert.badge_url" target="_blank" />
            </q-card-actions>
          </q-card>
        </div>
      </div>

      <div v-else class="text-center q-pa-xl">
        <q-icon name="workspace_premium" size="64px" color="grey-7" />
        <div class="text-h6 text-grey-5 q-mt-md">Belum ada permohonan sertifikasi</div>
        <div class="text-grey-6 text-caption">Lengkapi kompetensi Anda dan ajukan sertifikasi</div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'

const $q = useQuasar()
const loading = ref(false)
const applying = ref(false)
const certifications = ref([])
const eligibility = ref(null)

const hasPendingCert = computed(() =>
  certifications.value.some(c => ['pending', 'in_review'].includes(c.status))
)

function certStatusLabel(s) {
  const l = { pending: 'Menunggu', in_review: 'Dalam Review', approved: 'Disetujui', rejected: 'Ditolak', issued: 'Diterbitkan' }
  return l[s] || s
}
function certStatusColor(s) {
  const c = { pending: 'grey', in_review: 'blue', approved: 'teal', rejected: 'negative', issued: 'positive' }
  return c[s] || 'grey'
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' }) : '-'
}

async function applyCertification() {
  applying.value = true
  try {
    await api.post('/api/certification/apply', { min_level_required: 3 })
    $q.notify({ type: 'positive', message: 'Permohonan sertifikasi berhasil diajukan!' })
    await loadData()
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal mengajukan sertifikasi' })
  } finally { applying.value = false }
}

async function loadData() {
  loading.value = true
  try {
    const [certsRes, eligRes] = await Promise.all([
      api.get('/api/certification/me'),
      api.get('/api/certification/eligibility')
    ])
    certifications.value = certsRes.data
    eligibility.value = eligRes.data
  } catch (e) {} finally { loading.value = false }
}

onMounted(loadData)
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
.section-title { font-size: 1rem; font-weight: 700; color: white; display: flex; align-items: center; }
.content-card {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
}
.domain-status-item {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 8px;
  padding: 10px;
}
.domain-status-item.met {
  background: rgba(16,185,129,0.08);
  border-color: rgba(16,185,129,0.2);
}
.cert-card {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
}
.cert-issued { border-top: 3px solid #ffd700; }
.cert-pending { border-top: 3px solid #6b7280; }
.cert-in_review { border-top: 3px solid #3b82f6; }
.cert-rejected { border-top: 3px solid #ef4444; }
.cert-issued-info {
  background: rgba(255,215,0,0.05);
  border-radius: 8px;
  padding: 12px;
  border: 1px solid rgba(255,215,0,0.15);
}
.decision-item { display: flex; align-items: center; }
</style>
