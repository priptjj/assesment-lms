<template>
  <q-page class="auth-page flex flex-center relative-position">
    <!-- Decorative Background -->
    <div class="auth-bg">
      <div class="mesh-gradient"></div>
      <div class="auth-orb auth-orb-1"></div>
      <div class="auth-orb auth-orb-2"></div>
    </div>

    <div class="auth-container z-top animate-fade-in-up" style="animation-delay: 0.1s;">
      <!-- Logo & Title -->
      <div class="text-center q-mb-lg">
        <q-avatar size="72px" class="q-mb-sm bg-white shadow-3" style="padding: 6px;">
          <img src="/logo_ut.svg" @error="handleLogoError" v-if="logoValid" />
          <q-icon name="school" color="primary" size="40px" v-else />
        </q-avatar>
        <div class="text-h4 text-weight-bolder text-dark q-mt-md letter-spacing-tight">Daftar UT LMS</div>
        <div class="text-subtitle1 text-grey-7 font-medium">Bergabung sebagai peserta atau staf pengajar</div>
      </div>

      <!-- Registration Card -->
      <q-card class="auth-card" flat>
        <q-card-section class="q-pa-xl">
          <q-form @submit="handleRegister" class="q-gutter-y-md">
            <!-- Full Name -->
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Nama Lengkap</label>
              <q-input
                v-model="form.full_name"
                placeholder="Nama Lengkap Anda"
                outlined
                dense
                class="auth-input"
                :rules="[val => !!val || 'Nama diperlukan']"
                hide-bottom-space
              >
                <template #prepend><q-icon name="person" color="grey-6" size="20px" /></template>
              </q-input>
            </div>

            <!-- Email -->
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Email</label>
              <q-input
                v-model="form.email"
                type="email"
                placeholder="email@domain.com"
                outlined
                dense
                class="auth-input"
                :rules="[val => !!val || 'Email diperlukan']"
                hide-bottom-space
              >
                <template #prepend><q-icon name="email" color="grey-6" size="20px" /></template>
              </q-input>
            </div>

            <!-- Password -->
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Password</label>
              <q-input
                v-model="form.password"
                :type="showPass ? 'text' : 'password'"
                placeholder="Minimal 6 karakter"
                outlined
                dense
                class="auth-input"
                :rules="[val => val?.length >= 6 || 'Minimal 6 karakter']"
                hide-bottom-space
              >
                <template #prepend><q-icon name="lock" color="grey-6" size="20px" /></template>
                <template #append>
                  <q-icon
                    :name="showPass ? 'visibility_off' : 'visibility'"
                    color="grey-6"
                    class="cursor-pointer"
                    size="20px"
                    @click="showPass = !showPass"
                  />
                </template>
              </q-input>
            </div>

            <!-- Role Selection -->
            <div>
              <label class="input-label text-weight-medium text-dark q-mb-sm block">Daftar Sebagai</label>
              <q-select
                v-model="form.role"
                :options="roleOptions"
                emit-value
                map-options
                outlined
                dense
                class="auth-input"
                hide-bottom-space
              >
                <template #prepend><q-icon name="badge" color="grey-6" size="20px" /></template>
                <template #option="scope">
                  <q-item v-bind="scope.itemProps" class="q-py-sm">
                    <q-item-section avatar>
                      <q-icon :name="scope.opt.icon" :color="scope.opt.color" size="20px" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label class="text-weight-bold text-dark">{{ scope.opt.label }}</q-item-label>
                      <q-item-label caption class="text-grey-6">{{ scope.opt.desc }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </template>
              </q-select>
            </div>

            <!-- Institution & Position -->
            <div class="row q-col-gutter-md">
              <div class="col-12 col-sm-6">
                <label class="input-label text-weight-medium text-dark q-mb-sm block">Institusi (Opsional)</label>
                <q-input v-model="form.institution" outlined dense placeholder="Nama institusi" class="auth-input">
                  <template #prepend><q-icon name="business" color="grey-6" size="20px" /></template>
                </q-input>
              </div>
              <div class="col-12 col-sm-6">
                <label class="input-label text-weight-medium text-dark q-mb-sm block">Jabatan (Opsional)</label>
                <q-input v-model="form.position" outlined dense placeholder="Jabatan Anda" class="auth-input">
                  <template #prepend><q-icon name="work" color="grey-6" size="20px" /></template>
                </q-input>
              </div>
            </div>

            <!-- Error Banner -->
            <q-banner v-if="error" class="error-banner rounded-borders q-mt-md">
              <template #avatar><q-icon name="error" color="negative" /></template>
              {{ error }}
            </q-banner>

            <!-- Submit Button -->
            <q-btn
              type="submit"
              label="Daftar Sekarang"
              :loading="authStore.loading"
              color="primary"
              class="full-width login-btn q-mt-lg"
              no-caps
              unelevated
              size="lg"
            >
              <template #loading>
                <q-spinner-dots />
              </template>
            </q-btn>
          </q-form>
        </q-card-section>

        <q-separator color="grey-2" />

        <!-- Already have account -->
        <q-card-section class="text-center q-py-lg bg-grey-1">
          <span class="text-grey-7 font-medium">Sudah punya akun? </span>
          <q-btn flat no-caps label="Masuk Di Sini" color="primary" to="/login" dense class="text-weight-bold" />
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

const form = ref({
  full_name: '',
  email: '',
  password: '',
  role: 'peserta',
  institution: '',
  position: ''
})
const error = ref('')
const showPass = ref(false)

const roleOptions = [
  { label: 'Peserta', value: 'peserta', icon: 'school', color: 'amber-9', desc: 'Peserta pembelajaran & sertifikasi' },
  { label: 'Mentor / Fasilitator', value: 'mentor', icon: 'supervisor_account', color: 'blue-8', desc: 'Pembimbing & fasilitator' },
  { label: 'Asesor', value: 'asesor', icon: 'fact_check', color: 'teal-8', desc: 'Penilai kompetensi peserta' },
]

async function handleRegister() {
  error.value = ''
  try {
    await authStore.register(form.value)
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Gagal mendaftar. Silakan coba lagi.'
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
  max-width: 500px;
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
</style>
