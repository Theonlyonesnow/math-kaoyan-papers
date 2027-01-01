const SECTION_KINDS = new Map([
  ['大纲定位', 'overview'],
  ['核心定义与适用条件', 'core'],
  ['二级结论与常用推论', 'corollary'],
  ['适用边界与反例', 'boundary'],
  ['高频例题与套路', 'examples'],
  ['关联真题索引', 'index'],
])

function getRelativePath(env) {
  if (!env) return ''
  const raw = env.relativePath || env.path || ''
  return String(raw)
    .replace(/\\/g, '/')
    .replace(/^\.?\//, '')
}

function isWikiArticlePage(env) {
  const rel = getRelativePath(env).replace(/^math-kaoyan-papers\//, '')
  if (!rel.startsWith('wiki/')) return false
  const page = rel.slice('wiki/'.length)
  return page !== 'README.md' && page !== 'index.md' && page.endsWith('.md')
}

function getInlineText(inline) {
  if (!inline || inline.type !== 'inline') return ''
  if (Array.isArray(inline.children)) {
    let text = ''
    for (const child of inline.children) {
      if (child.type === 'text' || child.type === 'code_inline') {
        text += child.content
      }
    }
    return text.trim()
  }
  return String(inline.content || '').replace(/[*_`]/g, '').trim()
}

function makeToken(Token, type, tag, nesting, meta) {
  const token = new Token(type, tag, nesting)
  token.block = true
  token.level = 0
  if (meta) token.meta = meta
  return token
}

/**
 * Turn `决策信号` / `决策信号：` text tokens into a badge span.
 * Only plain text tokens outside links are touched; math_inline / math_block /
 * code_inline are separate token types and are never entered.
 */
function decorateDecisionSignals(inline, Token) {
  if (!Array.isArray(inline.children)) return
  let linkDepth = 0
  const next = []

  for (const child of inline.children) {
    if (child.type === 'link_open') {
      linkDepth += 1
      next.push(child)
      continue
    }
    if (child.type === 'link_close') {
      linkDepth = Math.max(0, linkDepth - 1)
      next.push(child)
      continue
    }
    if (
      child.type !== 'text' ||
      linkDepth > 0 ||
      !child.content ||
      !child.content.includes('决策信号')
    ) {
      next.push(child)
      continue
    }

    const pattern = /决策信号[：:]?/g
    let lastIndex = 0
    let match
    while ((match = pattern.exec(child.content)) !== null) {
      if (match.index > lastIndex) {
        const before = new Token('text', '', 0)
        before.content = child.content.slice(lastIndex, match.index)
        before.level = child.level
        next.push(before)
      }

      const badge = new Token('html_inline', '', 0)
      badge.content = '<span class="decision-signal">决策信号</span>'
      badge.level = child.level
      next.push(badge)

      const matched = match[0]
      if (matched.endsWith('：') || matched.endsWith(':')) {
        const colon = new Token('text', '', 0)
        colon.content = matched.slice(-1)
        colon.level = child.level
        next.push(colon)
      }

      lastIndex = match.index + matched.length
    }

    if (lastIndex < child.content.length) {
      const after = new Token('text', '', 0)
      after.content = child.content.slice(lastIndex)
      after.level = child.level
      next.push(after)
    }
  }

  inline.children = next
}

/**
 * Some pages put `所属科目` and `常见别名` in one blockquote separated by a
 * softbreak. Split them visually without touching the Markdown source: turn
 * the softbreak before `常见别名：` into a block-level `.wiki-meta-alias` span.
 */
function decorateMetaAlias(tokens, Token) {
  for (const token of tokens) {
    if (token.type !== 'inline' || !Array.isArray(token.children)) continue
    const children = token.children
    for (let i = 0; i < children.length; i += 1) {
      const child = children[i]
      if (child.type !== 'softbreak') continue
      const next = children[i + 1]
      if (!next || next.type !== 'text' || !next.content.startsWith('常见别名：')) continue

      const open = new Token('html_inline', '', 0)
      open.content = '<span class="wiki-meta-alias">'
      open.level = child.level
      children[i] = open

      const close = new Token('html_inline', '', 0)
      close.content = '</span>'
      close.level = child.level
      children.push(close)
    }
  }
}

function findExampleStarts(tokens, start, end) {
  const starts = []
  for (let i = start; i < end; i += 1) {
    const token = tokens[i]
    if (token.type !== 'paragraph_open' || token.level !== 0) continue

    const inline = tokens[i + 1]
    if (!inline || inline.type !== 'inline' || !Array.isArray(inline.children)) continue

    const children = inline.children
    let headStart = 0
    while (
      headStart < children.length &&
      children[headStart].type === 'text' &&
      !children[headStart].content.trim()
    ) {
      headStart += 1
    }

    const first = children[headStart]
    if (!first || first.type !== 'strong_open') continue

    let headText = ''
    for (let j = headStart + 1; j < children.length; j += 1) {
      const child = children[j]
      if (child.type === 'strong_close') break
      if (child.type === 'text' || child.type === 'code_inline' || child.type === 'math_inline') {
        headText += child.content
      }
    }

    if (/^(原型|真题考法)/.test(headText.trim())) starts.push(i)
  }
  return starts
}

function appendExamples(tokens, start, end, out, Token) {
  const starts = findExampleStarts(tokens, start, end)
  if (starts.length === 0) {
    for (let i = start; i < end; i += 1) out.push(tokens[i])
    return
  }

  let cursor = start
  let index = 0
  while (index < starts.length) {
    const headIndex = starts[index]
    while (cursor < headIndex) out.push(tokens[cursor++])

    out.push(makeToken(Token, 'wiki_example_open', 'article', 1))
    tokens[headIndex].attrJoin('class', 'wiki-example__head')

    const nextStart = index + 1 < starts.length ? starts[index + 1] : end
    while (cursor < nextStart) out.push(tokens[cursor++])
    out.push(makeToken(Token, 'wiki_example_close', 'article', -1))
    index += 1
  }

  while (cursor < end) out.push(tokens[cursor++])
}

export default function wikiVisualPlugin(md) {
  md.renderer.rules.wiki_section_open = (tokens, idx) => {
    const kind = tokens[idx].meta?.kind || 'overview'
    return `<section class="wiki-section wiki-section--${kind}">\n`
  }
  md.renderer.rules.wiki_section_close = () => '</section>\n'
  md.renderer.rules.wiki_example_open = () => '<article class="wiki-example">\n'
  md.renderer.rules.wiki_example_close = () => '</article>\n'

  md.core.ruler.push('wiki_visual', (state) => {
    if (!isWikiArticlePage(state.env)) return

    const Token = state.Token
    const tokens = state.tokens

    for (const token of tokens) {
      if (token.type === 'inline') decorateDecisionSignals(token, Token)
    }
    decorateMetaAlias(tokens, Token)

    const headings = []
    for (let i = 0; i < tokens.length; i += 1) {
      const token = tokens[i]
      if (token.type !== 'heading_open' || token.tag !== 'h2' || token.level !== 0) continue
      const title = getInlineText(tokens[i + 1])
      const kind = SECTION_KINDS.get(title)
      if (kind) headings.push({ index: i, kind })
    }
    if (headings.length === 0) return

    const out = []
    let cursor = 0

    for (let h = 0; h < headings.length; h += 1) {
      const { index, kind } = headings[h]
      const end = h + 1 < headings.length ? headings[h + 1].index : tokens.length

      while (cursor < index) out.push(tokens[cursor++])

      out.push(makeToken(Token, 'wiki_section_open', 'section', 1, { kind }))
      if (kind === 'examples') {
        appendExamples(tokens, index, end, out, Token)
      } else {
        while (cursor < end) out.push(tokens[cursor++])
      }
      out.push(makeToken(Token, 'wiki_section_close', 'section', -1))
      cursor = end
    }

    while (cursor < tokens.length) out.push(tokens[cursor++])
    state.tokens = out
  })
}
