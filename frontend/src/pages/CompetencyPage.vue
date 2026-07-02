<template>
  <q-page class="lms-page q-pa-md q-pa-lg-xl relative-position">
    <!-- Background decoration -->
    <div class="bg-decoration"></div>

    <div class="page-container relative-position animate-fade-in-up">
      <!-- Page Header -->
      <div class="page-header q-mb-xl">
        <div class="row items-center justify-between q-col-gutter-md">
          <div class="row items-center q-gutter-md">
            <div class="header-icon-box bg-primary-1 text-primary animate-scale-in">
              <q-icon name="verified" size="32px" />
            </div>
            <div>
              <div class="text-h4 text-weight-bolder text-dark letter-spacing-tight q-mb-xs">
                Profil Kompetensi
              </div>
              <div class="text-subtitle1 text-grey-7 font-medium">
                Pantau tingkat dan perkembangan penguasaan kompetensi Anda di setiap domain pembelajaran
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Level Legend -->
      <q-card class="content-card q-mb-xl q-pa-md" flat>
        <div class="row items-center q-col-gutter-sm">
          <div class="col-auto text-caption text-grey-6 font-semibold q-mr-sm">Keterangan Level:</div>
          <div class="col-auto" v-for="(lbl, i) in levelLabels" :key="i">
            <q-chip :color="levelBgColor(i+1)" :text-color="levelTextColorClass(i+1)" size="sm" class="text-weight-bold">
              Level {{ i+1 }}: {{ lbl }}
            </q-chip>
          </div>
        </div>
      </q-card>

      <!-- Loading State -->
      <div v-if="loading" class="text-center q-pa-xl">
        <q-spinner-orbit size="64px" color="primary" />
        <div class="text-grey-6 q-mt-md font-semibold">Memuat data kompetensi...</div>
      </div>

      <!-- Competency Domains Grid -->
      <div v-else class="row q-col-gutter-lg">
        <div v-for="domain in domains" :key="domain.id" class="col-12 col-md-6">
          <q-card class="domain-grid-card flex flex-column justify-between" flat>
            <q-card-section class="q-pa-lg">
              <div class="row items-start justify-between no-wrap q-mb-lg">
                <div class="col">
                  <div class="domain-code-badge q-mb-xs">{{ domain.code }}</div>
                  <div class="text-h5 text-weight-bold text-dark q-mb-sm leading-tight">{{ domain.name }}</div>
                  <div class="text-caption text-grey-6 font-medium leading-relaxed">{{ domain.description }}</div>
                </div>
                
                <div class="level-indicator-badge" :class="`level-${getProgress(domain.id)?.current_level || 0}`">
                  <div class="level-number">{{ getProgress(domain.id)?.current_level || 0 }}</div>
                  <div class="level-text">LEVEL</div>
                </div>
              </div>

              <!-- Level Progress Pathways -->
              <div class="row q-col-gutter-sm q-mb-lg">
                <div class="col-3" v-for="lvl in 4" :key="lvl">
                  <div
                    class="level-step-card"
                    :class="{
                      'active': (getProgress(domain.id)?.current_level || 0) >= lvl,
                      'current': (getProgress(domain.id)?.current_level || 0) === lvl
                    }"
                  >
                    <div class="level-step-num">L{{ lvl }}</div>
                    <div class="level-step-name">{{ levelLabels[lvl-1] }}</div>
                  </div>
                </div>
              </div>

              <!-- Rubric Accordion Details -->
              <q-expansion-item
                label="Lihat Rubrik Kompetensi"
                icon="format_list_bulleted"
                header-class="accordion-header text-primary font-bold"
                class="modern-accordion q-mb-sm"
                dense
              >
                <div class="q-pa-md q-gutter-y-sm">
                  <div
                    v-for="rubric in domain.rubric_levels"
                    :key="rubric.id"
                    class="rubric-item-box q-pa-md"
                    :class="{ 'rubric-achieved': (getProgress(domain.id)?.current_level || 0) >= rubric.level }"
                  >
                    <div class="row items-center justify-between q-mb-sm">
                      <q-chip
                        :color="levelColor(rubric.level)"
                        text-color="white"
                        size="xs"
                        dense
                        class="text-weight-bold"
                        :label="`Level ${rubric.level}: ${rubric.name}`"
                      />
                      <q-icon
                        v-if="(getProgress(domain.id)?.current_level || 0) >= rubric.level"
                        name="check_circle"
                        color="positive"
                        size="20px"
                      />
                    </div>
                    <div class="text-body2 text-dark font-medium">{{ rubric.description }}</div>
                    
                    <ul v-if="rubric.criteria?.length" class="criteria-bullet-list q-mt-sm q-pl-md">
                      <li v-for="(c, ci) in rubric.criteria" :key="ci" class="text-caption text-grey-7 font-medium q-mb-xs">
                        {{ c }}
                      </li>
                    </ul>
                  </div>
                </div>
              </q-expansion-item>

              <!-- Indicators Accordion Details -->
              <q-expansion-item
                label="Lihat Indikator Kompetensi"
                icon="checklist"
                header-class="accordion-header text-blue-9 font-bold"
                class="modern-accordion"
                dense
              >
                <div class="q-pa-md q-gutter-y-xs">
                  <div v-for="ind in domain.indicators" :key="ind.id" class="indicator-item-box row items-start no-wrap q-pa-sm">
                    <q-chip
                      :color="levelColor(ind.level)"
                      text-color="white"
                      size="xs"
                      dense
                      class="text-weight-bold q-mr-sm flex-shrink-0"
                      :label="`L${ind.level}`"
                    />
                    <div class="col">
                      <span class="text-caption text-primary font-bold q-mr-xs">{{ ind.code }}</span>
                      <span class="text-caption text-dark font-medium">{{ ind.description }}</span>
                    </div>
                  </div>
                </div>
              </q-expansion-item>
            </q-card-section>

            <q-separator class="q-mx-lg" style="opacity: 0.5;" />

            <!-- Card Action Footer -->
            <q-card-actions class="q-pa-lg row items-center justify-end q-gutter-sm">
              <q-btn
                outline
                no-caps
                color="primary"
                icon="quiz"
                label="Ikuti Asesmen"
                class="action-outline-btn font-bold bg-white"
                :to="`/assessment?domain=${domain.id}`"
              />
              <q-btn
                outline
                no-caps
                color="primary"
                icon="folder_open"
                label="Lihat Evidence"
                class="action-outline-btn font-bold bg-white"
                :to="`/evidence?domain=${domain.id}`"
              />
            </q-card-actions>
          </q-card>
        </div>

        <!-- Empty State -->
        <div v-if="!domains.length" class="col-12 text-center q-pa-xl content-card" flat>
          <q-avatar icon="verified" color="primary-1" text-color="primary" size="80px" class="q-mb-md" />
          <div class="text-h6 text-weight-bold text-dark">Belum ada domain kompetensi</div>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'

