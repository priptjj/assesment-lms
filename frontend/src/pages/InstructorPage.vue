<template>
  <q-page class="q-pa-lg" style="max-width: 1200px; margin: 0 auto;">
    <div class="row items-center justify-between q-mb-lg animate-fade-in">
      <div>
        <h1 class="section-title">Instructor Panel</h1>
        <p class="section-subtitle q-mb-none">Kelola kursus dan assessment Anda</p>
      </div>
      <q-btn class="btn-gradient" no-caps icon="add" label="Buat Kursus" @click="showCreateCourse = true" />
    </div>

    <!-- Stats -->
    <div v-if="dashboard" class="row q-gutter-lg q-mb-xl">
      <div class="col-12 col-sm col">
        <div class="stat-card">
          <p class="text-caption text-uppercase" style="color: var(--text-secondary); letter-spacing: 1px;">Kursus</p>
          <p class="text-h4 text-weight-bold" style="color: var(--text-primary);">{{ dashboard.total_courses }}</p>
        </div>
      </div>
      <div class="col-12 col-sm col">
        <div class="stat-card">
          <p class="text-caption text-uppercase" style="color: var(--text-secondary); letter-spacing: 1px;">Students</p>
          <p class="text-h4 text-weight-bold" style="color: var(--text-primary);">{{ dashboard.total_students }}</p>
        </div>
      </div>
      <div class="col-12 col-sm col">
        <div class="stat-card">
          <p class="text-caption text-uppercase" style="color: var(--text-secondary); letter-spacing: 1px;">Pass Rate</p>
          <p class="text-h4 text-weight-bold" style="color: #00c853;">{{ dashboard.average_pass_rate }}%</p>
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <q-tabs v-model="tab" class="q-mb-lg" dense active-color="amber" indicator-color="amber" align="left" dark>
      <q-tab name="courses" label="Kursus Saya" icon="menu_book" no-caps />
      <q-tab name="create-assessment" label="Buat Assessment" icon="quiz" no-caps />
    </q-tabs>

    <q-tab-panels v-model="tab" animated>
      <!-- MY COURSES TAB -->
      <q-tab-panel name="courses">
        <div v-if="loadingCourses" class="flex flex-center q-py-xl">
          <q-spinner-dots size="40px" color="amber" />
        </div>
        <div v-else class="q-gutter-md">
          <div v-for="course in myCourses" :key="course.id" class="glass-card q-pa-lg">
            <div class="row items-center justify-between">
              <div class="col">
                <div class="row items-center q-gutter-sm q-mb-xs">
                  <span class="text-h6 text-weight-bold" style="color: var(--text-primary);">{{ course.title }}</span>
                  <q-chip :color="course.is_published ? 'green' : 'orange'" text-color="white" dense size="sm"
                          :label="course.is_published ? 'Published' : 'Draft'" />
                </div>
                <p class="text-caption" style="color: var(--text-secondary);">
                  {{ course.module_count }} modules • {{ course.enrolled_count }} students • {{ course.difficulty }}
                </p>
              </div>
              <div class="row q-gutter-sm">
                <q-btn flat round icon="edit" color="amber" @click="editCourse(course)" />
                <q-btn flat round icon="library_add" color="light-blue" @click="openAddModule(course)" />
                <q-btn flat round :icon="course.is_published ? 'visibility_off' : 'visibility'"
                       :color="course.is_published ? 'orange' : 'green'"
                       @click="togglePublish(course)" />
                <q-btn flat round icon="delete" color="red" @click="deleteCourse(course)" />
              </div>
            </div>

            <!-- Modules List -->
            <q-expansion-item v-if="course.modules && course.modules.length > 0" label="Modules" dense
                              icon="view_module" header-class="text-amber q-mt-sm" dark>
              <div class="q-pa-md q-gutter-sm">
                <div v-for="mod in course.modules" :key="mod.id" class="row items-center justify-between q-pa-sm"
                     style="background: var(--surface-elevated); border-radius: 8px;">
                  <span style="color: var(--text-primary);">{{ mod.title }}</span>
                  <div class="row q-gutter-xs">
                    <q-btn flat dense size="sm" icon="quiz" color="amber" @click="openAddAssessment(mod)" label="Add Quiz" no-caps />
                    <q-btn flat dense size="sm" icon="delete" color="red" @click="deleteModule(mod)" />
                  </div>
                </div>
              </div>
            </q-expansion-item>
          </div>

          <div v-if="myCourses.length === 0" class="glass-card q-pa-xl text-center">
            <q-icon name="school" size="64px" color="grey-7" />
            <p class="text-h6 q-mt-md" style="color: var(--text-secondary);">Belum ada kursus</p>
            <q-btn class="btn-gradient q-mt-md" no-caps label="Buat Kursus Pertama" icon="add" @click="showCreateCourse = true" />
          </div>
        </div>
      </q-tab-panel>

      <!-- CREATE ASSESSMENT TAB -->
      <q-tab-panel name="create-assessment">
        <div class="glass-card q-pa-lg">
          <h3 class="text-h6 text-weight-bold q-mb-md" style="color: var(--text-primary);">Buat Assessment Baru</h3>

          <q-select v-model="selectedModule" :options="allModules" option-label="label" option-value="value"
                    label="Pilih Module" filled dark emit-value map-options class="q-mb-md" />

          <q-input v-model="assessmentForm.title" label="Judul Assessment" filled dark class="q-mb-md" />
          <q-input v-model="assessmentForm.description" label="Deskripsi" filled dark type="textarea" class="q-mb-md" />

          <div class="row q-gutter-md q-mb-lg">
            <q-input v-model.number="assessmentForm.time_limit_minutes" label="Batas Waktu (menit)" filled dark type="number" class="col" />
            <q-input v-model.number="assessmentForm.passing_score" label="Passing Score (%)" filled dark type="number" class="col" />
          </div>

          <!-- Questions -->
          <div class="q-mb-md">
            <div class="row items-center justify-between q-mb-md">
              <h4 class="text-subtitle1 text-weight-bold" style="color: var(--text-primary);">Soal-Soal</h4>
              <q-btn flat no-caps icon="add" label="Tambah Soal" color="amber" @click="addQuestion" />
            </div>

            <div v-for="(q, qi) in assessmentForm.questions" :key="qi" class="q-mb-lg" style="background: var(--surface-elevated); border-radius: 12px; padding: 16px;">
              <div class="row items-center justify-between q-mb-sm">
                <span class="text-weight-bold" style="color: var(--text-primary);">Soal #{{ qi + 1 }}</span>
                <q-btn flat dense round icon="delete" color="red" size="sm" @click="assessmentForm.questions.splice(qi, 1)" />
              </div>

              <q-input v-model="q.question_text" label="Pertanyaan" filled dark class="q-mb-sm" />

              <div class="row q-gutter-md q-mb-sm">
                <q-input v-model.number="q.points" label="Poin" filled dark type="number" class="col-4" />
              </div>

              <p class="text-caption q-mb-xs" style="color: var(--text-secondary);">Opsi Jawaban:</p>
              <div v-for="(opt, oi) in q.options" :key="oi" class="row items-center q-gutter-sm q-mb-xs">
                <q-radio v-model="q.correctIndex" :val="oi" color="green" dark />
                <q-input v-model="opt.option_text" filled dark dense class="col" placeholder="Teks opsi..." />
                <q-btn v-if="q.options.length > 2" flat dense round icon="close" color="red" size="sm"
                       @click="q.options.splice(oi, 1)" />
              </div>
              <q-btn flat dense no-caps icon="add" label="Opsi" color="grey" size="sm"
                     @click="q.options.push({ option_text: '', is_correct: false })" class="q-mt-xs" />
            </div>
          </div>

          <q-btn class="btn-gradient full-width" size="lg" no-caps label="Simpan Assessment" icon="save"
                 @click="saveAssessment" :loading="savingAssessment"
                 :disable="!selectedModule || !assessmentForm.title || assessmentForm.questions.length === 0" />
        </div>
      </q-tab-panel>
    </q-tab-panels>

    <!-- CREATE COURSE DIALOG -->
    <q-dialog v-model="showCreateCourse" persistent>
      <q-card style="width: 500px; max-width: 90vw; background: var(--surface-card); border: 1px solid var(--glass-border);" dark>
        <q-card-section>
          <div class="text-h6 text-weight-bold" style="color: var(--text-primary);">
            {{ editingCourse ? 'Edit Kursus' : 'Buat Kursus Baru' }}
          </div>
        </q-card-section>
        <q-card-section class="q-gutter-md">
          <q-input v-model="courseForm.title" label="Judul" filled dark />
          <q-input v-model="courseForm.description" label="Deskripsi" filled dark type="textarea" />
          <q-input v-model="courseForm.thumbnail" label="URL Thumbnail" filled dark />
          <q-select v-model="courseForm.difficulty" :options="['beginner','intermediate','advanced']" label="Difficulty" filled dark />
          <q-input v-model="courseForm.category" label="Kategori" filled dark />
        </q-card-section>
        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="Batal" color="grey" no-caps @click="showCreateCourse = false" />
          <q-btn class="btn-gradient" :label="editingCourse ? 'Update' : 'Buat'" no-caps @click="saveCourse" :loading="savingCourse" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- ADD MODULE DIALOG -->
    <q-dialog v-model="showAddModule" persistent>
      <q-card style="width: 400px; max-width: 90vw; background: var(--surface-card); border: 1px solid var(--glass-border);" dark>
        <q-card-section>
          <div class="text-h6 text-weight-bold" style="color: var(--text-primary);">Tambah Module</div>
        </q-card-section>
        <q-card-section class="q-gutter-md">
          <q-input v-model="moduleForm.title" label="Judul Module" filled dark />
          <q-input v-model="moduleForm.content" label="Konten" filled dark type="textarea" />
          <q-input v-model.number="moduleForm.order_index" label="Urutan" filled dark type="number" />
        </q-card-section>
        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="Batal" color="grey" no-caps @click="showAddModule = false" />
          <q-btn class="btn-gradient" label="Simpan" no-caps @click="saveModule" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useQuasar } from 'quasar'
