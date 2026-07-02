<template>
  <q-page class="dashboard-page relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="q-pa-md q-pa-lg-xl dashboard-container relative-position">
      <!-- Welcome Header -->
      <div class="welcome-header q-mb-xl animate-fade-in-up">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <q-avatar size="68px" color="primary" text-color="white" class="shadow-4">
              <span class="text-h4 text-weight-bold">{{ authStore.userName.charAt(0).toUpperCase() }}</span>
            </q-avatar>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Selamat Datang, {{ authStore.userName }}!
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                <q-chip :label="authStore.roleLabel" color="amber" text-color="dark" size="sm" class="text-weight-bold q-mr-sm" />
                <span>{{ new Date().toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }) }}</span>
              </div>
            </div>
          </div>
          <div>
            <q-btn
              unelevated
              round
              color="white"
              text-color="primary"
              icon="refresh"
              class="shadow-1"
              @click="initializeDashboard"
              :loading="loading"
            >
              <q-tooltip>Refresh Data</q-tooltip>
            </q-btn>
          </div>
        </div>
      </div>

      <q-inner-loading :showing="loading" style="background: transparent; z-index: 50;">
        <q-spinner-orbit size="60px" color="primary" />
        <div class="text-primary text-weight-bold q-mt-md">Memuat Data Dashboard...</div>
      </q-inner-loading>

      <!-- ==================== 1. PESERTA DASHBOARD ==================== -->
      <template v-if="authStore.isPeserta && !loading">
        <!-- Stats Cards -->
        <div class="row q-col-gutter-lg q-mb-xl">
          <div class="col-12 col-sm-6 col-md-3" v-for="(stat, index) in stats" :key="stat.label">
            <q-card class="stat-card animate-fade-in-up" :style="`--accent: ${stat.color}; animation-delay: ${index * 0.1}s`" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ stat.value }}</div>
                    <div class="stat-label text-grey-7 text-weight-medium">{{ stat.label }}</div>
                  </div>
                  <div class="stat-icon-wrapper" :style="`background: ${stat.color}15; color: ${stat.color}`">
                    <q-icon :name="stat.icon" size="32px" />
                  </div>
                </div>
              </q-card-section>
              <div class="stat-bar" :style="`width: ${stat.progress}%; background: ${stat.color}`"></div>
            </q-card>
          </div>
        </div>

        <!-- CADD Adaptive Alert / Rules Display -->
        <div class="q-mb-xl animate-fade-in-up" style="animation-delay: 0.3s;" v-if="activeCaddRecommendations.length > 0">
          <div class="text-subtitle1 text-dark text-weight-bold q-mb-md flex items-center">
            <q-icon name="campaign" color="amber" size="sm" class="q-mr-sm" />
            Notifikasi & Arahan Pembelajaran
          </div>
          <div v-for="rec in activeCaddRecommendations" :key="rec.id" class="cadd-alert q-mb-md q-pa-md rounded-borders shadow-1" :class="alertClass(rec.recommendation_type)">
            <div class="row items-center justify-between">
              <div class="row items-center q-gutter-md">
                <div class="alert-icon-box" :class="alertIconClass(rec.recommendation_type)">
                  <q-icon :name="recIcon(rec.recommendation_type)" size="28px" />
                </div>
                <div>
                  <div class="text-weight-bold text-dark text-subtitle1">{{ rec.title }}</div>
                  <div class="text-caption text-grey-8 font-medium">{{ rec.description }}</div>
                </div>
              </div>
              <q-btn
                v-if="rec.recommendation_type === 'certification_ready'"
                label="Ajukan Sertifikasi"
                color="amber"
                text-color="dark"
                no-caps
                unelevated
                to="/certification"
                class="q-px-lg text-weight-bold q-mt-sm q-mt-md-none shadow-2"
              />
              <q-btn
                v-else-if="rec.module_id"
                label="Mulai Belajar"
                color="primary"
                no-caps
                unelevated
                to="/learning"
                class="q-px-lg text-weight-bold q-mt-sm q-mt-md-none shadow-2"
              />
            </div>
          </div>
        </div>

        <div class="row q-col-gutter-xl animate-fade-in-up" style="animation-delay: 0.4s;">
          <!-- Competency Progress Matrix -->
          <div class="col-12 col-lg-7">
            <q-card class="content-card full-height" flat>
              <q-card-section class="q-pa-lg">
                <div class="section-title text-dark">
                  <div class="row items-center">
                    <q-icon name="radar" class="q-mr-sm" color="primary" size="24px" />
                    Profil Kompetensi Saya
                  </div>
                </div>
              </q-card-section>
              <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                <div v-if="analytics">
                  <div v-for="domain in analytics.domain_analytics" :key="domain.domain_id" class="domain-row q-mb-md">
                    <div class="row items-center q-mb-sm">
                      <div class="col">
                        <span class="text-weight-bold text-dark text-subtitle2">{{ domain.domain_name }}</span>
                        <q-chip
                          :label="`Level ${domain.current_level}`"
                          :color="levelColor(domain.current_level)"
                          text-color="white" size="sm" dense class="q-ml-sm text-weight-bold"
                        />
                        <q-chip v-if="domain.current_level === 1" label="Wajib Remedial" color="negative" text-color="white" size="sm" dense class="q-ml-xs text-weight-bold" />
                        <q-chip v-if="domain.current_level === 2" label="Pendampingan Coaching" color="warning" text-color="dark" size="sm" dense class="q-ml-xs text-weight-bold" />
                      </div>
                      <span class="text-primary text-weight-bolder">{{ domain.current_level }}/4</span>
                    </div>
                    <q-linear-progress
                      :value="domain.current_level / 4"
                      :color="levelColor(domain.current_level)"
                      track-color="grey-2"
                      size="12px"
                      rounded
                      class="level-progress"
                    />
                    <div class="row justify-between text-caption text-grey-7 q-mt-sm font-medium">
                      <span class="flex items-center"><q-icon name="check_circle" color="positive" class="q-mr-xs" size="14px"/>{{ domain.approved_submission_count }} tugas disetujui</span>
                      <span>Target: Level {{ domain.target_level }}</span>
                    </div>
                  </div>
                  <div v-if="!analytics.domain_analytics?.length" class="text-center text-grey-5 q-pa-xl">
                    <q-icon name="radar" size="64px" color="grey-4" class="q-mb-md" />
                    <div class="text-h6 text-grey-7">Belum ada data kompetensi</div>
                    <p class="q-mt-sm">Mulai dengan mengikuti asesmen diagnostik!</p>
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>

          <!-- Quick Actions & Recommendations -->
          <div class="col-12 col-lg-5">
            <div class="row q-col-gutter-lg h-100 column">
              <!-- Quick Actions -->
              <div class="col-auto">
                <q-card class="content-card" flat>
                  <q-card-section class="q-pa-lg">
                    <div class="section-title text-dark">
                      <div class="row items-center">
                        <q-icon name="bolt" class="q-mr-sm" color="amber" size="24px" />
                        Aksi Cepat
                      </div>
                    </div>
                  </q-card-section>
                  <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                    <div class="row q-col-gutter-md">
                      <div class="col-6" v-for="action in quickActions" :key="action.label">
                        <q-btn
                          :to="action.to"
                          :color="action.color"
                          class="quick-action-btn full-width shadow-2"
                          no-caps unelevated
                        >
                          <div class="column items-center q-pa-sm">
                            <q-icon :name="action.icon" size="28px" class="q-mb-sm" />
                            <span class="text-weight-bold">{{ action.label }}</span>
                          </div>
                        </q-btn>
                      </div>
                    </div>
                  </q-card-section>
                </q-card>
              </div>

              <!-- General Recommendations -->
              <div class="col">
                <q-card class="content-card full-height" flat>
                  <q-card-section class="q-pa-lg">
                    <div class="section-title text-dark">
                      <div class="row items-center">
                        <q-icon name="lightbulb" class="q-mr-sm" color="amber" size="24px" />
                        Aktivitas Terbaru
                      </div>
                    </div>
                  </q-card-section>
                  <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                    <div v-if="analytics?.recent_recommendations?.length">
                      <div v-for="rec in analytics.recent_recommendations" :key="rec.id" class="rec-item q-mb-md">
                        <div class="rec-icon-wrapper" :class="`text-${recColor(rec.recommendation_type)} bg-${recColor(rec.recommendation_type)}-1`">
                          <q-icon :name="recIcon(rec.recommendation_type)" size="20px" />
                        </div>
                        <div class="q-ml-md">
                          <div class="text-dark text-body2 text-weight-bold">{{ rec.title }}</div>
                          <div class="text-grey-7 text-caption font-medium">{{ rec.description }}</div>
                        </div>
                      </div>
                    </div>
                    <div v-else class="text-center text-grey-5 q-pa-xl">
                      <q-icon name="check_circle" size="64px" color="positive" class="q-mb-md opacity-50" /><br>
                      <div class="text-h6 text-grey-7">Seluruh target terpenuhi!</div>
                    </div>
                  </q-card-section>
                </q-card>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- ==================== 2. MENTOR DASHBOARD ==================== -->
      <template v-else-if="authStore.isMentor && !loading">
        <!-- Stats Cards -->
        <div class="row q-col-gutter-lg q-mb-xl">
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #9c27b0" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ students.length }}</div>
                    <div class="stat-label text-grey-7">Peserta Bimbingan</div>
                  </div>
                  <div class="stat-icon-wrapper bg-purple-1 text-purple">
                    <q-icon name="people" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #e91e63" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ pendingReviewEvidencesCount }}</div>
                    <div class="stat-label text-grey-7">Tugas Butuh Review</div>
                  </div>
                  <div class="stat-icon-wrapper bg-pink-1 text-pink">
                    <q-icon name="rate_review" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #f44336" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ studentsNeedingRemedialCount }}</div>
                    <div class="stat-label text-grey-7">Butuh Remedial</div>
                  </div>
                  <div class="stat-icon-wrapper bg-red-1 text-red">
                    <q-icon name="warning" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #ff9800" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ studentsNeedingCoachingCount }}</div>
                    <div class="stat-label text-grey-7">Butuh Coaching</div>
                  </div>
                  <div class="stat-icon-wrapper bg-orange-1 text-orange">
                    <q-icon name="school" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <div class="row q-col-gutter-lg">
          <!-- Pending review queue -->
          <div class="col-12 col-md-7">
            <q-card class="content-card full-height" flat>
              <q-card-section class="row items-center justify-between q-pa-lg">
                <div class="section-title text-dark">
                  <q-icon name="rate_review" class="q-mr-sm" color="amber" size="24px" />
                  Antrean Review Tugas Peserta
                </div>
                <q-btn label="Kelola Semua" to="/mentor/peserta" color="primary" flat dense class="text-weight-bold" />
              </q-card-section>
              <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                <q-list separator v-if="pendingEvidences.length > 0">
                  <q-item v-for="ev in pendingEvidences" :key="ev.id" class="q-py-md">
                    <q-item-section>
                      <q-item-label class="text-weight-bold text-dark">{{ ev.title }}</q-item-label>
                      <q-item-label caption class="text-grey-7 font-medium">
                        Oleh: {{ ev.user?.full_name }} | Domain: {{ ev.domain?.code }}
                      </q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <q-btn label="Beri Feedback" to="/mentor/peserta" color="primary" unelevated no-caps dense size="sm" class="q-px-md text-weight-bold shadow-1" />
                    </q-item-section>
                  </q-item>
                </q-list>
                <div class="text-center text-grey-5 q-pa-xl" v-else>
                  <q-icon name="check_circle" size="64px" color="positive" class="q-mb-md opacity-50" />
                  <div class="text-h6 text-grey-7">Kerja bagus!</div>
                  <p class="q-mt-sm">Seluruh tugas bimbingan telah direview.</p>
                </div>
              </q-card-section>
            </q-card>
          </div>

          <!-- Students monitoring overview -->
          <div class="col-12 col-md-5">
            <q-card class="content-card full-height" flat>
              <q-card-section class="q-pa-lg">
                <div class="section-title text-dark">
                  <q-icon name="people" class="q-mr-sm" color="amber" size="24px" />
                  Progres Ringkas Peserta
                </div>
              </q-card-section>
              <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                <q-list separator v-if="students.length > 0">
                  <q-item v-for="st in students" :key="st.id" class="q-py-md">
                    <q-item-section>
                      <q-item-label class="text-dark text-weight-bold">{{ st.full_name }}</q-item-label>
                      <q-item-label caption class="text-grey-6">{{ st.institution || '-' }}</q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <q-btn label="Detail" :to="`/portfolio/${st.id}`" outline color="primary" size="sm" class="text-weight-bold" />
                    </q-item-section>
                  </q-item>
                </q-list>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </template>

      <!-- ==================== 3. ASESOR DASHBOARD ==================== -->
      <template v-else-if="authStore.isAsesor && !loading">
        <!-- Stats Cards -->
        <div class="row q-col-gutter-lg q-mb-xl">
          <div class="col-12 col-sm-6 col-md-4">
            <q-card class="stat-card" style="--accent: #2196f3" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ students.length }}</div>
                    <div class="stat-label text-grey-7">Peserta Diuji</div>
                  </div>
                  <div class="stat-icon-wrapper bg-blue-1 text-blue">
                    <q-icon name="badge" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-4">
            <q-card class="stat-card" style="--accent: #9c27b0" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ pendingValidationCount }}</div>
                    <div class="stat-label text-grey-7">Tugas Menunggu Validasi</div>
                  </div>
                  <div class="stat-icon-wrapper bg-purple-1 text-purple">
                    <q-icon name="fact_check" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-4">
            <q-card class="stat-card" style="--accent: #4caf50" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ validatedCount }}</div>
                    <div class="stat-label text-grey-7">Tugas Selesai Validasi</div>
                  </div>
                  <div class="stat-icon-wrapper bg-green-1 text-green">
                    <q-icon name="verified" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <div class="row q-col-gutter-lg">
          <!-- Validation Queue -->
          <div class="col-12 col-md-8">
            <q-card class="content-card full-height" flat>
              <q-card-section class="row items-center justify-between q-pa-lg">
                <div class="section-title text-dark">
                  <q-icon name="fact_check" class="q-mr-sm" color="amber" size="24px" />
                  Antrean Validasi Asesor
                </div>
                <q-btn label="Buka Panel Validasi" to="/asesor/validation" color="primary" flat dense class="text-weight-bold" />
              </q-card-section>
              <q-card-section class="q-px-lg q-pb-lg q-pt-none">
                <q-list separator v-if="pendingEvidences.length > 0">
                  <q-item v-for="ev in pendingEvidences" :key="ev.id" class="q-py-md">
                    <q-item-section>
                      <q-item-label class="text-weight-bold text-dark">{{ ev.title }}</q-item-label>
                      <q-item-label caption class="text-grey-7 font-medium">
                        Oleh: {{ ev.user?.full_name }} | Klaim Level: Level {{ ev.claimed_level }}
                      </q-item-label>
                    </q-item-section>
                    <q-item-section side>
                      <q-btn label="Uji & Validasi" to="/asesor/validation" color="primary" unelevated no-caps dense size="sm" class="q-px-md text-weight-bold shadow-1" />
                    </q-item-section>
                  </q-item>
                </q-list>
                <div class="text-center text-grey-5 q-pa-xl" v-else>
                  <q-icon name="verified_user" size="64px" color="positive" class="q-mb-md opacity-50" />
                  <div class="text-h6 text-grey-7">Tidak ada berkas</div>
                  <p class="q-mt-sm">Belum ada tugas baru untuk divalidasi.</p>
                </div>
              </q-card-section>
            </q-card>
          </div>

          <!-- Quick access cards -->
          <div class="col-12 col-md-4">
            <q-card class="content-card q-mb-lg text-center full-height flex flex-center" flat>
              <q-card-section class="q-pa-xl w-full">
                <div class="q-mb-md flex flex-center">
                  <div class="stat-icon-wrapper bg-amber-1 text-amber" style="width: 80px; height: 80px;">
                    <q-icon name="quiz" size="40px" />
                  </div>
                </div>
                <div class="text-h6 text-dark text-weight-bold q-mb-sm">Bank Soal Asesmen</div>
                <div class="text-body2 text-grey-7 q-mb-xl">Kelola item pertanyaan diagnostic dan remedial</div>
                <q-btn label="Buka Manajemen Asesmen" to="/admin/assessments" color="primary" no-caps unelevated class="full-width text-weight-bold shadow-2" size="md" />
              </q-card-section>
            </q-card>
          </div>
        </div>
      </template>

      <!-- ==================== 4. ADMIN & PROGRAM DASHBOARD ==================== -->
      <template v-else-if="authStore.isAdmin && !loading">
        <div class="row q-col-gutter-lg q-mb-xl" v-if="overview">
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #8b5cf6" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ overview.users?.peserta || 0 }}</div>
                    <div class="stat-label text-grey-7 text-weight-medium">Peserta Aktif</div>
                  </div>
                  <div class="stat-icon-wrapper bg-purple-1 text-purple">
                    <q-icon name="people" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #10b981" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ overview.submissions?.approved || 0 }}</div>
                    <div class="stat-label text-grey-7 text-weight-medium">Tugas Disetujui</div>
                  </div>
                  <div class="stat-icon-wrapper bg-green-1 text-green">
                    <q-icon name="verified" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #f59e0b" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ overview.submissions?.pending || 0 }}</div>
                    <div class="stat-label text-grey-7 text-weight-medium">Tugas Pending</div>
                  </div>
                  <div class="stat-icon-wrapper bg-amber-1 text-amber">
                    <q-icon name="pending_actions" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6 col-md-3">
            <q-card class="stat-card" style="--accent: #0ea5e9" flat>
              <q-card-section class="q-pa-lg">
                <div class="row items-center justify-between">
                  <div>
                    <div class="stat-value text-dark">{{ overview.certifications?.issued || 0 }}</div>
                    <div class="stat-label text-grey-7 text-weight-medium">Sertifikat Diterbitkan</div>
                  </div>
                  <div class="stat-icon-wrapper bg-blue-1 text-blue">
                    <q-icon name="workspace_premium" size="32px" />
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <!-- Admin Quick Links -->
        <div class="row q-col-gutter-lg">
          <div class="col-12 col-sm-6 col-md-4" v-for="(link, idx) in adminLinks" :key="link.label">
            <q-card class="admin-link-card cursor-pointer animate-fade-in-up" :style="`animation-delay: ${idx * 0.1}s`" clickable @click="$router.push(link.to)" flat>
              <q-card-section class="q-pa-lg row items-center no-wrap">
                <div class="admin-icon-box q-mr-lg" :style="`color: ${link.color}; background: ${link.color}15;`">
                  <q-icon :name="link.icon" size="32px" />
                </div>
                <div class="col">
                  <div class="text-subtitle1 text-dark text-weight-bold q-mb-xs" style="line-height: 1.2;">{{ link.label }}</div>
                  <div class="text-grey-6 text-caption font-medium">{{ link.desc }}</div>
                </div>
                <q-icon name="chevron_right" color="grey-4" size="24px" class="q-ml-sm transition-transform" />
              </q-card-section>
            </q-card>
          </div>
        </div>
      </template>

      <!-- ==================== 5. SERTIFIKASI DASHBOARD ==================== -->
      <template v-else-if="authStore.isSertifikasi && !loading">
        <!-- Stats Row -->
        <div class="row q-col-gutter-lg q-mb-xl">
          <div class="col-12 col-sm-6">
            <q-card class="stat-card" style="--accent: #ff9800" flat>
              <q-card-section class="q-pa-lg text-center">
                <div class="stat-value text-dark text-h2">{{ pendingCertificationsCount }}</div>
                <div class="stat-label text-grey-7 text-h6">Permohonan Sidang Masuk</div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-12 col-sm-6">
            <q-card class="stat-card" style="--accent: #4caf50" flat>
              <q-card-section class="q-pa-lg text-center">
                <div class="stat-value text-dark text-h2">{{ issuedCertificationsCount }}</div>
                <div class="stat-label text-grey-7 text-h6">Sertifikat Resmi Diterbitkan</div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <q-card class="content-card text-center q-py-xl q-px-md" flat>
          <q-card-section class="q-pa-xl max-width-800 mx-auto">
            <div class="stat-icon-wrapper bg-amber-1 text-amber q-mx-auto q-mb-lg" style="width: 100px; height: 100px;">
              <q-icon name="workspace_premium" size="56px" />
            </div>
            <div class="text-h4 text-dark text-weight-bold">Buka Sidang Panel Pleno</div>
            <p class="text-grey-7 q-mt-md text-h6 text-weight-regular max-width-600 mx-auto">
              Periksa kelayakan seluruh domain kompetensi peserta CADD, diskusikan persetujuan minimal 3 panelis, dan terbitkan e-sertifikat serta digital badge.
            </p>
            <q-btn unelevated no-caps color="primary" label="Buka Panel Sertifikasi" to="/sertifikasi/panel" size="xl" class="q-mt-xl text-weight-bold shadow-3" />
          </q-card-section>
        </q-card>
      </template>

    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const analytics = ref(null)
