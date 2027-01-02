<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { withBase } from 'vitepress'

interface ManifestYear {
  year: number
  total: number
  complete: number
  incomplete: number
  solved: number
  human_solved: number
  ai_solved: number
  packs: string[]
  solution_shards?: Array<{
    id: string
    pack: string
    path: string
    count: number
    bytes: number
    schools: string[]
  }>
}

interface Manifest {
  schema_version?: number
  years?: ManifestYear[]
  totals?: {
    total: number
    complete: number
    incomplete: number
    solved: number
    human_solved: number
    ai_solved: number
  }
}

interface SchoolEntry {
  code: string
  name: string
  aliases?: string[]
}

interface Question {
  id: string
  legacy_id?: string
  year: number
  subject: string
  subject_code?: string
  solution_pack?: string
  solution_shard?: string
  school: string
  school_code?: string
  source_type?: string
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

interface HumanSolution {
  author?: string
  solved_at?: string
  verified?: boolean
  content: string
}

interface AiSolution {
  model?: string
  author?: string
  solved_at?: string
  verified?: boolean
  content: string
}

interface KnowledgePointRef {
  name: string
  brief?: string
}

interface SolutionEntry {
  human_solutions?: HumanSolution[]
  ai_solutions?: AiSolution[]
  knowledge_points?: KnowledgePointRef[]
  method_tags?: KnowledgePointRef[]
  pending_knowledge_points?: KnowledgePointRef[]
  difficulty?: number | null
}

interface KnowledgeEntry {
  name: string
  aliases?: string[]
  chapter?: string
  order?: number
  syllabus_points?: string[]
}

type KnowledgeJson = Record<string, KnowledgeEntry[] | unknown>

interface KatexLike {
  renderToString: (
    tex: string,
    options?: { displayMode?: boolean; throwOnError?: boolean; strict?: string }
  ) => string
}

const loading = ref(true)
const error = ref('')
const failedYears = ref<number[]>([])
const retryingFailedYears = ref(false)
const katexReady = ref(false)
let katexLib: KatexLike | null = null

const manifest = ref<Manifest | null>(null)
const schoolsList = ref<SchoolEntry[]>([])
const knowledgeTree = ref<KnowledgeJson>({})
const wikiMap = ref<Record<string, string>>({}) // canonical/alias lower -> '/wiki/<subj>/<name>'

// Sharded caches (in-memory per browser session)
const yearQuestionsCache = new Map<number, Question[]>()
const loadedYears = ref<number[]>([])
const solutionPackCache = new Map<string, Record<string, SolutionEntry>>()
const solutionPackLoads = new Map<string, Promise<Record<string, SolutionEntry>>>()
const solutionPackVersion = ref(0) // bump to trigger reactivity when a pack finishes loading
const loadingSolutionFor = ref<Record<string, boolean>>({})
const solutionLoadError = ref<Record<string, string>>({})

// Flattened questions from all currently loaded years
const questions = ref<Question[]>([])

// Filter states
const selectedYear = ref<string>('all')
const selectedCategory = ref<string>('all')
const selectedSection = ref<string>('all')
const schoolQuery = ref<string>('')
const selectedSchool = ref<string>('')
const schoolDropdownOpen = ref(false)
const selectedPoint = ref<string>('all')
const solutionFilter = ref<'all' | 'solved' | 'unsolved'>('all')
const difficultyFilter = ref<'all' | 'easy' | 'medium' | 'hard' | 'unrated'>('all')
const hideIncomplete = ref<boolean>(true)
const forcedShowIncompleteById = ref<boolean>(false)
const isSchoolComposing = ref<boolean>(false)
const mobileFilterOpen = ref<boolean>(false)
const keyword = ref<string>('')
const targetQuestionId = ref<string>('')
const idMap = ref<Record<string, string>>({})
let urlSyncTimer: ReturnType<typeof setTimeout> | null = null

// Pagination
const pageSize = 20
const currentPage = ref(1)
const loadingPageSolutions = ref(false)

// Random daily draw
const randomQuestion = ref<Question | null>(null)
const randomEmptyMsg = ref('')

// Expanded solutions set (by canonical question id)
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
    const mod = await import('katex')
    katexLib = (mod.default || mod) as unknown as KatexLike
    katexReady.value = true
  } catch (err) {
    console.warn('[QuestionFilter] KaTeX load failed:', err)
  }
}

function getPackName(q: Question): string {
  if (q.solution_pack) return q.solution_pack
  const code = q.subject_code || ''
  if (code === 'MA' || q.subject === '数学分析') return 'MA'
  if (code === 'HA' || q.subject === '高等代数') return 'HA'
  return 'MIX'
}

function getSolutionShardName(q: Question): string {
  return q.solution_shard || getPackName(q)
}

function getCachedSolution(q: Question): SolutionEntry | null {
  // Read reactive counter so Vue updates when a lazy pack resolves
  void solutionPackVersion.value
  const key = `${q.year}/${getSolutionShardName(q)}`
  const pack = solutionPackCache.get(key)
  if (!pack) return null
  return pack[q.id] || null
}

async function ensureSolutionPack(year: number, shardName: string): Promise<Record<string, SolutionEntry>> {
  const key = `${year}/${shardName}`
  const existing = solutionPackCache.get(key)
  if (existing) return existing
  const inFlight = solutionPackLoads.get(key)
  if (inFlight) return inFlight

  const request = (async () => {
    const res = await fetch(withBase(`/data/${year}/solutions/${shardName}.json`))
    if (!res.ok) {
      throw new Error(`加载解答分包失败（${year}/${shardName}.json，HTTP ${res.status}）`)
    }
    const data = (await res.json()) as Record<string, SolutionEntry>
    const pack = data && typeof data === 'object' ? data : {}
    solutionPackCache.set(key, pack)
    solutionPackVersion.value += 1
    return pack
  })()
  solutionPackLoads.set(key, request)
  try {
    return await request
  } finally {
    if (solutionPackLoads.get(key) === request) solutionPackLoads.delete(key)
  }
}

function rebuildQuestionsList() {
  const sortedYears = [...loadedYears.value].sort((a, b) => b - a)
  const merged: Question[] = []
  for (const y of sortedYears) {
    const list = yearQuestionsCache.get(y)
    if (list) merged.push(...list)
  }
  questions.value = merged
}

async function ensureYearLoaded(year: number): Promise<void> {
  if (yearQuestionsCache.has(year)) return
  const res = await fetch(withBase(`/data/${year}/questions.json`))
  if (!res.ok) {
    throw new Error(`加载 ${year} 年题干数据失败（HTTP ${res.status}）`)
  }
  const data = (await res.json()) as Question[]
  yearQuestionsCache.set(year, Array.isArray(data) ? data : [])
  if (!loadedYears.value.includes(year)) {
    loadedYears.value = [...loadedYears.value, year].sort((a, b) => b - a)
  }
  rebuildQuestionsList()
}

function normalizeWikiKey(name: string): string {
  return name.trim().replace(/\s+/g, '').toLowerCase()
}

function buildWikiLookup(raw: KnowledgeJson) {
  const map: Record<string, string> = {}
  for (const [subj, entries] of Object.entries(raw)) {
    if (subj === 'pending_knowledge' || !Array.isArray(entries)) continue
    for (const entry of entries as KnowledgeEntry[]) {
      if (!entry?.name) continue
      const canon = entry.name.trim()
      const href = withBase(
        `/wiki/${encodeURIComponent(subj)}/${encodeURIComponent(canon)}`
      )
      map[normalizeWikiKey(canon)] = href
      for (const al of entry.aliases || []) {
        if (al) map[normalizeWikiKey(al)] = href
      }
    }
  }
  wikiMap.value = map
}

function parseYearFromId(qid: string): number | null {
  const m = qid.match(/^(\d{4})-/)
  return m ? Number(m[1]) : null
}

function resolveMappedId(qid: string): string {
  if (!qid) return ''
  return idMap.value[qid] || qid
}

