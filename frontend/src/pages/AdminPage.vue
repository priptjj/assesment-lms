<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="page-header q-mb-xl text-center">
      <q-icon name="admin_panel_settings" color="amber" size="56px" class="q-mb-sm" />
      <div class="text-h3 text-weight-bold text-white">Portal Administrasi LMS</div>
      <div class="text-subtitle1 text-grey-4">Pusat Pengaturan Program, Data Pengguna, Modul, dan Ujian Kompetensi</div>
    </div>

    <!-- Quick Links Grid -->
    <div class="row q-col-gutter-lg max-width-container">
      <div class="col-12 col-sm-6 col-md-4" v-for="link in adminLinks" :key="link.label">
        <q-card class="glass-card cursor-pointer card-hover text-center q-pa-lg" clickable @click="$router.push(link.to)">
          <q-card-section>
            <q-icon :name="link.icon" size="48px" :color="link.color" class="q-mb-md" />
            <div class="text-h5 text-white text-weight-bold">{{ link.label }}</div>
            <div class="text-grey-4 text-caption q-mt-sm">{{ link.desc }}</div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
const adminLinks = [
  { label: 'Manajemen User', icon: 'people', to: '/admin/users', color: 'purple', desc: 'Kelola pendaftaran peserta, peran mentor, asesor, dan penugasan pendampingan.' },
  { label: 'Domain Kompetensi', icon: 'verified', to: '/admin/competency', color: 'amber', desc: 'Kelola rubrik tingkat 1-4, kode kompetensi, standar kelulusan, dan indikator.' },
  { label: 'Modul Belajar', icon: 'menu_book', to: '/admin/modules', color: 'blue', desc: 'Atur konten video, modul membaca, template tugas, acuan benchmark, dan remedial.' },
  { label: 'Ujian Asesmen', icon: 'quiz', to: '/admin/assessments', color: 'teal', desc: 'Atur bank pertanyaan diagnostic dan resit (asesmen ulang) per domain.' },
  { label: 'Validasi Evidence', icon: 'fact_check', to: '/asesor/validation', color: 'green', desc: 'Review, validasi, dan sertifikasi level bukti kompetensi yang disubmit peserta.' },
  { label: 'Pleno Sertifikasi', icon: 'workspace_premium', to: '/sertifikasi/panel', color: 'orange', desc: 'Lakukan sidang kelayakan panelis, persetujuan dewan (min. 3), dan penerbitan sertifikat.' }
]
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
  transition: all 0.3s ease;
}

.card-hover:hover {
  transform: translateY(-5px);
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
}
</style>