import { api } from '@/boot/axios'

const $q = useQuasar()
const tab = ref('courses')
const myCourses = ref([])
const loadingCourses = ref(true)
const dashboard = ref(null)

// Course form
const showCreateCourse = ref(false)
const editingCourse = ref(null)
const savingCourse = ref(false)
const courseForm = ref({ title: '', description: '', thumbnail: '', difficulty: 'beginner', category: '' })

// Module form
const showAddModule = ref(false)
const selectedCourseForModule = ref(null)
const moduleForm = ref({ title: '', content: '', order_index: 0 })

// Assessment form
const selectedModule = ref(null)
const savingAssessment = ref(false)
const assessmentForm = ref({
  title: '', description: '', time_limit_minutes: 30, passing_score: 70,
  questions: []
})

const allModules = computed(() => {
  const mods = []
  for (const c of myCourses.value) {
    if (c.modules) {
      for (const m of c.modules) {
        mods.push({ label: `${c.title} → ${m.title}`, value: m.id })
      }
    }
  }
  return mods
})

function addQuestion() {
  assessmentForm.value.questions.push({
    question_text: '', question_type: 'multiple_choice', points: 10, order_index: assessmentForm.value.questions.length,
    correctIndex: 0,
    options: [
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false },
      { option_text: '', is_correct: false }
    ]
  })
}

