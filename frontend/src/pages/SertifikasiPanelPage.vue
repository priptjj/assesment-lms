<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="page-header q-mb-xl">
      <div class="row items-center justify-between">
        <div>
          <div class="text-h4 text-weight-bold text-white">Panel Sidang Sertifikasi</div>
          <div class="text-subtitle1 text-grey-4">Pemeriksaan Kelayakan dan Penerbitan Lencana / E-Sertifikat Digital (CADD)</div>
        </div>
        <q-btn-toggle
          v-model="filterStatus"
          push
          glossy
          toggle-color="amber-9"
          color="grey-9"
          text-color="grey-4"
          :options="[
            { label: 'Pending / Review', value: 'pending' },
            { label: 'Approved', value: 'approved' },
            { label: 'Diterbitkan', value: 'issued' },
            { label: 'Ditolak', value: 'rejected' }
          ]"
          @update:model-value="loadCertifications"
        />
      </div>
    </div>

    <!-- Main Grid -->
    <div class="row q-col-gutter-lg">
      <!-- Certification Application List -->
      <div class="col-12 col-md-4">
        <q-card class="glass-card full-height-scroll">
          <q-card-section>
            <div class="section-title">
              <q-icon name="assignment" color="amber" class="q-mr-sm" size="sm" />
              Permohonan Masuk
            </div>
          </q-card-section>
          <q-card-section class="q-pt-none">
            <q-inner-loading :showing="loadingList">
              <q-spinner-orbit color="amber" size="40px" />
            </q-inner-loading>

            <q-list separator v-if="certifications.length > 0">
              <q-item
                v-for="cert in filteredCertifications"
                :key="cert.id"
                clickable
                :active="selectedCert?.id === cert.id"
                active-class="active-cert-item"
                class="cert-list-item q-mb-sm rounded-borders"
                @click="selectCert(cert)"
              >
                <q-item-section>
                  <q-item-label class="text-weight-bold text-white">
                    {{ cert.user?.full_name || 'Peserta' }}
                  </q-item-label>
                  <q-item-label class="text-grey-4 text-caption">
                    Instansi: {{ cert.user?.institution || '-' }}
                  </q-item-label>
                  <q-item-label class="text-grey-5 text-caption">
                    Tgl Pengajuan: {{ formatDate(cert.application_date) }}
                  </q-item-label>
                </q-item-section>
                <q-item-section side>
                  <q-chip :label="cert.status.toUpperCase()" :color="statusColor(cert.status)" text-color="white" size="xs" />
                  <div class="text-caption text-grey-4 text-weight-bold q-mt-xs">Target: Lvl {{ cert.min_level_required }}</div>
                </q-item-section>
              </q-item>
            </q-list>
            <div v-else-if="!loadingList" class="text-center q-pa-xl text-grey-5">
              <q-icon name="verified_user" size="48px" class="q-mb-sm" />
              <div>Tidak ada permohonan sertifikasi.</div>
            </div>
          </q-card-section>
        </q-card>
      </div>

      <!-- Application review / decision panel -->
      <div class="col-12 col-md-8">
        <q-card class="glass-card" v-if="selectedCert">
          <!-- Card Header -->
          <q-card-section class="q-pb-none">
            <div class="row items-center justify-between">
              <div>
                <div class="text-h5 text-white text-weight-bold">
                  Review Kelayakan: {{ selectedCert.user?.full_name }}
                </div>
                <div class="text-subtitle2 text-grey-4">
                  Email: {{ selectedCert.user?.email }} | Posisi: {{ selectedCert.user?.position || '-' }}
                </div>
              </div>
              <q-chip :label="selectedCert.status.toUpperCase()" :color="statusColor(selectedCert.status)" text-color="white" />
            </div>
            <q-separator dark class="q-my-md" />
          </q-card-section>

          <!-- Core details -->
          <q-card-section class="q-pt-none">
            <!-- Eligibility Checklist -->
            <div class="eligibility-checklist q-pa-md rounded-borders bg-black-20 q-mb-lg border-accent">
              <div class="text-subtitle1 text-white text-weight-bold q-mb-md">
                <q-icon name="playlist_add_check" color="amber" class="q-mr-xs" />
                Matriks Kelayakan Kompetensi (Syarat: Semua Domain Minimal Level {{ selectedCert.min_level_required }})
              </div>

              <div v-if="loadingEligibility" class="text-center q-pa-md">
                <q-spinner color="amber" size="30px" />
              </div>
              <div v-else-if="eligibility">
                <div class="row q-col-gutter-sm">
                  <div class="col-12 col-sm-6" v-for="dom in eligibility.domain_statuses" :key="dom.domain_id">
                    <q-card flat class="bg-black-10 text-white q-pa-sm rounded-borders">
                      <div class="row items-center justify-between">
                        <div>
                          <div class="text-caption text-grey-4">{{ dom.domain_name }}</div>
                          <div class="text-weight-bold">
                            Level: {{ dom.current_level }} / {{ dom.required_level }}
                          </div>
                        </div>
                        <q-icon
                          :name="dom.met ? 'check_circle' : 'cancel'"
                          :color="dom.met ? 'positive' : 'negative'"
                          size="md"
                        />
                      </div>
                      <div class="text-caption text-grey-5 q-mt-xs">
                        Evidence Disetujui: {{ dom.approved_evidences }}
                      </div>
                    </q-card>
                  </div>
                </div>

                <div class="row items-center q-mt-md q-pa-sm bg-black-10 rounded-borders justify-between">
                  <div class="text-caption text-grey-4">
                    Kelengkapan Bukti (Evidence Completeness):
                    <span class="text-white text-weight-bold q-ml-xs">{{ eligibility.evidence_completeness }}%</span>
                  </div>
                  <q-chip
                    :label="eligibility.eligible ? 'Memenuhi Syarat' : 'Belum Memenuhi Syarat'"
                    :color="eligibility.eligible ? 'positive' : 'negative'"
                    text-color="white"
                    size="sm"
                  />
                </div>
              </div>
            </div>

            <!-- Panel Member Approvals (Require at least 3) -->
            <div class="panel-approvals q-mb-lg">
              <div class="text-subtitle1 text-white text-weight-bold q-mb-sm">
                <q-icon name="groups" color="amber" class="q-mr-xs" />
                Sidang Dewan Panelis (Persetujuan Terkumpul: {{ selectedCert.panel_decisions?.length || 0 }} / 3)
              </div>
              <q-linear-progress
                :value="Math.min((selectedCert.panel_decisions?.length || 0) / 3, 1)"
                color="amber-9"
                track-color="grey-9"
                size="10px"
                rounded
                class="q-mb-md"
              />

              <div class="row q-col-gutter-sm">
                <!-- Current decisions -->
                <div class="col-12 col-sm-4" v-for="i in 3" :key="i">
                  <q-card flat class="bg-black-10 text-center q-pa-md rounded-borders full-height border-card">
                    <div v-if="selectedCert.panel_decisions && selectedCert.panel_decisions[i-1]">
                      <q-avatar size="40px" color="amber-9" text-color="white" class="q-mb-xs">
                        {{ selectedCert.panel_decisions[i-1].panelist?.full_name.charAt(0) }}
                      </q-avatar>
                      <div class="text-caption text-weight-bold text-white text-ellipsis">
                        {{ selectedCert.panel_decisions[i-1].panelist?.full_name }}
                      </div>
                      <q-chip
                        :label="selectedCert.panel_decisions[i-1].decision.toUpperCase()"
                        :color="selectedCert.panel_decisions[i-1].decision === 'approved' ? 'positive' : 'negative'"
                        text-color="white"
                        size="xs"
                      />
                      <div class="text-caption text-grey-5 q-mt-xs text-italic">
                        "{{ selectedCert.panel_decisions[i-1].notes || '-' }}"
                      </div>
                    </div>
                    <div v-else class="text-grey-6 flex flex-center full-height q-pa-sm">
                      <div>
                        <q-icon name="hourglass_empty" size="sm" class="q-mb-xs" /><br>
                        Menunggu Keputusan Panelis {{ i }}
                      </div>
                    </div>
                  </q-card>
                </div>
              </div>
            </div>

            <!-- Panel Vote / Form -->
            <div
              v-if="selectedCert.status === 'pending' || selectedCert.status === 'in_review'"
              class="panel-vote-form q-pa-md rounded-borders bg-black-20 border-accent"
            >
              <div class="text-subtitle2 text-white text-weight-bold q-mb-sm">
                Input Keputusan Sidang Panel
              </div>
              <div class="row q-col-gutter-md q-mb-sm">
                <div class="col-12 col-sm-6">
                  <q-select
                    v-model="panelVote"
                    dark
                    filled
                    label="Pilihan Keputusan Anda"
                    :options="[
                      { label: 'Setujui Kelayakan (Approved)', value: 'approved' },
                      { label: 'Tolak Kelayakan (Rejected)', value: 'rejected' }
                    ]"
                    emit-value
                    map-options
                    color="amber"
                  />
                </div>
                <div class="col-12 col-sm-6">
                  <q-input
                    v-model="panelNotes"
                    dark
                    filled
                    label="Catatan Sidang / Evaluasi Kelayakan"
                    color="amber"
                  />
                </div>
              </div>
              <div class="row justify-between items-center">
                <q-btn
                  v-if="selectedCert.status === 'pending'"
                  label="Mulai Proses Review Sidang"
                  color="purple-9"
                  no-caps
                  unelevated
                  icon="play_arrow"
                  :loading="submittingVote"
                  @click="startCertReview"
                />
                <div v-else></div>
                <q-btn
                  label="Kirim Keputusan Panelis"
                  color="amber-9"
                  no-caps
                  unelevated
                  icon="send"
                  :loading="submittingVote"
                  @click="submitPanelDecision"
                />
              </div>
            </div>

            <!-- E-Certificate / Digital Badge Issuance (For Approved status) -->
            <div
              v-if="selectedCert.status === 'approved'"
              class="issuance-block q-pa-md rounded-borders bg-amber-10 border-gold text-center q-mt-lg"
            >
              <q-icon name="workspace_premium" color="amber-9" size="48px" class="q-mb-sm" />
              <div class="text-h6 text-white text-weight-bold">
                Sidang Selesai: Kelayakan Disetujui (>= 3 Panelis)
              </div>
              <div class="text-grey-4 text-caption q-mb-md">
                Dewan panelis telah menyetujui seluruh aspek kelayakan kompetensi peserta ini.
              </div>
              <q-btn
                label="Terbitkan E-Sertifikat & Digital Badge"
                color="amber-9"
                text-color="white"
                unelevated
                no-caps
                icon="verified"
                size="lg"
                class="text-weight-bold"
                :loading="issuingCertificate"
                @click="issueCertificate"
              />
            </div>

            <!-- Issued Certificate View -->
            <div
              v-if="selectedCert.status === 'issued'"
              class="issued-certificate-view q-pa-md rounded-borders bg-black-20 border-accent text-center q-mt-lg"
            >
              <q-icon name="workspace_premium" color="positive" size="56px" class="q-mb-sm" />
              <div class="text-h6 text-white text-weight-bold">E-Sertifikat & Lencana Digital Resmi Terbit</div>
              <div class="text-amber text-subtitle2 q-mb-xs">No: {{ selectedCert.certificate_number }}</div>
              <div class="text-grey-5 text-caption q-mb-md">
                Diterbitkan pada: {{ formatDate(selectedCert.issue_date) }} | Masa Berlaku: 3 Tahun
              </div>
              <div class="row justify-center q-gutter-md">
                <q-btn
                  label="Unduh PDF Sertifikat"
                  color="purple-9"
                  no-caps
                  unelevated
                  icon="picture_as_pdf"
                  :href="`http://localhost:8000${selectedCert.certificate_url}`"
                  target="_blank"
                />
                <q-btn
                  label="Lihat Digital Badge"
                  color="amber-9"
                  no-caps
                  unelevated
                  icon="shield"
                  :href="`http://localhost:8000${selectedCert.badge_url}`"
                  target="_blank"
                />
              </div>
            </div>
          </q-card-section>
        </q-card>
        <q-card class="glass-card text-center q-pa-xl text-grey-4" v-else>
          <q-icon name="workspace_premium" size="64px" class="q-mb-md text-amber" />
          <div class="text-h6 text-weight-bold">Sidang Pengujian Kelayakan</div>
          <div>Pilih permohonan sertifikat masuk dari list sebelah kiri untuk memproses sidang kelayakan.</div>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const certifications = ref([])
