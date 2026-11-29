import { Link, Navigate } from 'react-router-dom'
import { Award, BookOpen, Handshake, MessageSquare, Route } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { getMyEnrollments } from '../services/enrollmentService'
import { getMyRoadmap, listRoadmaps } from '../services/roadmapService'
import { pickRoadmap } from '../utils/activeCareer'
import StateMessage from './StateMessage'
import useLoad from './journey/useLoad'
import './Dashboard.css'

const SHORTCUTS = [
    { to: '/courses', icon: BookOpen, title: 'Browse courses', text: 'Everything in the catalogue, by skill and level.' },
    { to: '/skill-exchange', icon: Handshake, title: 'Skill Exchange', text: 'Join a project or find teammates for yours.' },
    { to: '/chat', icon: MessageSquare, title: 'Messages', text: 'Ask your instructors a question.' },
    { to: '/my-certificates', icon: Award, title: 'Certificates', text: 'Download proof of the courses you finished.' },
]

async function loadDashboard(userId) {
    const [enrollments, summaries] = await Promise.all([getMyEnrollments(), listRoadmaps()])
    const active = pickRoadmap(summaries, userId)
    const roadmap = active ? await getMyRoadmap(active.careerId) : null
    return { enrollments: Array.isArray(enrollments) ? enrollments : [], roadmap }
}

/** A short horizontal slice of the route around the learner's current course. */
function MiniRoute({ roadmap }) {
    const required = roadmap.items.filter((i) => i.requirement === 'REQUIRED')
    const here = Math.max(0, required.findIndex((i) => i.courseId === roadmap.nextCourseId))
    const start = Math.max(0, Math.min(here - 1, required.length - 4))
    const visible = required.slice(start, start + 4)

    return (
        <ol className="mini-route">
            {visible.map((item) => {
                const state = item.courseId === roadmap.nextCourseId ? 'here' : item.status.toLowerCase()
                return (
                    <li key={item.courseId} className={`mini-route__stop mini-route__stop--${state}`}>
                        <span aria-hidden="true" />
                        <small>{item.courseTitle}</small>
                    </li>
                )
            })}
        </ol>
    )
}

export default function Dashboard() {
    const { user } = useAuth()
    const data = useLoad(() => loadDashboard(user?.id), `dashboard-${user?.id}`, 'Your dashboard could not be loaded.')

    if (user?.role === 'ROLE_INSTRUCTOR') return <Navigate to="/instructor/dashboard" replace />
    if (user?.role === 'ROLE_ADMIN') return <Navigate to="/admin" replace />

    const firstName = user?.name?.split(' ')[0] || 'there'

    if (data.loading) return <main className="dash"><StateMessage kind="loading" title="Loading your dashboard" /></main>
    if (data.error) {
        return (
            <main className="dash">
                <StateMessage
                    kind="error"
                    title="Dashboard did not load"
                    action={<button type="button" className="btn btn--primary" onClick={data.retry}>Try again</button>}
                >
                    {data.error}
                </StateMessage>
            </main>
        )
    }

    const { enrollments, roadmap } = data.data
    const unfinished = enrollments
        .filter((e) => !e.completed)
        .sort((a, b) => (b.progressPercentage || 0) - (a.progressPercentage || 0))
    const completed = enrollments.length - unfinished.length

    return (
        <main className="dash">
            <header className="dash__header">
                <h1>Hello, {firstName}</h1>
                <p>
                    {enrollments.length === 0
                        ? 'You have not started a course yet.'
                        : `${unfinished.length} course${unfinished.length === 1 ? '' : 's'} in progress, ${completed} finished.`}
                </p>
            </header>

            <section className="dash__route" aria-labelledby="route-title">
                {roadmap?.items?.length ? (
                    <>
                        <div className="dash__route-head">
                            <div>
                                <h2 id="route-title">{roadmap.careerName}</h2>
                                <p>
                                    {roadmap.nextCourseTitle
                                        ? `Next up: ${roadmap.nextCourseTitle}`
                                        : 'Every required course is done.'}
                                </p>
                            </div>
                            <strong className="dash__percent">{roadmap.progress}%</strong>
                        </div>
                        <MiniRoute roadmap={roadmap} />
                        <div className="dash__route-actions">
                            {roadmap.nextCourseId && (
                                <Link className="btn dash__btn-solid" to={`/courses/${roadmap.nextCourseId}`}>
                                    Continue learning
                                </Link>
                            )}
                            <Link className="btn dash__btn-line" to={`/roadmap?careerId=${roadmap.careerId}`}>
                                Open roadmap
                            </Link>
                        </div>
                    </>
                ) : (
                    <>
                        <h2 id="route-title">Pick a destination</h2>
                        <p>Choose a career and get a course-by-course route to it.</p>
                        <div className="dash__route-actions">
                            <Link className="btn dash__btn-solid" to="/roadmap?view=start">
                                <Route size={18} aria-hidden="true" /> Build my roadmap
                            </Link>
                        </div>
                    </>
                )}
            </section>

            {unfinished.length > 0 && (
                <section className="dash__section">
                    <h2>Pick up where you left off</h2>
                    <ul className="dash__courses">
                        {unfinished.slice(0, 3).map((e) => (
                            <li key={e.id}>
                                <Link to={`/courses/${e.course?.id}`} className="card dash__course">
                                    <strong>{e.course?.title}</strong>
                                    <span className="meter"><span style={{ width: `${e.progressPercentage || 0}%` }} /></span>
                                    <small>{e.progressPercentage || 0}% done</small>
                                </Link>
                            </li>
                        ))}
                    </ul>
                </section>
            )}

            <section className="dash__section">
                <h2>Elsewhere on SkillHub</h2>
                <ul className="dash__shortcuts">
                    {SHORTCUTS.map(({ to, icon: Icon, title, text }) => (
                        <li key={to}>
                            <Link to={to}>
                                <Icon size={22} aria-hidden="true" />
                                <span>
                                    <strong>{title}</strong>
                                    <small>{text}</small>
                                </span>
                            </Link>
                        </li>
                    ))}
                </ul>
            </section>
        </main>
    )
}