async function loadData() {
  try {
    const [coursesRes, dashRes] = await Promise.all([
      api.get('/api/courses/my-courses'),
      api.get('/api/dashboard/instructor')
    ])
    myCourses.value = coursesRes.data
    dashboard.value = dashRes.data

    // Load modules for each course
    for (const c of myCourses.value) {
      try {
        const { data } = await api.get(`/api/courses/${c.id}/modules`)
        c.modules = data
      } catch { c.modules = [] }
    }
  } catch (e) {
    console.error(e)
  } finally {
    loadingCourses.value = false
  }
}

function editCourse(course) {
  editingCourse.value = course
  courseForm.value = { title: course.title, description: course.description || '', thumbnail: course.thumbnail || '', difficulty: course.difficulty, category: course.category || '' }
  showCreateCourse.value = true
}

async function saveCourse() {
  savingCourse.value = true
  try {
    if (editingCourse.value) {
      await api.put(`/api/courses/${editingCourse.value.id}`, courseForm.value)
      $q.notify({ type: 'positive', message: 'Kursus diupdate!' })
    } else {
      await api.post('/api/courses', courseForm.value)
      $q.notify({ type: 'positive', message: 'Kursus dibuat!' })
    }
    showCreateCourse.value = false
    editingCourse.value = null
    courseForm.value = { title: '', description: '', thumbnail: '', difficulty: 'beginner', category: '' }
    loadingCourses.value = true
    await loadData()
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal menyimpan' })
  } finally {
    savingCourse.value = false
  }
}