function findQuestionByIdOrLegacy(qid: string): Question | undefined {
  if (!qid) return undefined
  const mapped = resolveMappedId(qid)
  return (
    questions.value.find((q) => q.id === qid) ||
    questions.value.find((q) => q.id === mapped) ||
    questions.value.find((q) => q.legacy_id === qid)
  )
}

function getDifficultyMeta(
  diff?: number | null
): { label: string; cls: string; title: string } | null {
  if (diff == null || Number.isNaN(Number(diff))) return null
  const d = Math.round(Number(diff))
  if (d < 1 || d > 5) return null
  if (d <= 2) return { label: '基础', cls: 'zii-meta-diff-easy', title: `AI 评估难度：${d}/5` }
  if (d === 3) return { label: '中等', cls: 'zii-meta-diff-medium', title: `AI 评估难度：${d}/5` }
  return { label: '拔高', cls: 'zii-meta-diff-hard', title: `AI 评估难度：${d}/5` }
}

async function loadInitialData() {
  loading.value = true
  error.value = ''
  failedYears.value = []
  try {
    const [, mRes, sRes, kRes, idMapRes] = await Promise.all([
      loadKatex(),
      fetch(withBase('/data/manifest.json')),
      fetch(withBase('/data/schools.json')),
      fetch(withBase('/data/knowledge.json')).catch(() => null),
      targetQuestionId.value
        ? fetch(withBase('/data/id_map.json')).catch(() => null)
        : Promise.resolve(null),
    ])
    if (!mRes.ok) {
      throw new Error(`加载 manifest.json 失败（HTTP ${mRes.status}）`)
    }
    manifest.value = (await mRes.json()) as Manifest

    if (sRes.ok) {
      const sData = await sRes.json()
      schoolsList.value = Array.isArray(sData) ? sData : []
    }
    if (kRes && kRes.ok) {
      const kData = (await kRes.json()) as KnowledgeJson
      if (kData && typeof kData === 'object') {
        knowledgeTree.value = kData
        buildWikiLookup(kData)
        // 兼容旧 ?topic= 与未知 ?point=：查不到规范知识点时安全忽略
        if (selectedPoint.value !== 'all' && !canonicalPoints.value.has(selectedPoint.value)) {
          selectedPoint.value = 'all'
        }
      }
    }
    if (idMapRes && idMapRes.ok) {
      const imData = await idMapRes.json()
      if (imData && typeof imData === 'object') {
        idMap.value = imData as Record<string, string>
      }
    }

    const years = (manifest.value?.years || [])
      .map((y) => y.year)
      .sort((a, b) => b - a)

    if (selectedYear.value !== 'all' && !years.includes(Number(selectedYear.value))) {
      selectedYear.value = 'all'
    }

    // Load every year up front with partial-failure tolerance so one bad
    // network request does not take down the entire filter page.
    const results = await Promise.allSettled(years.map((y) => ensureYearLoaded(y)))
    const failed: number[] = []
    results.forEach((result, idx) => {
      if (result.status === 'rejected') {
        console.warn(`[QuestionFilter] Year ${years[idx]} load failed:`, result.reason)
        failed.push(years[idx])
      }
    })
    failedYears.value = failed
    if (years.length > 0 && failed.length === years.length) {
      throw new Error('所有年份题干数据均加载失败，请检查网络后重试。')
    }

    // If ?school= came in as an alias or code (e.g. ?school=BNU), normalize to canonical name.
    // Unknown/partial names fall back to fuzzy school search instead of an exact mismatch.
    if (selectedSchool.value) {
      const matched = resolveSchoolByAliasOrCode(selectedSchool.value)
      if (matched) {
        selectedSchool.value = matched.name
        schoolQuery.value = matched.name
      } else {
        selectedSchool.value = ''
      }
    }

    // If ?id= is set, resolve old parent/legacy id -> canonical id and lazy-load its solution pack
    if (targetQuestionId.value) {
      const found = findQuestionByIdOrLegacy(targetQuestionId.value)
      if (found) {
        targetQuestionId.value = found.id
        if (hasSolution(found)) {
          openSolutions.value[found.id] = true
          await loadSolutionForQuestion(found)
        }
      } else {
        // Do not leave the page stuck on an empty pinned view for an invalid id.
        clearTargetId()
      }
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : '数据加载失败，请稍后重试。'
  } finally {
    loading.value = false
  }
}

function getPaperCategory(q: Question): string {
  const pack = getPackName(q)
  if (pack === 'MA') return '数学分析'
  if (pack === 'HA') return '高等代数'
  return '专业综合'
}

const canonicalPoints = computed(() => {
  const names = new Set<string>()
  for (const [subj, raw] of Object.entries(knowledgeTree.value)) {
    if (subj === 'pending_knowledge' || !Array.isArray(raw)) continue
    for (const entry of raw as KnowledgeEntry[]) {
      if (entry?.name) names.add(entry.name.trim())
    }
  }
  return names
})

const tagToKnowledge = computed(() => {
  const map = new Map<string, { subject: string; chapter: string }>()
  for (const [subj, raw] of Object.entries(knowledgeTree.value)) {
    if (subj === 'pending_knowledge' || !Array.isArray(raw)) continue
    for (const entry of raw as KnowledgeEntry[]) {
      if (entry?.name) {
        map.set(entry.name.trim(), {
          subject: subj,
          chapter: entry.chapter || '未分章',
        })
      }
    }
  }
  return map
})

function getQuestionSections(q: Question): string[] {
  const sections = new Set<string>()
  for (const tag of q.knowledge_tags || []) {
    const meta = tagToKnowledge.value.get(tag)
    if (meta) sections.add(meta.subject)
  }
  if (sections.size === 0) {
    sections.add(getPaperCategory(q))
  }
  return Array.from(sections)
}

function applyUrlQuery() {
  if (typeof window === 'undefined') return
  const params = new URLSearchParams(window.location.search)
  const yr = params.get('year')
  const cat = params.get('category')
  const subj = params.get('subject')
  const sec = params.get('section')
  const sch = params.get('school')
  const point = params.get('point')
  const legacyTopic = params.get('topic')
  const solved = params.get('solved')
  const diff = params.get('difficulty')
  const kw = params.get('q')
  const qid = params.get('id')

  if (yr) selectedYear.value = yr
  if (cat && ['数学分析', '高等代数', '专业综合'].includes(cat)) {
    selectedCategory.value = cat
  } else if (subj) {
    if (subj === '数学分析') selectedCategory.value = '数学分析'
    else if (subj === '高等代数') selectedCategory.value = '高等代数'
    else selectedCategory.value = '专业综合'
  }
  if (sec) selectedSection.value = sec
  if (sch) {
    selectedSchool.value = sch
    schoolQuery.value = sch
  }
  if (point || legacyTopic) selectedPoint.value = point || legacyTopic || 'all'
  if (solved === 'solved' || solved === 'unsolved') {
    solutionFilter.value = solved
  }
  if (diff && ['easy', 'medium', 'hard', 'unrated'].includes(diff)) {
    difficultyFilter.value = diff as 'easy' | 'medium' | 'hard' | 'unrated'
  }
  if (kw) keyword.value = kw
  if (qid) {
    targetQuestionId.value = qid
    if (hideIncomplete.value) {
      hideIncomplete.value = false
      forcedShowIncompleteById.value = true
    }
  }
}

function syncUrlQuery() {
  if (typeof window === 'undefined' || loading.value || targetQuestionId.value) return
  const url = new URL(window.location.href)
  const params = new URLSearchParams()
  if (selectedYear.value !== 'all') params.set('year', selectedYear.value)
  if (selectedCategory.value !== 'all') params.set('category', selectedCategory.value)
  if (selectedSection.value !== 'all') params.set('section', selectedSection.value)
  const schoolVal = selectedSchool.value || schoolQuery.value.trim()
  if (schoolVal) params.set('school', schoolVal)
  if (selectedPoint.value !== 'all') params.set('point', selectedPoint.value)
  if (solutionFilter.value !== 'all') params.set('solved', solutionFilter.value)
  if (difficultyFilter.value !== 'all') params.set('difficulty', difficultyFilter.value)
  if (keyword.value.trim()) params.set('q', keyword.value.trim())
  const nextSearch = params.toString()
  if (url.search !== (nextSearch ? `?${nextSearch}` : '')) {
    url.search = nextSearch
    window.history.replaceState({}, '', url.toString())
  }
}

function scheduleSyncUrl() {
  if (urlSyncTimer) clearTimeout(urlSyncTimer)
  urlSyncTimer = setTimeout(() => {
    syncUrlQuery()
  }, 300)
}

async function retryFailedYears() {
  if (retryingFailedYears.value || failedYears.value.length === 0) return
  retryingFailedYears.value = true
  try {
    const targets = [...failedYears.value]
    const results = await Promise.allSettled(targets.map((y) => ensureYearLoaded(y)))
    const stillFailed: number[] = []
    results.forEach((result, idx) => {
      if (result.status === 'rejected') {
        stillFailed.push(targets[idx])
      }
    })
    failedYears.value = stillFailed
  } finally {
    retryingFailedYears.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  applyUrlQuery()
  loadInitialData().then(() => {
    if (targetQuestionId.value && typeof window !== 'undefined') {
      requestAnimationFrame(() => {
        const el = document.querySelector(`[data-qid="${CSS.escape(targetQuestionId.value)}"]`)
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
      })
    }
  })
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
  if (urlSyncTimer) clearTimeout(urlSyncTimer)
})

const availableYears = computed(() => {
  const fromManifest = (manifest.value?.years || []).map((y) => y.year)
  return Array.from(new Set(fromManifest)).sort((a, b) => b - a)
})

const schoolByName = computed(() => {
  const map = new Map<string, SchoolEntry>()
  for (const s of schoolsList.value) {
    if (s?.name) map.set(s.name, s)
  }
  return map
})

function resolveSchoolByAliasOrCode(raw: string): SchoolEntry | undefined {
  const q = raw.trim().toLowerCase()
  if (!q) return undefined
  return schoolsList.value.find((s) => {
    if (s.name.toLowerCase() === q) return true
    if ((s.code || '').toLowerCase() === q) return true
    return (s.aliases || []).some((a) => a.toLowerCase() === q)
  })
}

function schoolMatchesQuery(schoolName: string, rawQuery: string): boolean {
  const kw = rawQuery.trim().toLowerCase()
  if (!kw) return true
  if (schoolName.toLowerCase().includes(kw)) return true
  const entry = schoolByName.value.get(schoolName)
  if (!entry) return false
  if ((entry.code || '').toLowerCase().includes(kw)) return true
  return (entry.aliases || []).some((a) => a.toLowerCase().includes(kw))
}

const yearScopedQuestions = computed(() => {
  const yr = selectedYear.value
  if (yr === 'all') return questions.value
  return questions.value.filter((q) => String(q.year) === yr)
})

const visibleYearQuestions = computed(() => {
  if (!hideIncomplete.value) return yearScopedQuestions.value
  return yearScopedQuestions.value.filter((q) => !q.incomplete)
})

const categoryScopedQuestions = computed(() => {
  const cat = selectedCategory.value
  if (cat === 'all') return visibleYearQuestions.value
  return visibleYearQuestions.value.filter((q) => getPaperCategory(q) === cat)
})

const sectionScopedQuestions = computed(() => {
  const sec = selectedSection.value
  if (sec === 'all') return categoryScopedQuestions.value
  return categoryScopedQuestions.value.filter((q) => getQuestionSections(q).includes(sec))
})

const paperCategories = computed(() => {
  const order = ['数学分析', '高等代数', '专业综合']
  const counts = new Map<string, number>()
  for (const name of order) counts.set(name, 0)
  for (const q of visibleYearQuestions.value) {
    const cat = getPaperCategory(q)
    counts.set(cat, (counts.get(cat) || 0) + 1)
  }
  return order.map((name) => ({ name, count: counts.get(name) || 0 }))
})

const sectionOptions = computed(() => {
  const counts = new Map<string, number>()
  for (const q of categoryScopedQuestions.value) {
    for (const sec of getQuestionSections(q)) {
      counts.set(sec, (counts.get(sec) || 0) + 1)
    }
  }
  const selected = selectedSection.value
  const preferred = [
    '数学分析', '高等代数', '空间解析几何', '常微分方程', '微分几何',
    '概率论', '数理统计', '复变函数', '实变函数', '近世代数', '初等数论', '专业综合',
  ]
  return Array.from(counts.entries())
    .filter(([name, count]) => count > 0 || name === selected)
    .sort((a, b) => {
      const ia = preferred.indexOf(a[0])
      const ib = preferred.indexOf(b[0])
      if (ia !== -1 && ib !== -1) return ia - ib
      if (ia !== -1) return -1
      if (ib !== -1) return 1
      return b[1] - a[1] || a[0].localeCompare(b[0], 'zh-CN')
    })
    .map(([name, count]) => ({ name, count }))
})

const recentYears = computed(() => availableYears.value.slice(0, 4))
const olderYears = computed(() => availableYears.value.slice(4))

const yearCounts = computed(() => {
  const map = new Map<string, number>()
  const pool = hideIncomplete.value ? questions.value.filter((q) => !q.incomplete) : questions.value
  for (const q of pool) {
    const k = String(q.year)
    map.set(k, (map.get(k) || 0) + 1)
  }
  return map
})

const totalVisibleCount = computed(() =>
  hideIncomplete.value ? questions.value.filter((q) => !q.incomplete).length : questions.value.length
)

const schools = computed(() => {
  const set = new Set<string>()
  for (const q of sectionScopedQuestions.value) {
    if (q.school) set.add(q.school)
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, 'zh-CN'))
})

