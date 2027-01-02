import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig, type DefaultTheme } from 'vitepress'
import katexPlugin from './plugins/markdown-it-katex.mjs'
import wikiVisualPlugin from './plugins/markdown-it-wiki-visual.mjs'

const ROOT_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const PAPERS_DIR = path.join(ROOT_DIR, 'papers')
const TOPICS_DIR = path.join(ROOT_DIR, 'topics')
const WIKI_DIR = path.join(ROOT_DIR, 'wiki')
const DATA_DIR = path.join(ROOT_DIR, 'data')
const PUBLIC_DATA_DIR = path.join(ROOT_DIR, 'public', 'data')

function getPaperYears(): string[] {
  if (!fs.existsSync(PAPERS_DIR)) return []
  return fs
    .readdirSync(PAPERS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && /^\d{4}$/.test(d.name))
    .map((d) => d.name)
    .sort((a, b) => Number(b) - Number(a))
}

const LATEST_YEAR = getPaperYears()[0] ?? '2026'

function copyIfChanged(src: string, dst: string): void {
  if (!fs.existsSync(src)) return
  fs.mkdirSync(path.dirname(dst), { recursive: true })
  const sourceStat = fs.statSync(src)
  if (fs.existsSync(dst)) {
    const destinationStat = fs.statSync(dst)
    if (
      sourceStat.size === destinationStat.size &&
      Math.abs(sourceStat.mtimeMs - destinationStat.mtimeMs) < 10
    ) {
      return
    }
  }
  fs.copyFileSync(src, dst)
  fs.utimesSync(dst, sourceStat.atime, sourceStat.mtime)
}

function syncPublicData(): void {
  if (!fs.existsSync(DATA_DIR)) return
  fs.mkdirSync(PUBLIC_DATA_DIR, { recursive: true })
  const expected = new Set<string>()
  const syncFile = (src: string, dst: string) => {
    if (!fs.existsSync(src)) return
    const relative = path.relative(PUBLIC_DATA_DIR, dst).split(path.sep).join('/')
    expected.add(relative)
    copyIfChanged(src, dst)
  }

  // Small metadata includes id_map.json for legacy deep-link resolution.
  // taxonomy.json is retained in data/ only for ingest/tag/solve pipelines; no
  // front-end consumer remains, so it is no longer published to public/data/.
  for (const name of ['manifest.json', 'schools.json', 'knowledge.json', 'id_map.json']) {
    syncFile(path.join(DATA_DIR, name), path.join(PUBLIC_DATA_DIR, name))
  }

  // Year questions and every dynamically named solution shard.
  for (const entry of fs.readdirSync(DATA_DIR, { withFileTypes: true })) {
    if (!entry.isDirectory() || !/^\d{4}$/.test(entry.name)) continue
    const yearDir = path.join(DATA_DIR, entry.name)
    const dstYearDir = path.join(PUBLIC_DATA_DIR, entry.name)
    syncFile(path.join(yearDir, 'questions.json'), path.join(dstYearDir, 'questions.json'))

    const solDir = path.join(yearDir, 'solutions')
    if (fs.existsSync(solDir)) {
      for (const f of fs.readdirSync(solDir, { withFileTypes: true })) {
        if (f.isFile() && f.name.endsWith('.json')) {
          syncFile(path.join(solDir, f.name), path.join(dstYearDir, 'solutions', f.name))
        }
      }
    }
  }

  // Prune stale JSON only inside the generated public/data tree, after copying succeeds.
  const pruneStaleJson = (directory: string) => {
    if (!fs.existsSync(directory)) return
    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const absolute = path.join(directory, entry.name)
      if (entry.isDirectory()) {
        pruneStaleJson(absolute)
        if (fs.readdirSync(absolute).length === 0) fs.rmdirSync(absolute)
      } else if (entry.isFile() && entry.name.endsWith('.json')) {
        const relative = path.relative(PUBLIC_DATA_DIR, absolute).split(path.sep).join('/')
        if (!expected.has(relative)) fs.unlinkSync(absolute)
      }
    }
  }
  pruneStaleJson(PUBLIC_DATA_DIR)
}

syncPublicData()

