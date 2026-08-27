import { createRouter, createWebHashHistory } from 'vue-router'
import DashboardView from './views/DashboardView.vue'
import ArticlesView from './views/ArticlesView.vue'
import ArticleDetailView from './views/ArticleDetailView.vue'
import AgentView from './views/AgentView.vue'
import OpportunitiesView from './views/OpportunitiesView.vue'
import ResearchRunsView from './views/ResearchRunsView.vue'
import ResearchRunDetailView from './views/ResearchRunDetailView.vue'
import SettingsView from './views/SettingsView.vue'

export default createRouter({
  history: createWebHashHistory(),

  routes: [
    { path: '/', component: DashboardView },
    { path: '/articles', component: ArticlesView },
    { path: '/articles/:id', component: ArticleDetailView },
    { path: '/opportunities', component: OpportunitiesView },
    { path: '/research-runs', component: ResearchRunsView },
    { path: '/research-runs/:id', component: ResearchRunDetailView },
    { path: '/agent', component: AgentView },
    { path: '/settings', component: SettingsView },
  ],
})
