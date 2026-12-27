import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig, type DefaultTheme } from 'vitepress'

const ROOT_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const PAPERS_DIR = path.join(ROOT_DIR, 'papers')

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

export default defineConfig({
  base: '/math-kaoyan-papers/',
  lang: 'zh-CN',
  title: 'ZiiMath · 数学系考研真题库',
  description: '公益开源的数学系考研真题库（数学分析 / 高等代数），持续补全 2010–2026',
  lastUpdated: true,

  srcExclude: [
    '_raw_pdfs/**',
    '_parsed/**',
    '.venv/**',
    'scripts/**',
    'node_modules/**',
    '.github/**',
    'CONTRIBUTING.md',
    'requirements.txt',
    'README.md',
  ],

  markdown: {
    math: true,
    config(md) {
      // Support GitHub-style ```math fenced code blocks via MathJax renderer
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
    nav: [
      { text: '首页', link: '/' },
      { text: '2026 数学分析', link: getFirstPaperLink('2026', '数学分析') },
      { text: '2026 高等代数', link: getFirstPaperLink('2026', '高等代数') },
      {
        text: 'GitHub',
        link: 'https://github.com/Theonlyonesnow/math-kaoyan-papers',
      },
    ],

    sidebar: buildSidebar(),

    search: {
      provider: 'local',
      options: {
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
