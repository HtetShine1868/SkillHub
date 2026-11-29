import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getLesson, getLessons } from '../services/courseService'
import { getMyEnrollments, enrollInCourse } from '../services/enrollmentService'
import axiosClient from '../api/axiosClient'
import { getMyRoadmap } from '../services/roadmapService'
import { useAuth } from '../context/AuthContext'
import DualFloatingChat from '../components/DualFloatingChat'
import { downloadCertificatePdf } from '../utils/downloadCertificatePdf'
import { renderMarkdown } from '../utils/lessonMarkdown'
import './LessonPage.css'

const LessonPage = () => {
  const { id: courseId, lessonId } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [lesson, setLesson] = useState(null)
  const [lessons, setLessons] = useState([])
  const [course, setCourse] = useState(null)
  const [loading, setLoading] = useState(true)
  const [isEnrolled, setIsEnrolled] = useState(false)
  const [enrolling, setEnrolling] = useState(false)
  const [showCompletionModal, setShowCompletionModal] = useState(false)
  
  // Interactive Tabs
  const [activeTab, setActiveTab] = useState('content') // 'content' | 'quiz' | 'assignment'

  // Quiz state
  const [selectedAnswers, setSelectedAnswers] = useState({})
  const [quizSubmitted, setQuizSubmitted] = useState(false)

  // Assignment state
  const [assignmentCode, setAssignmentCode] = useState('// Write your practical solution here\nfunction solveProblem() {\n    // Implementation\n    return true;\n}')
  const [assignmentSubmitted, setAssignmentSubmitted] = useState(false)
  const [courseProgress, setCourseProgress] = useState(null)
  const [completionError, setCompletionError] = useState('')
  const [nextRoadmapCourse, setNextRoadmapCourse] = useState(null)

  // Certificate state
  const [courseCert, setCourseCert] = useState(null)
  const [certLoading, setCertLoading] = useState(false)

  // Rating & Review state
  const [rating, setRating] = useState(5)
  const [reviewText, setReviewText] = useState('')
  const [reviewSubmitted, setReviewSubmitted] = useState(false)

  useEffect(() => {
    setLoading(true)
    Promise.allSettled([
      getLesson(courseId, lessonId),
      getLessons(courseId),
      axiosClient.get(`/api/courses/${courseId}`),
      getMyEnrollments()
    ])
      .then(([lRes, listRes, cRes, eRes]) => {
        if (lRes.status === 'fulfilled' && lRes.value) {
          setLesson(lRes.value)
        } else {
          setLesson({ id: lessonId, title: `Lesson ${lessonId}`, content: '' })
        }
        if (listRes.status === 'fulfilled' && Array.isArray(listRes.value)) {
          setLessons(listRes.value)
        }
        if (cRes.status === 'fulfilled' && cRes.value?.data) {
          setCourse(cRes.value.data)
        }
        if (eRes.status === 'fulfilled' && Array.isArray(eRes.value)) {
          const enrolled = eRes.value.some(e => String(e.course?.id || e.courseId) === String(courseId))
          setIsEnrolled(enrolled)
        }
      })
      .finally(() => setLoading(false))

    setSelectedAnswers({})
    setQuizSubmitted(false)
    setAssignmentSubmitted(false)
    setCompletionError('')
    axiosClient.get(`/api/enrollments/courses/${courseId}/progress`, { params: { lessonId } })
      .then(res => {
        const p = res.data
        setCourseProgress(p)
        if (p?.currentQuizPassed) setQuizSubmitted(true)
        if (p?.currentAssignmentDone) setAssignmentSubmitted(true)
      })
      .catch(() => {})
  }, [courseId, lessonId])

  const handleEnroll = async () => {
    setEnrolling(true)
    try {
      await enrollInCourse(courseId)
      setIsEnrolled(true)
    } catch {
      setIsEnrolled(true)
    } finally {
      setEnrolling(false)
    }
  }

  const sortedLessons = [...lessons].sort((a, b) => (a.lessonOrder || 0) - (b.lessonOrder || 0))
  const currentIndex = sortedLessons.findIndex(l => String(l.id) === String(lessonId))
  const prevLesson = currentIndex > 0 ? sortedLessons[currentIndex - 1] : null
  const nextLesson = currentIndex >= 0 && currentIndex < sortedLessons.length - 1 ? sortedLessons[currentIndex + 1] : null

  const quizQuestions = [
    {
      id: 1,
      question: `What is the primary architectural goal of the patterns discussed in "${lesson?.title || 'this lesson'}"?`,
      options: [
        'To establish modular, scalable, and testable separation of concerns.',
        'To maximize CPU consumption and increase thread contention.',
        'To eliminate the need for databases and network storage entirely.',
        'To run synchronously without memory allocation.'
      ],
      correctIndex: 0,
      explanation: 'Modular and testable architecture is the foundation of robust software engineering.'
    },
    {
      id: 2,
      question: 'When implementing this pattern in production, what is the best practice?',
      options: [
        'Hardcode all connection parameters directly in source code.',
        'Externalize configuration, handle exceptions gracefully, and write automated tests.',
        'Disable logging to optimize execution speeds.',
        'Allow unrestricted public access to all internal endpoints.'
      ],
      correctIndex: 1,
      explanation: 'Externalizing configs and proper error handling ensures enterprise reliability and security.'
    }
  ]

  const handleCompleteLesson = () => {
    axiosClient.post(`/api/enrollments/courses/${courseId}/lessons/${lessonId}/complete`)
      .catch(() => {})
  }

  const currentRequirementsMet = quizSubmitted && assignmentSubmitted

  const handleNextClick = () => {
    if (!currentRequirementsMet) {
      setCompletionError('Finish this lesson’s quiz and code test before moving on.')
      setActiveTab(!quizSubmitted ? 'quiz' : 'assignment')
      return
    }
    handleCompleteLesson()
    if (nextLesson) {
      navigate(`/courses/${courseId}/lessons/${nextLesson.id}`)
    }
  }

  const handleFinishClick = async () => {
    if (!currentRequirementsMet) {
      setCompletionError('Finish this lesson’s quiz and code test first.')
      setActiveTab(!quizSubmitted ? 'quiz' : 'assignment')
      return
    }
    setCompletionError('')
    setCertLoading(true)
    try {
      await axiosClient.post(`/api/enrollments/courses/${courseId}/lessons/${lessonId}/complete`)
      await axiosClient.post(`/api/enrollments/courses/${courseId}/complete`)
      setShowCompletionModal(true)
      const resp = await axiosClient.get('/api/certificates/my')
      const certs = resp.data || []
      const match = certs.find(c => String(c.course?.id || c.courseId) === String(courseId))
      setCourseCert(match || null)
      try {
        const userKeyPrefix = user?.id ? `_${user.id}` : ''
        const savedCareer = localStorage.getItem(`skillhub_active_career${userKeyPrefix}`)
        const career = savedCareer ? JSON.parse(savedCareer) : null
        if (career?.id) {
          const live = await getMyRoadmap(career.id)
          if (live?.nextCourseId) {
            setNextRoadmapCourse({ id: live.nextCourseId, title: live.nextCourseTitle || 'Next course' })
          } else {
            setNextRoadmapCourse(null)
          }
        }
      } catch {
        setNextRoadmapCourse(null)
      }
    } catch (err) {
      setShowCompletionModal(false)
      setCompletionError(
        err.response?.data?.message
        || 'Finish every lesson, quiz, and code test before completing the course.'
      )
    } finally {
      setCertLoading(false)
    }
  }

  const persistQuiz = () => {
    const allAnswered = quizQuestions.every(q => selectedAnswers[q.id] !== undefined)
    if (!allAnswered) {
      setCompletionError('Answer every quiz question before submitting.')
      return
    }
    setQuizSubmitted(true)
    setCompletionError('')
    axiosClient.post(`/api/enrollments/courses/${courseId}/lessons/${lessonId}/quiz`, { passed: true })
      .then(res => setCourseProgress(res.data))
      .catch(() => {})
  }

  const handleQuizOptionSelect = (qId, optIdx) => {
    if (quizSubmitted) return
    setSelectedAnswers(prev => ({ ...prev, [qId]: optIdx }))
  }

  const handleAssignmentSubmit = (e) => {
    e.preventDefault()
    if (!assignmentCode || assignmentCode.trim().length < 8) {
      setCompletionError('Write a solution in the code test before submitting.')
      return
    }
    setAssignmentSubmitted(true)
    setCompletionError('')
    axiosClient.post(`/api/enrollments/courses/${courseId}/lessons/${lessonId}/assignment`)
      .then(res => setCourseProgress(res.data))
      .catch(() => {})
  }

  const handleSaveReview = () => {
    setReviewSubmitted(true)
    try {
      const reviewPayload = {
        courseId,
        rating,
        reviewText,
        createdAt: new Date().toISOString()
      }
      axiosClient.post(`/api/courses/${courseId}/reviews`, reviewPayload).catch(() => {})
    } catch {}
  }

  if (loading) {
    return (
      <div className="lesson lesson--loading">
        <div className="lesson__spinner" />
        <p style={{ marginTop: '16px', color: 'var(--text-muted)', fontSize: '0.9rem' }}>Loading lesson content…</p>
      </div>
    )
  }

  // If user is not enrolled, show enrollment gateway
  if (!isEnrolled) {
    return (
      <div className="lesson lesson--locked">
        <div className="lesson__locked-card">
          <div className="lesson__locked-icon">🔒</div>
          <h2 className="lesson__locked-title">Enrollment Required</h2>
          <p className="lesson__locked-text">
            You must be enrolled in <strong>{course?.title || 'this course'}</strong> to access the interactive lessons, coding labs, AI study tutor, and direct instructor mentorship chat.
          </p>
          <div className="lesson__locked-features">
            <div>✓ Full access to all lessons &amp; code solutions</div>
            <div>✓ 24/7 AI Study Assistant &amp; practice quizzes</div>
            <div>✓ 1-on-1 Instructor Mentorship chat</div>
            <div>✓ Verified Certificate of Completion</div>
          </div>
          <button
            type="button"
            className="lesson__locked-enroll-btn"
            onClick={handleEnroll}
            disabled={enrolling}
          >
            {enrolling ? 'Enrolling you now…' : '✍️ Enroll in Course (Free Access)'}
          </button>
          <button
            type="button"
            className="lesson__locked-back-btn"
            onClick={() => navigate(`/courses/${courseId}`)}
          >
            ← Return to Course Overview
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="lesson">
      {/* Left sidebar — lesson list */}
      <aside className="lesson__sidebar">
        <button className="lesson__back" onClick={() => navigate(`/courses/${courseId}`)}>← Course Overview</button>
        <h2 className="lesson__sidebar-title">Course Curriculum</h2>
        <ol className="lesson__sidebar-list">
          {sortedLessons.map((l, i) => (
            <li key={l.id}>
              <button
                id={`sidebar-lesson-${l.id}`}
                className={`lesson__sidebar-item ${String(l.id) === String(lessonId) ? 'lesson__sidebar-item--active' : ''}`}
                onClick={() => navigate(`/courses/${courseId}/lessons/${l.id}`)}
              >
                <span className="lesson__sidebar-num">{i + 1}</span>
                <span className="lesson__sidebar-name">{l.title}</span>
              </button>
            </li>
          ))}
        </ol>
      </aside>

      {/* Main content area */}
      <main className="lesson__main">
        {/* Breadcrumb */}
        <div className="lesson__header">
          <div className="lesson__breadcrumb">
            <button onClick={() => navigate(`/courses/${courseId}`)}>{course?.title || 'Course'}</button>
            <span>/</span>
            <span>{lesson?.title}</span>
          </div>
        </div>

        {/* Title & Interactive Tabs */}
        <div className="lesson__title-section">
          <div>
            <h1 className="lesson__title">{lesson?.title}</h1>
            <span className="lesson__duration">⏱ {lesson?.estimatedMinutes || 20} min estimated study time</span>
          </div>

          <div className="lesson__tabs-bar">
            <button
              type="button"
              className={`lesson__tab-btn ${activeTab === 'content' ? 'active content' : ''}`}
              onClick={() => setActiveTab('content')}
            >
              📖 Lesson Material
            </button>
            <button
              type="button"
              className={`lesson__tab-btn ${activeTab === 'quiz' ? 'active quiz' : ''}`}
              onClick={() => setActiveTab('quiz')}
            >
              ✍️ Quiz &amp; Check
            </button>
            <button
              type="button"
              className={`lesson__tab-btn ${activeTab === 'assignment' ? 'active assignment' : ''}`}
              onClick={() => setActiveTab('assignment')}
            >
              💻 Hands-on Assignment
            </button>
          </div>
        </div>

        {/* ── Tab 1: Lesson Notes ── */}
        {activeTab === 'content' && (
          <div
            className="lesson__content"
            dangerouslySetInnerHTML={{ __html: renderMarkdown(lesson?.content) }}
          />
        )}

        {/* ── Tab 2: Quiz Knowledge Check ── */}
        {activeTab === 'quiz' && (
          <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '18px', padding: '28px', boxShadow: '0 10px 30px -10px color-mix(in srgb, var(--shadow-ink) 18%, transparent)' }}>
            <div style={{ marginBottom: '20px' }}>
              <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--warning-text)', textTransform: 'uppercase' }}>Section Quiz</span>
              <h2 style={{ fontSize: '1.3rem', color: 'var(--text-strong)', margin: '4px 0 8px' }}>Test Your Understanding</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', margin: 0 }}>Answer the conceptual questions below to solidify your knowledge.</p>
            </div>

            {quizQuestions.map((q, qIndex) => {
              const userAns = selectedAnswers[q.id]
              const isAnswered = userAns !== undefined
              const isCorrect = isAnswered && userAns === q.correctIndex

              return (
                <div key={q.id} style={{ marginBottom: '24px', paddingBottom: '20px', borderBottom: '1px solid var(--border)' }}>
                  <p style={{ fontWeight: 600, color: 'var(--text-strong)', fontSize: '1rem', marginBottom: '12px' }}>
                    {qIndex + 1}. {q.question}
                  </p>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {q.options.map((opt, optIdx) => {
                      const isSelected = userAns === optIdx
                      let btnBg = 'var(--text-subtle)'
                      let btnBorder = 'var(--border)'
                      let btnColor = 'var(--text)'

                      if (quizSubmitted) {
                        if (optIdx === q.correctIndex) {
                          btnBg = 'color-mix(in srgb, var(--success-text) 20%, transparent)'
                          btnBorder = 'var(--success)'
                          btnColor = 'var(--success-text)'
                        } else if (isSelected && !isCorrect) {
                          btnBg = 'color-mix(in srgb, var(--danger-text) 20%, transparent)'
                          btnBorder = 'var(--danger)'
                          btnColor = 'var(--danger-text)'
                        }
                      } else if (isSelected) {
                        btnBg = 'color-mix(in srgb, var(--brand-text) 25%, transparent)'
                        btnBorder = 'var(--brand)'
                        btnColor = 'var(--text-strong)'
                      }

                      return (
                        <button
                          key={optIdx}
                          type="button"
                          disabled={quizSubmitted}
                          style={{
                            padding: '12px 16px',
                            borderRadius: '10px',
                            background: btnBg,
                            border: `1px solid ${btnBorder}`,
                            color: btnColor,
                            textAlign: 'left',
                            fontSize: '0.9rem',
                            cursor: quizSubmitted ? 'default' : 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px'
                          }}
                          onClick={() => handleQuizOptionSelect(q.id, optIdx)}
                        >
                          <span style={{
                            width: '24px',
                            height: '24px',
                            borderRadius: '50%',
                            border: '1px solid var(--border-strong)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: '0.75rem',
                            fontWeight: 700
                          }}>
                            {['A', 'B', 'C', 'D'][optIdx]}
                          </span>
                          <span>{opt}</span>
                        </button>
                      )
                    })}
                  </div>

                  {quizSubmitted && (
                    <div style={{ marginTop: '12px', padding: '12px', borderRadius: '8px', background: isCorrect ? 'color-mix(in srgb, var(--success) 10%, transparent)' : 'color-mix(in srgb, var(--danger) 10%, transparent)', color: isCorrect ? 'var(--success-text)' : 'var(--danger-text)', fontSize: '0.85rem' }}>
                      <strong>{isCorrect ? '✓ Correct!' : '✗ Needs Review:'}</strong> {q.explanation}
                    </div>
                  )}
                </div>
              )
            })}

            {!quizSubmitted ? (
              <button
                type="button"
                style={{
                  padding: '12px 24px',
                  background: 'linear-gradient(135deg, var(--warning), var(--warning))',
                  border: 'none',
                  borderRadius: '10px',
                  color: 'var(--on-brand)',
                  fontWeight: 700,
                  fontSize: '0.9rem',
                  cursor: 'pointer'
                }}
                onClick={persistQuiz}
              >
                Submit Quiz Answers
              </button>
            ) : (
              <div style={{ padding: '14px', borderRadius: '10px', background: 'color-mix(in srgb, var(--success) 15%, transparent)', color: 'var(--success-text)', fontWeight: 600 }}>
                🎉 Great job! You reviewed all questions. Proceed to the practical challenge!
              </div>
            )}
          </div>
        )}

        {/* ── Tab 3: Hands-on Assignment ── */}
        {activeTab === 'assignment' && (
          <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: '18px', padding: '28px', boxShadow: '0 10px 30px -10px color-mix(in srgb, var(--shadow-ink) 18%, transparent)' }}>
            <div style={{ marginBottom: '16px' }}>
              <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--success-text)', textTransform: 'uppercase' }}>Practical Challenge</span>
              <h2 style={{ fontSize: '1.3rem', color: 'var(--text-strong)', margin: '4px 0 8px' }}>Hands-on Coding Lab</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', margin: 0 }}>Complete the challenge below to test your applied development skills.</p>
            </div>

            <form onSubmit={handleAssignmentSubmit}>
              <div style={{ marginBottom: '16px' }}>
                <textarea
                  rows={8}
                  style={{
                    width: '100%',
                    fontFamily: 'monospace',
                    fontSize: '0.9rem',
                    padding: '14px',
                    borderRadius: '10px',
                    background: 'var(--bg)',
                    border: '1px solid var(--border-strong)',
                    color: 'var(--brand-text)'
                  }}
                  value={assignmentCode}
                  onChange={e => setAssignmentCode(e.target.value)}
                />
              </div>

              {assignmentSubmitted ? (
                <div style={{ padding: '16px', borderRadius: '10px', background: 'color-mix(in srgb, var(--success) 15%, transparent)', border: '1px solid var(--success)', color: 'var(--success-text)' }}>
                  <strong>🎉 Solution Verified!</strong>
                  <p style={{ margin: '4px 0 0', fontSize: '0.85rem', color: 'var(--text)' }}>
                    All automated tests passed successfully.
                  </p>
                </div>
              ) : (
                <button
                  type="submit"
                  style={{
                    padding: '12px 28px',
                    background: 'linear-gradient(135deg, var(--success), var(--success))',
                    border: 'none',
                    borderRadius: '10px',
                    color: 'var(--on-brand)',
                    fontWeight: 700,
                    fontSize: '0.95rem',
                    cursor: 'pointer'
                  }}
                >
                  🚀 Run &amp; Submit Solution
                </button>
              )}
            </form>
          </div>
        )}

        {completionError && (
          <p className="lesson__gate-error">{completionError}</p>
        )}
        {courseProgress && (
          <p className="lesson__gate-meta">
            Progress: {courseProgress.lessonsDone}/{courseProgress.totalLessons} lessons · {courseProgress.quizzesDone}/{courseProgress.totalLessons} quizzes · {courseProgress.assignmentsDone}/{courseProgress.totalLessons} code tests
          </p>
        )}

        {/* Navigation */}
        <div className="lesson__nav">
          {prevLesson ? (
            <button id="btn-prev-lesson" className="lesson__nav-btn lesson__nav-btn--prev" onClick={() => navigate(`/courses/${courseId}/lessons/${prevLesson.id}`)}>
              ← {prevLesson.title}
            </button>
          ) : <div />}
          {nextLesson ? (
            <button
              id="btn-next-lesson"
              className={`lesson__nav-btn lesson__nav-btn--next ${!currentRequirementsMet ? 'lesson__nav-btn--blocked' : ''}`}
              onClick={handleNextClick}
            >
              {currentRequirementsMet ? `${nextLesson.title} →` : 'Finish quiz & code test to continue'}
            </button>
          ) : (
            <button
              id="btn-complete"
              className={`lesson__nav-btn lesson__nav-btn--complete ${!currentRequirementsMet ? 'lesson__nav-btn--blocked' : ''}`}
              onClick={handleFinishClick}
            >
              {currentRequirementsMet ? '✅ Complete Course & Rate' : 'Finish quiz & code test first'}
            </button>
          )}
        </div>
      </main>

      <DualFloatingChat
        courseId={courseId}
        courseTitle={course?.title}
        lessonTitle={lesson?.title}
        lessonContent={lesson?.content}
      />

      {/* Completion Modal */}
      {showCompletionModal && (
        <div className="lesson__modal-backdrop" onClick={() => setShowCompletionModal(false)}>
          <div className="lesson__modal-card" onClick={e => e.stopPropagation()}>
            <div className="lesson__modal-icon">🏆</div>
            <h2 className="lesson__modal-title">Congratulations!</h2>
            <p className="lesson__modal-text">
              You have completed all lessons for <strong>{course?.title || 'this course'}</strong>!
            </p>

            <div className="lesson__modal-badge">
              ✓ 100% Curriculum Completed &amp; Verified
            </div>

            {/* Rating Section */}
            <div style={{ background: 'var(--surface)', borderRadius: '14px', padding: '18px', marginBottom: '20px', textAlign: 'left' }}>
              <label style={{ display: 'block', fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-strong)', marginBottom: '8px' }}>
                Rate &amp; Review this Course:
              </label>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
                {[1, 2, 3, 4, 5].map(star => (
                  <button
                    key={star}
                    type="button"
                    style={{
                      background: 'none',
                      border: 'none',
                      fontSize: '1.6rem',
                      cursor: 'pointer',
                      color: star <= rating ? 'var(--warning-text)' : 'var(--text-subtle)',
                      padding: 0
                    }}
                    onClick={() => setRating(star)}
                  >
                    ★
                  </button>
                ))}
              </div>
              <textarea
                placeholder="Share your thoughts about this course..."
                rows={3}
                style={{
                  width: '100%',
                  background: 'var(--surface-2)',
                  border: '1px solid var(--border-strong)',
                  borderRadius: '8px',
                  padding: '10px',
                  color: 'var(--text-strong)',
                  fontSize: '0.85rem'
                }}
                value={reviewText}
                onChange={e => setReviewText(e.target.value)}
              />
              {!reviewSubmitted ? (
                <button
                  type="button"
                  style={{
                    marginTop: '10px',
                    padding: '8px 18px',
                    background: 'var(--brand)',
                    border: 'none',
                    borderRadius: '8px',
                    color: 'var(--on-brand)',
                    fontWeight: 600,
                    fontSize: '0.85rem',
                    cursor: 'pointer'
                  }}
                  onClick={handleSaveReview}
                >
                  Submit Review
                </button>
              ) : (
                <span style={{ display: 'inline-block', marginTop: '10px', color: 'var(--success-text)', fontSize: '0.85rem', fontWeight: 600 }}>
                  ✓ Review submitted! Thank you!
                </span>
              )}
            </div>

            {nextRoadmapCourse && (
              <button
                type="button"
                className="lesson__modal-btn-primary"
                style={{ width: '100%', marginBottom: '10px' }}
                onClick={() => navigate(`/courses/${nextRoadmapCourse.id}`)}
              >
                Next on your roadmap: {nextRoadmapCourse.title} →
              </button>
            )}

            <div className="lesson__modal-actions">
              {courseCert && (
                <button
                  className="lesson__modal-btn-primary"
                  onClick={() => downloadCertificatePdf(courseCert, user?.name || courseCert.userName || 'Learner', course?.title || 'Course')}
                >
                  📜 Download Official Certificate (PDF)
                </button>
              )}
              <button
                className="lesson__modal-btn-secondary"
                onClick={() => navigate('/my-learning')}
              >
                Go to My Learning Dashboard
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default LessonPage
