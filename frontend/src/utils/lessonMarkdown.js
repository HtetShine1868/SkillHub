const escapeHtml = (value) => value
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')

const KEYWORDS = 'const|let|var|function|return|class|extends|new|async|await|import|export|from|default|if|else|switch|case|break|try|catch|finally|throw|typeof|instanceof|void|public|private|protected|static|final|package'

// One pass over the source, so a later rule can never match inside inserted markup.
// Groups: 1 comment, 2 string (3 is its quote), 4 keyword, 5 literal, 6 number.
const TOKENS = new RegExp(
  [
    String.raw`(\/\/[^\n]*|\/\*[\s\S]*?\*\/|^[ \t]*#[^\n]*)`,
    String.raw`((["'\x60])(?:\\[\s\S]|(?!\3)[^\\])*\3)`,
    String.raw`\b(${KEYWORDS})\b`,
    String.raw`\b(true|false|null|undefined)\b`,
    String.raw`\b(\d+(?:\.\d+)?)\b`,
  ].join('|'),
  'gm',
)

/** Rich code syntax highlighter */
export function highlightCode(code) {
  const wrap = (type, text) => `<span class="token-${type}">${escapeHtml(text)}</span>`
  let html = ''
  let last = 0
  for (const match of code.matchAll(TOKENS)) {
    const [text, comment, string, , keyword, literal] = match
    const type = comment ? 'comment' : string ? 'string' : keyword ? 'keyword' : literal ? 'boolean' : 'number'
    html += escapeHtml(code.slice(last, match.index)) + wrap(type, text)
    last = match.index + text.length
  }
  return html + escapeHtml(code.slice(last))
}

const SAFE_LINK = /^(https?:\/\/|mailto:|\/|#)/i

/** Markdown → HTML renderer. Any raw HTML in the source is shown as text. */
export const renderMarkdown = (md) => {
  if (!md || !md.trim()) {
    return '<p class="lesson__empty">No content yet. The instructor is still preparing this lesson.</p>'
  }

  const codeBlocks = []

  // 1. Extract and preserve code blocks
  let text = md.replace(/\r\n/g, '\n').replace(/```([\w]*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length
    const langLabel = lang ? lang.toUpperCase() : 'CODE'
    const highlighted = highlightCode(code.trim())
    codeBlocks.push(`
      <div class="lesson__code-container">
        <div class="lesson__code-header">
          <span>${langLabel}</span>
          <span>Snippet</span>
        </div>
        <pre class="lesson__code"><code>${highlighted}</code></pre>
      </div>
    `)
    return `%%%CODE_BLOCK_${idx}%%%`
  })

  // 2. Headings & standard markdown
  text = escapeHtml(text).replace(/"/g, '&quot;')
    .replace(/^### (.*$)/gm, '<h3 class="lesson__h3">$1</h3>')
    .replace(/^## (.*$)/gm,  '<h2 class="lesson__h2">$1</h2>')
    .replace(/^# (.*$)/gm,   '<h1 class="lesson__h1">$1</h1>')
    .replace(/`([^`]+)`/g, '<code class="lesson__inline-code">$1</code>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g,   '<em>$1</em>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, url) => (SAFE_LINK.test(url)
      ? `<a href="${url}" target="_blank" rel="noreferrer" class="lesson__link">${label}</a>`
      : label))
    .replace(/^&gt; (.*$)/gm, '<blockquote class="lesson__blockquote">$1</blockquote>')
    .replace(/^- (.*$)/gm,   '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, '<ul class="lesson__list">$&</ul>')
    .replace(/\n\n+/g, '</p><p class="lesson__p">')

  let result = `<p class="lesson__p">${text}</p>`
    .replace(/<p class="lesson__p">\s*<(h[1-3]|div|ul|blockquote)/g, '<$1')
    .replace(/<\/(h[1-3]|div|ul|blockquote)>\s*<\/p>/g, '</$1>')

  // 3. Restore code blocks (a function, so "$" in the code is kept as written)
  codeBlocks.forEach((block, idx) => {
    result = result.replace(`%%%CODE_BLOCK_${idx}%%%`, () => block)
  })

  return result
}