function buildWikiSidebar(): DefaultTheme.SidebarItem[] {
  if (!fs.existsSync(WIKI_DIR)) return []

  const sidebar: DefaultTheme.SidebarItem[] = []
  if (fs.existsSync(path.join(WIKI_DIR, 'README.md'))) {
    sidebar.push({
      text: '知识点讲解总览',
      link: '/wiki/',
    })
  }

  const knowledgePath = path.join(DATA_DIR, 'knowledge.json')
  if (!fs.existsSync(knowledgePath)) return sidebar
  let knowledge: Record<string, unknown>
  try {
    knowledge = JSON.parse(fs.readFileSync(knowledgePath, 'utf8')) as Record<string, unknown>
  } catch (error) {
    console.warn('[wiki sidebar] Could not read data/knowledge.json:', error)
    return sidebar
  }

  for (const [subject, rawEntries] of Object.entries(knowledge)) {
    if (subject === 'pending_knowledge' || !Array.isArray(rawEntries)) continue
    const groups = new Map<string, Array<{ name: string; order: number }>>()
    for (const raw of rawEntries) {
      if (!raw || typeof raw !== 'object') continue
      const entry = raw as { name?: unknown; chapter?: unknown; order?: unknown }
      if (typeof entry.name !== 'string') continue
      const name = entry.name.trim()
      const chapter = typeof entry.chapter === 'string' && entry.chapter.trim() ? entry.chapter.trim() : '未分章'
      const pagePath = path.join(WIKI_DIR, subject, `${name}.md`)
      if (!name || !fs.existsSync(pagePath)) continue
      const order = typeof entry.order === 'number' ? entry.order : Number.MAX_SAFE_INTEGER
      const group = groups.get(chapter) || []
      group.push({ name, order })
      groups.set(chapter, group)
    }
    const chapterGroups = [...groups.entries()]
      .map(([chapter, entries]) => ({
        chapter,
        entries: entries.sort((a, b) => a.order - b.order || a.name.localeCompare(b.name, 'zh-CN')),
        order: Math.min(...entries.map((entry) => entry.order)),
      }))
      .sort((a, b) => a.order - b.order || a.chapter.localeCompare(b.chapter, 'zh-CN'))
    const total = chapterGroups.reduce((sum, group) => sum + group.entries.length, 0)
    if (!total) continue
    sidebar.push({
      text: `${subject}（${total}）`,
      collapsed: false,
      items: chapterGroups.map((group) => ({
        text: `${group.chapter}（${group.entries.length}）`,
        collapsed: true,
        items: group.entries.map(({ name }) => ({
          text: name,
          link: `/wiki/${subject}/${name}`,
        })),
      })),
    })
  }

  return sidebar
}

function buildTopicsSidebar(): DefaultTheme.SidebarItem[] {
  if (!fs.existsSync(TOPICS_DIR) || !fs.existsSync(path.join(TOPICS_DIR, 'README.md'))) {
    return []
  }

  const sidebar: DefaultTheme.SidebarItem[] = [
    { text: '按知识点刷题总览', link: '/topics/' },
  ]

  const knowledgePath = path.join(DATA_DIR, 'knowledge.json')
  if (!fs.existsSync(knowledgePath)) return sidebar
  let knowledge: Record<string, unknown>
  try {
    knowledge = JSON.parse(fs.readFileSync(knowledgePath, 'utf8')) as Record<string, unknown>
  } catch (error) {
    console.warn('[topics sidebar] Could not read data/knowledge.json:', error)
    return sidebar
  }

  for (const [subject, rawEntries] of Object.entries(knowledge)) {
    if (subject === 'pending_knowledge' || !Array.isArray(rawEntries)) continue
    const groups = new Map<string, Array<{ name: string; order: number }>>()
    for (const raw of rawEntries) {
      if (!raw || typeof raw !== 'object') continue
      const entry = raw as { name?: unknown; chapter?: unknown; order?: unknown }
      if (typeof entry.name !== 'string') continue
      const name = entry.name.trim()
      const chapter = typeof entry.chapter === 'string' && entry.chapter.trim()
        ? entry.chapter.trim()
        : '未分章'
      const pagePath = path.join(TOPICS_DIR, subject, chapter, `${name}.md`)
      if (!name || !fs.existsSync(pagePath)) continue
      const order = typeof entry.order === 'number' ? entry.order : Number.MAX_SAFE_INTEGER
      const group = groups.get(chapter) || []
      group.push({ name, order })
      groups.set(chapter, group)
    }
    const chapterGroups = [...groups.entries()]
      .map(([chapter, entries]) => ({
        chapter,
        entries: entries.sort((a, b) => a.order - b.order || a.name.localeCompare(b.name, 'zh-CN')),
        order: Math.min(...entries.map((entry) => entry.order)),
      }))
      .sort((a, b) => a.order - b.order || a.chapter.localeCompare(b.chapter, 'zh-CN'))
    const total = chapterGroups.reduce((sum, group) => sum + group.entries.length, 0)
    if (!total) continue
    sidebar.push({
      text: `${subject}（${chapterGroups.length} 章 / ${total} 点）`,
      collapsed: true,
      items: chapterGroups.map((group) => ({
        text: `${group.chapter}（${group.entries.length}）`,
        link: `/topics/${subject}/${group.chapter}`,
        collapsed: true,
        items: group.entries.map(({ name }) => ({
          text: name,
          link: `/topics/${subject}/${group.chapter}/${name}`,
        })),
      })),
    })
  }

  if (fs.existsSync(path.join(TOPICS_DIR, '未打标.md'))) {
    sidebar.push({ text: '未打标（兜底桶）', link: '/topics/未打标' })
  }

  return sidebar
}

