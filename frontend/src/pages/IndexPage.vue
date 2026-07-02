<template>
  <q-page class="home-page">
    <!-- Hero Section -->
    <section id="hero" class="hero-section">
      <div class="hero-bg">
        <div class="mesh-gradient"></div>
        <div class="glass-overlay"></div>
        <div class="hero-orb hero-orb-1"></div>
        <div class="hero-orb hero-orb-2"></div>
        <div class="hero-orb hero-orb-3"></div>
      </div>

      <div class="hero-content q-pa-xl text-center">
        <div class="hero-badge q-mb-lg animate-fade-in-up" style="animation-delay: 0.1s;">
          <q-avatar size="24px" class="q-mr-sm" style="background: white; padding: 3px; border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.1)">
            <img src="/logo_ut.svg" @error="handleLogoError" v-if="logoValid" />
            <q-icon name="school" color="primary" size="16px" v-else />
          </q-avatar>
          <span class="text-weight-bold letter-spacing-1">LMS UNIVERSITAS TERBUKA</span>
        </div>

        <h1 class="hero-title animate-fade-in-up" style="animation-delay: 0.2s;">
          Kembangkan Kompetensi <br class="lt-md" /> Anda
          <span class="text-gradient"> di UT LMS</span>
        </h1>

        <p class="hero-subtitle text-grey-8 animate-fade-in-up" style="animation-delay: 0.3s;">
          Platform pembelajaran adaptif yang mengintegrasikan kompetensi, evidence, asesmen,
          dan sertifikasi dalam satu ekosistem yang komprehensif.
        </p>

        <div class="row justify-center q-gutter-md q-mt-xl animate-fade-in-up" style="animation-delay: 0.4s;">
          <q-btn
            v-if="!authStore.isLoggedIn"
            unelevated no-caps to="/register"
            class="hero-btn-primary"
          >
            <div class="row items-center q-gutter-sm">
              <span class="text-weight-bold">Mulai Belajar</span>
              <q-icon name="arrow_forward" size="20px" class="btn-icon" />
            </div>
          </q-btn>
          
          <q-btn
            v-else
            unelevated no-caps to="/dashboard"
            class="hero-btn-primary"
          >
            <div class="row items-center q-gutter-sm">
              <span class="text-weight-bold">Ke Dashboard</span>
              <q-icon name="dashboard" size="20px" class="btn-icon" />
            </div>
          </q-btn>

          <q-btn
            v-if="!authStore.isLoggedIn"
            flat no-caps to="/login"
            class="hero-btn-secondary"
          >
            <span class="text-weight-bold">Sudah Punya Akun</span>
          </q-btn>
        </div>
      </div>

      <!-- Decorative Elements -->
      <div class="hero-decoration dec-1"><q-icon name="menu_book" size="32px" color="primary" /></div>
      <div class="hero-decoration dec-2"><q-icon name="verified" size="40px" color="amber" /></div>
      <div class="hero-decoration dec-3"><q-icon name="emoji_objects" size="28px" color="info" /></div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features-section q-py-xl q-px-md">
      <div class="container">
        <div class="text-center q-mb-xl">
          <div class="section-badge animate-fade-in-up">7 ENGINE TERINTEGRASI</div>
          <h2 class="section-title text-dark text-weight-bold q-mt-md animate-fade-in-up">Fitur Unggulan Platform LMS</h2>
          <p class="section-subtitle text-grey-7 animate-fade-in-up">Solusi komprehensif untuk manajemen pembelajaran dan sertifikasi berbasis kompetensi yang adaptif.</p>
        </div>

        <div class="row q-col-gutter-lg justify-center">
          <div v-for="(feature, index) in features" :key="feature.title" class="col-12 col-sm-6 col-md-4 col-lg-3">
            <q-card class="feature-card h-100" flat bordered>
              <q-card-section class="q-pa-lg text-center flex column h-100">
                <div class="feature-icon-wrapper q-mx-auto q-mb-md" :style="`background: ${feature.color}15; color: ${feature.color}`">
                  <q-icon :name="feature.icon" size="36px" />
                </div>
                <h3 class="text-h6 text-dark text-weight-bold q-my-sm">{{ feature.title }}</h3>
                <p class="text-grey-7 feature-desc flex-1">{{ feature.desc }}</p>
                <div class="q-mt-md tags-container">
                  <q-chip v-for="tag in feature.tags" :key="tag"
                    :label="tag" color="grey-1" text-color="grey-8" size="sm" class="q-ma-xs text-weight-medium" outline />
                </div>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </div>
    </section>

    <!-- Roles Section -->
    <section id="roles" class="roles-section q-py-xl q-px-md">
      <div class="roles-bg"></div>
      <div class="container relative-position">
        <div class="text-center q-mb-xl">
          <div class="section-badge bg-white">5 PERAN PENGGUNA</div>
          <h2 class="section-title text-white text-weight-bold q-mt-md">Untuk Semua Stakeholder</h2>
          <p class="text-grey-4 section-subtitle">Dirancang khusus untuk memenuhi kebutuhan berbagai pihak yang terlibat dalam proses pembelajaran.</p>
        </div>
        
        <div class="row q-col-gutter-md justify-center">
          <div v-for="role in roles" :key="role.name" class="col-12 col-sm-6 col-md-4 col-lg-2">
            <q-card class="role-card text-center" flat>
              <q-card-section class="q-pa-lg">
                <div class="role-icon-box q-mx-auto q-mb-md" :class="`bg-${role.color}`">
                  <q-icon :name="role.icon" size="32px" color="white" />
                </div>
                <div class="text-dark text-weight-bolder text-subtitle1">{{ role.name }}</div>
                <div class="text-grey-6 text-caption q-mt-xs font-medium">{{ role.desc }}</div>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-section q-py-xl q-px-md text-center" v-if="!authStore.isLoggedIn">
      <div class="cta-container">
        <h2 class="text-h3 text-dark text-weight-bold q-mb-md">Siap Meningkatkan Kompetensi?</h2>
        <p class="text-grey-8 q-mb-xl text-h6 text-weight-regular">Bergabunglah sekarang dan rasakan pengalaman belajar yang adaptif dan terstruktur.</p>
        <q-btn unelevated no-caps to="/register" color="primary" text-color="white" size="xl"
          label="Daftar Sekarang - Gratis" class="cta-btn" icon-right="rocket_launch" />
      </div>
    </section>
  </q-page>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
