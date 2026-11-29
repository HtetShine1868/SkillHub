import { lazy, Suspense } from 'react'
import { Routes, Route, Navigate, useParams, useSearchParams } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import { ChatNotificationProvider } from './context/ChatNotificationContext'
import { NotificationProvider } from './context/NotificationContext'

// Navigation
import NavBar from './components/NavBar'
import StateMessage from './components/StateMessage'

// Public
import LandingPage from './pages/LandingPage'
import Login from './components/auth/Login'
import Register from './components/auth/Register'

// Routing guards
import ProtectedRoute from './components/routing/ProtectedRoute'
import AdminRoute from './components/routing/AdminRoute'
import InstructorRoute from './components/routing/InstructorRoute'

const Dashboard = lazy(() => import('./components/Dashboard'))
const PersonalizedRoadmapPage = lazy(() => import('./pages/PersonalizedRoadmapPage'))
const CoursesPage = lazy(() => import('./pages/CoursesPage'))
const CoursePage = lazy(() => import('./pages/CoursePage'))
const LessonPage = lazy(() => import('./pages/LessonPage'))
const MyLearningPage = lazy(() => import('./pages/MyLearningPage'))
const CertificatesPage = lazy(() => import('./pages/CertificatesPage'))
const ChatPage = lazy(() => import('./pages/ChatPage'))
const ProfilePage = lazy(() => import('./pages/ProfilePage'))
const InstructorDashboard = lazy(() => import('./pages/instructor/InstructorDashboard'))
const CourseEditorPage = lazy(() => import('./pages/instructor/CourseEditorPage'))
const ForumHome = lazy(() => import('./forum/pages/ForumHome'))
const CreateProject = lazy(() => import('./forum/pages/CreateProject'))
const ProjectDetails = lazy(() => import('./forum/pages/ProjectDetails'))
const MyProjects = lazy(() => import('./forum/pages/MyProjects'))
const ProjectRequests = lazy(() => import('./forum/pages/ProjectRequests'))
const AdminDashboard = lazy(() => import('./pages/admin/AdminDashboard'))
const AdminStatsPage = lazy(() => import('./pages/admin/AdminStatsPage'))
const AdminCareersPage = lazy(() => import('./pages/admin/AdminCareersPage'))
const AdminSkillsPage = lazy(() => import('./pages/admin/AdminSkillsPage'))
const AdminCareerSkillsPage = lazy(() => import('./pages/admin/AdminCareerSkillsPage'))
const AdminDiscoveryQuestionsPage = lazy(() => import('./pages/admin/AdminDiscoveryQuestionsPage'))
const AdminAssessmentQuestionsPage = lazy(() => import('./pages/admin/AdminAssessmentQuestionsPage'))
const AdminCoursesPage = lazy(() => import('./pages/admin/AdminCoursesPage'))
const AdminCertificatesPage = lazy(() => import('./pages/admin/AdminCertificatesPage'))
const AdminSkillExchangePage = lazy(() => import('./pages/admin/AdminSkillExchangePage'))
const AdminUsersPage = lazy(() => import('./pages/admin/AdminUsersPage'))
const AdminReviewsPage = lazy(() => import('./pages/admin/AdminReviewsPage'))
const AdminMessagesPage = lazy(() => import('./pages/admin/AdminMessagesPage'))

/** Old career links open the matching screen of the journey page. */
function ToJourney({ view }) {
  const { id } = useParams()
  const [params] = useSearchParams()
  const careerId = id || params.get('careerId')
  const needsCareer = view === 'career' || view === 'quiz'
  const target = needsCareer && !careerId ? 'careers' : view
  return <Navigate to={`/roadmap?view=${target}${careerId ? `&careerId=${careerId}` : ''}`} replace />
}

/** Root redirect: guests → landing, users → dashboard, instructors → /instructor/dashboard, admins → /admin */
function RootRedirect() {
  const { user, loading } = useAuth()
  if (loading) return null
  if (!user) return <Navigate to="/" replace />
  if (user.role === 'ROLE_ADMIN') return <Navigate to="/admin" replace />
  if (user.role === 'ROLE_INSTRUCTOR') return <Navigate to="/instructor/dashboard" replace />
  return <Navigate to="/dashboard" replace />
}

