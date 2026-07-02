<template>
  <q-page class="lms-page q-pa-md">
    <!-- Background decoration -->
    <div class="page-bg"></div>

    <div class="page-header q-mb-xl">
      <div class="row items-center justify-between">
        <div>
          <div class="text-h4 text-weight-bold text-white">Manajemen User</div>
          <div class="text-subtitle1 text-grey-4">Kelola peran pengguna, status akun, dan penugasan Mentor / Asesor (CADD)</div>
        </div>
      </div>
    </div>

    <!-- Users Table Card -->
    <q-card class="glass-card">
      <q-card-section>
        <q-table
          :rows="users"
          :columns="columns"
          row-key="id"
          dark
          flat
          bordered
          :loading="loading"
          :pagination="pagination"
          class="bg-transparent"
        >
          <!-- Top template for filters -->
          <template v-slot:top-right>
            <q-select
              v-model="roleFilter"
              dark
              dense
              filled
              label="Filter Peran"
              :options="[
                { label: 'Semua Peran', value: '' },
                { label: 'Peserta', value: 'peserta' },
                { label: 'Mentor', value: 'mentor' },
                { label: 'Asesor', value: 'asesor' },
                { label: 'Admin', value: 'admin' },
                { label: 'Panel Sertifikasi', value: 'sertifikasi' }
              ]"
              emit-value
              map-options
              style="width: 200px"
              class="q-mr-sm"
              @update:model-value="loadUsers"
            />
          </template>

          <!-- Custom Avatar Column -->
          <template v-slot:body-cell-avatar="props">
            <q-td :props="props">
              <q-avatar size="36px" color="amber-9" text-color="white" class="text-weight-bold">
                {{ props.row.full_name ? props.row.full_name.charAt(0) : 'U' }}
              </q-avatar>
            </q-td>
          </template>

          <!-- Custom Role Chip Column -->
          <template v-slot:body-cell-role="props">
            <q-td :props="props">
              <q-chip :label="props.row.role.toUpperCase()" :color="roleColor(props.row.role)" text-color="white" size="sm" />
            </q-td>
          </template>

          <!-- Custom Status Toggle Column -->
          <template v-slot:body-cell-status="props">
            <q-td :props="props">
              <q-toggle
                v-model="props.row.is_active"
                color="positive"
                dark
                dense
                @update:model-value="toggleActive(props.row)"
              />
            </q-td>
          </template>

          <!-- Actions Column -->
          <template v-slot:body-cell-actions="props">
            <q-td :props="props" class="q-gutter-xs">
              <!-- Change Role -->
              <q-btn
                flat
                round
                dense
                color="amber"
                icon="manage_accounts"
                @click="openRoleDialog(props.row)"
              >
                <q-tooltip dark>Ubah Peran User</q-tooltip>
              </q-btn>

              <!-- Assign Mentor/Asesor (only for peserta) -->
              <q-btn
                v-if="props.row.role === 'peserta'"
                flat
                round
                dense
                color="purple-4"
                icon="person_add"
                @click="openAssignmentDialog(props.row)"
              >
                <q-tooltip dark>Tugaskan Mentor & Asesor</q-tooltip>
              </q-btn>
            </q-td>
          </template>
        </q-table>
      </q-card-section>
    </q-card>

    <!-- Dialog: Ubah Peran -->
    <q-dialog v-model="roleDialog" persistent>
      <q-card dark class="glass-card" style="width: 400px; max-width: 90vw;">
        <q-card-section class="row items-center q-pb-none">
          <div class="text-h6 text-white text-weight-bold">Ubah Peran Pengguna</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-pt-md">
          <div class="text-subtitle2 text-grey-4 q-mb-md">
            Ubah peran untuk: <span class="text-amber text-weight-bold">{{ selectedUser?.full_name }}</span>
          </div>
          <q-select
            v-model="newRole"
            dark
            filled
            label="Pilih Peran Baru"
            :options="[
              { label: 'Peserta', value: 'peserta' },
              { label: 'Mentor / Fasilitator', value: 'mentor' },
              { label: 'Asesor', value: 'asesor' },
              { label: 'Admin / Program', value: 'admin' },
              { label: 'Panel Sertifikasi', value: 'sertifikasi' }
            ]"
            emit-value
            map-options
            color="amber"
          />
        </q-card-section>

        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="Batal" color="grey" v-close-popup />
          <q-btn label="Simpan Perubahan" color="amber-9" :loading="savingRole" @click="saveRole" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- Dialog: Penugasan Mentor / Asesor -->
    <q-dialog v-model="assignDialog" persistent>
      <q-card dark class="glass-card" style="width: 500px; max-width: 90vw;">
        <q-card-section class="row items-center q-pb-none">
          <div class="text-h6 text-white text-weight-bold">Tugaskan Mentor & Asesor</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-pt-md">
          <div class="text-subtitle2 text-grey-4 q-mb-lg">
            Peserta: <span class="text-amber text-weight-bold">{{ selectedUser?.full_name }}</span> ({{ selectedUser?.institution || '-' }})
          </div>

          <!-- Select Mentor -->
          <div class="q-mb-md">
            <div class="text-caption text-amber text-weight-bold q-mb-xs">MENTOR / FASILITATOR</div>
            <q-select
              v-model="selectedMentorId"
              dark
              filled
              label="Pilih Mentor Pendamping"
              :options="mentors"
              option-value="id"
              option-label="full_name"
              emit-value
              map-options
              color="amber"
            />
          </div>

          <!-- Select Asesor -->
          <div class="q-mb-md">
            <div class="text-caption text-amber text-weight-bold q-mb-xs">ASESOR PENGUJI</div>
            <q-select
              v-model="selectedAsesorId"
              dark
              filled
              label="Pilih Asesor Penguji"
              :options="asesors"
              option-value="id"
              option-label="full_name"
              emit-value
              map-options
              color="amber"
            />
          </div>
        </q-card-section>

        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="Batal" color="grey" v-close-popup />
          <q-btn label="Simpan Penugasan" color="amber-9" :loading="savingAssign" @click="saveAssignments" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '@/boot/axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const users = ref([])
