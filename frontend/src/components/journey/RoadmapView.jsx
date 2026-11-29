import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Check, ChevronDown, Compass, ListChecks, Lock, RefreshCw, Trophy } from 'lucide-react'
import { titleCase } from '../../utils/labels'
import StateMessage from '../StateMessage'

const STATUS = {
  COMPLETED: { label: 'Done', chip: 'chip--success', action: 'Review course' },
  IN_PROGRESS: { label: 'In progress', chip: 'chip--brand', action: 'Continue course' },
  AVAILABLE: { label: 'Ready', chip: 'chip--brand', action: 'Start course' },
  LOCKED: { label: 'Locked', chip: '', action: 'Preview course' },
}

const meta = (item) => [
  titleCase(item.courseDifficulty),
  item.courseDurationHours ? `${item.courseDurationHours} hours` : null,
].filter(Boolean).join(', ')

function ProgressRing({ value }) {
  const length = 2 * Math.PI * 52
  return (
    <div className="ring" role="img" aria-label={`${value}% of required courses done`}>
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="52" className="ring__track" />
        <circle
          cx="60" cy="60" r="52"
          className="ring__value"
          strokeDasharray={length}
          strokeDashoffset={length * (1 - value / 100)}
        />
      </svg>
      <strong>{value}%</strong>
    </div>
  )
}

function Station({ item, number, current, open, onToggle }) {
  const status = STATUS[item.status] || STATUS.AVAILABLE
  const state = item.status.toLowerCase()
  const panelId = `station-${item.courseId}`

  return (
    <li className={`station station--${state}${current ? ' station--current' : ''}`}>
      <span className="station__marker" aria-hidden="true">
        {item.status === 'COMPLETED' ? <Check size={18} />
          : item.status === 'LOCKED' ? <Lock size={15} />
            : number}
      </span>
      <div className="station__card">
        <button type="button" className="station__head" aria-expanded={open} aria-controls={panelId} onClick={onToggle}>
          <span className="station__title">
            {current && <span className="chip chip--highlight">You are here</span>}
            <strong>{item.courseTitle}</strong>
            <small>{meta(item)}</small>
          </span>
          {!current && <span className={`chip ${status.chip}`}>{status.label}</span>}
          <ChevronDown size={18} className="station__chevron" aria-hidden="true" />
        </button>

        {open && (
          <div className="station__panel" id={panelId}>
            <p className="station__why">{item.lockedReason || item.reason}</p>
            {item.courseDescription && <p>{item.courseDescription}</p>}
            <div className="station__skills">
              {(item.skills || []).map((skill) => <span key={skill} className="chip">{skill}</span>)}
            </div>
            {item.status === 'IN_PROGRESS' && (
              <div className="station__progress">
                <div className="meter"><span style={{ width: `${item.progress}%` }} /></div>
                <small>{item.progress}% done</small>
              </div>
            )}
            <Link
              to={`/courses/${item.courseId}`}
              className={`btn ${item.status === 'LOCKED' ? 'btn--secondary' : 'btn--primary'}`}
            >
              {status.action}
            </Link>
          </div>
        )}
      </div>
    </li>
  )
}

function CourseList({ items }) {
  return (
    <ul className="extras__list">
      {items.map((item) => (
        <li key={item.courseId}>
          <Link to={`/courses/${item.courseId}`}>
            <strong>{item.courseTitle}</strong>
            <small>{item.reason}</small>
          </Link>
        </li>
      ))}
    </ul>
  )
}

