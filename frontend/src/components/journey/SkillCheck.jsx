import { useState } from 'react'
import { Check, Route } from 'lucide-react'
import { getAssessmentQuestions, submitAssessment } from '../../services/assessmentService'
import { getCareerById } from '../../services/careerService'
import { errorMessage, LEVEL_NAMES } from '../../utils/labels'
import StateMessage from '../StateMessage'
import QuestionFlow from './QuestionFlow'
import useLoad from './useLoad'

function parseOptions(json) {
  try {
    return JSON.parse(json) || []
  } catch {
    return []
  }
}

// Self-rating options carry { value, label }; knowledge options carry { optionKey, text }.
const toFlowQuestion = (q) => ({
  id: q.id,
  text: q.question,
  tag: q.skillName,
  options: parseOptions(q.optionsJson).map((option) => (
    option.optionKey
      ? { value: String(option.optionKey), label: option.text }
      : { value: String(option.value), label: option.label, description: option.description }
  )),
})

/** Career skill quiz, then a clear picture of where the learner stands. */
export default function SkillCheck({ careerId, onExit, onBuild, busy }) {
  const loaded = useLoad(
    () => Promise.all([getCareerById(careerId), getAssessmentQuestions(careerId)]),
    `check-${careerId}`,
    'The skill check could not be loaded.',
  )
  const [result, setResult] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  const submit = async (answers) => {
    setSaving(true)
    setError(null)
    try {
      setResult(await submitAssessment(careerId, answers))
    } catch (err) {
      setError(errorMessage(err, 'Your answers were not saved. Try again.'))
    } finally {
      setSaving(false)
    }
  }

  if (loaded.loading) return <StateMessage kind="loading" title="Preparing your skill check" />
  if (loaded.error) {
    return (
      <StateMessage
        kind="error"
        title="Skill check did not load"
        action={<button type="button" className="btn btn--primary" onClick={loaded.retry}>Try again</button>}
      >
        {loaded.error}
      </StateMessage>
    )
  }

  const [career, rawQuestions] = loaded.data
  const questions = (rawQuestions || []).map(toFlowQuestion).filter((q) => q.options.length)

  if (!questions.length) {
    return (
      <StateMessage
        title="No questions for this career yet"
        action={<button type="button" className="btn btn--primary" onClick={onBuild} disabled={busy}>Build roadmap</button>}
      >
        Your roadmap can still be built from the skills we already know about.
      </StateMessage>
    )
  }

  if (!result) {
    return (
      <QuestionFlow
        title={`${career.name} skill check`}
        questions={questions}
        onSubmit={submit}
        onExit={onExit}
        submitLabel="See my results"
        busy={saving}
        error={error}
      />
    )
  }

  const measured = new Map(result.skillResults.map((s) => [s.skillId, s.level]))
  const rows = [...(career.requiredSkills || [])]
    .sort((a, b) => (b.importance || 0) - (a.importance || 0))
    .map((skill) => ({ ...skill, level: measured.get(skill.skillId) }))
  const met = rows.filter((r) => r.level !== undefined && r.level >= r.requiredLevel).length

  return (
    <section className="journey__section">
      <header className="journey__heading">
        <h1>You already meet {met} of {rows.length} skills</h1>
        <p>
          You scored {Math.round(result.overallScore)}% on this check. The marker shows the level the role needs.
          Skills marked not checked were not part of these questions.
        </p>
      </header>

      <ul className="card gap">
        {rows.map((row) => {
          const done = row.level !== undefined && row.level >= row.requiredLevel
          return (
            <li key={row.skillId} className={done ? 'is-met' : ''}>
              <span className="gap__name">
                {row.skillName}
                {done && <Check size={16} aria-label="Level met" />}
              </span>
              <span className="gap__bar" aria-hidden="true">
                <span style={{ width: `${((row.level || 0) / 5) * 100}%` }} />
                <i style={{ left: `${(row.requiredLevel / 5) * 100}%` }} />
              </span>
              <small>
                {row.level === undefined ? 'Not checked' : LEVEL_NAMES[row.level]}, needs {LEVEL_NAMES[row.requiredLevel].toLowerCase()}
              </small>
            </li>
          )
        })}
      </ul>

      <div className="journey__actions">
        <button type="button" className="btn btn--primary btn--lg" onClick={onBuild} disabled={busy}>
          <Route size={18} aria-hidden="true" /> Build my roadmap
        </button>
        <button type="button" className="btn btn--ghost" onClick={() => setResult(null)}>
          Retake the check
        </button>
      </div>
    </section>
  )
}