const loading = ref(false)
const roleFilter = ref('')

// Dialog states
const roleDialog = ref(false)
const assignDialog = ref(false)
const selectedUser = ref(null)

// Role change states
const newRole = ref('peserta')
const savingRole = ref(false)

// Assignment states
const mentors = ref([])
const asesors = ref([])
const selectedMentorId = ref(null)
const selectedAsesorId = ref(null)
const savingAssign = ref(false)

const pagination = {
  sortBy: 'id',
  descending: false,
  page: 1,
  rowsPerPage: 15
}

const columns = [
  { name: 'avatar', label: '', field: 'avatar', align: 'center' },
  { name: 'full_name', label: 'Nama Lengkap', field: 'full_name', align: 'left', sortable: true },
  { name: 'email', label: 'Email', field: 'email', align: 'left', sortable: true },
  { name: 'institution', label: 'Instansi / Kampus', field: 'institution', align: 'left' },
  { name: 'role', label: 'Peran / Role', field: 'role', align: 'center', sortable: true },
  { name: 'status', label: 'Aktif', field: 'is_active', align: 'center' },
  { name: 'actions', label: 'Aksi', align: 'center' }
]

async function loadUsers() {
  loading.value = true
  try {
    const { data } = await api.get('/api/users/', {
      params: { role: roleFilter.value || undefined }
    })
    users.value = data
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal memuat data pengguna'
    })
  } finally {
    loading.value = false
  }
}

async function loadMentorsAndAsesors() {
  try {
    const resMentors = await api.get('/api/users/', { params: { role: 'mentor' } })
    mentors.value = resMentors.data || []
    
    const resAsesors = await api.get('/api/users/', { params: { role: 'asesor' } })
    asesors.value = resAsesors.data || []
  } catch (e) {
    console.error('Error loading mentors/asesors:', e)
  }
}

async function toggleActive(user) {
  try {
    await api.patch(`/api/users/${user.id}/activate`, null, {
      params: { is_active: user.is_active }
    })
    $q.notify({
      type: 'positive',
      message: `Status ${user.full_name} berhasil diubah`
    })
  } catch (e) {
    console.error(e)
    user.is_active = !user.is_active // Revert
    $q.notify({
      type: 'negative',
      message: 'Gagal mengubah status pengguna'
    })
  }
}

function openRoleDialog(user) {
  selectedUser.value = user
  newRole.value = user.role
  roleDialog.value = true
}

async function saveRole() {
  if (!selectedUser.value) return
  savingRole.value = true
  try {
    await api.patch(`/api/users/${selectedUser.value.id}/role`, null, {
      params: { role: newRole.value }
    })
    $q.notify({
      type: 'positive',
      message: 'Peran pengguna berhasil diubah'
    })
    roleDialog.value = false
    await loadUsers()
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal mengubah peran pengguna'
    })
  } finally {
    savingRole.value = false
  }
}

async function openAssignmentDialog(user) {
  selectedUser.value = user
  selectedMentorId.value = null
  selectedAsesorId.value = null
  assignDialog.value = true
  
  // Fetch existing assignments if any
  try {
    const { data: activeMentors } = await api.get('/api/users/mentor-assignments/my-peserta', {
      params: { mentor_id: null } // We will search from mentor's assignments
    })
    // For simplicity, we just select from list
  } catch (e) {
    console.error(e)
  }
}

async function saveAssignments() {
  if (!selectedUser.value) return
  savingAssign.value = true
  try {
    let success = false
    if (selectedMentorId.value) {
      await api.post('/api/users/mentor-assignments', {
        mentor_id: selectedMentorId.value,
        peserta_id: selectedUser.value.id
      })
      success = true
    }
    if (selectedAsesorId.value) {
      await api.post('/api/users/asesor-assignments', {
        asesor_id: selectedAsesorId.value,
        peserta_id: selectedUser.value.id
      })
      success = true
    }

    if (success) {
      $q.notify({
        type: 'positive',
        message: 'Penugasan Mentor / Asesor berhasil disimpan'
      })
      assignDialog.value = false
    } else {
      $q.notify({
        type: 'warning',
        message: 'Pilih mentor atau asesor terlebih dahulu'
      })
    }
  } catch (e) {
    console.error(e)
    $q.notify({
      type: 'negative',
      message: 'Gagal menyimpan penugasan. Kemungkinan sudah ditugaskan sebelumnya.'
    })
  } finally {
    savingAssign.value = false
  }
}

function roleColor(role) {
  const colors = {
    peserta: 'purple-8',
    mentor: 'amber-9',
    asesor: 'teal-8',
    sertifikasi: 'blue-8',
    admin: 'negative'
  }
  return colors[role] || 'grey'
}

onMounted(() => {
  loadUsers()
  loadMentorsAndAsesors()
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
</style>