async function togglePublish(course) {
  try {
    await api.put(`/api/courses/${course.id}`, { is_published: !course.is_published })
    course.is_published = !course.is_published
    $q.notify({ type: 'positive', message: course.is_published ? 'Published!' : 'Unpublished!' })
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Gagal mengubah status' })
  }
}

async function deleteCourse(course) {
  $q.dialog({ title: 'Hapus Kursus?', message: `Yakin ingin menghapus "${course.title}"?`, cancel: true, dark: true, color: 'red' })
    .onOk(async () => {
      try {
        await api.delete(`/api/courses/${course.id}`)
        myCourses.value = myCourses.value.filter(c => c.id !== course.id)
        $q.notify({ type: 'positive', message: 'Kursus dihapus' })
      } catch (e) {
        $q.notify({ type: 'negative', message: 'Gagal menghapus' })
      }
    })
}

function openAddModule(course) {
  selectedCourseForModule.value = course
  moduleForm.value = { title: '', content: '', order_index: (course.modules?.length || 0) }
  showAddModule.value = true
}

async function saveModule() {
  try {
    await api.post(`/api/courses/${selectedCourseForModule.value.id}/modules`, moduleForm.value)
    showAddModule.value = false
    $q.notify({ type: 'positive', message: 'Module ditambahkan!' })
    loadingCourses.value = true
    await loadData()
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Gagal menambah module' })
  }
}

async function deleteModule(mod) {
  try {
    await api.delete(`/api/courses/modules/${mod.id}`)
    $q.notify({ type: 'positive', message: 'Module dihapus' })
    loadingCourses.value = true
    await loadData()
  } catch (e) {
    $q.notify({ type: 'negative', message: 'Gagal menghapus module' })
  }
}

function openAddAssessment(mod) {
  selectedModule.value = mod.id
  tab.value = 'create-assessment'
}

async function saveAssessment() {
  savingAssessment.value = true
  try {
    const payload = {
      title: assessmentForm.value.title,
      description: assessmentForm.value.description,
      time_limit_minutes: assessmentForm.value.time_limit_minutes,
      passing_score: assessmentForm.value.passing_score,
      questions: assessmentForm.value.questions.map((q, qi) => ({
        question_text: q.question_text,
        question_type: q.question_type,
        points: q.points,
        order_index: qi,
        options: q.options.map((o, oi) => ({
          option_text: o.option_text,
          is_correct: oi === q.correctIndex
        }))
      }))
    }
    await api.post(`/api/modules/${selectedModule.value}/assessments`, payload)
    $q.notify({ type: 'positive', message: 'Assessment berhasil dibuat!' })
    assessmentForm.value = { title: '', description: '', time_limit_minutes: 30, passing_score: 70, questions: [] }
    selectedModule.value = null
    tab.value = 'courses'
    loadingCourses.value = true
    await loadData()
  } catch (e) {
    $q.notify({ type: 'negative', message: e.response?.data?.detail || 'Gagal membuat assessment' })
  } finally {
    savingAssessment.value = false
  }
}

onMounted(loadData)
</script>