const loadingList = ref(false)
const selectedCert = ref(null)
const filterStatus = ref('pending')

// Eligibility details
const loadingEligibility = ref(false)
const eligibility = ref(null)

// Vote form
const panelVote = ref('approved')
const panelNotes = ref('')
const submittingVote = ref(false)
const issuingCertificate = ref(false)

const filteredCertifications = computed(() => {
  if (filterStatus.value === 'pending') {
    return certifications.value.filter(c => c.status === 'pending' || c.status === 'in_review')
  }
  return certifications.value.filter(c => c.status === filterStatus.value)
})

async function loadCertifications() {
  loadingList.value = true
  try {
    const { data } = await api.get('/api/certification')
    certifications.value = data
    if (selectedCert.value) {
      const updated = data.find(c => c.id === selectedCert.value.id)
      if (updated) {
        selectedCert.value = updated
      }
    }
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memuat permohonan sertifikasi'
    })
  } finally {
    loadingList.value = false
  }
}

async function selectCert(cert) {
  selectedCert.value = cert
  panelVote.value = 'approved'
  panelNotes.value = ''
  
  // Load eligibility
  loadingEligibility.value = true
  try {
    const { data } = await api.get('/api/certification/eligibility', {
      params: {
        user_id: cert.user_id,
        min_level: cert.min_level_required
      }
    })
    eligibility.value = data
  } catch (e) {
    console.error(e)
  } finally {
    loadingEligibility.value = false
  }
}