const authStore = useAuthStore()

const logoValid = ref(true)
function handleLogoError() {
  logoValid.value = false
}

const features = [
  {
    title: 'User Management',
    icon: 'people',
    color: '#8b5cf6',
    desc: 'Kelola peserta, mentor, asesor, admin, dan panel sertifikasi secara terpusat.',
    tags: ['Multi-role', 'Akses']
  },
  {
    title: 'Competency Engine',
    icon: 'verified',
    color: '#06b6d4',
    desc: 'Domain kompetensi, indikator, dan rubrik level 1-4 yang terstruktur rapi.',
    tags: ['Rubrik', 'Indikator']
  },
  {
    title: 'Learning Engine',
    icon: 'menu_book',
    color: '#10b981',
    desc: 'Modul komprehensif, video, forum, dan benchmark evidence terintegrasi.',
    tags: ['Modul', 'Multimedia']
  },
  {
    title: 'Evidence Engine',
    icon: 'folder_open',
    color: '#f59e0b',
    desc: 'Upload artefak, versioning, revisi, komentar, dan e-portfolio dinamis.',
    tags: ['E-Portfolio', 'Artefak']
  },
  {
    title: 'Adaptive Assessment',
    icon: 'quiz',
    color: '#ef4444',
    desc: 'Rekomendasi belajar adaptif dan remediasi berbasis hasil yang akurat.',
    tags: ['Adaptif', 'Remediasi']
  },
  {
    title: 'Analytics Dashboard',
    icon: 'analytics',
    color: '#3b82f6',
    desc: 'Pantau progres, status evidence, level kompetensi, dan analisis data riwayat.',
    tags: ['Progres', 'Data']
  },
  {
    title: 'Certification',
    icon: 'workspace_premium',
    color: '#eab308',
    desc: 'Digital badge dan sertifikat resmi melalui panel sertifikasi independen.',
    tags: ['Badge', 'Sertifikat']
  },
]

