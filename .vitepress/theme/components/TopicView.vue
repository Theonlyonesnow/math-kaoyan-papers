<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { withBase } from 'vitepress'

interface ManifestYear {
  year: number
}

interface Manifest {
  years?: ManifestYear[]
}

interface KnowledgeEntry {
  name: string
  chapter?: string
}

type KnowledgeJson = Record<string, KnowledgeEntry[]>

interface Question {
  id: string
  year: number
  subject: string
  school: string
  source_path?: string
  qnum?: string | number
  score?: number | null
  knowledge_tags?: string[]
  stem?: string
  incomplete?: boolean
  origin_status?: 'recall' | 'ai_revised' | 'ai_generated'
  origin_note?: string
  origin_verified?: boolean
  archive_ref?: string
  has_solution?: boolean
  has_human_solution?: boolean
  has_ai_solution?: boolean
  verified?: boolean
  difficulty?: number | null
}

interface KatexLike {
  renderToString: (
    tex: string,
    options?: { displayMode?: boolean; throwOnError?: boolean; strict?: string }
  ) => string
}

const props = defineProps<{
  subject?: string
  chapter?: string
  point?: string
  untagged?: boolean | string
}>()

// Module-level session caches shared across SPA navigations between topic pages
let cachedManifestPromise: Promise<Manifest | null> | null = null
let cachedKnowledgePromise: Promise<KnowledgeJson | null> | null = null
const yearCache = new Map<number, Promise<Question[]>>()
let katexLib: KatexLike | null = null
const knowledge = ref<KnowledgeJson | null>(null)

function fetchManifest(): Promise<Manifest | null> {
  if (!cachedManifestPromise) {
    cachedManifestPromise = fetch(withBase('/data/manifest.json'))
      .then((res) => (res.ok ? res.json() : null))
      .catch(() => null)
  }
  return cachedManifestPromise
}

function fetchKnowledge(): Promise<KnowledgeJson | null> {
  if (!cachedKnowledgePromise) {
    cachedKnowledgePromise = fetch(withBase('/data/knowledge.json'))
      .then((res) => (res.ok ? res.json() : null))
      .catch(() => null)
  }
  return cachedKnowledgePromise
}

function fetchYearQuestions(year: number): Promise<Question[]> {
  if (!yearCache.has(year)) {
    const p = fetch(withBase(`/data/${year}/questions.json`))
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => (Array.isArray(data) ? (data as Question[]) : []))
      .catch((err) => {
        yearCache.delete(year)
        throw err
      })
    yearCache.set(year, p)
  }
  return yearCache.get(year)!
}

async function ensureKatex(): Promise<void> {
  if (typeof window === 'undefined' || katexLib) return
  try {
    const mod = await import('katex')
    katexLib = (mod.default || mod) as unknown as KatexLike
  } catch (err) {
    console.warn('[TopicView] KaTeX load failed:', err)
  }
}

const loading = ref(true)
const error = ref('')
const katexReady = ref(false)
const allQuestions = ref<Question[]>([])
const failedYears = ref<number[]>([])

const selectedYear = ref<string>('all')
const hideIncomplete = ref<boolean>(true)
const pageSize = 20
const currentPage = ref(1)

const isUntagged = computed(
  () => props.untagged === true || props.untagged === 'true' || props.untagged === ''
)

const chapterPoints = computed(() => {
  const points = new Set<string>()
  if (!props.chapter || !knowledge.value) return points
  for (const [subj, entries] of Object.entries(knowledge.value)) {
    if (props.subject && subj !== props.subject) continue
    if (!Array.isArray(entries)) continue
    for (const entry of entries) {
      if (entry && (entry.chapter || '未分章') === props.chapter) points.add(entry.name)
    }
  }
  return points
})

const scopeQuestions = computed(() => {
  return allQuestions.value
    .filter((q) => {
      const tags = q.knowledge_tags || []
      if (isUntagged.value) return tags.length === 0
      if (props.point) return tags.includes(props.point)
      if (props.chapter) return tags.some((tag) => chapterPoints.value.has(tag))
      return true
    })
    .sort((a, b) => {
      if (b.year !== a.year) return b.year - a.year
      const sch = (a.school || '').localeCompare(b.school || '', 'zh-CN')
      if (sch !== 0) return sch
      return (a.id || '').localeCompare(b.id || '')
    })
})

const incompleteCount = computed(() =>
  scopeQuestions.value.filter((q) => q.incomplete).length
)

const visibleScopeQuestions = computed(() =>
  hideIncomplete.value
    ? scopeQuestions.value.filter((q) => !q.incomplete)
    : scopeQuestions.value
)

const yearStats = computed(() => {
  const map = new Map<number, number>()
  for (const q of visibleScopeQuestions.value) {
    map.set(q.year, (map.get(q.year) || 0) + 1)
  }
  return Array.from(map.entries())
    .sort((a, b) => b[0] - a[0])
    .map(([year, count]) => ({ year, count }))
})