const loading = ref(false)
const domains = ref([])
const myProgress = ref([])

const levelLabels = ['Pemula', 'Dasar', 'Mahir', 'Ahli']

function levelColor(level) {
  return ['', 'blue-8', 'teal-8', 'orange-8', 'positive'][level] || 'grey'
}

function levelBgColor(level) {
  return ['', 'blue-1', 'teal-1', 'orange-1', 'green-1'][level] || 'grey-1'
}

function levelTextColorClass(level) {
  return ['', 'blue-9', 'teal-9', 'orange-9', 'positive'][level] || 'grey-9'
}

function getProgress(domainId) {
  return myProgress.value.find(p => p.domain_id === domainId)
}

onMounted(async () => {
  loading.value = true
  try {
    const [domainsRes, progressRes] = await Promise.all([
      api.get('/api/competency/domains'),
      api.get('/api/competency/progress/me').catch(() => ({ data: [] }))
    ])
    domains.value = domainsRes.data || []
    myProgress.value = progressRes.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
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
.font-semibold { font-weight: 600; }
.font-medium { font-weight: 500; }
.leading-tight { line-height: 1.35; }
.leading-relaxed { line-height: 1.6; }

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

/* Content Cards */
.content-card {
  background: #ffffff;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.03);
  border: 1px solid rgba(0,0,0,0.02);
}

/* Domain Grid Cards */
.domain-grid-card {
  background: #ffffff;
  border-radius: 24px;
  border: 1px solid rgba(0,0,0,0.05);
  box-shadow: 0 4px 15px rgba(0,0,0,0.02);
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.domain-grid-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(0,20,137,0.06);
  border-color: rgba(0,20,137,0.15);
}

.domain-code-badge {
  display: inline-block;
  background: rgba(0, 20, 137, 0.05);
  color: #002b9e;
  font-size: 0.725rem;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 8px;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

/* Level Indicator Badge */
.level-indicator-badge {
  width: 56px; height: 56px;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  flex-shrink: 0;
}

.level-indicator-badge.level-0 { background: #f1f5f9; color: #64748b; border: 1.5px solid #cbd5e1; }
.level-indicator-badge.level-1 { background: #eff6ff; color: #2563eb; border: 1.5px solid #bfdbfe; }
.level-indicator-badge.level-2 { background: #f0fdf4; color: #16a34a; border: 1.5px solid #bbf7d0; }
.level-indicator-badge.level-3 { background: #fffbeb; color: #d97706; border: 1.5px solid #fde68a; }
.level-indicator-badge.level-4 { background: #faf5ff; color: #7c3aed; border: 1.5px solid #e9d5ff; }

.level-number {
  font-size: 1.5rem;
  line-height: 1;
}

.level-text {
  font-size: 0.55rem;
  font-weight: 700;
  letter-spacing: 0.5px;
  margin-top: 2px;
}

/* Level Step Progress Cards */
.level-step-card {
  background: #f8fafc;
  border: 1.5px solid rgba(0, 0, 0, 0.04);
  border-radius: 12px;
  padding: 10px 4px;
  text-align: center;
  transition: all 0.3s ease;
}

.level-step-num {
  font-weight: 800;
  font-size: 0.95rem;
  color: #475569;
}

.level-step-name {
  font-size: 0.725rem;
  font-weight: 600;
  color: #64748b;
  margin-top: 2px;
}

/* Active Step */
.level-step-card.active {
  background: #f0fdf4;
  border-color: #bbf7d0;
}

.level-step-card.active .level-step-num {
  color: #15803d;
}

.level-step-card.active .level-step-name {
  color: #16a34a;
}

/* Current Step */
.level-step-card.current {
  background: #eff6ff;
  border-color: #93c5fd;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.08);
}

.level-step-card.current .level-step-num {
  color: #1d4ed8;
}

.level-step-card.current .level-step-name {
  color: #2563eb;
}

/* Accordions */
.modern-accordion {
  border: 1px solid rgba(0,0,0,0.04);
  border-radius: 12px;
  overflow: hidden;
  background: #ffffff;
}

.accordion-header {
  padding: 8px 12px;
  font-size: 0.85rem;
}

.rubric-item-box {
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.05);
  background: #f8fafc;
}

.rubric-achieved {
  border-color: #bbf7d0;
  background: #f0fdf4;
}

.criteria-bullet-list {
  padding-left: 20px;
}

.indicator-item-box {
  border-radius: 10px;
  background: #f8fafc;
  border: 1.5px solid rgba(0, 0, 0, 0.03);
}

.action-outline-btn {
  border-radius: 10px;
  padding: 6px 14px;
}
</style>