export default function RoadmapView({ roadmap, summaries, busy, onSwitchTrack, onRebuild, onCheckSkills, onOpenRoadmap, onNewCareer }) {
  const items = roadmap.items || []
  const required = items.filter((i) => i.requirement === 'REQUIRED')
  const covered = items.filter((i) => i.requirement === 'ALREADY_HAVE')
  const optional = items.filter((i) => i.requirement === 'CHOICE')
  const done = required.filter((i) => i.status === 'COMPLETED').length
  const hoursLeft = required
    .filter((i) => i.status !== 'COMPLETED')
    .reduce((sum, i) => sum + (i.courseDurationHours || 0), 0)

  // undefined means "follow the next course"; null means the learner closed everything.
  const [openId, setOpenId] = useState(undefined)
  const expanded = openId === undefined ? roadmap.nextCourseId : openId

  const summary = required.length === 0
    ? 'You already cover every course on this path.'
    : done === required.length
      ? 'Every required course is done.'
      : `${done} of ${required.length} required courses done, about ${hoursLeft} hours left.`

  return (
    <section className="roadmap">
      <header className="roadmap__header">
        <div>
          <h1>{roadmap.careerName}</h1>
          <p>{summary}</p>
        </div>

        {roadmap.tracks?.length > 1 && (
          <div className="roadmap__tracks">
            <span id="track-label">Your track</span>
            <div className="segmented" role="group" aria-labelledby="track-label">
              {roadmap.tracks.map((track) => (
                <button
                  key={track}
                  type="button"
                  aria-pressed={track === roadmap.selectedTrack}
                  disabled={busy}
                  onClick={() => track !== roadmap.selectedTrack && onSwitchTrack(track)}
                >
                  {track}
                </button>
              ))}
            </div>
          </div>
        )}
      </header>

      <div className="roadmap__layout">
        <aside className="roadmap__side">
          <div className="card roadmap__panel">
            <ProgressRing value={roadmap.progress} />
            {roadmap.nextCourseId ? (
              <>
                <p>Next: <strong>{roadmap.nextCourseTitle}</strong></p>
                <Link to={`/courses/${roadmap.nextCourseId}`} className="btn btn--primary">Go to course</Link>
              </>
            ) : (
              <p>Nothing left to start. Nice work.</p>
            )}
          </div>

          <div className="roadmap__links">
            <button type="button" className="btn btn--secondary btn--sm" onClick={onCheckSkills}>
              <ListChecks size={16} aria-hidden="true" /> Check my skills
            </button>
            <button type="button" className="btn btn--secondary btn--sm" onClick={onRebuild} disabled={busy}>
              <RefreshCw size={16} aria-hidden="true" /> Rebuild roadmap
            </button>
            <button type="button" className="btn btn--ghost btn--sm" onClick={onNewCareer}>
              <Compass size={16} aria-hidden="true" /> Add or change career
            </button>
          </div>

          {summaries.length > 1 && (
            <div className="roadmap__saved">
              <h2>Your roadmaps</h2>
              {summaries.map((s) => (
                <button
                  key={s.careerId}
                  type="button"
                  aria-pressed={s.careerId === roadmap.careerId}
                  onClick={() => onOpenRoadmap(s.careerId)}
                >
                  <strong>{s.careerName}</strong>
                  <small>{s.completedCount} of {s.totalCount} done</small>
                </button>
              ))}
            </div>
          )}
        </aside>

        <div className="roadmap__main">
          {items.length === 0 ? (
            <StateMessage title="No courses for this career yet">
              Rebuild the roadmap once courses have been published.
            </StateMessage>
          ) : (
            <ol className="route">
              {required.map((item, i) => (
                <Station
                  key={item.courseId}
                  item={item}
                  number={i + 1}
                  current={item.courseId === roadmap.nextCourseId}
                  open={expanded === item.courseId}
                  onToggle={() => setOpenId(expanded === item.courseId ? null : item.courseId)}
                />
              ))}
              <li className={`station station--finish${roadmap.progress === 100 ? ' station--completed' : ''}`}>
                <span className="station__marker" aria-hidden="true"><Trophy size={18} /></span>
                <div className="station__card station__card--finish">
                  <strong>Ready for {roadmap.careerName}</strong>
                </div>
              </li>
            </ol>
          )}

          {roadmap.uncoveredSkills?.length > 0 && (
            <p className="notice notice--warning">
              <Compass size={18} aria-hidden="true" />
              <span>
                No course teaches {roadmap.uncoveredSkills.join(', ')} yet. Plan to learn it outside SkillHub
                or ask in Skill Exchange.
              </span>
            </p>
          )}

          {covered.length > 0 && (
            <details className="extras">
              <summary>Skipped because you already know it ({covered.length})</summary>
              <CourseList items={covered} />
            </details>
          )}

          {optional.length > 0 && (
            <details className="extras">
              <summary>Courses on other tracks ({optional.length})</summary>
              <CourseList items={optional} />
            </details>
          )}
        </div>
      </div>
    </section>
  )
}