const overview = ref(null)
const loading = ref(false)

// Mentor / Asesor states
const students = ref([])
const pendingEvidences = ref([])
const completedCerts = ref([])

// Counts
const pendingReviewEvidencesCount = ref(0)
const studentsNeedingRemedialCount = ref(0)
const studentsNeedingCoachingCount = ref(0)

const pendingValidationCount = ref(0)
const validatedCount = ref(0)

const pendingCertificationsCount = ref(0)
const issuedCertificationsCount = ref(0)

const stats = computed(() => {
  if (!analytics.value) return []
  return [
    {
      label: 'Modul Selesai', value: analytics.value.modules_completed,
      icon: 'menu_book', color: '#8b5cf6', progress: (analytics.value.modules_completed / Math.max(analytics.value.modules_total, 1)) * 100
    },
    {
      label: 'Tugas Dikumpulkan', value: analytics.value.submissions_submitted,
      icon: 'folder_open', color: '#0ea5e9', progress: (analytics.value.submissions_submitted / Math.max(analytics.value.total_domains, 1)) * 100
    },
    {
      label: 'Tugas Disetujui', value: analytics.value.submissions_approved,
      icon: 'verified', color: '#10b981', progress: (analytics.value.submissions_approved / Math.max(analytics.value.submissions_submitted, 1)) * 100
    },
    {
      label: 'Rata-rata Level', value: analytics.value.average_level.toFixed(1),
      icon: 'bar_chart', color: '#f59e0b', progress: analytics.value.average_level / 4 * 100
    }
  ]
})