function buildSidebar(): DefaultTheme.SidebarItem[] {
  if (!fs.existsSync(PAPERS_DIR)) return []

  const years = fs
    .readdirSync(PAPERS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && /^\d{4}$/.test(d.name))
    .map((d) => d.name)
    .sort((a, b) => Number(b) - Number(a))

  const sidebar: DefaultTheme.SidebarItem[] = []

  for (let yi = 0; yi < years.length; yi++) {
    const year = years[yi]
    const yearPath = path.join(PAPERS_DIR, year)
    const subjectItems: DefaultTheme.SidebarItem[] = []

    if (fs.existsSync(path.join(yearPath, 'README.md'))) {
      subjectItems.push({
        text: `${year} 年真题总览`,
        link: `/papers/${year}/README`,
      })
    }

    const subjects = fs
      .readdirSync(yearPath, { withFileTypes: true })
      .filter((d) => d.isDirectory() && !d.name.startsWith('.'))
      .map((d) => d.name)
      .sort((a, b) => a.localeCompare(b, 'zh-CN'))

    for (const subject of subjects) {
      const subjectPath = path.join(yearPath, subject)
      const papers = fs
        .readdirSync(subjectPath, { withFileTypes: true })
        .filter(
          (f) =>
            f.isFile() &&
            f.name.endsWith('.md') &&
            f.name.toLowerCase() !== 'readme.md'
        )
        .map((f) => f.name.replace(/\.md$/, ''))
        .sort((a, b) => a.localeCompare(b, 'zh-CN'))

      if (papers.length === 0) continue

      subjectItems.push({
        text: `${subject}（${papers.length}）`,
        collapsed: true,
        items: papers.map((name) => ({
          text: name,
          link: `/papers/${year}/${subject}/${name}`,
        })),
      })
    }

    if (subjectItems.length > 0) {
      sidebar.push({
        text: `${year} 年真题`,
        collapsed: yi > 0,
        items: subjectItems,
      })
    }
  }

  return sidebar
}

function getFirstPaperLink(year: string, subject: string): string {
  const dir = path.join(PAPERS_DIR, year, subject)
  if (!fs.existsSync(dir)) return `/papers/${year}/README`
  const files = fs
    .readdirSync(dir, { withFileTypes: true })
    .filter(
      (f) =>
        f.isFile() &&
        f.name.endsWith('.md') &&
        f.name.toLowerCase() !== 'readme.md'
    )
    .map((f) => f.name.replace(/\.md$/, ''))
    .sort((a, b) => a.localeCompare(b, 'zh-CN'))
  return files.length > 0
    ? `/papers/${year}/${subject}/${files[0]}`
    : `/papers/${year}/README`
}

function buildPapersNavItems(): DefaultTheme.NavItemWithLink[] | DefaultTheme.NavItemWithChildren[] {
  const years = getPaperYears()
  // Show recent complete years directly in the dropdown; keep older/sparse years compact.
  const recentYears = years.slice(0, 5)
  const items: DefaultTheme.NavItemWithChildren[] = recentYears.map((year) => ({
    text: `${year} 年真题`,
    items: [
      { text: `${year} 总览`, link: `/papers/${year}/README` },
      { text: `${year} 数学分析`, link: getFirstPaperLink(year, '数学分析') },
      { text: `${year} 高等代数`, link: getFirstPaperLink(year, '高等代数') },
    ],
  }))
  if (years.length > 5) {
    items.push({
      text: `早期归档（${years[years.length - 1]}–${years[5]}）`,
      items: years.slice(5).map((year) => ({
        text: `${year} 年总览`,
        link: `/papers/${year}/README`,
      })),
    })
  }
  return items
}

