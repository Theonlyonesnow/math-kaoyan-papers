<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { withBase } from 'vitepress'

interface Question {
  id: string
  year: number
  subject: string
  school: string
  source_type?: string
  source_path?: string
  qnum?: string | number
  score?: number | null
  topics?: string[]
  stem?: string
  incomplete?: boolean
  ai_solution?: string | null
  solution_model?: string
  solution_author?: string
  solution_source?: string
  solution_solved_at?: string
  difficulty?: number | null
  verified?: boolean
}

type Taxonomy = Record<string, string[]>

interface KatexLike {
  renderToString: (
    tex: string,
    options?: { displayMode?: boolean; throwOnError?: boolean; strict?: string }
  ) => string
}

const loading = ref(true)
const error = ref('')
const katexReady = ref(false)
let katexLib: KatexLike | null = null

const questions = ref<Question[]>([])
const taxonomy = ref<Taxonomy>({})

// Filter states
const selectedYear = ref<string>('all')
const selectedSubject = ref<string>('all')
const schoolQuery = ref<string>('')
const selectedSchool = ref<string>('')
const schoolDropdownOpen = ref(false)
const selectedTopic = ref<string>('all')
const solutionFilter = ref<'all' | 'solved' | 'unsolved'>('all')
const hideIncomplete = ref<boolean>(true)
const keyword = ref<string>('')
const targetQuestionId = ref<string>('')

// Pagination
const pageSize = 20
const currentPage = ref(1)

// Random daily draw
const randomQuestion = ref<Question | null>(null)
const randomEmptyMsg = ref('')

// Expanded AI solutions set (by question id)
const openSolutions = ref<Record<string, boolean>>({})

const schoolBoxRef = ref<HTMLElement | null>(null)

function handleClickOutside(e: MouseEvent) {
  if (schoolBoxRef.value && !schoolBoxRef.value.contains(e.target as Node)) {
    schoolDropdownOpen.value = false
  }
}

async function loadKatex() {
  if (typeof window === 'undefined' || katexLib) return
  try {
    const [, mod] = await Promise.all([
      import('katex/dist/katex.min.css'),
      import('katex'),
    ])
    katexLib = (mod.default || mod) as unknown as KatexLike
    katexReady.value = true
  } catch (err) {
    console.warn('[QuestionFilter] KaTeX load failed:', err)
  }
}

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    const [qRes, tRes] = await Promise.all([
      fetch(withBase('/data/questions.json')),
      fetch(withBase('/data/taxonomy.json')),
    ])
    if (!qRes.ok) {
      throw new Error(`加载 questions.json 失败（HTTP ${qRes.status}）`)
    }
    const qData = await qRes.json()
    questions.value = Array.isArray(qData) ? qData : []

    if (tRes.ok) {
      const tData = await tRes.json()
      taxonomy.value = tData && typeof tData === 'object' ? tData : {}
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : '数据加载失败，请稍后重试。'
  } finally {
    loading.value = false
  }
}

function applyUrlQuery() {
  if (typeof window === 'undefined') return
  const params = new URLSearchParams(window.location.search)
  const yr = params.get('year')
  const subj = params.get('subject')
  const sch = params.get('school')
  const topic = params.get('topic')
  const solved = params.get('solved')
  const qid = params.get('id')

  if (yr) selectedYear.value = yr
  if (subj) selectedSubject.value = subj
  if (sch) {
    selectedSchool.value = sch
    schoolQuery.value = sch
  }
  if (topic) selectedTopic.value = topic
  if (solved === 'solved' || solved === 'unsolved') {
    solutionFilter.value = solved
  }
  if (qid) {
    targetQuestionId.value = qid
    hideIncomplete.value = false
    openSolutions.value[qid] = true
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  applyUrlQuery()
  loadKatex()
  loadData().then(() => {
    if (targetQuestionId.value && typeof window !== 'undefined') {
      requestAnimationFrame(() => {
        const el = document.getElementById(`q-${targetQuestionId.value}`)
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' })
      })
    }
  })
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Filter option lists
const years = computed(() => {
  const set = new Set<number>()
  for (const q of questions.value) {
    if (typeof q.year === 'number') set.add(q.year)
  }
  return Array.from(set).sort((a, b) => b - a)
})

const subjects = computed(() => {
  const counts = new Map<string, number>()
  for (const q of questions.value) {
    if (!q.subject) continue
    counts.set(q.subject, (counts.get(q.subject) || 0) + 1)
  }
  return Array.from(counts.entries())
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'zh-CN'))
    .map(([name, count]) => ({ name, count }))
})

