import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import QuestionFilter from './components/QuestionFilter.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('QuestionFilter', QuestionFilter)
  },
} satisfies Theme