const matchedSchools = computed(() => {
  const kw = schoolQuery.value.trim()
  if (!kw) return schools.value
  return schools.value.filter((s) => schoolMatchesQuery(s, kw))
})

const groupedPoints = computed(() => {
  const counts = new Map<string, number>()
  for (const q of sectionScopedQuestions.value) {
    for (const tag of q.knowledge_tags || []) {
      if (tag) counts.set(tag, (counts.get(tag) || 0) + 1)
    }
  }
  const visible = (name: string) => (counts.get(name) || 0) > 0 || name === selectedPoint.value
  const groups: Array<{ key: string; label: string; items: Array<{ name: string; count: number }> }> = []
  const used = new Set<string>()
  for (const [subj, raw] of Object.entries(knowledgeTree.value)) {
    if (subj === 'pending_knowledge' || !Array.isArray(raw)) continue
    const byChapter = new Map<string, Array<{ name: string; order: number }>>()
    for (const entry of raw as KnowledgeEntry[]) {
      if (!entry?.name || used.has(entry.name.trim())) continue
      const chapter = entry.chapter || '未分章'
      const arr = byChapter.get(chapter) || []
      arr.push({
        name: entry.name.trim(),
        order: typeof entry.order === 'number' ? entry.order : Number.MAX_SAFE_INTEGER,
      })
      byChapter.set(chapter, arr)
    }
    for (const [chapter, pts] of byChapter) {
      const ordered = pts.sort((a, b) => a.order - b.order || a.name.localeCompare(b.name, 'zh-CN'))
      const items = ordered
        .filter((p) => visible(p.name))
        .map((p) => ({ name: p.name, count: counts.get(p.name) || 0 }))
      if (items.length > 0) {
        groups.push({ key: `${subj}/${chapter}`, label: `${subj} · ${chapter}`, items })
        for (const p of ordered) used.add(p.name)
      }
    }
  }
  const extra = new Set<string>()
  for (const q of sectionScopedQuestions.value) {
    for (const tag of q.knowledge_tags || []) {
      if (tag && !used.has(tag) && visible(tag)) extra.add(tag)
    }
  }
  if (extra.size > 0) {
    groups.push({
      key: '其他标签',
      label: '其他标签',
      items: Array.from(extra)
        .sort((a, b) => a.localeCompare(b, 'zh-CN'))
        .map((t) => ({ name: t, count: counts.get(t) || 0 })),
    })
  }
  return groups
})

const totalIncompleteCount = computed(
  () => yearScopedQuestions.value.filter((q) => q.incomplete).length
)

function hasSolution(q: Question): boolean {
  return Boolean(q.has_solution || q.has_human_solution || q.has_ai_solution)
}