const schools = computed(() => {
  const set = new Set<string>()
  for (const q of questions.value) {
    if (q.school) set.add(q.school)
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'zh-CN'))
})

const matchedSchools = computed(() => {
  const kw = schoolQuery.value.trim().toLowerCase()
  if (!kw) return schools.value
  return schools.value.filter((s) => s.toLowerCase().includes(kw))
})

const groupedTopics = computed(() => {
  const groups: Array<{ category: string; items: string[] }> = []
  const used = new Set<string>()
  for (const [cat, list] of Object.entries(taxonomy.value)) {
    if (Array.isArray(list) && list.length > 0) {
      groups.push({ category: cat, items: list })
      for (const t of list) used.add(t)
    }
  }
  // Any topic present in questions.json but missing in taxonomy.json
  const extra = new Set<string>()
  for (const q of questions.value) {
    for (const t of q.topics || []) {
      if (t && !used.has(t)) extra.add(t)
    }
  }
  if (extra.size > 0) {
    groups.push({
      category: '其他标签',
      items: Array.from(extra).sort((a, b) => a.localeCompare(b, 'zh-CN')),
    })
  }
  return groups
})

const totalIncompleteCount = computed(
  () => questions.value.filter((q) => q.incomplete).length
)

const filteredQuestions = computed(() => {
  const targetId = targetQuestionId.value
  if (targetId) {
    return questions.value.filter((q) => q.id === targetId)
  }

  const yr = selectedYear.value
  const subj = selectedSubject.value
  const schoolExact = selectedSchool.value
  const schoolFuzzy = schoolQuery.value.trim().toLowerCase()
  const topic = selectedTopic.value
  const solFilter = solutionFilter.value
  const hideInc = hideIncomplete.value
  const kw = keyword.value.trim().toLowerCase()

  return questions.value.filter((q) => {
    if (yr !== 'all' && String(q.year) !== yr) return false
    if (subj !== 'all' && q.subject !== subj) return false
    if (schoolExact) {
      if (q.school !== schoolExact) return false
    } else if (schoolFuzzy) {
      if (!q.school || !q.school.toLowerCase().includes(schoolFuzzy)) return false
    }
    if (topic !== 'all') {
      if (!q.topics || !q.topics.includes(topic)) return false
    }
    if (solFilter === 'solved' && !hasSolution(q)) return false
    if (solFilter === 'unsolved' && hasSolution(q)) return false
    if (hideInc && q.incomplete) return false
    if (kw) {
      const hay = [
        q.stem || '',
        q.school || '',
        q.subject || '',
        q.id || '',
        (q.topics || []).join(' '),
      ]
        .join(' ')
        .toLowerCase()
      if (!hay.includes(kw)) return false
    }
    return true
  })
})

const completeFilteredCount = computed(
  () => filteredQuestions.value.filter((q) => !q.incomplete).length
)

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredQuestions.value.length / pageSize))
)

const paginatedQuestions = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredQuestions.value.slice(start, start + pageSize)
})

watch(
  [
    selectedYear,
    selectedSubject,
    selectedSchool,
    schoolQuery,
    selectedTopic,
    solutionFilter,
    hideIncomplete,
    keyword,
  ],
  () => {
    currentPage.value = 1
    randomEmptyMsg.value = ''
  }
)

watch(totalPages, (maxPage) => {
  if (currentPage.value > maxPage) currentPage.value = maxPage
})

function selectSchool(name: string) {
  selectedSchool.value = name
  schoolQuery.value = name
  schoolDropdownOpen.value = false
}

function onSchoolInput() {
  if (selectedSchool.value && schoolQuery.value !== selectedSchool.value) {
    selectedSchool.value = ''
  }
  schoolDropdownOpen.value = true
}

function clearSchool() {
  selectedSchool.value = ''
  schoolQuery.value = ''
  schoolDropdownOpen.value = false
}