async function startCertReview() {
  if (!selectedCert.value) return
  submittingVote.value = true
  try {
    await api.put(`/api/certification/${selectedCert.value.id}/review`)
    $q.notify({
      type: 'info',
      message: 'Review sidang dimulai'
    })
    await loadCertifications()
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memulai proses review'
    })
  } finally {
    submittingVote.value = false
  }
}

async function submitPanelDecision() {
  if (!selectedCert.value) return
  submittingVote.value = true
  try {
    await api.post(`/api/certification/${selectedCert.value.id}/panel-decision`, {
      decision: panelVote.value,
      notes: panelNotes.value
    })
    $q.notify({
      type: 'positive',
      message: 'Keputusan panelis berhasil dikirim'
    })
    await loadCertifications()
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal mengirim keputusan panelis'
    })
  } finally {
    submittingVote.value = false
  }
}

async function issueCertificate() {
  if (!selectedCert.value) return
  issuingCertificate.value = true
  try {
    await api.put(`/api/certification/${selectedCert.value.id}/issue`, null, {
      params: {
        notes: 'Diterbitkan setelah kelayakan sidang pleno disetujui'
      }
    })
    $q.notify({
      type: 'positive',
      message: 'Sertifikat dan digital badge berhasil diterbitkan!'
    })
    await loadCertifications()
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal menerbitkan sertifikat'
    })
  } finally {
    issuingCertificate.value = false
  }
}

function statusColor(status) {
  const colors = {
    pending: 'warning',
    in_review: 'purple',
    approved: 'info',
    issued: 'positive',
    rejected: 'negative'
  }
  return colors[status] || 'grey'
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('id-ID', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadCertifications()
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

.cert-list-item {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.cert-list-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.2);
}

.active-cert-item {
  background: rgba(255, 215, 0, 0.12) !important;
  border-color: #ffd700 !important;
}

.border-accent {
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.border-card {
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.border-gold {
  border: 1px solid rgba(255, 215, 0, 0.4);
}

.bg-black-10 {
  background: rgba(0, 0, 0, 0.15);
}

.bg-black-20 {
  background: rgba(0, 0, 0, 0.3);
}

.bg-amber-10 {
  background: rgba(217, 119, 6, 0.15);
}

.text-ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
