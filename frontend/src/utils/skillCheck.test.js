import test from 'node:test'
import assert from 'node:assert/strict'
import { toSkillQuestions, completeAnswers, DONT_KNOW, NEW_TO_ME } from './skillCheck.js'

const self = {
  id: 1, skillId: 10, skillName: 'Java', question: 'Rate your Java',
  optionsJson: JSON.stringify([{ label: 'Beginner', value: 1 }, { label: 'Advanced', value: 4 }]),
}
const knowledge = (id) => ({
  id, skillId: 10, skillName: 'Java', question: `Q${id}`,
  optionsJson: JSON.stringify(['A', 'B', 'C', 'D'].map((k) => ({ optionKey: k, text: `text ${k}` }))),
})

test('self rating gets a "new to me" choice first', () => {
  const [q] = toSkillQuestions([self])
  assert.deepEqual(q.options.map((o) => o.value), [NEW_TO_ME, '1', '4'])
})

test('knowledge options are shuffled, stable, and end with "don’t know"', () => {
  const raw = Array.from({ length: 40 }, (_, i) => knowledge(i + 2))
  const first = toSkillQuestions(raw)
  const again = toSkillQuestions(raw)
  const bPositions = new Set()
  first.forEach((q, i) => {
    assert.deepEqual(q.options.map((o) => o.value), again[i].options.map((o) => o.value))
    assert.equal(q.options.at(-1).value, DONT_KNOW)
    assert.deepEqual(q.options.slice(0, 4).map((o) => o.value).sort(), ['A', 'B', 'C', 'D'])
    bPositions.add(q.options.findIndex((o) => o.value === 'B'))
  })
  assert.equal(bPositions.size, 4)
})

test('a skill that is new to the learner is skipped and counted as not known', () => {
  const questions = toSkillQuestions([self, knowledge(2), knowledge(3)])
  const answers = { 1: NEW_TO_ME, 2: 'B' }
  assert.equal(questions[1].skipIf(answers), true)
  assert.deepEqual(completeAnswers(questions, answers), { 1: NEW_TO_ME, 2: DONT_KNOW, 3: DONT_KNOW })
})

test('questions are asked when the learner has some experience', () => {
  const questions = toSkillQuestions([self, knowledge(2)])
  assert.equal(questions[1].skipIf({ 1: '1' }), false)
  assert.deepEqual(completeAnswers(questions, { 1: '1', 2: 'C' }), { 1: '1', 2: 'C' })
})