const activeCaddRecommendations = computed(() => {
  if (!analytics.value || !analytics.value.recent_recommendations) return []
  return analytics.value.recent_recommendations.filter(r => 
    ['remediation', 'coaching', 'mentor_offer', 'certification_ready'].includes(r.recommendation_type)
  )
})

const quickActions = [
  { label: 'Mulai Asesmen', icon: 'quiz', to: '/assessment', color: 'purple-8' },
  { label: 'Upload Tugas', icon: 'upload', to: '/tugas', color: 'blue-8' },
  { label: 'Belajar', icon: 'menu_book', to: '/learning', color: 'teal-7' },
  { label: 'E-Portfolio', icon: 'badge', to: '/portfolio', color: 'amber-9' },
]

const adminLinks = [
  { label: 'Manajemen User', icon: 'people', to: '/admin/users', color: '#8b5cf6', desc: 'Kelola peserta, mentor, asesor' },
  { label: 'Domain Kompetensi', icon: 'verified', to: '/admin/competency', color: '#f59e0b', desc: 'Rubrik, indikator, dan level' },
  { label: 'Modul & Asesmen', icon: 'menu_book', to: '/admin/modules', color: '#0ea5e9', desc: 'Konten pembelajaran' },
  { label: 'Validasi Tugas', icon: 'fact_check', to: '/asesor/validation', color: '#10b981', desc: 'Review tugas peserta' },
  { label: 'Panel Sertifikasi', icon: 'workspace_premium', to: '/sertifikasi/panel', color: '#f97316', desc: 'Proses sertifikasi' },
  { label: 'Analytics', icon: 'analytics', to: '/analytics', color: '#06b6d4', desc: 'Laporan dan statistik' },
]

