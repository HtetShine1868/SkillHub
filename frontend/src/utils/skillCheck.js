// Turns skill check questions from the API into what the question screen shows.

// Sent for "I don't know yet" and for questions skipped as new to the learner. Never a correct key.
export const DONT_KNOW = 'SKIP'
export const NEW_TO_ME = '0'

function parseOptions(json) {
  try {
    return JSON.parse(json) || []
  } catch {
    return []
  }
}

// Same order every time for a question, so going back does not reshuffle it.
function shuffle(items, seed) {
  let state = (Number(seed) || 1) * 2654435761 % 4294967296
  const random = () => {
    state = (state * 1664525 + 1013904223) % 4294967296
    return state / 4294967296
  }
  const result = [...items]
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1))
    ;[result[i], result[j]] = [result[j], result[i]]
  }
  return result
}

// Self-rating options carry { value, label }; knowledge options carry { optionKey, text }.
export function toSkillQuestions(rawQuestions) {
  const selfRatingBySkill = new Map()

  return (rawQuestions || []).flatMap((q) => {
    const parsed = parseOptions(q.optionsJson)
    if (!parsed.length) return []

    const base = { id: q.id, text: q.question, tag: q.skillName }

    if (!parsed[0].optionKey) {
      selfRatingBySkill.set(q.skillId, q.id)
      const options = parsed.map((o) => ({ value: String(o.value), label: o.label, description: o.description }))
      if (!options.some((o) => o.value === NEW_TO_ME)) {
        options.unshift({ value: NEW_TO_ME, label: 'New to me', description: 'I have not tried this yet' })
      }
      return [{ ...base, options }]
    }

    const selfId = selfRatingBySkill.get(q.skillId)
    return [{
      ...base,
      options: [
        ...shuffle(parsed.map((o) => ({ value: String(o.optionKey), label: o.text })), q.id),
        { value: DONT_KNOW, label: 'I don’t know yet', description: 'That is fine, it helps us place you', muted: true },
      ],
      skipIf: selfId === undefined ? undefined : (answers) => answers[selfId] === NEW_TO_ME,
    }]
  })
}

// Skipped questions still count as not known, so the score is not inflated.
export function completeAnswers(questions, answers) {
  const complete = { ...answers }
  for (const q of questions) {
    if (q.skipIf?.(answers)) complete[q.id] = DONT_KNOW
  }
  return complete
}
