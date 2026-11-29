// Remembers which career the learner last worked on, per account.
const keyFor = (userId) => (userId ? `skillhub_active_career_${userId}` : 'skillhub_active_career')

export function readActiveCareer(userId) {
  try {
    return JSON.parse(localStorage.getItem(keyFor(userId)))
  } catch {
    return null
  }
}

export function saveActiveCareer(userId, career) {
  try {
    localStorage.setItem(keyFor(userId), JSON.stringify(career))
  } catch {
    // Without storage the server's roadmap list still picks a sensible default.
  }
}

/** The saved roadmap to show first: the last one opened, otherwise the newest. */
export function pickRoadmap(summaries, userId) {
  if (!summaries?.length) return null
  const active = readActiveCareer(userId)
  return summaries.find((s) => s.careerId === active?.id) || summaries[summaries.length - 1]
}