const filteredQuestions = computed(() => {
  const targetId = targetQuestionId.value
  if (targetId) {
    const mapped = resolveMappedId(targetId)
    return questions.value.filter(
      (q) => q.id === targetId || q.id === mapped || q.legacy_id === targetId
    )
  }

  const yr = selectedYear.value
  const cat = selectedCategory.value
  const sec = selectedSection.value
  const schoolExact = selectedSchool.value
  const schoolFuzzy = schoolQuery.value.trim()
  const point = selectedPoint.value
  const solFilter = solutionFilter.value
  const diffFilter = difficultyFilter.value
  const hideInc = hideIncomplete.value
  const kw = keyword.value.trim().toLowerCase()

  return questions.value.filter((q) => {
    if (yr !== 'all' && String(q.year) !== yr) return false
    if (cat !== 'all' && getPaperCategory(q) !== cat) return false
    if (sec !== 'all' && !getQuestionSections(q).includes(sec)) return false
    if (schoolExact) {
      if (q.school !== schoolExact) return false
    } else if (schoolFuzzy) {
      if (!q.school || !schoolMatchesQuery(q.school, schoolFuzzy)) return false
    }
    if (point !== 'all') {
      if (!q.knowledge_tags || !q.knowledge_tags.includes(point)) return false
    }
    if (solFilter === 'solved' && !hasSolution(q)) return false
    if (solFilter === 'unsolved' && hasSolution(q)) return false
    if (diffFilter !== 'all') {
      const d = q.difficulty
      if (diffFilter === 'unrated') {
        if (d != null) return false
      } else if (diffFilter === 'easy') {
        if (d == null || d < 1 || d > 2) return false
      } else if (diffFilter === 'medium') {
        if (d !== 3) return false
      } else if (diffFilter === 'hard') {
        if (d == null || d < 4 || d > 5) return false
      }
    }
    if (hideInc && q.incomplete) return false
    if (kw) {
      const schEntry = q.school ? schoolByName.value.get(q.school) : undefined
      const hay = [
        q.stem || '',
        q.school || '',
        schEntry?.code || '',
        ...(schEntry?.aliases || []),
        q.subject || '',
        (q.knowledge_tags || []).join(' '),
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

const visibleSolvedQuestions = computed(() =>
  paginatedQuestions.value.filter((q) => hasSolution(q))
)
const allVisibleSolutionsOpen = computed(
  () =>
    visibleSolvedQuestions.value.length > 0 &&
    visibleSolvedQuestions.value.every((q) => openSolutions.value[q.id])
)

const targetQuestionLabel = computed(() => {
  if (!targetQuestionId.value) return ''
  const q = findQuestionByIdOrLegacy(targetQuestionId.value)
  if (!q) return ''
  const parts = [`${q.year} 年`, q.school, q.subject]
  if (q.qnum) parts.push(`第 ${q.qnum} 题`)
  return parts.filter(Boolean).join(' · ')
})

// Active filter chips shown above results for one-click clearing
const activeChips = computed(() => {
  const chips: Array<{ key: string; label: string; clear: () => void }> = []
  if (selectedYear.value !== 'all') {
    chips.push({ key: 'year', label: `年份：${selectedYear.value}`, clear: () => { selectedYear.value = 'all' } })
  }
  if (selectedCategory.value !== 'all') {
    chips.push({ key: 'category', label: `类别：${selectedCategory.value}`, clear: () => { selectedCategory.value = 'all' } })
  }
  if (selectedSection.value !== 'all') {
    chips.push({ key: 'section', label: `板块：${selectedSection.value}`, clear: () => { selectedSection.value = 'all' } })
  }
  const schoolVal = selectedSchool.value || schoolQuery.value.trim()
  if (schoolVal) {
    chips.push({ key: 'school', label: `高校：${schoolVal}`, clear: clearSchool })
  }
  if (selectedPoint.value !== 'all') {
    chips.push({ key: 'point', label: `知识点：${selectedPoint.value}`, clear: () => { selectedPoint.value = 'all' } })
  }
  if (solutionFilter.value !== 'all') {
    chips.push({
      key: 'solved',
      label: solutionFilter.value === 'solved' ? '状态：已解答' : '状态：未解答',
      clear: () => { solutionFilter.value = 'all' },
    })
  }
  if (difficultyFilter.value !== 'all') {
    const labelMap: Record<string, string> = { easy: '基础', medium: '中等', hard: '拔高', unrated: '未评估' }
    chips.push({
      key: 'difficulty',
      label: `难度：${labelMap[difficultyFilter.value] || difficultyFilter.value}`,
      clear: () => { difficultyFilter.value = 'all' },
    })
  }
  if (keyword.value.trim()) {
    chips.push({ key: 'keyword', label: `关键词：${keyword.value.trim()}`, clear: () => { keyword.value = '' } })
  }
  return chips
})

// When year/category/section changes, drop dependent filters that no longer have any
// matching questions so the selects never show a stale value with zero results.
watch([selectedYear, selectedCategory, selectedSection, hideIncomplete, loading], () => {
  if (loading.value) return
  const catPool = categoryScopedQuestions.value
  if (
    selectedSection.value !== 'all' &&
    !catPool.some((q) => getQuestionSections(q).includes(selectedSection.value))
  ) {
    selectedSection.value = 'all'
  }
  const secPool = sectionScopedQuestions.value
  if (
    selectedPoint.value !== 'all' &&
    !secPool.some((q) => (q.knowledge_tags || []).includes(selectedPoint.value))
  ) {
    selectedPoint.value = 'all'
  }
  if (
    selectedSchool.value &&
    !secPool.some((q) => q.school === selectedSchool.value)
  ) {
    const previousSchool = selectedSchool.value
    selectedSchool.value = ''
    if (schoolQuery.value === previousSchool) schoolQuery.value = ''
  }
})

watch(
  [
    selectedYear,
    selectedCategory,
    selectedSection,
    selectedSchool,
    schoolQuery,
    selectedPoint,
    solutionFilter,
    difficultyFilter,
    hideIncomplete,
  ],
  () => {
    currentPage.value = 1
    randomEmptyMsg.value = ''
    syncUrlQuery()
  }
)

watch(keyword, () => {
  currentPage.value = 1
  randomEmptyMsg.value = ''
  scheduleSyncUrl()
})

watch(totalPages, (maxPage) => {
  if (currentPage.value > maxPage) currentPage.value = maxPage
})

function selectSchool(name: string) {
  selectedSchool.value = name
  schoolQuery.value = name
  schoolDropdownOpen.value = false
}

function onSchoolInput() {
  if (isSchoolComposing.value) return
  if (selectedSchool.value && schoolQuery.value !== selectedSchool.value) {
    selectedSchool.value = ''
  }
  schoolDropdownOpen.value = true
}

function onSchoolCompositionEnd() {
  isSchoolComposing.value = false
  onSchoolInput()
}

function clearSchool() {
  selectedSchool.value = ''
  schoolQuery.value = ''
  schoolDropdownOpen.value = false
}

function clearTargetId() {
  targetQuestionId.value = ''
  if (forcedShowIncompleteById.value) {
    hideIncomplete.value = true
    forcedShowIncompleteById.value = false
  }
  if (typeof window !== 'undefined') {
    const url = new URL(window.location.href)
    url.searchParams.delete('id')
    window.history.replaceState({}, '', url.toString())
  }
}

function resetFilters() {
  targetQuestionId.value = ''
  forcedShowIncompleteById.value = false
  selectedYear.value = 'all'
  selectedCategory.value = 'all'
  selectedSection.value = 'all'
  selectedSchool.value = ''
  schoolQuery.value = ''
  selectedPoint.value = 'all'
  solutionFilter.value = 'all'
  difficultyFilter.value = 'all'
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

async function loadSolutionForQuestion(q: Question) {
  const shardName = getSolutionShardName(q)
  const key = `${q.year}/${shardName}`
  if (solutionPackCache.has(key) || loadingSolutionFor.value[q.id]) return
  loadingSolutionFor.value[q.id] = true
  solutionLoadError.value[q.id] = ''
  try {
    await ensureSolutionPack(q.year, shardName)
  } catch (err) {
    console.warn(`[QuestionFilter] Solution pack load failed (${key}):`, err)
    solutionLoadError.value[q.id] = '解答加载失败，请检查网络后重试。'
  } finally {
    loadingSolutionFor.value[q.id] = false
  }
}

async function toggleVisiblePageSolutions() {
  if (loadingPageSolutions.value || visibleSolvedQuestions.value.length === 0) return
  if (allVisibleSolutionsOpen.value) {
    for (const q of visibleSolvedQuestions.value) openSolutions.value[q.id] = false
    return
  }

  loadingPageSolutions.value = true
  try {
    const requests: Promise<void>[] = []
    for (const q of visibleSolvedQuestions.value) {
      openSolutions.value[q.id] = true
      requests.push(loadSolutionForQuestion(q))
    }
    await Promise.all(requests)
  } finally {
    loadingPageSolutions.value = false
  }
}

async function toggleSolution(q: Question) {
  if (loadingSolutionFor.value[q.id]) return
  const next = !openSolutions.value[q.id]
  openSolutions.value[q.id] = next
  if (next) {
    await loadSolutionForQuestion(q)
  }
}

async function retrySolution(q: Question) {
  if (loadingSolutionFor.value[q.id]) return
  await loadSolutionForQuestion(q)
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

function getWikiLink(name: string): string | null {
  if (!name) return null
  return wikiMap.value[normalizeWikiKey(name)] || null
}

function hasKnowledgeRefs(entry: SolutionEntry | null | undefined): boolean {
  return !!(
    entry?.knowledge_points?.length ||
    entry?.method_tags?.length ||
    entry?.pending_knowledge_points?.length
  )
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
  // Markdown headings (### / ####) inside solutions
  out = out.replace(
    /^(?:####|###)\s+(.+)$/gm,
    '<h4 class="zii-sol-heading">$1</h4>'
  )
  // Simple unordered / ordered list items
  out = out.replace(/^\s*[-*]\s+(.+)$/gm, '<div class="zii-sol-li">• $1</div>')
  out = out.replace(/^\s*(\d+)\.\s+(.+)$/gm, '<div class="zii-sol-li">$1. $2</div>')
  // Inline code
  out = out.replace(/`([^`\n]+)`/g, '<code class="zii-inline-code">$1</code>')
  // Bold
  out = out.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>')
  // Remove redundant blank lines right around rendered headings / list items
  out = out.replace(/(<\/h4>|<\/div>)\s*\r?\n+/g, '$1')
  // Line breaks
  out = out.replace(/\r?\n{2,}/g, '<br><br>').replace(/\r?\n/g, '<br>')
  return out
}

const MATH_TOKEN_RE =
  /```math\s*\r?\n([\s\S]*?)\r?\n```|\$\$([\s\S]*?)\$\$|\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|(?<!\\)\$(?!\s)((?:\\.|[^$\\\n])+?)(?<!\s)\$/gi

function renderRichMath(raw?: string | null): string {
  if (!raw) return ''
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

function formatHumanTitle(sol: HumanSolution): string {
  const author = (sol.author || '').trim()
  const dateStr = (sol.solved_at || '').trim().slice(0, 10)
  return ['✅ 人工解答', author, dateStr].filter(Boolean).join(' · ')
}

function formatAiTitle(sol: AiSolution): string {
  const author = (sol.author || sol.model || '').trim()
  const dateStr = (sol.solved_at || '').trim().slice(0, 10)
  if (sol.verified) {
    return ['✅ AI 解答（已人工核验）', author, dateStr].filter(Boolean).join(' · ')
  }
  return ['⚠️ AI 参考解答', author, dateStr, '待人工核验'].filter(Boolean).join(' · ')
}
</script>

<template>
  <div class="zii-filter-page">
    <header class="zii-hero">
      <div class="zii-hero-main">
        <h1>交互式筛题与随机抽题</h1>
        <p class="zii-hero-desc">
          按年份、科目、高校（支持简称与英文缩写如 <code>BNU</code> / <code>FDU</code> / <code>北师</code>）与知识点精准筛选真题。题干与长解答分片存储，展开解答时按需加载。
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
      <p>正在加载轻量化题库索引...</p>
    </div>

    <div v-else-if="error" class="zii-state-card zii-state-error">
      <p>{{ error }}</p>
      <button type="button" class="zii-btn zii-btn-secondary" @click="loadInitialData">
        重新加载
      </button>
    </div>

    <template v-else>
      <section v-if="failedYears.length" class="zii-state-card zii-state-warn">
        <p>
          部分年份题干加载失败（{{ failedYears.join('、') }}），其余年份仍可正常筛选。
        </p>
        <button
          type="button"
          class="zii-btn zii-btn-sm zii-btn-secondary"
          :disabled="retryingFailedYears"
          @click="retryFailedYears"
        >
          {{ retryingFailedYears ? '正在重试...' : '重试加载失败年份' }}
        </button>
      </section>

      <!-- Random draw result panel -->
      <section v-if="randomEmptyMsg" class="zii-state-card zii-state-warn">
        <p>{{ randomEmptyMsg }}</p>
      </section>

      <section
        v-if="randomQuestion"
        class="zii-daily-card"
        :data-qid="randomQuestion.id"
        aria-label="今日一练"
      >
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
            v-if="randomQuestion.has_human_solution"
            class="zii-meta-pill zii-meta-human"
          >
            人工解答
          </span>
          <span
            v-else-if="hasSolution(randomQuestion)"
            class="zii-meta-pill zii-meta-solved"
          >
            {{ randomQuestion.verified ? '已核验' : '已解答' }}
          </span>
          <span
            v-if="getDifficultyMeta(randomQuestion.difficulty)"
            class="zii-meta-pill"
            :class="getDifficultyMeta(randomQuestion.difficulty)!.cls"
            :title="getDifficultyMeta(randomQuestion.difficulty)!.title"
          >
            {{ getDifficultyMeta(randomQuestion.difficulty)!.label }}
          </span>
        </div>

        <div class="zii-q-stem" v-html="renderRichMath(randomQuestion.stem)"></div>

        <div v-if="randomQuestion.knowledge_tags?.length" class="zii-q-topics">
          <span
            v-for="t in randomQuestion.knowledge_tags"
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
            @click="toggleSolution(randomQuestion)"
          >
            {{ openSolutions[randomQuestion.id] ? '收起解答' : '查看解答' }}
          </button>
        </div>

        <div
          v-if="hasSolution(randomQuestion) && openSolutions[randomQuestion.id]"
          class="zii-solution-wrap"
        >
          <div v-if="loadingSolutionFor[randomQuestion.id]" class="zii-sol-loading">
            正在按需加载解答分包...
          </div>
          <div v-else-if="solutionLoadError[randomQuestion.id]" class="zii-sol-error" role="status" aria-live="polite">
            <span>{{ solutionLoadError[randomQuestion.id] }}</span>
            <button
              type="button"
              class="zii-sol-retry"
              :disabled="loadingSolutionFor[randomQuestion.id]"
              @click.stop="retrySolution(randomQuestion)"
            >
              重试
            </button>
          </div>
          <template v-else-if="getCachedSolution(randomQuestion)">
            <!-- Human solutions FIRST -->
            <div
              v-for="(hSol, idx) in getCachedSolution(randomQuestion)?.human_solutions || []"
              :key="`rh-${idx}`"
              class="zii-solution-box zii-solution-human"
            >
              <div class="zii-solution-title zii-title-human">
                {{ formatHumanTitle(hSol) }}
              </div>
              <div class="zii-solution-body" v-html="renderRichMath(hSol.content)"></div>
            </div>

            <!-- AI solutions AFTER -->
            <div
              v-for="(aSol, idx) in getCachedSolution(randomQuestion)?.ai_solutions || []"
              :key="`ra-${idx}`"
              class="zii-solution-box"
            >
              <div class="zii-solution-title">
                {{ formatAiTitle(aSol) }}
              </div>
              <div class="zii-solution-body" v-html="renderRichMath(aSol.content)"></div>
            </div>

            <!-- Related knowledge points -->
            <div
              v-if="hasKnowledgeRefs(getCachedSolution(randomQuestion))"
              class="zii-kp-bar"
            >
              <span v-if="getCachedSolution(randomQuestion)?.knowledge_points?.length" class="zii-kp-label">涉及知识点：</span>
              <template
                v-for="(kp, kIdx) in getCachedSolution(randomQuestion)?.knowledge_points || []"
                :key="`rkp-${kIdx}`"
              >
                <a
                  v-if="getWikiLink(kp.name)"
                  :href="getWikiLink(kp.name)!"
                  class="zii-kp-link"
                  :title="kp.brief || kp.name"
                >
                  {{ kp.name }}
                </a>
                <span
                  v-else
                  class="zii-kp-plain"
                  :title="kp.brief || '待补充 Wiki 词条'"
                >
                  {{ kp.name }}
                </span>
              </template>
              <span v-if="getCachedSolution(randomQuestion)?.method_tags?.length" class="zii-kp-label">解题方法：</span>
              <span
                v-for="(tag, tagIdx) in getCachedSolution(randomQuestion)?.method_tags || []"
                :key="`r-method-${tagIdx}`"
                class="zii-kp-plain"
                :title="tag.brief || tag.name"
              >{{ tag.name }}</span>
              <span v-if="getCachedSolution(randomQuestion)?.pending_knowledge_points?.length" class="zii-kp-label">待归类：</span>
              <span
                v-for="(tag, tagIdx) in getCachedSolution(randomQuestion)?.pending_knowledge_points || []"
                :key="`r-pending-${tagIdx}`"
                class="zii-kp-plain"
                :title="tag.brief || tag.name"
              >{{ tag.name }}</span>
            </div>
          </template>
        </div>
      </section>

      <!-- Dual-column workspace: sticky filter sidebar (desktop) / collapsible drawer (mobile) -->
      <div class="zii-workspace">
        <!-- Mobile filter toggle -->
        <div class="zii-mobile-filter-bar">
          <button
            type="button"
            class="zii-btn zii-btn-secondary zii-mobile-filter-toggle"
            @click="mobileFilterOpen = !mobileFilterOpen"
          >
            {{ mobileFilterOpen ? '收起筛选条件' : `筛选条件${activeChips.length ? `（${activeChips.length}）` : ''}` }}
          </button>
          <span class="zii-result-stat">
            匹配 <strong>{{ filteredQuestions.length }}</strong> 题
          </span>
        </div>

        <aside
          class="zii-filter-panel"
          :class="{ 'is-open': mobileFilterOpen }"
          aria-label="筛选条件"
        >
          <!-- Year quick buttons + full select (scales to 20+ sparse years) -->
          <div class="zii-field zii-year-group">
            <label for="zii-year">年份</label>
            <div class="zii-year-pills" role="group" aria-label="快捷年份">
              <button
                type="button"
                class="zii-year-pill"
                :class="{ active: selectedYear === 'all' }"
                @click="selectedYear = 'all'"
              >
                全部({{ totalVisibleCount }})
              </button>
              <button
                v-for="y in recentYears"
                :key="y"
                type="button"
                class="zii-year-pill"
                :class="{ active: selectedYear === String(y) }"
                @click="selectedYear = String(y)"
              >
                {{ y }}({{ yearCounts.get(String(y)) || 0 }})
              </button>
            </div>
            <select v-if="olderYears.length" id="zii-year" v-model="selectedYear">
              <option value="all">全部年份</option>
              <optgroup label="近几年">
                <option v-for="y in recentYears" :key="`r-${y}`" :value="String(y)">
                  {{ y }} 年（{{ yearCounts.get(String(y)) || 0 }}）
                </option>
              </optgroup>
              <optgroup label="早期归档">
                <option v-for="y in olderYears" :key="`o-${y}`" :value="String(y)">
                  {{ y }} 年（{{ yearCounts.get(String(y)) || 0 }}）
                </option>
              </optgroup>
            </select>
          </div>

          <div class="zii-filter-grid">
            <!-- Keyword -->
            <div class="zii-field">
              <label for="zii-kw">题干关键字</label>
              <input
                id="zii-kw"
                v-model="keyword"
                type="search"
                placeholder="如 一致收敛 / Jordan / 黎曼"
              />
            </div>

            <!-- Paper Category (MA / HA / 专业综合) -->
            <div class="zii-field">
              <label for="zii-category">试卷类别</label>
              <select id="zii-category" v-model="selectedCategory">
                <option value="all">全部类别</option>
                <option v-for="c in paperCategories" :key="c.name" :value="c.name">
                  {{ c.name }}（{{ c.count }}）
                </option>
              </select>
            </div>

            <!-- Section (question-level plate) -->
            <div class="zii-field">
              <label for="zii-section">学科板块</label>
              <select id="zii-section" v-model="selectedSection">
                <option value="all">全部板块</option>
                <option v-for="s in sectionOptions" :key="s.name" :value="s.name">
                  {{ s.name }}（{{ s.count }}）
                </option>
              </select>
            </div>

            <!-- Knowledge Point -->
            <div class="zii-field">
              <label for="zii-point">知识点</label>
              <select id="zii-point" v-model="selectedPoint">
                <option value="all">全部知识点</option>
                <optgroup
                  v-for="grp in groupedPoints"
                  :key="grp.key"
                  :label="grp.label"
                >
                  <option v-for="p in grp.items" :key="p.name" :value="p.name">
                    {{ p.name }}（{{ p.count }}）
                  </option>
                </optgroup>
              </select>
            </div>

            <!-- School with fuzzy alias/code search -->
            <div ref="schoolBoxRef" class="zii-field zii-school-field">
              <label for="zii-school">学校（简称 / 缩写）</label>
              <div class="zii-school-input-wrap">
                <input
                  id="zii-school"
                  v-model="schoolQuery"
                  type="text"
                  autocomplete="off"
                  placeholder="如 北师 / BNU / FDU"
                  @focus="schoolDropdownOpen = true"
                  @compositionstart="isSchoolComposing = true"
                  @compositionend="onSchoolCompositionEnd"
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
                  <span>{{ sch }}</span>
                  <span v-if="schoolByName.get(sch)?.code" class="zii-school-code">
                    {{ schoolByName.get(sch)?.code }}
                  </span>
                </li>
              </ul>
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

            <!-- Difficulty -->
            <div class="zii-field">
              <label for="zii-difficulty">难度</label>
              <select id="zii-difficulty" v-model="difficultyFilter">
                <option value="all">全部难度</option>
                <option value="easy">基础 (1-2)</option>
                <option value="medium">中等 (3)</option>
                <option value="hard">拔高 (4-5)</option>
                <option value="unrated">未评估</option>
              </select>
            </div>
          </div>

          <div class="zii-filter-toolbar">
            <label class="zii-checkbox">
              <input v-model="hideIncomplete" type="checkbox" />
              <span>
                隐藏回忆不全题（{{ selectedYear === 'all' ? '已加载' : `${selectedYear} 年` }} {{ totalIncompleteCount }} 道）
              </span>
            </label>
            <button
              type="button"
              class="zii-btn zii-btn-sm zii-btn-secondary"
              @click="resetFilters"
            >
              重置筛选
            </button>
          </div>
        </aside>

        <div class="zii-results-col">
          <div v-if="targetQuestionId" class="zii-pin-banner">
            <span>
              当前正在精确定位单题<template v-if="targetQuestionLabel">：<strong>{{ targetQuestionLabel }}</strong></template>
            </span>
            <button
              type="button"
              class="zii-btn zii-btn-sm zii-btn-secondary"
              @click="clearTargetId"
            >
              显示全部筛选结果
            </button>
          </div>

          <div class="zii-results-bar">
            <span class="zii-result-stat">
              匹配 <strong>{{ filteredQuestions.length }}</strong> 题
              <template v-if="!hideIncomplete">
                （完整 {{ completeFilteredCount }} 题）
              </template>
            </span>
            <div v-if="activeChips.length" class="zii-chips">
              <button
                v-for="chip in activeChips"
                :key="chip.key"
                type="button"
                class="zii-chip"
                @click="chip.clear"
              >
                {{ chip.label }} <span aria-hidden="true">×</span>
              </button>
            </div>
          </div>

          <!-- Results List -->
          <div class="zii-list-anchor"></div>

          <div v-if="filteredQuestions.length === 0" class="zii-state-card">
            <p>没有找到符合条件的题目，试试清空关键词或放宽筛选条件。</p>
            <button type="button" class="zii-btn zii-btn-secondary" @click="resetFilters">
              重置筛选条件
            </button>
          </div>

          <section v-else class="zii-q-list" aria-label="筛选结果">
        <div v-if="visibleSolvedQuestions.length" class="zii-page-solution-actions">
          <span>本页 {{ visibleSolvedQuestions.length }} 道题有解答</span>
          <button
            type="button"
            class="zii-btn zii-btn-sm zii-btn-secondary"
            :disabled="loadingPageSolutions"
            @click="toggleVisiblePageSolutions"
          >
            {{ loadingPageSolutions ? '正在加载本页解答...' : allVisibleSolutionsOpen ? '收起本页解答' : '展开本页解答' }}
          </button>
        </div>
        <article
          v-for="q in paginatedQuestions"
          :key="q.id"
          :data-qid="q.id"
          class="zii-q-card"
          :class="{ 'is-incomplete': q.incomplete }"
        >
          <div class="zii-q-meta">
            <span class="zii-meta-pill zii-meta-school">{{ q.school }}</span>
            <span class="zii-meta-pill">{{ q.year }}</span>
            <span class="zii-meta-pill">{{ q.subject }}</span>
            <span v-if="q.qnum" class="zii-meta-pill">第 {{ q.qnum }} 题</span>
            <span v-if="q.score != null" class="zii-meta-pill">{{ q.score }} 分</span>
            <span v-if="q.has_human_solution" class="zii-meta-pill zii-meta-human">
              人工解答
            </span>
            <span v-else-if="hasSolution(q)" class="zii-meta-pill zii-meta-solved">
              {{ q.verified ? '已核验' : '已解答' }}
            </span>
            <span
              v-if="getDifficultyMeta(q.difficulty)"
              class="zii-meta-pill"
              :class="getDifficultyMeta(q.difficulty)!.cls"
              :title="getDifficultyMeta(q.difficulty)!.title"
            >
              {{ getDifficultyMeta(q.difficulty)!.label }}
            </span>
            <span v-if="q.incomplete" class="zii-meta-pill zii-meta-warn">
              回忆不全
            </span>
            <span
              v-if="originStatusLabel(q)"
              class="zii-meta-pill zii-meta-origin"
              :title="q.origin_note || ''"
            >
              {{ originStatusLabel(q) }}
            </span>
          </div>

          <div class="zii-q-stem" v-html="renderRichMath(q.stem)"></div>

          <div v-if="q.knowledge_tags?.length" class="zii-q-topics">
            <button
              v-for="t in q.knowledge_tags"
              :key="t"
              type="button"
              class="zii-topic-tag zii-topic-btn"
              :class="{ active: selectedPoint === t }"
              @click="selectedPoint = selectedPoint === t ? 'all' : t"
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
            <a
              v-if="getArchiveHref(q)"
              :href="getArchiveHref(q)!"
              class="zii-link-archive"
            >
              查看原回忆记录 →
            </a>
            <button
              v-if="hasSolution(q)"
              type="button"
              class="zii-btn zii-btn-sm zii-btn-secondary"
              :disabled="loadingSolutionFor[q.id]"
              @click="toggleSolution(q)"
            >
              {{ loadingSolutionFor[q.id] ? '正在加载...' : openSolutions[q.id] ? '收起解答' : '查看解答' }}
            </button>
          </div>

          <div
            v-if="hasSolution(q) && openSolutions[q.id]"
            class="zii-solution-wrap"
            :aria-busy="loadingSolutionFor[q.id] ? 'true' : 'false'"
          >
            <div v-if="loadingSolutionFor[q.id]" class="zii-sol-loading" role="status" aria-live="polite">
              <span class="zii-sol-spinner" aria-hidden="true"></span>
              正在加载解答，请稍候...
            </div>
            <div v-else-if="solutionLoadError[q.id]" class="zii-sol-error" role="status" aria-live="polite">
              <span>{{ solutionLoadError[q.id] }}</span>
              <button
                type="button"
                class="zii-sol-retry"
                :disabled="loadingSolutionFor[q.id]"
                @click.stop="retrySolution(q)"
              >
                重试
              </button>
            </div>
            <template v-else-if="getCachedSolution(q)">
              <!-- Human solutions FIRST -->
              <div
                v-for="(hSol, idx) in getCachedSolution(q)?.human_solutions || []"
                :key="`h-${idx}`"
                class="zii-solution-box zii-solution-human"
              >
                <div class="zii-solution-title zii-title-human">
                  {{ formatHumanTitle(hSol) }}
                </div>
                <div class="zii-solution-body" v-html="renderRichMath(hSol.content)"></div>
              </div>

              <!-- AI solutions AFTER -->
              <div
                v-for="(aSol, idx) in getCachedSolution(q)?.ai_solutions || []"
                :key="`a-${idx}`"
                class="zii-solution-box"
              >
                <div class="zii-solution-title">
                  {{ formatAiTitle(aSol) }}
                </div>
                <div class="zii-solution-body" v-html="renderRichMath(aSol.content)"></div>
              </div>

              <!-- Related knowledge points -->
              <div
                v-if="hasKnowledgeRefs(getCachedSolution(q))"
                class="zii-kp-bar"
              >
                <span v-if="getCachedSolution(q)?.knowledge_points?.length" class="zii-kp-label">涉及知识点：</span>
                <template
                  v-for="(kp, kIdx) in getCachedSolution(q)?.knowledge_points || []"
                  :key="`kp-${kIdx}`"
                >
                  <a
                    v-if="getWikiLink(kp.name)"
                    :href="getWikiLink(kp.name)!"
                    class="zii-kp-link"
                    :title="kp.brief || kp.name"
                  >
                    {{ kp.name }}
                  </a>
                  <span
                    v-else
                    class="zii-kp-plain"
                    :title="kp.brief || '待补充 Wiki 词条'"
                  >
                    {{ kp.name }}
                  </span>
                </template>
                <span v-if="getCachedSolution(q)?.method_tags?.length" class="zii-kp-label">解题方法：</span>
                <span
                  v-for="(tag, tagIdx) in getCachedSolution(q)?.method_tags || []"
                  :key="`method-${tagIdx}`"
                  class="zii-kp-plain"
                  :title="tag.brief || tag.name"
                >{{ tag.name }}</span>
                <span v-if="getCachedSolution(q)?.pending_knowledge_points?.length" class="zii-kp-label">待归类：</span>
                <span
                  v-for="(tag, tagIdx) in getCachedSolution(q)?.pending_knowledge_points || []"
                  :key="`pending-${tagIdx}`"
                  class="zii-kp-plain"
                  :title="tag.brief || tag.name"
                >{{ tag.name }}</span>
              </div>
            </template>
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
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.zii-filter-page {
  max-width: 1320px;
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

.zii-hero-desc code {
  font-family: var(--vp-font-family-mono);
  font-size: 0.86rem;
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--vp-c-bg-soft);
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

/* Dual-column workspace */
.zii-workspace {
  display: grid;
  grid-template-columns: 296px minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.zii-mobile-filter-bar {
  display: none;
}

.zii-results-col {
  min-width: 0;
}

.zii-results-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  margin-bottom: 12px;
}

.zii-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.zii-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid rgba(59, 130, 246, 0.35);
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}

.zii-chip:hover {
  border-color: var(--vp-c-brand-1);
}

/* Filter panel */
.zii-filter-panel {
  position: sticky;
  top: calc(var(--vp-nav-height, 64px) + 16px);
  padding: 16px;
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-year-group {
  margin-bottom: 12px;
}

.zii-year-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.zii-year-pill {
  padding: 4px 9px;
  border-radius: 8px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s, background-color 0.15s;
}

.zii-year-pill:hover,
.zii-year-pill.active {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}

.zii-filter-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.zii-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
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
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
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

.zii-school-code {
  font-family: var(--vp-font-family-mono);
  font-size: 0.76rem;
  color: var(--vp-c-text-3);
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

.zii-page-solution-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 8px 12px;
  color: var(--vp-c-text-2);
  font-size: 0.84rem;
}

.zii-q-card {
  padding: 18px 20px;
  border-radius: 12px;
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  transition: border-color 0.16s;
  scroll-margin-top: calc(var(--vp-nav-height, 64px) + 20px);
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

.zii-meta-origin {
  color: var(--vp-c-brand-1);
  border-color: var(--vp-c-brand-2);
  background: var(--vp-c-brand-soft);
}

.zii-meta-solved,
.zii-meta-human {
  color: #15803d;
  border-color: rgba(22, 163, 74, 0.35);
  background: rgba(22, 163, 74, 0.1);
  font-weight: 600;
}

.zii-meta-human {
  border-color: rgba(22, 163, 74, 0.55);
  background: rgba(22, 163, 74, 0.16);
}

.dark .zii-meta-solved,
.dark .zii-meta-human {
  color: #4ade80;
  border-color: rgba(74, 222, 128, 0.35);
  background: rgba(74, 222, 128, 0.12);
}

.zii-meta-diff-easy {
  color: #0369a1;
  border-color: rgba(14, 165, 233, 0.35);
  background: rgba(14, 165, 233, 0.1);
  font-weight: 600;
  cursor: help;
}

.zii-meta-diff-medium {
  color: #b45309;
  border-color: rgba(245, 158, 11, 0.35);
  background: rgba(245, 158, 11, 0.12);
  font-weight: 600;
  cursor: help;
}

.zii-meta-diff-hard {
  color: #b91c1c;
  border-color: rgba(239, 68, 68, 0.35);
  background: rgba(239, 68, 68, 0.1);
  font-weight: 600;
  cursor: help;
}

.dark .zii-meta-diff-easy {
  color: #38bdf8;
  border-color: rgba(56, 189, 248, 0.35);
  background: rgba(56, 189, 248, 0.12);
}

.dark .zii-meta-diff-medium {
  color: #fbbf24;
  border-color: rgba(251, 191, 36, 0.35);
  background: rgba(251, 191, 36, 0.12);
}

.dark .zii-meta-diff-hard {
  color: #f87171;
  border-color: rgba(248, 113, 113, 0.35);
  background: rgba(248, 113, 113, 0.12);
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

.zii-q-stem {
  font-size: 0.96rem;
  line-height: 1.75;
  color: var(--vp-c-text-1);
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}

.zii-q-stem :deep(.zii-math-display),
.zii-solution-body :deep(.zii-math-display) {
  max-width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  padding: 0.55rem 0.25rem;
  margin: 0.35rem 0;
  text-align: center;
}

.zii-q-stem :deep(.zii-math-display .katex-display),
.zii-solution-body :deep(.zii-math-display .katex-display) {
  margin: 0;
}

.zii-q-stem :deep(.zii-math-fallback),
.zii-solution-body :deep(.zii-math-fallback) {
  font-family: var(--vp-font-family-mono);
  font-size: 0.86rem;
  padding: 2px 6px;
  border-radius: 6px;
  background: var(--vp-c-bg-soft);
  overflow-x: auto;
}

.zii-q-stem :deep(.zii-inline-code),
.zii-solution-body :deep(.zii-inline-code) {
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

.zii-link-archive {
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--vp-c-text-2);
  text-decoration: none;
}

.zii-link-archive:hover {
  color: var(--vp-c-brand-1);
}

.zii-link-paper:hover {
  text-decoration: underline;
}

/* Lazy solution area */
.zii-solution-wrap {
  margin-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.zii-sol-loading {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
  border: 1px dashed var(--vp-c-divider);
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
}

.zii-sol-spinner {
  width: 14px;
  height: 14px;
  flex: 0 0 auto;
  border: 2px solid var(--vp-c-divider);
  border-top-color: var(--vp-c-brand-1);
  border-radius: 50%;
  animation: zii-sol-spin 0.8s linear infinite;
}

@keyframes zii-sol-spin {
  to { transform: rotate(360deg); }
}

.zii-sol-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px 12px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--vp-c-danger-soft);
  border: 1px solid var(--vp-c-danger-2);
  font-size: 0.86rem;
  color: var(--vp-c-danger-1);
}

.zii-sol-retry {
  padding: 3px 10px;
  border: 1px solid currentColor;
  border-radius: 6px;
  background: transparent;
  color: inherit;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.zii-sol-retry:disabled {
  cursor: wait;
  opacity: 0.65;
}

.zii-solution-box {
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}

.zii-solution-human {
  border-color: rgba(22, 163, 74, 0.45);
  background: rgba(22, 163, 74, 0.05);
}

.dark .zii-solution-human {
  border-color: rgba(74, 222, 128, 0.38);
  background: rgba(74, 222, 128, 0.06);
}

.zii-solution-title {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--vp-c-text-2);
  margin-bottom: 8px;
}

.zii-title-human {
  color: #15803d;
}

.dark .zii-title-human {
  color: #4ade80;
}

.zii-solution-body {
  font-size: 0.93rem;
  line-height: 1.75;
  color: var(--vp-c-text-1);
  min-width: 0;
  overflow-wrap: anywhere;
}

.zii-solution-body :deep(.zii-sol-li) {
  padding-left: 1em;
  margin: 0.2rem 0;
}

.zii-solution-body :deep(p) {
  margin: 0.35rem 0;
}

.zii-solution-body :deep(h3),
.zii-solution-body :deep(h4),
.zii-solution-body :deep(.zii-sol-heading) {
  margin: 0.55rem 0 0.3rem;
  font-size: 0.94rem;
  font-weight: 700;
  color: var(--vp-c-text-1);
}

.zii-solution-body :deep(h3:first-child),
.zii-solution-body :deep(h4:first-child),
.zii-solution-body :deep(.zii-sol-heading:first-child) {
  margin-top: 0;
}

.zii-solution-body :deep(.zii-math-display) {
  margin: 0.2rem 0;
  padding: 0.3rem 0.15rem;
}

.zii-solution-body :deep(.zii-math-display .katex-display) {
  margin: 0.15rem 0;
}

@media (max-width: 640px) {
  /* Prevent iOS Safari auto-zoom on form field focus */
  .zii-field input,
  .zii-field select {
    font-size: 16px;
  }

  .zii-solution-box {
    padding: 12px;
  }

  .zii-solution-body {
    font-size: 0.9rem;
    line-height: 1.65;
  }

  .zii-solution-body :deep(p) {
    margin: 0.25rem 0;
  }

  .zii-solution-body :deep(h3),
  .zii-solution-body :deep(h4),
  .zii-solution-body :deep(.zii-sol-heading) {
    margin: 0.45rem 0 0.25rem;
  }

  .zii-solution-body :deep(.zii-math-display) {
    margin: 0.15rem 0;
    padding: 0.2rem 0.1rem;
  }
}

/* Knowledge point backlinks */
.zii-kp-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 8px;
  padding: 10px 14px;
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  font-size: 0.82rem;
}

.zii-kp-label {
  color: var(--vp-c-text-2);
  font-weight: 600;
}

.zii-kp-link {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  border: 1px solid rgba(59, 130, 246, 0.25);
  text-decoration: none;
  font-weight: 500;
  transition: border-color 0.15s;
}

.zii-kp-link:hover {
  border-color: var(--vp-c-brand-1);
  text-decoration: underline;
}

.zii-kp-plain {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  color: var(--vp-c-text-2);
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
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

/* Responsive: collapse filter sidebar into toggleable panel below 960px */
@media (max-width: 959px) {
  .zii-workspace {
    grid-template-columns: 1fr;
    gap: 14px;
  }
  .zii-mobile-filter-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .zii-filter-panel {
    position: static;
    display: none;
  }
  .zii-filter-panel.is-open {
    display: block;
  }
  .zii-filter-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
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
