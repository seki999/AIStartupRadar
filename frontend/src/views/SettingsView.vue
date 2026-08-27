<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, type SettingsData } from '../api'
import PageHeader from '../components/PageHeader.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'

const data = ref<SettingsData | null>(null); const loading = ref(true); const error = ref('')
async function load() { loading.value = true; try { data.value = await api.settings(); error.value = '' } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) } finally { loading.value = false } }
onMounted(load)
</script>
<template><div class="page">
  <PageHeader title="设置" subtitle="V1 配置只读展示。修改 backend/.env 或 config/*.yaml 后重启服务。" />
  <ErrorBanner v-if="error" :message="error" @retry="load" /><LoadingState v-else-if="loading" />
  <template v-else-if="data"><div class="settings-grid">
    <section class="panel setting-card"><p class="eyebrow">STORAGE</p><h2>本地数据库</h2><dl><div><dt>SQLite</dt><dd>{{ data.database }}</dd></div></dl></section>
    <section class="panel setting-card"><p class="eyebrow">LOCAL INFERENCE</p><h2>LM Studio</h2><dl><div><dt>URL</dt><dd>{{ data.lm_studio_url }}</dd></div><div><dt>当前模型</dt><dd>{{ data.current_model || '未连接' }}</dd></div></dl></section>
    <section class="panel setting-card"><p class="eyebrow">AUTOMATION</p><h2>研究限制</h2><dl><div><dt>运行间隔</dt><dd>每 {{ data.agent_interval_hours }} 小时</dd></div><div><dt>每轮最大文章</dt><dd>{{ data.max_articles_per_run }}</dd></div><div><dt>搜索服务</dt><dd>{{ data.search_provider === 'none' ? '未配置（RSS/HN 可用）' : data.search_provider }}</dd></div></dl></section>
  </div><section class="panel feed-list"><div class="panel-heading"><div><p class="eyebrow">DISCOVERY SOURCES</p><h2>RSS Feeds</h2></div><span>{{ data.rss_feeds.length }} 个来源</span></div><div v-for="feed in data.rss_feeds" :key="feed.url" class="feed-row"><div><i /><b>{{ feed.name }}</b></div><a :href="feed.url" target="_blank" rel="noopener">{{ feed.url }} ↗</a></div></section></template>
</div></template>
