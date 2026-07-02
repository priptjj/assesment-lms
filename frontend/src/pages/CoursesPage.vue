<template>
  <q-page class="q-pa-lg" style="max-width: 1200px; margin: 0 auto;">
    <!-- Header -->
    <div class="q-mb-xl animate-fade-in">
      <h1 class="section-title">Katalog Kursus</h1>
      <p class="section-subtitle">Temukan kursus yang sesuai dengan kebutuhanmu</p>
    </div>

    <!-- Filters -->
    <div class="row q-gutter-md q-mb-lg animate-fade-in" style="animation-delay: 0.1s">
      <q-input v-model="search" placeholder="Cari kursus..." filled dark dense class="col-12 col-sm" style="max-width: 400px;">
        <template v-slot:prepend><q-icon name="search" color="grey" /></template>
        <template v-slot:append v-if="search">
          <q-icon name="close" class="cursor-pointer" @click="search = ''" color="grey" />
        </template>
      </q-input>
      <q-select v-model="filterDifficulty" :options="difficultyOpts" filled dark dense emit-value map-options label="Difficulty" style="min-width: 160px;" clearable />
      <q-select v-model="filterCategory" :options="categoryOpts" filled dark dense label="Category" style="min-width: 160px;" clearable />
    </div>

    <!-- Loading -->
    <div v-if="loading" class="row justify-center q-py-xl">
      <q-spinner-dots size="50px" color="amber" />
    </div>

    <!-- Courses Grid -->
    <div v-else class="row q-gutter-lg">
      <div v-for="course in filteredCourses" :key="course.id"
           class="col-12 col-sm-5 col-md-3 animate-fade-in">
        <div class="course-card" @click="$router.push(`/courses/${course.id}`)">
          <div style="overflow: hidden; height: 180px;">
            <img :src="course.thumbnail || defaultImg" class="course-thumbnail" :alt="course.title" />
          </div>
          <div class="course-body">
            <div class="row items-center q-gutter-sm q-mb-sm">
              <span class="difficulty-badge" :class="`badge-${course.difficulty}`">{{ course.difficulty }}</span>
              <span v-if="course.category" class="text-caption" style="color: var(--text-secondary);">{{ course.category }}</span>
            </div>
            <h3 class="text-subtitle1 text-weight-bold q-mb-xs" style="color: var(--text-primary); line-height: 1.4;">
              {{ course.title }}
            </h3>
            <p class="text-caption q-mb-sm" style="color: var(--text-secondary); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
              {{ course.description }}
            </p>
            <q-separator class="q-my-sm" />
            <div class="row items-center justify-between">
              <div class="row items-center q-gutter-xs">
                <q-avatar size="24px" color="primary" text-color="white">
                  <span style="font-size: 10px;">{{ course.instructor?.full_name?.charAt(0) || 'I' }}</span>
                </q-avatar>
                <span class="text-caption" style="color: var(--text-secondary);">{{ course.instructor?.full_name }}</span>
              </div>
              <div class="row items-center q-gutter-xs">
                <q-icon name="people" size="16px" color="grey" />
                <span class="text-caption" style="color: var(--text-secondary);">{{ course.enrolled_count }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="filteredCourses.length === 0 && !loading" class="col-12 text-center q-py-xl">
        <q-icon name="search_off" size="64px" color="grey-7" />
        <p class="text-h6 q-mt-md" style="color: var(--text-secondary);">Tidak ada kursus ditemukan</p>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '@/boot/axios'

const courses = ref([])
const loading = ref(true)
const search = ref('')
const filterDifficulty = ref(null)
const filterCategory = ref(null)
const defaultImg = 'https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=400'

const difficultyOpts = [
  { label: 'Beginner', value: 'beginner' },
  { label: 'Intermediate', value: 'intermediate' },
  { label: 'Advanced', value: 'advanced' }
]

const categoryOpts = computed(() => {
  const cats = [...new Set(courses.value.map(c => c.category).filter(Boolean))]
  return cats
})

const filteredCourses = computed(() => {
  return courses.value.filter(c => {
    const matchSearch = !search.value || c.title.toLowerCase().includes(search.value.toLowerCase())
    const matchDiff = !filterDifficulty.value || c.difficulty === filterDifficulty.value
    const matchCat = !filterCategory.value || c.category === filterCategory.value
    return matchSearch && matchDiff && matchCat
  })
})

onMounted(async () => {
  try {
    const { data } = await api.get('/api/courses')
    courses.value = data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})
</script>
