<template>
  <q-page class="auth-page flex flex-center relative-position">
    <!-- Decorative Background -->
    <div class="auth-bg">
      <div class="mesh-gradient"></div>
      <div class="auth-orb auth-orb-1"></div>
      <div class="auth-orb auth-orb-2"></div>
    </div>
    
    <div class="auth-container z-top">
      <!-- Logo -->
      <div class="text-center q-mb-lg animate-fade-in-up" style="animation-delay: 0.1s;">
        <q-avatar size="72px" class="q-mb-sm bg-white shadow-3" style="padding: 6px;">
          <img src="/logo_ut.svg" @error="handleLogoError" v-if="logoValid" />
          <q-icon name="school" color="primary" size="40px" v-else />
        </q-avatar>
        <div class="text-h4 text-weight-bolder text-dark q-mt-md letter-spacing-tight">LMS Universitas Terbuka</div>
        <div class="text-subtitle1 text-grey-7 font-medium">Learning Management System</div>
      </div>

      <q-card class="auth-card animate-fade-in-up" style="animation-delay: 0.2s;" flat>
        <q-card-section class="q-pa-xl">
          <div class="text-h5 text-weight-bold text-dark q-mb-xs">Masuk ke Akun Anda</div>
          <div class="text-grey-6 q-mb-xl text-body1">Masukkan email dan password Anda untuk melanjutkan</div>

          <q-form @submit="handleLogin" class="q-gutter-y-md">
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Email</label>
              <q-input
                v-model="form.email"
                type="email"
                placeholder="contoh@email.com"
                outlined dense
                class="auth-input"
                :rules="[val => !!val || 'Email diperlukan']"
                hide-bottom-space
              >
                <template #prepend><q-icon name="email" color="grey-6" size="20px" /></template>
              </q-input>
            </div>
            
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Password</label>
              <q-input
                v-model="form.password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Password Anda"
                outlined dense
                class="auth-input"
                :rules="[val => !!val || 'Password diperlukan']"
                hide-bottom-space
              >
                <template #prepend><q-icon name="lock" color="grey-6" size="20px" /></template>
                <template #append>
                  <q-icon
                    :name="showPassword ? 'visibility_off' : 'visibility'"
                    color="grey-6" class="cursor-pointer" size="20px"
                    @click="showPassword = !showPassword"
                  />
                </template>
              </q-input>
            </div>

            <div class="row justify-end">
              <a href="#" class="text-primary text-caption text-weight-medium text-decoration-none hover-underline">Lupa Password?</a>
            </div>

            <q-banner v-if="error" class="error-banner rounded-borders q-mt-md">
              <template #avatar><q-icon name="error" color="negative" /></template>
              {{ error }}
            </q-banner>

            <q-btn
              type="submit"
              label="Masuk Sekarang"
              :loading="authStore.loading"
              color="primary"
              class="full-width login-btn q-mt-lg"
              no-caps unelevated size="lg"
            >
              <template #loading>
                <q-spinner-dots />
              </template>
            </q-btn>
          </q-form>

          <!-- Demo credentials -->
          <div class="q-mt-xl demo-section">
            <div class="text-grey-5 text-caption text-center q-mb-md text-weight-medium">— Akun Demo —</div>
            <div class="row q-col-gutter-sm justify-center">
              <div class="col-6" v-for="demo in demoAccounts" :key="demo.role">
                <q-btn
                  outline no-caps
                  :label="demo.label"
                  :color="demo.color"
                  class="demo-btn full-width"
                  size="sm"
                  @click="fillDemo(demo)"
                />
              </div>
            </div>
          </div>
        </q-card-section>

        <q-separator color="grey-2" />

        <q-card-section class="text-center q-py-lg bg-grey-1">
          <span class="text-grey-7 font-medium">Belum punya akun? </span>
          <q-btn flat no-caps label="Daftar Sekarang" color="primary" to="/register" dense class="text-weight-bold" />
        </q-card-section>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()

const logoValid = ref(true)
function handleLogoError() {
  logoValid.value = false
}

const form = ref({ email: '', password: '' })
const error = ref('')
const showPassword = ref(false)

const demoAccounts = [
  { label: 'Admin', role: 'admin', email: 'admin@lms.id', password: 'admin123', color: 'purple' },
  { label: 'Mentor', role: 'mentor', email: 'mentor@lms.id', password: 'mentor123', color: 'blue' },
  { label: 'Asesor', role: 'asesor', email: 'asesor@lms.id', password: 'asesor123', color: 'teal' },
  { label: 'Peserta', role: 'peserta', email: 'peserta1@lms.id', password: 'peserta123', color: 'amber' },
]

function fillDemo(demo) {
  form.value.email = demo.email
  form.value.password = demo.password
}

async function handleLogin() {
  error.value = ''
  try {
    await authStore.login(form.value.email, form.value.password)
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Email atau password salah'
  }
}
</script>

<style scoped>
/* Typography & Base */
.auth-page {
  background: #f8fafc;
  min-height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  opacity: 0;
}

@keyframes float-slow {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(5deg); }
}

/* Background */
.auth-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
}

.mesh-gradient {
  position: absolute;
  inset: 0;
  background: 
    radial-gradient(at 20% 30%, rgba(0, 20, 137, 0.05) 0px, transparent 50%),
    radial-gradient(at 80% 70%, rgba(255, 209, 0, 0.05) 0px, transparent 50%);
}

.auth-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
}

.auth-orb-1 {
  width: 400px; height: 400px;
  background: rgba(0, 20, 137, 0.15);
  top: -100px; left: -100px;
  animation: float-slow 12s ease-in-out infinite;
}

.auth-orb-2 {
  width: 350px; height: 350px;
  background: rgba(255, 209, 0, 0.12);
  bottom: -100px; right: -50px;
  animation: float-slow 10s ease-in-out infinite reverse;
}

/* Container & Card */
.auth-container {
  width: 100%;
  max-width: 460px;
  padding: 24px;
}

.auth-card {
  background: #ffffff;
  border-radius: 24px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(0,0,0,0.04);
  overflow: hidden;
}

.letter-spacing-tight {
  letter-spacing: -0.5px;
}

.font-medium {
  font-weight: 500;
}

/* Inputs & Form */
.input-label {
  font-size: 0.9rem;
}

.auth-input :deep(.q-field__control) {
  border-radius: 12px;
  background: #f8fafc;
  transition: all 0.3s ease;
}

.auth-input :deep(.q-field__control:hover) {
  background: #ffffff;
}

.auth-input :deep(.q-field--focused .q-field__control) {
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(0, 20, 137, 0.1);
}

.login-btn {
  border-radius: 12px;
  font-weight: 700;
  letter-spacing: 0.3px;
  box-shadow: 0 8px 20px rgba(0, 20, 137, 0.25);
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #001489 0%, #0056b3 100%) !important;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 25px rgba(0, 20, 137, 0.35);
}

.error-banner {
  background: rgba(239, 68, 68, 0.1);
  color: #dc2626;
  border: 1px solid rgba(239, 68, 68, 0.2);
}

/* Demo Section */
.demo-section {
  border-top: 1px dashed rgba(0,0,0,0.1);
}

.demo-btn {
  border-radius: 8px;
  font-weight: 600;
  border-width: 1.5px;
  background: #ffffff;
}

.demo-btn:hover {
  background: rgba(0,0,0,0.02);
}

.text-decoration-none {
  text-decoration: none;
}

.hover-underline:hover {
  text-decoration: underline;
}
</style>