export default defineConfig({
  base: '/math-kaoyan-papers/',
  lang: 'zh-CN',
  title: 'ZiiMath · 数学系考研真题库',
  description: `公益开源的数学系考研真题库（数学分析 / 高等代数），持续补全 2010–${LATEST_YEAR}`,
  lastUpdated: true,

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/math-kaoyan-papers/favicon.svg' }],
  ],

  srcExclude: [
    '_raw_pdfs/**',
    '_parsed/**',
    '_ai_proofread/**',
    '_info_and_todo/**',
    '.venv/**',
    'scripts/**',
    'node_modules/**',
    '.github/**',
    'CONTRIBUTING.md',
    'requirements.txt',
    'README.md',
    'ISSUES_INDEX.md',
  ],

  rewrites: {
    'topics/README.md': 'topics/index.md',
    'wiki/README.md': 'wiki/index.md',
  },

  transformPageData(pageData) {
    if (pageData.relativePath.startsWith('wiki/')) {
      const existing = pageData.frontmatter.pageClass
      const classes = typeof existing === 'string'
        ? existing.split(/\s+/).filter(Boolean)
        : []
      if (!classes.includes('zii-wiki-page')) classes.push('zii-wiki-page')
      pageData.frontmatter.pageClass = classes.join(' ')
    }
  },

  markdown: {
    math: false,
    config(md) {
      md.use(katexPlugin)
      md.use(wikiVisualPlugin)

      // Support GitHub-style ```math fenced code blocks via KaTeX renderer
      const defaultFence = md.renderer.rules.fence
      md.renderer.rules.fence = (tokens, idx, options, env, self) => {
        const token = tokens[idx]
        if (token.info.trim().toLowerCase() === 'math') {
          const mathBlock = md.renderer.rules.math_block
          if (mathBlock) {
            return mathBlock(tokens, idx, options, env, self)
          }
        }
        return defaultFence
          ? defaultFence(tokens, idx, options, env, self)
          : self.renderToken(tokens, idx, options)
      }
    },
  },

  themeConfig: {
    logo: '/logo.svg',

    nav: [
      { text: '首页', link: '/' },
      { text: '按知识点刷题', link: '/topics/' },
      { text: '筛题 / 抽题', link: '/filter' },
      { text: '知识点', link: '/wiki/' },
      {
        text: '真题',
        items: buildPapersNavItems(),
      },
      {
        text: 'GitHub',
        link: 'https://github.com/Theonlyonesnow/math-kaoyan-papers',
      },
    ],

    sidebar: {
      '/topics/': buildTopicsSidebar(),
      '/wiki/': buildWikiSidebar(),
      '/': buildSidebar(),
    },

    search: {
      provider: 'local',
      options: {
        // Slim localSearch index: skip topics/ pages (duplicated from papers/)
        // and strip huge KaTeX v-html HTML/SVG blobs so MiniSearch only indexes
        // readable prose and concise LaTeX source annotations.
        async _render(src, env, md) {
          const rel = (env.relativePath || '').replace(/\\/g, '/')
          if (rel.startsWith('topics/') && !rel.endsWith('README.md') && !rel.endsWith('index.md')) {
            return ''
          }
          // Hidden raw-issue archive: reachable only via explicit archive_ref links.
          if (rel.startsWith('archived/')) {
            return ''
          }
          const html = md.render(src, env)
          return html
            .replace(/<div class="math-block" v-html='([^']*)'><\/div>/g, (_m, escaped) => {
              const ann = escaped.match(/application\/x-tex\\?">([^<]*)</)
              return ann ? ` ${ann[1]} ` : ' '
            })
            .replace(/<span class="math-inline" v-html='([^']*)'><\/span>/g, (_m, escaped) => {
              const ann = escaped.match(/application\/x-tex\\?">([^<]*)</)
              return ann ? ` ${ann[1]} ` : ' '
            })
            .replace(/<svg[\s\S]*?<\/svg>/g, '')
        },
        locales: {
          root: {
            translations: {
              button: {
                buttonText: '搜索真题',
                buttonAriaLabel: '搜索真题（学校名、题型、关键词）',
              },
              modal: {
                noResultsText: '未找到相关真题，换个关键词试试',
                resetButtonTitle: '清空搜索条件',
                displayDetails: '显示详细结果',
                footer: {
                  selectText: '选择',
                  navigateText: '切换',
                  closeText: '关闭',
                },
              },
            },
          },
        },
      },
    },

    editLink: {
      pattern:
        'https://github.com/Theonlyonesnow/math-kaoyan-papers/edit/main/:path',
      text: '发现 OCR 错误？在 GitHub 上编辑勘误',
    },

    socialLinks: [
      {
        icon: 'github',
        link: 'https://github.com/Theonlyonesnow/math-kaoyan-papers',
      },
    ],

    outline: {
      level: [2, 3],
      label: '本页目录',
    },

    docFooter: {
      prev: '上一篇',
      next: '下一篇',
    },

    lastUpdated: {
      text: '最后更新于',
    },

    returnToTopLabel: '返回顶部',
    sidebarMenuLabel: '真题目录',
    darkModeSwitchLabel: '外观',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式',
  },
})