const filteredQuestions = computed(() => {
  if (selectedYear.value === 'all') return visibleScopeQuestions.value
  return visibleScopeQuestions.value.filter((q) => String(q.year) === selectedYear.value)
})

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredQuestions.value.length / pageSize))
)

const paginatedQuestions = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredQuestions.value.slice(start, start + pageSize)
})

const filterHref = computed(() => {
  const params = new URLSearchParams()
  if (props.point) params.set('point', props.point)
  else if (props.subject) params.set('section', props.subject)
  if (selectedYear.value !== 'all') params.set('year', selectedYear.value)
  return withBase(`/filter?${params.toString()}`)
})

function hasSolution(q: Question): boolean {
  return Boolean(q.has_solution || q.has_human_solution || q.has_ai_solution)
}

function getPaperUrl(q: Question): string | null {
  if (!q.source_path) return null
  const clean = q.source_path.replace(/^\/+/, '').replace(/\.md$/i, '')
  return withBase('/' + clean)
}

function originStatusLabel(q: Question): string {
  if (q.origin_status === 'ai_revised') return 'AI 修订'
  if (q.origin_status === 'ai_generated') return 'AI 生成'
  return ''
}

function getArchiveHref(q: Question): string {
  if (!q.archive_ref) return ''
  const m = /^archive\/(\d{4})_raw_issues\.json#(.+)$/.exec(q.archive_ref)
  if (!m) return ''
  return withBase(`/archived/${m[1]}#${m[2].toLowerCase()}`)
}

function getDifficultyMeta(
  diff?: number | null
): { label: string; cls: string; title: string } | null {
  if (diff == null || Number.isNaN(Number(diff))) return null
  const d = Math.round(Number(diff))
  if (d < 1 || d > 5) return null
  if (d <= 2) return { label: '基础', cls: 'zii-diff-easy', title: `AI 评估难度：${d}/5` }
  if (d === 3) return { label: '中等', cls: 'zii-diff-medium', title: `AI 评估难度：${d}/5` }
  return { label: '拔高', cls: 'zii-diff-hard', title: `AI 评估难度：${d}/5` }
}

