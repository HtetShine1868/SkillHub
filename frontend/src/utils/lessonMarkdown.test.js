import assert from 'node:assert/strict'
import test from 'node:test'
import { highlightCode, renderMarkdown } from './lessonMarkdown.js'

const visibleText = (html) => html.replace(/<[^>]+>/g, '')

test('highlighting never corrupts the code it wraps', () => {
  const code = '/** Handles "retries" for class A */\nclass A { x = "return 5" }'
  const shown = visibleText(highlightCode(code))

  assert.equal(shown, code)
})

test('keywords, strings, comments and numbers are marked', () => {
  const html = highlightCode('const url = "http://x" // keep 3\nreturn 42')

  assert.match(html, /<span class="token-keyword">const<\/span>/)
  assert.match(html, /<span class="token-string">"http:\/\/x"<\/span>/)
  assert.match(html, /<span class="token-comment">\/\/ keep 3<\/span>/)
  assert.match(html, /<span class="token-number">42<\/span>/)
})

test('raw HTML in a lesson is shown as text, not run', () => {
  const html = renderMarkdown('Hello <img src=x onerror=alert(1)>')

  assert.doesNotMatch(html, /<img/)
  assert.match(html, /&lt;img/)
})

test('script links are not turned into links', () => {
  const html = renderMarkdown('[click](javascript:alert(1))')

  assert.doesNotMatch(html, /href="javascript/)
})

test('normal markdown still renders', () => {
  const html = renderMarkdown('## Title\n\n> note\n\n- one\n\n[docs](https://example.com) and `List<String>`')

  assert.match(html, /<h2 class="lesson__h2">Title<\/h2>/)
  assert.match(html, /<blockquote class="lesson__blockquote">note<\/blockquote>/)
  assert.match(html, /<li>one<\/li>/)
  assert.match(html, /href="https:\/\/example.com"/)
  assert.match(html, /List&lt;String&gt;/)
})

test('empty lessons say so instead of inventing content', () => {
  assert.match(renderMarkdown(''), /No content yet/)
})
