import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, ArrowRight, Check, Clock } from 'lucide-react'

const SECONDS_PER_QUESTION = 12

/**
 * One question at a time. Number keys choose, Enter continues.
 * questions: [{ id, text, tag, options: [{ value, label, description, muted }], skipIf?(answers) }]
 * Questions that share a tag form a group ("Part 2 of 4", "Skill 3 of 5").
 * intro: { heading, lead, points: string[], startLabel } shows a short welcome first.
 */
export default function QuestionFlow({
  title, questions: allQuestions, onSubmit, onExit, submitLabel, busy, error, intro, groupLabel = 'Part',
}) {
  const [started, setStarted] = useState(!intro)
  const [index, setIndex] = useState(0)
  const [answers, setAnswers] = useState({})
  const headingRef = useRef(null)

  // Skips depend on earlier answers only, so the current position stays valid.
  const questions = allQuestions.filter((q) => !q.skipIf?.(answers))
  const question = questions[index]
  const selected = answers[question.id]
  const answered = selected !== undefined
  const isLast = index === questions.length - 1

  const groups = [...new Set(questions.map((q) => q.tag).filter(Boolean))]
  const groupNumber = groups.indexOf(question.tag) + 1

  const choose = (value) => setAnswers((previous) => ({ ...previous, [question.id]: value }))

  const forward = () => {
    if (!answered || busy) return
    if (isLast) onSubmit(answers)
    else setIndex(index + 1)
  }

  const back = () => (index === 0 ? onExit() : setIndex(index - 1))

  // Move focus to the new question so screen readers announce it.
  useEffect(() => {
    if (started) headingRef.current?.focus({ preventScroll: true })
  }, [index, started])

  useEffect(() => {
    const onKey = (event) => {
      if (event.ctrlKey || event.metaKey || event.altKey) return
      if (event.target.closest?.('input, textarea, select, a')) return
      const onOtherButton = event.target.closest?.('button:not([data-option])')
      if (!started) {
        if (event.key === 'Enter' && !onOtherButton) {
          event.preventDefault()
          setStarted(true)
        }
        return
      }
      if (event.key === 'Enter' && !onOtherButton && answered) {
        event.preventDefault()
        forward()
        return
      }
      const option = question.options[Number(event.key) - 1]
      if (option) choose(option.value)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  })

  if (!started) {
    const minutes = Math.max(1, Math.round((questions.length * SECONDS_PER_QUESTION) / 60))
    return (
      <section className="flow flow--intro">
        <div className="flow__intro card">
          <h1>{intro.heading}</h1>
          <p className="flow__lead">{intro.lead}</p>
          <p className="flow__meta">
            <Clock size={16} aria-hidden="true" />
            About {minutes} {minutes === 1 ? 'minute' : 'minutes'} · up to {questions.length} questions
          </p>
          <ul className="flow__points">
            {intro.points.map((point) => (
              <li key={point}><Check size={16} aria-hidden="true" />{point}</li>
            ))}
          </ul>
          <div className="flow__intro-actions">
            <button type="button" className="btn btn--ghost" onClick={onExit}>
              <ArrowLeft size={16} aria-hidden="true" /> Not now
            </button>
            <button type="button" className="btn btn--primary btn--lg" onClick={() => setStarted(true)}>
              {intro.startLabel || 'Start'} <ArrowRight size={18} aria-hidden="true" />
            </button>
          </div>
        </div>
      </section>
    )
  }

  return (
    <section className="flow">
      <header className="flow__header">
        <button type="button" className="btn btn--ghost btn--sm" onClick={onExit}>
          <ArrowLeft size={16} aria-hidden="true" /> Leave
        </button>
        <span className="flow__title">{title}</span>
        <span className="flow__count">{isLast ? 'Last question' : `${index + 1} of ${questions.length}`}</span>
      </header>

      <div
        className="flow__track"
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={questions.length}
        aria-valuenow={questions.filter((q) => answers[q.id] !== undefined).length}
        aria-label="Questions answered"
      >
        {questions.map((q, i) => (
          <span
            key={q.id}
            className={`flow__segment${answers[q.id] !== undefined ? ' is-done' : ''}${i === index ? ' is-here' : ''}${
              i > 0 && q.tag !== questions[i - 1].tag ? ' is-group-start' : ''
            }`}
          />
        ))}
      </div>

      <div className="flow__question" key={question.id}>
        {question.tag && (
          <p className="flow__group">
            <span className="chip chip--brand">{question.tag}</span>
            {groups.length > 1 && <small>{groupLabel} {groupNumber} of {groups.length}</small>}
          </p>
        )}
        <h1 ref={headingRef} tabIndex={-1}>{question.text}</h1>

        <div className="flow__options" role="radiogroup" aria-label={question.text}>
          {question.options.map((option, i) => {
            const isSelected = selected === option.value
            return (
              <button
                key={option.value}
                type="button"
                data-option
                role="radio"
                aria-checked={isSelected}
                className={`flow__option${isSelected ? ' is-selected' : ''}${option.muted ? ' is-muted' : ''}`}
                onClick={() => choose(option.value)}
              >
                <kbd>{i + 1}</kbd>
                <span className="flow__option-text">
                  <strong>{option.label}</strong>
                  {option.description && <small>{option.description}</small>}
                </span>
                <span className="flow__tick" aria-hidden="true">
                  {isSelected && <Check size={16} />}
                </span>
              </button>
            )
          })}
        </div>
      </div>

      {error && <p className="notice notice--danger" role="alert">{error}</p>}

      <footer className="flow__footer">
        <button type="button" className="btn btn--secondary" onClick={back} disabled={busy}>
          Back
        </button>
        <span className="flow__hint">Press a number to choose, Enter to continue</span>
        <button type="button" className="btn btn--primary" onClick={forward} disabled={!answered || busy}>
          {busy ? 'Saving your answers' : isLast ? submitLabel : 'Next question'}
        </button>
      </footer>
    </section>
  )
}