function App() {
  return (
    <ChatNotificationProvider>
      <NotificationProvider>
      <NavBar />
      <Suspense fallback={<StateMessage kind="loading" title="Loading" />}>
      <Routes>

        {/* Root smart redirect */}
        <Route path="/home" element={<RootRedirect />} />

        {/* Public */}
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* ── User Protected Routes ── */}
        <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/profile" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />

        {/* Discovery, skill check and roadmap live on one page */}
        <Route path="/roadmap" element={<ProtectedRoute><PersonalizedRoadmapPage /></ProtectedRoute>} />
        <Route path="/onboarding" element={<ToJourney view="start" />} />
        <Route path="/discover" element={<ToJourney view="discover" />} />
        <Route path="/careers" element={<ToJourney view="careers" />} />
        <Route path="/careers/:id" element={<ToJourney view="career" />} />
        <Route path="/assessment" element={<ToJourney view="quiz" />} />
        <Route path="/my-certificates" element={<ProtectedRoute><CertificatesPage /></ProtectedRoute>} />

        {/* Courses */}
        <Route path="/courses" element={<ProtectedRoute><CoursesPage /></ProtectedRoute>} />
        <Route path="/courses/:id" element={<ProtectedRoute><CoursePage /></ProtectedRoute>} />
        <Route path="/courses/:id/lessons/:lessonId" element={<ProtectedRoute><LessonPage /></ProtectedRoute>} />

        {/* My Learning (with sub-tabs for courses + roadmap) */}
        <Route path="/learning" element={<Navigate to="/my-learning" replace />} />
        <Route path="/my-learning" element={<ProtectedRoute><MyLearningPage /></ProtectedRoute>} />

        {/* Chat / Instructor Messaging */}
        <Route path="/chat" element={<ProtectedRoute><ChatPage /></ProtectedRoute>} />

        {/* Skill Exchange — new routes */}
        <Route path="/skill-exchange" element={<ProtectedRoute><ForumHome /></ProtectedRoute>} />
        <Route path="/skill-exchange/create" element={<ProtectedRoute><CreateProject /></ProtectedRoute>} />
        <Route path="/skill-exchange/project/:id" element={<ProtectedRoute><ProjectDetails /></ProtectedRoute>} />
        <Route path="/skill-exchange/project/:id/requests" element={<ProtectedRoute><ProjectRequests /></ProtectedRoute>} />
        <Route path="/skill-exchange/my-projects" element={<ProtectedRoute><MyProjects /></ProtectedRoute>} />

        {/* Legacy /forum aliases → redirect to /skill-exchange */}
        <Route path="/forum" element={<Navigate to="/skill-exchange" replace />} />
        <Route path="/forum/create" element={<Navigate to="/skill-exchange/create" replace />} />
        <Route path="/forum/my-projects" element={<Navigate to="/skill-exchange/my-projects" replace />} />

        {/* ── Instructor Routes ── */}
        <Route path="/instructor" element={<Navigate to="/instructor/dashboard" replace />} />
        <Route path="/instructor/dashboard" element={<InstructorRoute><InstructorDashboard /></InstructorRoute>} />
        <Route path="/instructor/courses" element={<Navigate to="/instructor/dashboard" replace />} />
        <Route path="/instructor/courses/create" element={<InstructorRoute><CourseEditorPage /></InstructorRoute>} />
        <Route path="/instructor/courses/:id/edit" element={<InstructorRoute><CourseEditorPage /></InstructorRoute>} />

        {/* ── Admin Routes ── */}
        <Route path="/admin" element={<AdminRoute><AdminDashboard /></AdminRoute>}>
          <Route index element={<AdminStatsPage />} />
          <Route path="users" element={<AdminUsersPage />} />
          <Route path="careers" element={<AdminCareersPage />} />
          <Route path="skills" element={<AdminSkillsPage />} />
          <Route path="career-skills" element={<AdminCareerSkillsPage />} />
          <Route path="discovery" element={<AdminDiscoveryQuestionsPage />} />
          <Route path="assessment" element={<AdminAssessmentQuestionsPage />} />
          <Route path="courses" element={<AdminCoursesPage />} />
          <Route path="reviews" element={<AdminReviewsPage />} />
          <Route path="certificates" element={<AdminCertificatesPage />} />
          <Route path="messages" element={<AdminMessagesPage />} />
          <Route path="skill-exchange" element={<AdminSkillExchangePage />} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />

      </Routes>
      </Suspense>
      </NotificationProvider>
    </ChatNotificationProvider>
  )
}

export default App