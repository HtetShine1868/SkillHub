import { Link, Navigate, useSearchParams } from 'react-router-dom'
import { Check } from 'lucide-react'
import { getMyEnrollments } from '../services/enrollmentService'
import StateMessage from '../components/StateMessage'
import useLoad from '../components/journey/useLoad'
import './MyLearningPage.css'

const FILTERS = [
  { key: 'in_progress', label: 'In progress', match: (e) => !e.completed },
  { key: 'completed', label: 'Completed', match: (e) => e.completed },
  { key: 'all', label: 'All', match: () => true },
]

export default function MyLearningPage() {
  const [params, setParams] = useSearchParams()
  const enrollments = useLoad(getMyEnrollments, 'my-learning', 'Your courses could not be loaded.')

  if (params.get('tab') === 'roadmap') return <Navigate to="/roadmap" replace />

  const requested = params.get('filter')
  const list = Array.isArray(enrollments.data) ? enrollments.data : []
  // Land on a tab that has something in it.
  const fallback = list.some((e) => !e.completed) ? 'in_progress' : 'all'
  const filter = FILTERS.find((f) => f.key === requested) || FILTERS.find((f) => f.key === fallback)
  const visible = list
    .filter(filter.match)
    .sort((a, b) => (b.progressPercentage || 0) - (a.progressPercentage || 0))

  let body
  if (enrollments.loading) {
    body = <StateMessage kind="loading" title="Loading your courses" />
  } else if (enrollments.error) {
    body = (
      <StateMessage
        kind="error"
        title="Courses did not load"
        action={<button type="button" className="btn btn--primary" onClick={enrollments.retry}>Try again</button>}
      >
        {enrollments.error}
      </StateMessage>
    )
  } else if (visible.length === 0) {
    body = (
      <StateMessage
        title={list.length ? 'Nothing here yet' : 'No courses yet'}
        action={<Link to="/courses" className="btn btn--primary">Browse courses</Link>}
      >
        {list.length ? 'Try another filter.' : 'Enrol in a course and it will show up here.'}
      </StateMessage>
    )
  } else {
    body = (
      <ul className="mylearn__list">
        {visible.map((e) => {
          const progress = e.progressPercentage || 0
          return (
            <li key={e.id} className="card mylearn__course">
              <span className="chip">{e.course?.category}</span>
              <h2>{e.course?.title}</h2>
              <div className={`meter${e.completed ? ' mylearn__meter--done' : ''}`}>
                <span style={{ width: `${progress}%` }} />
              </div>
              <small>
                {e.completed ? <><Check size={14} aria-hidden="true" /> Completed</> : `${progress}% done`}
              </small>
              <Link
                to={`/courses/${e.course?.id}`}
                className={`btn btn--sm ${e.completed ? 'btn--secondary' : 'btn--primary'}`}
              >
                {e.completed ? 'Review course' : 'Continue course'}
              </Link>
            </li>
          )
        })}
      </ul>
    )
  }

  return (
    <main className="mylearn">
      <header className="mylearn__header">
        <div>
          <h1>My learning</h1>
          <p>Courses you have enrolled in.</p>
        </div>
        <Link to="/roadmap" className="btn btn--secondary">Open my roadmap</Link>
      </header>

      <div className="mylearn__filters" role="group" aria-label="Filter courses">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            type="button"
            aria-pressed={f.key === filter.key}
            onClick={() => setParams({ filter: f.key })}
          >
            {f.label} ({list.filter(f.match).length})
          </button>
        ))}
      </div>

      {body}
    </main>
  )
}