function alertClass(type) {
  const classes = {
    certification_ready: 'bg-amber-1 border-amber',
    remediation: 'bg-red-1 border-red',
    coaching: 'bg-orange-1 border-orange',
    mentor_offer: 'bg-green-1 border-green'
  }
  return classes[type] || 'bg-blue-1 border-blue'
}

function alertIconClass(type) {
  const classes = {
    certification_ready: 'text-amber bg-amber-2',
    remediation: 'text-red bg-red-2',
    coaching: 'text-orange bg-orange-2',
    mentor_offer: 'text-green bg-green-2'
  }
  return classes[type] || 'text-blue bg-blue-2'
}

function levelColor(level) {
  const colors = { 0: 'grey-5', 1: 'negative', 2: 'warning', 3: 'info', 4: 'positive' }
  return colors[level] || 'grey'
}

function recIcon(type) {
  const icons = {
    remediation: 'refresh', reassessment: 'quiz',
    evidence_revision: 'edit', module_study: 'menu_book',
    coaching: 'school', mentor_offer: 'groups',
    certification_ready: 'workspace_premium'
  }
  return icons[type] || 'lightbulb'
}

function recColor(type) {
  const colors = {
    remediation: 'negative', reassessment: 'purple',
    evidence_revision: 'warning', module_study: 'positive',
    coaching: 'warning', mentor_offer: 'positive',
    certification_ready: 'amber'
  }
  return colors[type] || 'blue'
}

