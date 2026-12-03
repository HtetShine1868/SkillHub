import { useState } from 'react'
import { getDiscoveryQuestions, submitDiscoveryAnswers } from '../../services/careerService'
import { errorMessage } from '../../utils/labels'
import StateMessage from '../StateMessage'
import QuestionFlow from './QuestionFlow'
import useLoad from './useLoad'

const toFlowQuestion = (q) => ({
  id: q.id,
  text: q.question,
  tag: q.section,
  options: (q.options || []).map((option, index) => ({
    value: index,
    label: option.label,
    description: option.description,
  })),
})

/** Interest quiz followed by the careers that match best. */
export default function DiscoverView({ onExit, onOpenCareer, onBrowse }) {
  const questions = useLoad(getDiscoveryQuestions, 'discovery', 'The questions could not be loaded.')
  const [matches, setMatches] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  const submit = async (answers) => {
    setBusy(true)
    setError(null)
    try {
      const response = await submitDiscoveryAnswers(answers)
      setMatches(response.topCareers || [])
    } catch (err) {
      setError(errorMessage(err, 'Your matches could not be calculated. Try again.'))
    } finally {
      setBusy(false)
    }
  }

  if (questions.loading) return <StateMessage kind="loading" title="Loading questions" />

  if (questions.error || !questions.data?.length) {
    return (
      <StateMessage
        kind={questions.error ? 'error' : 'empty'}
        title={questions.error ? 'Questions did not load' : 'No questions yet'}
        action={<button type="button" className="btn btn--primary" onClick={questions.error ? questions.retry : onBrowse}>
          {questions.error ? 'Try again' : 'Browse careers'}
        </button>}
      >
        {questions.error || 'You can still pick a career from the list.'}
      </StateMessage>
    )
  }

  if (!matches) {
    return (
      <QuestionFlow
        title="Find your career"
        questions={questions.data.map(toFlowQuestion)}
        onSubmit={submit}
        onExit={onExit}
        submitLabel="Show my matches"
        busy={busy}
        error={error}
      />
    )
  }

  return (
    <section className="journey__section">
      <header className="journey__heading">
        <h1>Careers that fit your answers</h1>
        <p>Open one to see what it asks for and build a roadmap.</p>
      </header>

      <ol className="matches">
        {matches.slice(0, 5).map((match, i) => (
          <li key={match.careerId}>
            <button
              type="button"
              className={`match${i === 0 ? ' match--top' : ''}`}
              onClick={() => onOpenCareer(match.careerId)}
              style={{ '--delay': `${i * 70}ms` }}
            >
              <span className="match__icon" aria-hidden="true">{match.careerIcon}</span>
              <span className="match__body">
                <strong>{match.careerName}</strong>
                <small>{match.careerDescription}</small>
                <span className="meter" aria-hidden="true">
                  <span style={{ width: `${match.matchPercentage}%` }} />
                </span>
              </span>
              <span className="match__score">{Math.round(match.matchPercentage)}%</span>
            </button>
          </li>
        ))}
      </ol>

      <div className="journey__actions">
        <button type="button" className="btn btn--secondary" onClick={() => setMatches(null)}>
          Answer again
        </button>
        <button type="button" className="btn btn--ghost" onClick={onBrowse}>
          See all careers
        </button>
      </div>
    </section>
  )
}