const roles = [
  { name: 'Peserta', icon: 'school', color: 'amber-9', desc: 'Belajar & Sertifikasi' },
  { name: 'Mentor', icon: 'supervisor_account', color: 'blue-8', desc: 'Pembimbing Belajar' },
  { name: 'Asesor', icon: 'fact_check', color: 'teal-7', desc: 'Penilai Kompetensi' },
  { name: 'Admin', icon: 'admin_panel_settings', color: 'purple-7', desc: 'Pengelola Sistem' },
  { name: 'Sertifikasi', icon: 'workspace_premium', color: 'orange-8', desc: 'Panel Independen' },
]
</script>

<style scoped>
/* Typography & Base */
.home-page {
  background: #f8fafc;
  min-height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
  animation: fadeInUp 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  opacity: 0;
}

@keyframes float-slow {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(5deg); }
}

@keyframes float-fast {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-15px) scale(1.05); }
}

/* Hero Section */
.hero-section {
  min-height: 92vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background-color: #ffffff;
}

.hero-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
}

.mesh-gradient {
  position: absolute;
  inset: 0;
  background: 
    radial-gradient(at 10% 20%, rgba(0, 20, 137, 0.08) 0px, transparent 50%),
    radial-gradient(at 90% 10%, rgba(255, 209, 0, 0.08) 0px, transparent 50%),
    radial-gradient(at 50% 90%, rgba(0, 86, 179, 0.05) 0px, transparent 50%);
}

.glass-overlay {
  position: absolute;
  inset: 0;
  backdrop-filter: blur(80px);
  -webkit-backdrop-filter: blur(80px);
}

.hero-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.6;
}

.hero-orb-1 {
  width: 600px; height: 600px;
  background: rgba(0, 20, 137, 0.2);
  top: -200px; left: -200px;
  animation: float-slow 15s ease-in-out infinite;
}

.hero-orb-2 {
  width: 500px; height: 500px;
  background: rgba(255, 209, 0, 0.15);
  bottom: -150px; right: -150px;
  animation: float-slow 12s ease-in-out infinite reverse;
}

.hero-content {
  position: relative;
  z-index: 1;
  max-width: 900px;
  margin: 0 auto;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(0, 20, 137, 0.1);
  color: var(--primary-dark);
  padding: 8px 24px 8px 8px;
  border-radius: 100px;
  font-size: 0.85rem;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  backdrop-filter: blur(10px);
}

.letter-spacing-1 {
  letter-spacing: 1px;
}

.hero-title {
  font-size: clamp(2.5rem, 6vw, 4.5rem);
  font-weight: 900;
  color: #001233;
  line-height: 1.15;
  margin: 24px 0;
  letter-spacing: -1px;
}