async function initializeDashboard() {
  loading.value = true
  try {
    if (authStore.isPeserta) {
      const { data } = await api.get('/api/analytics/me')
      analytics.value = data
    } else if (authStore.isAdmin) {
      const { data } = await api.get('/api/analytics/overview')
      overview.value = data
    } else if (authStore.isMentor) {
      const resSt = await api.get('/api/users/mentor-assignments/my-peserta')
      students.value = resSt.value || resSt.data || []
      
      const resEv = await api.get('/api/submissions', { params: { status: 'submitted' } })
      pendingEvidences.value = resEv.data || []
      pendingReviewEvidencesCount.value = pendingEvidences.value.length

      studentsNeedingRemedialCount.value = 0
      studentsNeedingCoachingCount.value = 0
      for (const student of students.value) {
        const { data: stAnal } = await api.get(`/api/analytics/user/${student.id}`)
        const levels = (stAnal.domain_analytics || []).map(d => d.current_level)
        if (levels.some(l => l === 1)) studentsNeedingRemedialCount.value++
        if (levels.filter(l => l === 2).length >= 2) studentsNeedingCoachingCount.value++
      }
    } else if (authStore.isAsesor) {
      const resSt = await api.get('/api/users/asesor-assignments/my-peserta')
      students.value = resSt.value || resSt.data || []
      
      const resEv = await api.get('/api/submissions')
      const allEv = resEv.data || []
      pendingEvidences.value = allEv.filter(x => x.status === 'submitted')
      pendingValidationCount.value = pendingEvidences.value.length
      validatedCount.value = allEv.filter(x => x.status === 'approved' || x.status === 'rejected').length
    } else if (authStore.isSertifikasi) {
      const { data: certs } = await api.get('/api/certification')
      pendingCertificationsCount.value = certs.filter(c => c.status === 'pending' || c.status === 'in_review').length
      issuedCertificationsCount.value = certs.filter(c => c.status === 'issued').length
    }
  } catch (e) {
    console.error('Dashboard init error:', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  initializeDashboard()
})
</script>

<style scoped>
/* Typography & Utilities */
.dashboard-page {
  background: #f4f7fe;
  min-height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.dashboard-container {
  max-width: 1400px;
  margin: 0 auto;
}

.letter-spacing-tight { letter-spacing: -0.5px; }
.font-medium { font-weight: 500; }
.w-full { width: 100%; }
.h-100 { height: 100%; }
.opacity-50 { opacity: 0.5; }

/* Animations */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  opacity: 0;
}

/* Background */
.bg-decoration {
  position: absolute;
  top: 0; left: 0; right: 0; height: 350px;
  background: linear-gradient(180deg, rgba(0, 20, 137, 0.03) 0%, transparent 100%);
  pointer-events: none;
  z-index: 0;
}

/* Cards */
.stat-card {
  background: #ffffff;
  border-radius: 20px;
  overflow: hidden;
  position: relative;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 30px rgba(0,0,0,0.08);
}

.stat-value {
  font-size: 2.2rem;
  font-weight: 800;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.9rem;
}

.stat-icon-wrapper {
  width: 60px; height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-bar {
  height: 4px;
  transition: width 1s ease;
  position: absolute;
  bottom: 0; left: 0;
}

.content-card {
  background: #ffffff;
  border-radius: 24px;
  box-shadow: 0 6px 24px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

.section-title {
  font-size: 1.15rem;
  font-weight: 700;
}

/* Participants Matrix */
.domain-row {
  padding: 16px;
  background: #f8fafc;
  border-radius: 16px;
  border: 1px solid rgba(0,0,0,0.03);
}

.level-progress {
  border-radius: 6px;
}

/* Lists & Items */
.rec-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid rgba(0,0,0,0.03);
}

.rec-icon-wrapper {
  width: 40px; height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.quick-action-btn {
  border-radius: 16px;
  padding: 12px 4px;
}

.admin-link-card {
  background: #ffffff;
  border-radius: 16px;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
  height: 100%;
}

.admin-link-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(0,0,0,0.08);
}

.admin-link-card:hover .transition-transform {
  transform: translateX(4px);
  color: var(--primary-mid) !important;
}

.admin-icon-box {
  width: 56px; height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

/* Alerts */
.cadd-alert {
  border: 1px solid transparent;
}

.alert-icon-box {
  width: 48px; height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.border-amber { border-color: rgba(245, 158, 11, 0.3); }
.border-red { border-color: rgba(220, 38, 38, 0.3); }
.border-orange { border-color: rgba(234, 88, 12, 0.3); }
.border-green { border-color: rgba(16, 185, 129, 0.3); }
.border-blue { border-color: rgba(37, 99, 235, 0.3); }

/* Utilities */
.mx-auto { margin-left: auto; margin-right: auto; }
.max-width-600 { max-width: 600px; }
.max-width-800 { max-width: 800px; }
</style>
