import { useState, useEffect } from 'react'
import { useNavigate, useParams, useLocation } from 'react-router-dom'
import { getCourseById, getLessons } from '../services/courseService'
import { getMyEnrollments, enrollInCourse } from '../services/enrollmentService'
import DualFloatingChat from '../components/DualFloatingChat'
import StateMessage from '../components/StateMessage'
import './CoursePage.css'

const CoursePage = () => {
  const { id }      = useParams()
  const navigate    = useNavigate()
  const location    = useLocation()
  const fromSkill   = location.state?.fromSkill
  const [course, setCourse]       = useState(null)
  const [lessons, setLessons]     = useState([])
  const [loading, setLoading]     = useState(true)
  const [isEnrolled, setIsEnrolled] = useState(false)
  const [enrolling, setEnrolling]   = useState(false)
  const [enrollError, setEnrollError] = useState('')

  useEffect(() => {
    Promise.allSettled([
      getCourseById(id),
      getLessons(id),
      getMyEnrollments()
    ])
      .then(([cr, lr, er]) => {
        setCourse(cr.status === 'fulfilled' && cr.value?.id ? cr.value : null)
        setLessons(lr.status === 'fulfilled' && Array.isArray(lr.value) ? lr.value : [])
        if (er.status === 'fulfilled' && Array.isArray(er.value)) {
          const enrolled = er.value.some(e => String(e.course?.id || e.courseId) === String(id))
          setIsEnrolled(enrolled)
        }
      })
      .finally(() => setLoading(false))
  }, [id])

  const totalMinutes = lessons.reduce((s, l) => s + (l.estimatedMinutes || 0), 0)
  const totalHours   = Math.ceil(totalMinutes / 60)

  const firstLessonId = [...lessons].sort((a, b) => (a.lessonOrder || 0) - (b.lessonOrder || 0))[0]?.id

  const handleCtaClick = async () => {
    if (!isEnrolled) {
      setEnrolling(true)
      try {
        await enrollInCourse(id)
        setIsEnrolled(true)
        setEnrollError('')
      } catch {
        setEnrollError('You could not be enrolled. Check your connection and try again.')
        return
      } finally {
        setEnrolling(false)
      }
    }
    if (firstLessonId) navigate(`/courses/${id}/lessons/${firstLessonId}`)
  }

  if (loading) return (
    <div className="cpage cpage--loading"><div className="cpage__spinner" /></div>
  )

  if (!course) {
    return (
      <StateMessage
        kind="error"
        title="Course did not load"
        action={<button type="button" className="btn btn--primary" onClick={() => navigate('/courses')}>Back to courses</button>}
      >
        It may have been removed, or the server could not be reached.
      </StateMessage>
    )
  }

  const displayCourse = course

  const DIFF_COLOR = {
    BEGINNER:     'var(--success-text)', INTERMEDIATE: 'var(--warning-text)', ADVANCED: 'var(--danger-text)'
  }
  const diffColor = DIFF_COLOR[(displayCourse.difficulty || '').toUpperCase().trim()] || 'var(--warning-text)'

  return (
    <div className="cpage">
      <div className="cpage__blob cpage__blob--1" />
      <div className="cpage__blob cpage__blob--2" />

      <div className="cpage__inner">
        {/* Breadcrumb */}
        <nav className="cpage__breadcrumb">
          <button onClick={() => navigate(fromSkill ? `/courses?skill=${encodeURIComponent(fromSkill)}` : '/courses')}>
            {fromSkill ? `← ${fromSkill} courses` : '← Courses'}
          </button>
          <span>/</span>
          <span>{displayCourse.title}</span>
        </nav>

        {/* Hero */}
        <div className="cpage__hero">
          <div className="cpage__hero-body">
            <div className="cpage__hero-tags">
              <span className="cpage__cat">{displayCourse.category}</span>
              <span className="cpage__diff" style={{ color: diffColor }}>
                {displayCourse.difficulty?.charAt(0) + displayCourse.difficulty?.slice(1).toLowerCase()}
              </span>
            </div>
            <h1 className="cpage__title">{displayCourse.title}</h1>
            <p className="cpage__desc">{displayCourse.description}</p>
            <div className="cpage__stats">
              <span>⏱ {displayCourse.durationHours || totalHours}h total</span>
              <span>📖 {lessons.length} lessons</span>
              <span>⭐ {displayCourse.rating ? displayCourse.rating.toFixed(1) : 'No ratings'}</span>
              <span>👥 {(displayCourse.enrollmentCount || 0).toLocaleString()} students</span>
            </div>
            <button
              id="btn-start-course"
              className={`cpage__cta ${isEnrolled ? 'cpage__cta--enrolled' : ''}`}
              onClick={handleCtaClick}
              disabled={enrolling || !firstLessonId}
            >
              {enrolling ? 'Enrolling…' : isEnrolled ? '🚀 Start Learning' : '✍️ Enroll in Course'}
            </button>
            {!firstLessonId && <p className="notice">Lessons for this course are not published yet.</p>}
            {enrollError && <p className="notice notice--danger" role="alert">{enrollError}</p>}
          </div>
        </div>

        <div className="cpage__content">
          {/* Lesson list */}
          <div className="cpage__lessons-card">
            <div className="cpage__lessons-header">
              <h2 className="cpage__section-title">Course Content</h2>
              <span className="cpage__lessons-meta">{lessons.length} lessons · {totalHours}h</span>
            </div>
            <ol className="cpage__lessons">
              {[...lessons].sort((a,b) => (a.lessonOrder || 0) - (b.lessonOrder || 0)).map((lesson, i) => (
                <li key={lesson.id} className="cpage__lesson-item">
                  <button
                    id={`lesson-${lesson.id}`}
                    className="cpage__lesson-btn"
                    onClick={() => navigate(`/courses/${id}/lessons/${lesson.id}`)}
                  >
                    <div className="cpage__lesson-num">{i + 1}</div>
                    <div className="cpage__lesson-info">
                      <span className="cpage__lesson-title">{lesson.title}</span>
                      <span className="cpage__lesson-mins">{lesson.estimatedMinutes} min</span>
                    </div>
                    <span className="cpage__lesson-arrow">▶</span>
                  </button>
                </li>
              ))}
            </ol>
          </div>

          {/* Sidebar */}
          <div className="cpage__sidebar">
            <div className="cpage__sidebar-card">
              <h3 className="cpage__sidebar-title">What You'll Learn</h3>
              <ul className="cpage__learn-list">
                <li>✓ Core concepts and theory</li>
                <li>✓ Hands-on practical exercises</li>
                <li>✓ Real-world project experience</li>
                <li>✓ Industry best practices</li>
                <li>✓ Assessment & certificate</li>
              </ul>
            </div>
            <div className="cpage__sidebar-card cpage__sidebar-card--cta">
              <h3 className="cpage__sidebar-title">Ready to Level Up?</h3>
              <p className="cpage__sidebar-desc">Complete this course to earn your skill badge and update your career roadmap.</p>
              <button
                id="btn-start-sidebar"
                className="cpage__cta cpage__cta--full"
                disabled={enrolling || !firstLessonId}
                onClick={handleCtaClick}>
                Start First Lesson →
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Dual Stacked Floating Chats: AI Tutor (Top) & Instructor Chat (Bottom) */}
      <DualFloatingChat
        courseId={id}
        courseTitle={displayCourse.title}
      />
    </div>
  )
}

export default CoursePage
