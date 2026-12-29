<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useData, withBase } from 'vitepress'

interface QuestionBrief {
  source_path?: string
  incomplete?: boolean
  ai_solution?: string | null
  year?: number
  school?: string
  subject?: string
}

let cachedPromise: Promise<QuestionBrief[]> | null = null

function fetchQuestionsOnce(): Promise<QuestionBrief[]> {
  if (!cachedPromise) {
    cachedPromise = fetch(withBase('/data/questions.json'))
      .then((res) => (res.ok ? res.json() : []))
      .then((data) => (Array.isArray(data) ? data : []))
      .catch(() => [])
  }
  return cachedPromise
}

const { page, frontmatter } = useData()
const questions = ref<QuestionBrief[]>([])
const loaded = ref(false)

const isPaperPage = computed(() => {
  const rel = (page.value.relativePath || '').replace(/\\/g, '/')
  if (!rel.startsWith('papers/')) return false
  const lower = rel.toLowerCase()
  return !lower.endsWith('/readme.md') && !lower.endsWith('/index.md')
})

watch(
  isPaperPage,
  async (active) => {
    if (!active || loaded.value) return
    if (typeof window === 'undefined') return
    questions.value = await fetchQuestionsOnce()
    loaded.value = true
  },
  { immediate: true }
)

const stats = computed(() => {
  if (!isPaperPage.value || !loaded.value) return null
  const rel = (page.value.relativePath || '').replace(/\\/g, '/')
  const matched = questions.value.filter(
    (q) => (q.source_path || '').replace(/\\/g, '/') === rel
  )
  if (matched.length === 0) return null

  const complete = matched.filter((q) => !q.incomplete)
  const solved = complete.filter((q) => Boolean(q.ai_solution && String(q.ai_solution).trim()))
  const incomplete = matched.length - complete.length
  const sample = matched[0]
  return {
    solved: solved.length,
    complete: complete.length,
    incomplete,
    year: String(frontmatter.value.year ?? sample.year ?? ''),
    school: String(frontmatter.value.school ?? sample.school ?? ''),
    subject: String(frontmatter.value.subject ?? sample.subject ?? ''),
  }
})

const filterHref = computed(() => {
  if (!stats.value) return withBase('/filter')
  const params = new URLSearchParams()
  if (stats.value.year) params.set('year', stats.value.year)
  if (stats.value.school) params.set('school', stats.value.school)
  if (stats.value.subject) params.set('subject', stats.value.subject)
  return withBase(`/filter?${params.toString()}`)
})
</script>

<template>
  <div v-if="stats" class="zii-paper-bar">
    <span class="zii-paper-bar-text">
      本卷解答进度：<strong>已解答 {{ stats.solved }} / {{ stats.complete }} 题</strong>
      <span v-if="stats.incomplete > 0" class="zii-paper-bar-muted">
        （另 {{ stats.incomplete }} 题回忆不全）
      </span>
    </span>
    <a :href="filterHref" class="zii-paper-bar-link">
      查看本卷单题解析与知识点 →
    </a>
  </div>
</template>

<style scoped>
.zii-paper-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 16px;
  padding: 10px 14px;
  margin-bottom: 18px;
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  font-size: 0.88rem;
  color: var(--vp-c-text-2);
}

.zii-paper-bar-text strong {
  color: var(--vp-c-text-1);
}

.zii-paper-bar-muted {
  color: var(--vp-c-text-3);
  font-size: 0.82rem;
}

.zii-paper-bar-link {
  font-weight: 600;
  color: var(--vp-c-brand-1);
  text-decoration: none;
  white-space: nowrap;
}

.zii-paper-bar-link:hover {
  text-decoration: underline;
}
</style>
