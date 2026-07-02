const routes = [
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      // Public
      { path: '', name: 'home', component: () => import('@/pages/IndexPage.vue') },
      { path: 'login', name: 'login', component: () => import('@/pages/LoginPage.vue') },
      { path: 'register', name: 'register', component: () => import('@/pages/RegisterPage.vue') },

      // Protected - all authenticated users
      {
        path: 'dashboard',
        name: 'dashboard',
        component: () => import('@/pages/DashboardPage.vue'),
        meta: { requiresAuth: true }
      },

      // Peserta routes
      {
        path: 'learning',
        name: 'learning',
        component: () => import('@/pages/LearningPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'learning/modules/:id',
        name: 'module-detail',
        component: () => import('@/pages/ModuleDetailPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'competency',
        name: 'competency',
        component: () => import('@/pages/CompetencyPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'tugas',
        name: 'tugas',
        component: () => import('@/pages/TugasPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'tugas/:id',
        name: 'tugas-detail',
        component: () => import('@/pages/TugasDetailPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'assessment',
        name: 'assessment',
        component: () => import('@/pages/AssessmentPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'assessment/:id/take',
        name: 'take-assessment',
        component: () => import('@/pages/TakeAssessmentPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'assessment/result/:attemptId',
        name: 'assessment-result',
        component: () => import('@/pages/AssessmentResultPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'analytics',
        name: 'analytics',
        component: () => import('@/pages/AnalyticsPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'certification',
        name: 'certification',
        component: () => import('@/pages/CertificationPage.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'portfolio/:userId?',
        name: 'portfolio',
        component: () => import('@/pages/PortfolioPage.vue'),
        meta: { requiresAuth: true }
      },

      // Admin/Mentor/Asesor routes
      {
        path: 'admin',
        name: 'admin',
        component: () => import('@/pages/AdminPage.vue'),
        meta: { requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'admin/users',
        name: 'admin-users',
        component: () => import('@/pages/AdminUsersPage.vue'),
        meta: { requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'admin/competency',
        name: 'admin-competency',
        component: () => import('@/pages/AdminCompetencyPage.vue'),
        meta: { requiresAuth: true, roles: ['admin'] }
      },
      {
        path: 'admin/modules',
        name: 'admin-modules',
        component: () => import('@/pages/AdminModulesPage.vue'),
        meta: { requiresAuth: true, roles: ['admin', 'mentor'] }
      },
      {
        path: 'admin/assessments',
        name: 'admin-assessments',
        component: () => import('@/pages/AdminAssessmentsPage.vue'),
        meta: { requiresAuth: true, roles: ['admin', 'asesor'] }
      },
      {
        path: 'mentor/peserta',
        name: 'mentor-peserta',
        component: () => import('@/pages/MentorPesertaPage.vue'),
        meta: { requiresAuth: true, roles: ['mentor', 'admin'] }
      },
      {
        path: 'asesor/validation',
        name: 'asesor-validation',
        component: () => import('@/pages/AsesorValidationPage.vue'),
        meta: { requiresAuth: true, roles: ['asesor', 'admin'] }
      },
      {
        path: 'sertifikasi/panel',
        name: 'sertifikasi-panel',
        component: () => import('@/pages/SertifikasiPanelPage.vue'),
        meta: { requiresAuth: true, roles: ['sertifikasi', 'admin'] }
      },
    ]
  },

  {
    path: '/:catchAll(.*)*',
    component: () => import('@/pages/ErrorNotFound.vue'),
  }
]

export default routes