function clearTargetId() {
  targetQuestionId.value = ''
  if (typeof window !== 'undefined') {
    const url = new URL(window.location.href)
    url.searchParams.delete('id')
    window.history.replaceState({}, '', url.toString())
  }
}

function resetFilters() {
  targetQuestionId.value = ''
  selectedYear.value = 'all'
  selectedSubject.value = 'all'
  selectedSchool.value = ''
  schoolQuery.value = ''
  selectedTopic.value = 'all'
  solutionFilter.value = 'all'
  hideIncomplete.value = true
  keyword.value = ''
  randomEmptyMsg.value = ''
  currentPage.value = 1
  if (typeof window !== 'undefined') {
    const url = new URL(window.location.href)
    url.search = ''
    window.history.replaceState({}, '', url.toString())
  }
}

function drawRandomQuestion() {
  randomEmptyMsg.value = ''
  const pool = filteredQuestions.value.filter((q) => !q.incomplete)
  if (pool.length === 0) {
    randomQuestion.value = null
    randomEmptyMsg.value = '当前筛选结果中没有完整题目可抽取，请放宽筛选条件后再试。'
    return
  }
  let candidates = pool
  if (randomQuestion.value && pool.length > 1) {
    candidates = pool.filter((q) => q.id !== randomQuestion.value!.id)
  }
  const picked = candidates[Math.floor(Math.random() * candidates.length)]
  randomQuestion.value = picked
  openSolutions.value[picked.id] = false
}

function toggleSolution(id: string) {
  openSolutions.value[id] = !openSolutions.value[id]
}

function getPaperUrl(q: Question): string | null {
  if (!q.source_path) return null
  const clean = q.source_path.replace(/^\/+/, '').replace(/\.md$/i, '')
  return withBase('/' + clean)
}

function goToPage(page: number) {
  const target = Math.min(Math.max(1, page), totalPages.value)
  currentPage.value = target
  if (typeof window !== 'undefined') {
    const el = document.querySelector('.zii-list-anchor')
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  }
}

