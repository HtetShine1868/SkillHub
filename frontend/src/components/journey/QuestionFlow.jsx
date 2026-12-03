import { useEffect, useRef, useState } from 'react'
import { ArrowLeft, Check } from 'lucide-react'

/**
 * One question at a time. Number keys choose, Enter continues.
 * questions: [{ id, text, tag, options: [{ value, label, description }], skipIf?(answers) }]
 */
export default function QuestionFlow({ title, questions: allQuestions, onSubmit, onExit, submitLabel, busy, error }) {
  const [index, setIndex] = useState(0)
  const [answers, setAnswers] = useState({})
  const headingRef = useRef(null)

  // Skips depend on earlier answers only, so the current position stays valid.
  const questions = allQuestions.filter((q) => !q.skipIf?.(answers))
  const question = questions[index]
  const selected = answers[question.id]
  const answered = selected !== undefined
  const isLast = index === questions.length - 1

  const choose = (value) => setAnswers((previous) => ({ ...previous, [question.id]: value }))

  const forward = () => {
    if (!answered || busy) return
    if (isLast) onSubmit(answers)
    else setIndex(index + 1)
  }

  const back = () => (index === 0 ? onExit() : setIndex(index - 1))

  // Move focus to the new question so screen readers announce it.
  useEffect(() => {
    headingRef.current?.focus({ preventScroll: true })
  }, [index])

  useEffect(() => {
    const onKey = (event) => {
      if (event.ctrlKey || event.metaKey || event.altKey) return
      if (event.target.closest?.('input, textarea, select, a')) return
      const onOtherButton = event.target.closest?.('button:not([data-option])')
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

  return (
    <section className="flow">
      <header className="flow__header">
        <button type="button" className="btn btn--ghost btn--sm" onClick={onExit}>
          <ArrowLeft size={16} aria-hidden="true" /> Leave
        </button>
        <span className="flow__title">{title}</span>
        <span className="flow__count">{index + 1} of {questions.length}</span>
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
            className={`flow__segment${answers[q.id] !== undefined ? ' is-done' : ''}${i === index ? ' is-here' : ''}`}
          />
        ))}
      </div>

      <div className="flow__question" key={question.id}>
        {question.tag && <span className="chip chip--brand">{question.tag}</span>}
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
                className={`flow__option${isSelected ? ' is-selected' : ''}`}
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