function escapeHtml(raw: string): string {
  return raw
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

const MATH_TOKEN_RE =
  /```math\s*\r?\n([\s\S]*?)\r?\n```|\$\$([\s\S]*?)\$\$|\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|(?<!\\)\$(?!\s)((?:\\.|[^$\\\n])+?)(?<!\s)\$/gi

function renderRichMath(raw?: string | null): string {
  if (!raw) return ''
  const katex = katexReady.value ? katexLib : null
  const parts: string[] = []
  let lastIndex = 0
  MATH_TOKEN_RE.lastIndex = 0

  let match: RegExpExecArray | null
  while ((match = MATH_TOKEN_RE.exec(raw)) !== null) {
    if (match.index > lastIndex) {
      parts.push(
        escapeHtml(raw.slice(lastIndex, match.index))
          .replace(/\r?\n{2,}/g, '<br><br>')
          .replace(/\r?\n/g, '<br>')
      )
    }
    const isDisplay =
      match[1] !== undefined || match[2] !== undefined || match[3] !== undefined
    const expr = (match[1] ?? match[2] ?? match[3] ?? match[4] ?? match[5] ?? '').trim()
    if (katex && expr) {
      try {
        const rendered = katex.renderToString(expr, {
          displayMode: isDisplay,
          throwOnError: false,
          strict: 'ignore',
        })
        parts.push(
          isDisplay
            ? `<div class="zii-tv-math-display">${rendered}</div>`
            : `<span class="zii-tv-math-inline">${rendered}</span>`
        )
      } catch {
        parts.push(
          isDisplay
            ? `<pre class="zii-tv-fallback">${escapeHtml(expr)}</pre>`
            : `<code class="zii-tv-fallback">${escapeHtml(expr)}</code>`
        )
      }
    } else {
      parts.push(
        isDisplay
          ? `<pre class="zii-tv-fallback">${escapeHtml(expr)}</pre>`
          : `<code class="zii-tv-fallback">${escapeHtml(expr)}</code>`
      )
    }
    lastIndex = MATH_TOKEN_RE.lastIndex
  }
  if (lastIndex < raw.length) {
    parts.push(
      escapeHtml(raw.slice(lastIndex))
        .replace(/\r?\n{2,}/g, '<br><br>')
        .replace(/\r?\n/g, '<br>')
    )
  }
  return parts.join('')
}

function goToPage(page: number) {
  currentPage.value = Math.min(Math.max(1, page), totalPages.value)
  if (typeof window !== 'undefined') {
    const el = document.querySelector('.zii-tv-anchor')
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

async function loadData() {
  loading.value = true
  error.value = ''
  failedYears.value = []
  try {
    const [, manifest, kData] = await Promise.all([
      ensureKatex(),
      fetchManifest(),
      fetchKnowledge(),
    ])
    katexReady.value = Boolean(katexLib)
    knowledge.value = kData
    if (!manifest?.years?.length) {
      throw new Error('无法读取题库索引 manifest.json')
    }
    const years = manifest.years.map((y) => y.year).sort((a, b) => b - a)
    const results = await Promise.allSettled(years.map((y) => fetchYearQuestions(y)))
    const merged: Question[] = []
    const failed: number[] = []
    results.forEach((res, idx) => {
      if (res.status === 'fulfilled') merged.push(...res.value)
      else failed.push(years[idx])
    })
    failedYears.value = failed
    if (merged.length === 0 && failed.length === years.length) {
      throw new Error('题干数据加载失败，请检查网络后重试。')
    }
    allQuestions.value = merged
  } catch (err) {
    error.value = err instanceof Error ? err.message : '加载失败，请稍后重试。'
  } finally {
    loading.value = false
  }
}

watch([selectedYear, hideIncomplete], () => {
  currentPage.value = 1
})

watch(
  () => [props.subject, props.chapter, props.point, props.untagged],
  () => {
    selectedYear.value = 'all'
    currentPage.value = 1
  }
)

onMounted(loadData)
</script>

<template>
  <div class="zii-topic-view">
    <div v-if="loading" class="zii-tv-state">正在按需加载知识点题目...</div>
    <div v-else-if="error" class="zii-tv-state zii-tv-error">
      <span>{{ error }}</span>
      <button type="button" class="zii-tv-btn" @click="loadData">重新加载</button>
    </div>
    <template v-else>
      <div v-if="failedYears.length" class="zii-tv-warn">
        部分年份加载失败（{{ failedYears.join('、') }}），已展示其余年份题目。
      </div>

      <div class="zii-tv-controls">
        <div class="zii-tv-year-pills" role="group" aria-label="按年份筛选">
          <button
            type="button"
            class="zii-tv-pill"
            :class="{ active: selectedYear === 'all' }"
            @click="selectedYear = 'all'"
          >
            全部（{{ visibleScopeQuestions.length }}）
          </button>
          <button
            v-for="ys in yearStats"
            :key="ys.year"
            type="button"
            class="zii-tv-pill"
            :class="{ active: selectedYear === String(ys.year) }"
            @click="selectedYear = String(ys.year)"
          >
            {{ ys.year }}（{{ ys.count }}）
          </button>
        </div>

        <div class="zii-tv-right">
          <label v-if="incompleteCount > 0" class="zii-tv-check">
            <input v-model="hideIncomplete" type="checkbox" />
            <span>隐藏回忆不全（{{ incompleteCount }}）</span>
          </label>
          <a :href="filterHref" class="zii-tv-filter-link">在筛题页筛选 →</a>
        </div>
      </div>

      <div class="zii-tv-anchor"></div>

      <div v-if="filteredQuestions.length === 0" class="zii-tv-state">
        当前筛选条件下暂无题目。
      </div>

      <div v-else class="zii-tv-list">
        <article
          v-for="q in paginatedQuestions"
          :key="q.id"
          class="zii-tv-card"
          :class="{ 'is-incomplete': q.incomplete }"
        >
          <div class="zii-tv-meta">
            <span class="zii-tv-badge zii-tv-year">{{ q.year }}</span>
            <span class="zii-tv-badge zii-tv-school">{{ q.school }}</span>
            <span class="zii-tv-badge">{{ q.subject }}</span>
            <span v-if="q.qnum" class="zii-tv-badge">第 {{ q.qnum }} 题</span>
            <span v-if="q.score != null" class="zii-tv-badge">{{ q.score }} 分</span>
            <span v-if="q.incomplete" class="zii-tv-badge zii-tv-warn-pill">回忆不全</span>
            <span
              v-if="originStatusLabel(q)"
              class="zii-tv-badge zii-tv-origin-pill"
              :title="q.origin_note || ''"
            >
              {{ originStatusLabel(q) }}
            </span>
            <span v-else-if="!q.incomplete && hasSolution(q)" class="zii-tv-badge zii-tv-solved">已解答</span>
            <span
              v-if="getDifficultyMeta(q.difficulty)"
              class="zii-diff-badge"
              :class="getDifficultyMeta(q.difficulty)!.cls"
              :title="getDifficultyMeta(q.difficulty)!.title"
            >
              {{ getDifficultyMeta(q.difficulty)!.label }}
            </span>
          </div>

          <div class="zii-tv-stem" v-html="renderRichMath(q.stem)"></div>

          <div class="zii-tv-footer">
            <a v-if="getPaperUrl(q)" :href="getPaperUrl(q)!" class="zii-tv-link">
              原整卷直达 →
            </a>
            <a v-if="getArchiveHref(q)" :href="getArchiveHref(q)!" class="zii-tv-link">
              查看原回忆记录 →
            </a>
            <a :href="withBase(`/filter?id=${q.id}`)" class="zii-tv-link zii-tv-link-primary">
              {{ hasSolution(q) ? '查看解答与拓展 →' : '查看单题详情 →' }}
            </a>
          </div>
        </article>
      </div>

      <nav v-if="totalPages > 1" class="zii-tv-pagination" aria-label="知识点分页">
        <button
          type="button"
          class="zii-tv-btn"
          :disabled="currentPage <= 1"
          @click="goToPage(currentPage - 1)"
        >
          上一页
        </button>
        <span class="zii-tv-page-info">
          第 <strong>{{ currentPage }}</strong> / {{ totalPages }} 页（共 {{ filteredQuestions.length }} 题）
        </span>
        <button
          type="button"
          class="zii-tv-btn"
          :disabled="currentPage >= totalPages"
          @click="goToPage(currentPage + 1)"
        >
          下一页
        </button>
      </nav>
    </template>
  </div>
</template>

<style scoped>
.zii-topic-view {
  margin-top: 16px;
}

.zii-tv-state {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 28px 16px;
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  color: var(--vp-c-text-2);
  font-size: 0.92rem;
}

.zii-tv-error {
  border-color: var(--vp-c-danger-2);
  color: var(--vp-c-danger-1);
}

.zii-tv-warn {
  margin-bottom: 12px;
  padding: 10px 14px;
  border-radius: 10px;
  background: var(--vp-c-warning-soft);
  border: 1px solid var(--vp-c-warning-2);
  color: var(--vp-c-warning-1);
  font-size: 0.86rem;
}

.zii-tv-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 16px;
  padding: 12px 14px;
  margin-bottom: 14px;
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-tv-year-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.zii-tv-pill {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}

.zii-tv-pill:hover,
.zii-tv-pill.active {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}

.zii-tv-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  font-size: 0.84rem;
}

.zii-tv-check {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  color: var(--vp-c-text-2);
}

.zii-tv-filter-link {
  font-weight: 600;
  color: var(--vp-c-brand-1);
  text-decoration: none;
  white-space: nowrap;
}

.zii-tv-filter-link:hover {
  text-decoration: underline;
}

.zii-tv-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.zii-tv-card {
  padding: 16px 18px;
  border-radius: 12px;
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  min-width: 0;
}

.zii-tv-card.is-incomplete {
  border-style: dashed;
}

.zii-tv-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}

.zii-tv-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.76rem;
  color: var(--vp-c-text-2);
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-tv-year,
.zii-tv-school {
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.zii-tv-solved {
  color: #15803d;
  border-color: rgba(22, 163, 74, 0.35);
  background: rgba(22, 163, 74, 0.1);
  font-weight: 600;
}

.dark .zii-tv-solved {
  color: #4ade80;
  border-color: rgba(74, 222, 128, 0.35);
  background: rgba(74, 222, 128, 0.12);
}

.zii-tv-warn-pill {
  color: var(--vp-c-warning-1);
  border-color: var(--vp-c-warning-2);
  background: var(--vp-c-warning-soft);
}

.zii-tv-origin-pill {
  color: var(--vp-c-brand-1);
  border-color: var(--vp-c-brand-2);
  background: var(--vp-c-brand-soft);
}

.zii-tv-stem {
  font-size: 0.96rem;
  line-height: 1.75;
  color: var(--vp-c-text-1);
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}

.zii-tv-stem :deep(.zii-tv-math-display) {
  max-width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  padding: 0.45rem 0.2rem;
  margin: 0.3rem 0;
  text-align: center;
}

.zii-tv-stem :deep(.zii-tv-fallback) {
  font-family: var(--vp-font-family-mono);
  font-size: 0.86rem;
  padding: 2px 6px;
  border-radius: 6px;
  background: var(--vp-c-bg-soft);
  overflow-x: auto;
}

.zii-tv-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 14px;
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid var(--vp-c-divider);
}

.zii-tv-link {
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
  text-decoration: none;
}

.zii-tv-link-primary {
  font-weight: 600;
  color: var(--vp-c-brand-1);
}

.zii-tv-link:hover {
  text-decoration: underline;
  color: var(--vp-c-brand-1);
}

.zii-tv-pagination {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-top: 24px;
}

.zii-tv-btn {
  padding: 6px 14px;
  border-radius: 8px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
}

.zii-tv-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.zii-tv-btn:hover:not(:disabled) {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}

.zii-tv-page-info {
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
}

@media (max-width: 640px) {
  .zii-tv-card {
    padding: 13px 14px;
  }
}
</style>