function escapeHtml(raw: string): string {
  return raw
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function formatPlainText(raw: string): string {
  let out = escapeHtml(raw)
  // Inline code
  out = out.replace(/`([^`\n]+)`/g, '<code class="zii-inline-code">$1</code>')
  // Bold
  out = out.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>')
  // Line breaks
  out = out.replace(/\r?\n{2,}/g, '<br><br>').replace(/\r?\n/g, '<br>')
  return out
}

const MATH_TOKEN_RE =
  /```math\s*\r?\n([\s\S]*?)\r?\n```|\$\$([\s\S]*?)\$\$|\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|(?<!\\)\$(?!\s)((?:\\.|[^$\\\n])+?)(?<!\s)\$/gi

function renderRichMath(raw?: string | null): string {
  if (!raw) return ''
  // Touch reactive flag so Vue re-renders once KaTeX finishes loading
  const ready = katexReady.value
  const katex = ready ? katexLib : null

  const parts: string[] = []
  let lastIndex = 0
  MATH_TOKEN_RE.lastIndex = 0

  let match: RegExpExecArray | null
  while ((match = MATH_TOKEN_RE.exec(raw)) !== null) {
    if (match.index > lastIndex) {
      parts.push(formatPlainText(raw.slice(lastIndex, match.index)))
    }

    const fenceDisplay = match[1]
    const dollarDisplay = match[2]
    const bracketDisplay = match[3]
    const parenInline = match[4]
    const dollarInline = match[5]

    const isDisplay =
      fenceDisplay !== undefined ||
      dollarDisplay !== undefined ||
      bracketDisplay !== undefined
    const expr = (
      fenceDisplay ??
      dollarDisplay ??
      bracketDisplay ??
      parenInline ??
      dollarInline ??
      ''
    ).trim()

    if (katex && expr) {
      try {
        const rendered = katex.renderToString(expr, {
          displayMode: isDisplay,
          throwOnError: false,
          strict: 'ignore',
        })
        if (isDisplay) {
          parts.push(`<div class="zii-math-display">${rendered}</div>`)
        } else {
          parts.push(`<span class="zii-math-inline">${rendered}</span>`)
        }
      } catch {
        parts.push(
          isDisplay
            ? `<pre class="zii-math-fallback">${escapeHtml(expr)}</pre>`
            : `<code class="zii-math-fallback">${escapeHtml(expr)}</code>`
        )
      }
    } else {
      parts.push(
        isDisplay
          ? `<pre class="zii-math-fallback">${escapeHtml(expr)}</pre>`
          : `<code class="zii-math-fallback">${escapeHtml(expr)}</code>`
      )
    }

    lastIndex = MATH_TOKEN_RE.lastIndex
  }

  if (lastIndex < raw.length) {
    parts.push(formatPlainText(raw.slice(lastIndex)))
  }

  return parts.join('')
}

function hasSolution(q: Question): boolean {
  return Boolean(q.ai_solution && String(q.ai_solution).trim().length > 0)
}

function formatSolutionTitle(q: Question): string {
  const author = (q.solution_author || '').trim()
  const dateStr = (q.solution_solved_at || '').trim().slice(0, 10)
  if (q.verified) {
    return ['已人工核验', author, dateStr].filter(Boolean).join(' · ')
  }
  return ['AI 参考解答', author, dateStr, '待人工核验'].filter(Boolean).join(' · ')
}
</script>

<template>
  <div class="zii-filter-page">
    <header class="zii-hero">
      <div class="zii-hero-main">
        <h1>交互式筛题与随机抽题</h1>
        <p class="zii-hero-desc">
          按年份、科目、高校与考点精准筛选真题，支持题干关键词检索与「今日一练」随机抽题。数据在浏览器端按需加载，阅读体验清爽流畅。
        </p>
      </div>
      <div class="zii-hero-actions">
        <button
          type="button"
          class="zii-btn zii-btn-primary zii-btn-lg"
          :disabled="loading || completeFilteredCount === 0"
          @click="drawRandomQuestion"
        >
          <span class="zii-dice" aria-hidden="true">🎲</span>
          随机抽 1 题（今日一练）
        </button>
      </div>
    </header>

    <!-- Loading / Error -->
    <div v-if="loading" class="zii-state-card">
      <div class="zii-spinner" aria-hidden="true"></div>
      <p>正在加载题库索引与考点分类...</p>
    </div>

    <div v-else-if="error" class="zii-state-card zii-state-error">
      <p>{{ error }}</p>
      <button type="button" class="zii-btn zii-btn-secondary" @click="loadData">
        重新加载
      </button>
    </div>

    <template v-else>
      <!-- Random draw result panel -->
      <section v-if="randomEmptyMsg" class="zii-state-card zii-state-warn">
        <p>{{ randomEmptyMsg }}</p>
      </section>

      <section v-if="randomQuestion" class="zii-daily-card" aria-label="今日一练">
        <div class="zii-daily-header">
          <div class="zii-daily-badge">今日一练 · 随机抽题</div>
          <div class="zii-daily-btns">
            <button
              type="button"
              class="zii-btn zii-btn-sm zii-btn-primary"
              :disabled="completeFilteredCount === 0"
              @click="drawRandomQuestion"
            >
              再抽一题
            </button>
            <button
              type="button"
              class="zii-btn zii-btn-sm zii-btn-ghost"
              @click="randomQuestion = null"
            >
              收起
            </button>
          </div>
        </div>

        <div class="zii-q-meta">
          <span class="zii-meta-pill zii-meta-school">{{ randomQuestion.school }}</span>
          <span class="zii-meta-pill">{{ randomQuestion.year }}</span>
          <span class="zii-meta-pill">{{ randomQuestion.subject }}</span>
          <span v-if="randomQuestion.qnum" class="zii-meta-pill">
            第 {{ randomQuestion.qnum }} 题
          </span>
          <span v-if="randomQuestion.score != null" class="zii-meta-pill">
            {{ randomQuestion.score }} 分
          </span>
          <span
            v-if="hasSolution(randomQuestion)"
            class="zii-meta-pill zii-meta-solved"
          >
            {{ randomQuestion.verified ? '已核验' : '已解答' }}
          </span>
        </div>

        <div class="zii-q-stem" v-html="renderRichMath(randomQuestion.stem)"></div>

        <div v-if="randomQuestion.topics?.length" class="zii-q-topics">
          <span
            v-for="t in randomQuestion.topics"
            :key="t"
            class="zii-topic-tag"
          >
            {{ t }}
          </span>
        </div>

        <div class="zii-q-footer">
          <a
            v-if="getPaperUrl(randomQuestion)"
            :href="getPaperUrl(randomQuestion)!"
            class="zii-link-paper"
          >
            原整卷直达 →
          </a>
          <button
            v-if="hasSolution(randomQuestion)"
            type="button"
            class="zii-btn zii-btn-sm zii-btn-secondary"
            @click="toggleSolution(randomQuestion.id)"
          >
            {{ openSolutions[randomQuestion.id] ? '收起 AI 解答' : '查看 AI 解答' }}
          </button>
        </div>

        <div
          v-if="hasSolution(randomQuestion) && openSolutions[randomQuestion.id]"
          class="zii-solution-box"
        >
          <div class="zii-solution-title">{{ formatSolutionTitle(randomQuestion) }}</div>
          <div
            class="zii-solution-body"
            v-html="renderRichMath(randomQuestion.ai_solution)"
          ></div>
        </div>
      </section>

      <!-- Filter Panel -->
      <section class="zii-filter-panel" aria-label="筛选条件">
        <div class="zii-filter-grid">
          <!-- Keyword -->
          <div class="zii-field zii-field-wide">
            <label for="zii-kw">题干关键字</label>
            <input
              id="zii-kw"
              v-model="keyword"
              type="search"
              placeholder="输入题干关键词、定理名或公式片段（如 一致收敛 / Jordan / 黎曼）"
            />
          </div>

          <!-- Year -->
          <div class="zii-field">
            <label for="zii-year">年份</label>
            <select id="zii-year" v-model="selectedYear">
              <option value="all">全部年份</option>
              <option v-for="y in years" :key="y" :value="String(y)">
                {{ y }} 年
              </option>
            </select>
          </div>

          <!-- Subject -->
          <div class="zii-field">
            <label for="zii-subject">科目</label>
            <select id="zii-subject" v-model="selectedSubject">
              <option value="all">全部科目</option>
              <option v-for="s in subjects" :key="s.name" :value="s.name">
                {{ s.name }}（{{ s.count }}）
              </option>
            </select>
          </div>

          <!-- School with fuzzy search -->
          <div ref="schoolBoxRef" class="zii-field zii-school-field">
            <label for="zii-school">学校（支持模糊搜索）</label>
            <div class="zii-school-input-wrap">
              <input
                id="zii-school"
                v-model="schoolQuery"
                type="text"
                autocomplete="off"
                placeholder="输入高校名称筛选..."
                @focus="schoolDropdownOpen = true"
                @input="onSchoolInput"
              />
              <button
                v-if="schoolQuery || selectedSchool"
                type="button"
                class="zii-clear-icon"
                aria-label="清空学校筛选"
                @click="clearSchool"
              >
                ×
              </button>
            </div>
            <ul
              v-if="schoolDropdownOpen && matchedSchools.length > 0"
              class="zii-school-dropdown"
              role="listbox"
            >
              <li
                class="zii-school-option"
                :class="{ active: !selectedSchool && !schoolQuery }"
                @mousedown.prevent="clearSchool"
              >
                全部高校（{{ schools.length }}）
              </li>
              <li
                v-for="sch in matchedSchools"
                :key="sch"
                class="zii-school-option"
                :class="{ active: selectedSchool === sch }"
                @mousedown.prevent="selectSchool(sch)"
              >
                {{ sch }}
              </li>
            </ul>
          </div>

          <!-- Topic -->
          <div class="zii-field">
            <label for="zii-topic">考点标签</label>
            <select id="zii-topic" v-model="selectedTopic">
              <option value="all">全部考点</option>
              <optgroup
                v-for="grp in groupedTopics"
                :key="grp.category"
                :label="grp.category"
              >
                <option v-for="t in grp.items" :key="t" :value="t">
                  {{ t }}
                </option>
              </optgroup>
            </select>
          </div>

          <!-- Solution status -->
          <div class="zii-field">
            <label for="zii-solved">解答状态</label>
            <select id="zii-solved" v-model="solutionFilter">
              <option value="all">全部</option>
              <option value="solved">仅看已解答</option>
              <option value="unsolved">仅看未解答</option>
            </select>
          </div>
        </div>

        <div v-if="targetQuestionId" class="zii-pin-banner">
          <span>当前正在精确定位单题：<code>{{ targetQuestionId }}</code></span>
          <button
            type="button"
            class="zii-btn zii-btn-sm zii-btn-secondary"
            @click="clearTargetId"
          >
            显示全部筛选结果
          </button>
        </div>

        <div class="zii-filter-toolbar">
          <label class="zii-checkbox">
            <input v-model="hideIncomplete" type="checkbox" />
            <span>
              隐藏回忆不全题（当前题库共 {{ totalIncompleteCount }} 道）
            </span>
          </label>

          <div class="zii-toolbar-right">
            <span class="zii-result-stat">
              匹配 <strong>{{ filteredQuestions.length }}</strong> 题
              <template v-if="!hideIncomplete">
                （完整 {{ completeFilteredCount }} 题）
              </template>
            </span>
            <button
              type="button"
              class="zii-btn zii-btn-sm zii-btn-secondary"
              @click="resetFilters"
            >
              重置筛选
            </button>
          </div>
        </div>
      </section>

      <!-- Results List -->
      <div class="zii-list-anchor"></div>

      <div v-if="filteredQuestions.length === 0" class="zii-state-card">
        <p>没有找到符合条件的题目，试试清空关键词或放宽筛选条件。</p>
        <button type="button" class="zii-btn zii-btn-secondary" @click="resetFilters">
          重置筛选条件
        </button>
      </div>

      <section v-else class="zii-q-list" aria-label="筛选结果">
        <article
          v-for="q in paginatedQuestions"
          :id="`q-${q.id}`"
          :key="q.id"
          class="zii-q-card"
          :class="{ 'is-incomplete': q.incomplete }"
        >
          <div class="zii-q-meta">
            <span class="zii-meta-pill zii-meta-school">{{ q.school }}</span>
            <span class="zii-meta-pill">{{ q.year }}</span>
            <span class="zii-meta-pill">{{ q.subject }}</span>
            <span v-if="q.qnum" class="zii-meta-pill">第 {{ q.qnum }} 题</span>
            <span v-if="q.score != null" class="zii-meta-pill">{{ q.score }} 分</span>
            <span v-if="hasSolution(q)" class="zii-meta-pill zii-meta-solved">
              {{ q.verified ? '已核验' : '已解答' }}
            </span>
            <span v-if="q.incomplete" class="zii-meta-pill zii-meta-warn">
              回忆不全
            </span>
          </div>

          <div class="zii-q-stem" v-html="renderRichMath(q.stem)"></div>

          <div v-if="q.topics?.length" class="zii-q-topics">
            <button
              v-for="t in q.topics"
              :key="t"
              type="button"
              class="zii-topic-tag zii-topic-btn"
              :class="{ active: selectedTopic === t }"
              @click="selectedTopic = selectedTopic === t ? 'all' : t"
            >
              {{ t }}
            </button>
          </div>

          <div class="zii-q-footer">
            <a
              v-if="getPaperUrl(q)"
              :href="getPaperUrl(q)!"
              class="zii-link-paper"
            >
              原整卷直达 →
            </a>
            <button
              v-if="hasSolution(q)"
              type="button"
              class="zii-btn zii-btn-sm zii-btn-secondary"
              @click="toggleSolution(q.id)"
            >
              {{ openSolutions[q.id] ? '收起 AI 解答' : '查看 AI 解答' }}
            </button>
          </div>

          <div
            v-if="hasSolution(q) && openSolutions[q.id]"
            class="zii-solution-box"
          >
            <div class="zii-solution-title">{{ formatSolutionTitle(q) }}</div>
            <div
              class="zii-solution-body"
              v-html="renderRichMath(q.ai_solution)"
            ></div>
          </div>
        </article>
      </section>

      <!-- Pagination -->
      <nav
        v-if="totalPages > 1"
        class="zii-pagination"
        aria-label="分页导航"
      >
        <button
          type="button"
          class="zii-btn zii-btn-sm zii-btn-secondary"
          :disabled="currentPage <= 1"
          @click="goToPage(currentPage - 1)"
        >
          上一页
        </button>
        <span class="zii-page-info">
          第 <strong>{{ currentPage }}</strong> / {{ totalPages }} 页
        </span>
        <button
          type="button"
          class="zii-btn zii-btn-sm zii-btn-secondary"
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
.zii-filter-page {
  max-width: 1080px;
  margin: 0 auto;
  padding: 28px 20px 64px;
}

.zii-hero {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px 24px;
  margin-bottom: 24px;
}

.zii-hero h1 {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 700;
  line-height: 1.25;
  color: var(--vp-c-text-1);
}

.zii-hero-desc {
  margin: 8px 0 0;
  max-width: 660px;
  font-size: 0.95rem;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}

.zii-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  border-radius: 10px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  border: 1px solid transparent;
  transition: background-color 0.18s, border-color 0.18s, transform 0.12s, opacity 0.18s;
  white-space: nowrap;
}

.zii-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.zii-btn-lg {
  padding: 10px 18px;
  font-size: 0.95rem;
}

.zii-btn-sm {
  padding: 5px 12px;
  font-size: 0.84rem;
  border-radius: 8px;
}

.zii-btn-primary {
  background: var(--vp-c-brand-1);
  color: #fff;
}

.zii-btn-primary:hover:not(:disabled) {
  background: var(--vp-c-brand-2);
  transform: translateY(-1px);
}

.zii-btn-secondary {
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  border-color: var(--vp-c-divider);
}

.zii-btn-secondary:hover:not(:disabled) {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}

.zii-btn-ghost {
  background: transparent;
  color: var(--vp-c-text-2);
  border-color: transparent;
}

.zii-btn-ghost:hover:not(:disabled) {
  color: var(--vp-c-text-1);
  background: var(--vp-c-bg-soft);
}

.zii-state-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 36px 20px;
  margin-bottom: 20px;
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  color: var(--vp-c-text-2);
  text-align: center;
}

.zii-state-error {
  border-color: var(--vp-c-danger-2);
  color: var(--vp-c-danger-1);
}

.zii-state-warn {
  border-color: var(--vp-c-warning-2);
  color: var(--vp-c-warning-1);
  padding: 18px 20px;
}

.zii-spinner {
  width: 28px;
  height: 28px;
  border: 3px solid var(--vp-c-divider);
  border-top-color: var(--vp-c-brand-1);
  border-radius: 50%;
  animation: zii-spin 0.8s linear infinite;
}

@keyframes zii-spin {
  to {
    transform: rotate(360deg);
  }
}

/* Daily random draw card */
.zii-daily-card {
  margin-bottom: 22px;
  padding: 20px;
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
  border: 1.5px solid var(--vp-c-brand-1);
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.04);
}

.zii-daily-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}

.zii-daily-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}

.zii-daily-btns {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* Filter panel */
.zii-filter-panel {
  padding: 18px 20px;
  margin-bottom: 20px;
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-filter-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.zii-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.zii-field-wide {
  grid-column: span 4;
}

.zii-field label {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--vp-c-text-2);
}

.zii-field input,
.zii-field select {
  width: 100%;
  height: 38px;
  padding: 0 12px;
  border-radius: 9px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 0.9rem;
  outline: none;
  transition: border-color 0.16s;
}

.zii-field input:focus,
.zii-field select:focus {
  border-color: var(--vp-c-brand-1);
}

.zii-school-field {
  position: relative;
}

.zii-school-input-wrap {
  position: relative;
}

.zii-school-input-wrap input {
  padding-right: 30px;
}

.zii-clear-icon {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  width: 20px;
  height: 20px;
  border: none;
  border-radius: 50%;
  background: transparent;
  color: var(--vp-c-text-2);
  font-size: 1.1rem;
  line-height: 1;
  cursor: pointer;
}

.zii-clear-icon:hover {
  color: var(--vp-c-text-1);
}

.zii-school-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  max-height: 240px;
  overflow-y: auto;
  margin: 0;
  padding: 6px;
  list-style: none;
  border-radius: 10px;
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.12);
  z-index: 30;
}

.zii-school-option {
  padding: 7px 10px;
  border-radius: 7px;
  font-size: 0.88rem;
  color: var(--vp-c-text-1);
  cursor: pointer;
}

.zii-school-option:hover,
.zii-school-option.active {
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}

.zii-filter-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--vp-c-divider);
}

.zii-checkbox {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 0.88rem;
  color: var(--vp-c-text-1);
  cursor: pointer;
  user-select: none;
}

.zii-checkbox input {
  width: 16px;
  height: 16px;
  accent-color: var(--vp-c-brand-1);
  cursor: pointer;
}

.zii-toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.zii-result-stat {
  font-size: 0.88rem;
  color: var(--vp-c-text-2);
}

.zii-result-stat strong {
  color: var(--vp-c-brand-1);
  font-weight: 700;
}

/* Question cards */
.zii-q-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.zii-q-card {
  padding: 18px 20px;
  border-radius: 12px;
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  transition: border-color 0.16s;
}

.zii-q-card:hover {
  border-color: var(--vp-c-brand-2);
}

.zii-q-card.is-incomplete {
  border-style: dashed;
}

.zii-q-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-bottom: 12px;
}

.zii-meta-pill {
  display: inline-block;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--vp-c-text-2);
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-meta-school {
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.zii-meta-warn {
  color: var(--vp-c-warning-1);
  border-color: var(--vp-c-warning-2);
  background: var(--vp-c-warning-soft);
}

.zii-meta-solved {
  color: #15803d;
  border-color: rgba(22, 163, 74, 0.35);
  background: rgba(22, 163, 74, 0.1);
  font-weight: 600;
}

.dark .zii-meta-solved {
  color: #4ade80;
  border-color: rgba(74, 222, 128, 0.35);
  background: rgba(74, 222, 128, 0.12);
}

.zii-pin-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 9px;
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-text-1);
  font-size: 0.88rem;
}

.zii-pin-banner code {
  font-family: var(--vp-font-family-mono);
  font-size: 0.84rem;
}

.zii-q-stem {
  font-size: 0.96rem;
  line-height: 1.75;
  color: var(--vp-c-text-1);
  word-break: break-word;
}

.zii-q-stem :deep(.zii-math-display) {
  overflow-x: auto;
  overflow-y: hidden;
  padding: 0.55rem 0.25rem;
  margin: 0.35rem 0;
  text-align: center;
}

.zii-q-stem :deep(.zii-math-display .katex-display) {
  margin: 0;
}

.zii-q-stem :deep(.zii-math-fallback) {
  font-family: var(--vp-font-family-mono);
  font-size: 0.86rem;
  padding: 2px 6px;
  border-radius: 6px;
  background: var(--vp-c-bg-soft);
  overflow-x: auto;
}

.zii-q-stem :deep(.zii-inline-code) {
  font-family: var(--vp-font-family-mono);
  font-size: 0.86rem;
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--vp-c-bg-soft);
}

.zii-q-topics {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
}

.zii-topic-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  border: 1px solid transparent;
}

.zii-topic-btn {
  cursor: pointer;
  transition: border-color 0.15s, background-color 0.15s;
}

.zii-topic-btn:hover,
.zii-topic-btn.active {
  border-color: var(--vp-c-brand-1);
}

.zii-q-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--vp-c-divider);
}

.zii-link-paper {
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--vp-c-brand-1);
  text-decoration: none;
}

.zii-link-paper:hover {
  text-decoration: underline;
}

.zii-solution-box {
  margin-top: 14px;
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-solution-title {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--vp-c-text-2);
  margin-bottom: 8px;
}

.zii-solution-body {
  font-size: 0.93rem;
  line-height: 1.75;
  color: var(--vp-c-text-1);
  overflow-x: auto;
}

/* Pagination */
.zii-pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 28px;
}

.zii-page-info {
  font-size: 0.9rem;
  color: var(--vp-c-text-2);
}

.zii-page-info strong {
  color: var(--vp-c-text-1);
}

/* Mobile responsiveness */
@media (max-width: 820px) {
  .zii-filter-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .zii-field-wide {
    grid-column: span 2;
  }
}

@media (max-width: 560px) {
  .zii-filter-page {
    padding: 20px 14px 48px;
  }
  .zii-hero h1 {
    font-size: 1.45rem;
  }
  .zii-hero-actions,
  .zii-hero-actions .zii-btn-lg {
    width: 100%;
  }
  .zii-filter-grid {
    grid-template-columns: 1fr;
  }
  .zii-field-wide {
    grid-column: span 1;
  }
  .zii-q-card,
  .zii-daily-card,
  .zii-filter-panel {
    padding: 14px;
  }
  .zii-toolbar-right {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
