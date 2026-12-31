import katex from 'katex'

function escapeHtml(value) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

// Mirrors markdown-it-mathjax3's delimiter checks so that currency such as
// "$5 and $10" is not accidentally treated as inline math.
function isValidDelim(state, pos) {
  const max = state.posMax
  let canOpen = true
  let canClose = true
  const prevChar = pos > 0 ? state.src.charCodeAt(pos - 1) : -1
  const nextChar = pos + 1 <= max ? state.src.charCodeAt(pos + 1) : -1

  if (
    prevChar === 0x20 ||
    prevChar === 0x09 ||
    (nextChar >= 0x30 && nextChar <= 0x39)
  ) {
    canClose = false
  }
  if (nextChar === 0x20 || nextChar === 0x09) {
    canOpen = false
  }
  return { can_open: canOpen, can_close: canClose }
}

function mathInline(state, silent) {
  if (state.src[state.pos] !== '$') return false

  let res = isValidDelim(state, state.pos)
  if (!res.can_open) {
    if (!silent) state.pending += '$'
    state.pos += 1
    return true
  }

  const start = state.pos + 1
  let match = start
  while ((match = state.src.indexOf('$', match)) !== -1) {
    let pos = match - 1
    while (state.src[pos] === '\\') pos -= 1
    if ((match - pos) % 2 === 1) break
    match += 1
  }

  if (match === -1) {
    if (!silent) state.pending += '$'
    state.pos = start
    return true
  }

  if (match - start === 0) {
    if (!silent) state.pending += '$$'
    state.pos = start + 1
    return true
  }

  res = isValidDelim(state, match)
  if (!res.can_close) {
    if (!silent) state.pending += '$'
    state.pos = start
    return true
  }

  if (!silent) {
    const token = state.push('math_inline', 'math', 0)
    token.markup = '$'
    token.content = state.src.slice(start, match)
  }
  state.pos = match + 1
  return true
}

function mathBlock(state, start, end, silent) {
  let next
  let lastPos
  let found = false
  let pos = state.bMarks[start] + state.tShift[start]
  let max = state.eMarks[start]
  let lastLine = ''

  if (pos + 2 > max) return false
  if (state.src.slice(pos, pos + 2) !== '$$') return false
  pos += 2

  let firstLine = state.src.slice(pos, max)
  if (silent) return true
  if (firstLine.trim().slice(-2) === '$$') {
    firstLine = firstLine.trim().slice(0, -2)
    found = true
  }

  for (next = start; !found; ) {
    next++
    if (next >= end) break
    pos = state.bMarks[next] + state.tShift[next]
    max = state.eMarks[next]

    if (pos < max && state.tShift[next] < state.blkIndent) break

    if (state.src.slice(pos, max).trim().slice(-2) === '$$') {
      lastPos = state.src.slice(0, max).lastIndexOf('$$')
      lastLine = state.src.slice(pos, lastPos)
      found = true
    }
  }

  state.line = next + 1
  const token = state.push('math_block', 'math', 0)
  token.block = true
  token.content =
    (firstLine && firstLine.trim() ? firstLine + '\n' : '') +
    state.getLines(start + 1, next, state.tShift[start], true) +
    (lastLine && lastLine.trim() ? lastLine : '')
  token.map = [start, state.line]
  token.markup = '$$'
  return true
}

const warnedErrors = new Set()

// Emit each formula as a single element with v-html instead of letting Vue
// compile every KaTeX <span>/<svg> into VNodes. This keeps build-time static
// HTML and SSR output unchanged while greatly reducing template/AST memory.
function wrapRenderedHtml(html, displayMode) {
  const json = JSON.stringify(html)
    .replace(/\u2028/g, '\\u2028')
    .replace(/\u2029/g, '\\u2029')
    .replace(/&/g, '&amp;')
    .replace(/'/g, '&#39;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  return displayMode
    ? `<div class="math-block" v-html='${json}'></div>`
    : `<span class="math-inline" v-html='${json}'></span>`
}

function renderKatex(tex, displayMode, env) {
  const expr = tex.trim()
  if (!expr) return ''

  // Keep KaTeX's default htmlAndMathml output for accessibility and copy/paste.
  const baseOptions = {
    displayMode,
    strict: 'ignore',
  }

  try {
    return wrapRenderedHtml(
      katex.renderToString(expr, { ...baseOptions, throwOnError: true }),
      displayMode
    )
  } catch (error) {
    const file =
      (env && (env.relativePath || env.path)) || 'unknown markdown file'
    const key = `${file}:${displayMode ? 'display' : 'inline'}:${expr}`
    if (!warnedErrors.has(key)) {
      warnedErrors.add(key)
      const oneLineExpr = expr.slice(0, 300).replace(/\s+/g, ' ')
      console.warn(
        `[markdown-it-katex] ${file}: ${displayMode ? 'display' : 'inline'} formula failed: ${
          error && error.message ? error.message : error
        }\n  ${oneLineExpr}`
      )
    }

    try {
      return wrapRenderedHtml(
        katex.renderToString(expr, { ...baseOptions, throwOnError: false }),
        displayMode
      )
    } catch {
      const fallback = escapeHtml(expr)
      return displayMode
        ? `<pre class="katex-fallback">${fallback}</pre>`
        : `<code class="katex-fallback">${fallback}</code>`
    }
  }
}

export default function katexPlugin(md) {
  md.inline.ruler.after('escape', 'math_inline', mathInline)
  md.block.ruler.after('blockquote', 'math_block', mathBlock, {
    alt: ['paragraph', 'reference', 'blockquote', 'list'],
  })
  md.renderer.rules.math_inline = (tokens, idx, options, env) =>
    renderKatex(tokens[idx].content, false, env)
  md.renderer.rules.math_block = (tokens, idx, options, env) =>
    renderKatex(tokens[idx].content, true, env)
}