.text-gradient {
  background: linear-gradient(135deg, #001489, #0056b3);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  display: inline-block;
  position: relative;
}

.text-gradient::after {
  content: '';
  position: absolute;
  bottom: 10%;
  left: 0;
  width: 100%;
  height: 30%;
  background: rgba(255, 209, 0, 0.3);
  z-index: -1;
  transform: skewX(-15deg);
}

.hero-subtitle {
  font-size: 1.25rem;
  color: #475569;
  max-width: 700px;
  margin: 0 auto;
  line-height: 1.7;
  font-weight: 400;
}

.hero-btn-primary {
  border-radius: 100px;
  padding: 14px 36px;
  background: linear-gradient(135deg, #ffd100 0%, #ffb700 100%);
  color: #001233 !important;
  font-size: 1.1rem;
  box-shadow: 0 10px 25px rgba(255, 209, 0, 0.4);
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  position: relative;
  overflow: hidden;
}

.hero-btn-primary::before {
  content: '';
  position: absolute;
  top: 0; left: -100%; width: 100%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
  transition: all 0.5s;
}

.hero-btn-primary:hover::before {
  left: 100%;
}

.hero-btn-primary:hover {
  transform: translateY(-3px);
  box-shadow: 0 15px 30px rgba(255, 209, 0, 0.5);
}

.hero-btn-primary .btn-icon {
  transition: transform 0.3s ease;
}

.hero-btn-primary:hover .btn-icon {
  transform: translateX(4px);
}

.hero-btn-secondary {
  border-radius: 100px;
  padding: 12px 32px;
  color: #475569 !important;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(0,0,0,0.1);
  font-size: 1.05rem;
  transition: all 0.3s ease;
}

.hero-btn-secondary:hover {
  background: #ffffff;
  color: #001489 !important;
  border-color: rgba(0, 20, 137, 0.3);
  box-shadow: 0 5px 15px rgba(0,0,0,0.05);
}

.hero-decoration {
  position: absolute;
  background: white;
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.08);
  z-index: 1;
}

.dec-1 {
  top: 25%; left: 10%;
  animation: float-fast 6s ease-in-out infinite;
}

.dec-2 {
  bottom: 20%; right: 15%;
  animation: float-fast 8s ease-in-out infinite reverse;
}

.dec-3 {
  top: 30%; right: 12%;
  animation: float-fast 7s ease-in-out infinite;
}

/* Common */
.container {
  max-width: 1200px;
  margin: 0 auto;
}

.section-badge {
  display: inline-block;
  background: rgba(0, 20, 137, 0.08);
  color: var(--primary-mid);
  padding: 6px 16px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.section-title {
  font-size: clamp(1.75rem, 4vw, 2.5rem);
  line-height: 1.2;
}

.section-subtitle {
  font-size: 1.1rem;
  max-width: 600px;
  margin: 16px auto 0;
  line-height: 1.6;
}

/* Features */
.features-section {
  background: #f8fafc;
  position: relative;
}

.feature-card {
  background: #ffffff;
  border-radius: 24px;
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  border: 1px solid rgba(0,0,0,0.04);
  overflow: hidden;
}

.feature-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 20px 40px rgba(0,0,0,0.08);
  border-color: rgba(0, 20, 137, 0.1);
}

.feature-icon-wrapper {
  width: 72px; height: 72px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.3s ease;
}

.feature-card:hover .feature-icon-wrapper {
  transform: scale(1.1) rotate(5deg);
}

.feature-desc {
  line-height: 1.6;
  font-size: 0.95rem;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px;
}

.flex-1 {
  flex: 1;
}

.h-100 {
  height: 100%;
}

/* Roles */
.roles-section {
  position: relative;
  overflow: hidden;
}

.roles-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #001233 0%, #001489 100%);
  transform: skewY(-3deg);
  transform-origin: 0;
  z-index: 0;
}

.role-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  transition: all 0.3s ease;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
  backdrop-filter: blur(10px);
  height: 100%;
}

.role-card:hover {
  transform: translateY(-8px);
  background: #ffffff;
  box-shadow: 0 15px 40px rgba(0,0,0,0.2);
}

.role-icon-box {
  width: 64px; height: 64px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 16px rgba(0,0,0,0.1);
}

.font-medium {
  font-weight: 500;
}

/* CTA */
.cta-section {
  background: #f8fafc;
}

.cta-container {
  max-width: 800px;
  margin: 0 auto;
  background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
  padding: 60px 40px;
  border-radius: 32px;
  box-shadow: 0 20px 40px rgba(0,0,0,0.05);
  border: 1px solid rgba(0,0,0,0.05);
}

.cta-btn {
  border-radius: 100px;
  padding: 16px 40px;
  font-weight: 700;
  font-size: 1.15rem;
  box-shadow: 0 10px 25px rgba(0, 20, 137, 0.3);
  transition: all 0.3s ease;
}

.cta-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 15px 35px rgba(0, 20, 137, 0.4);
}

/* Media Queries */
@media (max-width: 768px) {
  .hero-decoration {
    display: none;
  }
  
  .hero-title {
    font-size: 2.5rem;
  }
  
  .roles-bg {
    transform: skewY(-5deg);
  }
  
  .cta-container {
    padding: 40px 20px;
  }
}
</style>
