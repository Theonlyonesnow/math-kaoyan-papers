<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useData, withBase } from 'vitepress'

interface ManifestPaper {
  year: number
  subject: string
  subject_code: string
  solution_pack: string
  school: string
  code: string
  source_path: string
  total: number
  complete: number
  incomplete: number
  solved: number
  human_solved: number
  ai_solved: number
  ai_revised?: number
  ai_generated?: number
}

interface Manifest {
  schema_version?: number
  papers?: ManifestPaper[]
}

let cachedManifestPromise: Promise<Manifest | null> | null = null

function fetchManifestOnce(): Promise<Manifest | null> {
  if (!cachedManifestPromise) {
    cachedManifestPromise = fetch(withBase('/data/manifest.json'))
      .then((res) => (res.ok ? res.json() : null))
      .catch(() => null)
  }
  return cachedManifestPromise
}

const { page, frontmatter } = useData()
const manifest = ref<Manifest | null>(null)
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
    manifest.value = await fetchManifestOnce()
    loaded.value = true
  },
  { immediate: true }
)

const stats = computed(() => {
  if (!isPaperPage.value || !loaded.value || !manifest.value?.papers) return null
  const rel = (page.value.relativePath || '').replace(/\\/g, '/')
  const p = manifest.value.papers.find(
    (item) => (item.source_path || '').replace(/\\/g, '/') === rel
  )
  if (!p) return null
  return {
    solved: p.solved,
    complete: p.complete,
    incomplete: p.incomplete,
    humanSolved: p.human_solved,
    originDerived: (p.ai_revised ?? 0) + (p.ai_generated ?? 0),
    year: String(frontmatter.value.year ?? p.year ?? ''),
    school: String(frontmatter.value.school ?? p.school ?? ''),
    subject: String(frontmatter.value.subject ?? p.subject ?? ''),
    category:
      p.solution_pack === 'MA'
        ? '数学分析'
        : p.solution_pack === 'HA'
          ? '高等代数'
          : '专业综合',
  }
})

const hasSolutions = computed(() => (stats.value?.solved ?? 0) > 0)
const originDerivedCount = computed(() => stats.value?.originDerived ?? 0)

const filterHref = computed(() => {
  if (!stats.value) return withBase('/filter')
  const params = new URLSearchParams()
  if (stats.value.year) params.set('year', stats.value.year)
  if (stats.value.school) params.set('school', stats.value.school)
  if (stats.value.category) params.set('category', stats.value.category)
  return withBase(`/filter?${params.toString()}`)
})
</script>

<template>
  <div v-if="stats" class="zii-paper-bar">
    <span class="zii-paper-bar-text">
      <template v-if="hasSolutions">
        本卷解答进度：<strong>已解答 {{ stats.solved }} / {{ stats.complete }} 题</strong>
        <span v-if="stats.humanSolved > 0" class="zii-paper-bar-human">
          （含 {{ stats.humanSolved }} 题人工解答）
        </span>
      </template>
      <template v-else>
        本卷暂无参考解答（完整题 {{ stats.complete }} 题，欢迎提交 PR 补充）
      </template>
      <span v-if="stats.incomplete > 0" class="zii-paper-bar-muted">
        （另 {{ stats.incomplete }} 题回忆不全）
      </span>
      <span v-if="originDerivedCount > 0" class="zii-paper-bar-muted">
        （含 {{ originDerivedCount }} 题 AI 修订/生成）
      </span>
    </span>
    <a :href="filterHref" class="zii-paper-bar-link">
      {{ hasSolutions ? '查看本卷单题解析与知识点 →' : '查看本卷题目 →' }}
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

.zii-paper-bar-human {
  color: #15803d;
  font-size: 0.82rem;
  font-weight: 500;
}

.dark .zii-paper-bar-human {
  color: #4ade80;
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
