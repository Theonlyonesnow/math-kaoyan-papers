import { h } from 'vue'
import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import QuestionFilter from './components/QuestionFilter.vue'
import PaperSolutionBar from './components/PaperSolutionBar.vue'
import TopicView from './components/TopicView.vue'
import 'katex/dist/katex.min.css'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout() {
    return h(DefaultTheme.Layout, null, {
      'doc-before': () => h(PaperSolutionBar),
    })
  },
  enhanceApp({ app }) {
    app.component('QuestionFilter', QuestionFilter)
    app.component('TopicView', TopicView)
  },
} satisfies Theme
