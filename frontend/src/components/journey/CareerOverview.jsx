import { ArrowLeft, ListChecks, Route } from 'lucide-react'
import { getCareerById } from '../../services/careerService'
import { LEVEL_NAMES } from '../../utils/labels'
import StateMessage from '../StateMessage'
import useLoad from './useLoad'

export default function CareerOverview({ careerId, hasRoadmap, onBack, onCheckSkills, onBuild, onOpenRoadmap, busy }) {
  const career = useLoad(() => getCareerById(careerId), `career-${careerId}`, 'This career could not be loaded.')

  if (career.loading) return <StateMessage kind="loading" title="Loading career" />
  if (career.error) {
    return (
      <StateMessage
        kind="error"
        title="Career did not load"
        action={<button type="button" className="btn btn--primary" onClick={career.retry}>Try again</button>}
      >
        {career.error}
      </StateMessage>
    )
  }

  const { name, description, icon, category, responsibilities, requiredSkills = [] } = career.data
  const duties = (responsibilities || '').split(/[;·]/).map((d) => d.trim()).filter(Boolean)
  const skills = [...requiredSkills].sort((a, b) => (b.importance || 0) - (a.importance || 0))

  return (
    <section className="journey__section overview">
      <button type="button" className="btn btn--ghost btn--sm journey__back" onClick={onBack}>
        <ArrowLeft size={16} aria-hidden="true" /> All careers
      </button>

      <div className="overview__layout">
        <div className="overview__intro">
          <span className="overview__icon" aria-hidden="true">{icon}</span>
          <h1>{name}</h1>
          <span className="chip">{category}</span>
          <p>{description}</p>
          {duties.length > 0 && (
            <ul className="overview__duties">
              {duties.map((duty) => <li key={duty}>{duty}</li>)}
            </ul>
          )}

          <div className="overview__actions">
            {hasRoadmap && (
              <button type="button" className="btn btn--primary btn--lg" onClick={onOpenRoadmap}>
                <Route size={18} aria-hidden="true" /> Open my roadmap
              </button>
            )}
            <button
              type="button"
              className={`btn btn--lg ${hasRoadmap ? 'btn--secondary' : 'btn--primary'}`}
              onClick={onCheckSkills}
              disabled={busy}
            >
              <ListChecks size={18} aria-hidden="true" /> Check my skills first
            </button>
            {!hasRoadmap && (
              <button type="button" className="btn btn--secondary btn--lg" onClick={onBuild} disabled={busy}>
                <Route size={18} aria-hidden="true" /> Build roadmap now
              </button>
            )}
          </div>
          <p className="overview__note">
            The skill check takes a few minutes and lets the roadmap skip what you already know.
          </p>
        </div>

        <div className="card overview__skills">
          <h2>What this role asks for</h2>
          <ul>
            {skills.map((skill) => (
              <li key={skill.skillId}>
                <span>{skill.skillName}</span>
                <span className="dots" aria-hidden="true">
                  {[1, 2, 3, 4, 5].map((n) => (
                    <i key={n} className={n <= skill.requiredLevel ? 'is-on' : ''} />
                  ))}
                </span>
                <small>{LEVEL_NAMES[skill.requiredLevel]}</small>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}
