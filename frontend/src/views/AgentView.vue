<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { api, type AgentStatus } from '../api'
import { formatDate } from '../utils'
import PageHeader from '../components/PageHeader.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'

const status = ref<AgentStatus | null>(null); const busy = ref(false); const loading = ref(true)
const message = ref(''); const error = ref(''); let timer: ReturnType<typeof globalThis.setInterval> | undefined
const statusLabel = computed(() => ({ running: '运行中', idle: '空闲', error: '错误', disabled: '已禁用' })[status.value?.status || 'idle'])
async function load() {
  try { status.value = await api.agent(); error.value = '' }
  catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { loading.value = false }
}
async function run() {
  busy.value = true; message.value = ''; error.value = ''
  try { await api.runAgent(); message.value = '研究任务已接受，页面将自动刷新运行状态。'; await load() }
  catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { busy.value = false }
}
onMounted(async () => { await load(); timer = globalThis.setInterval(() => void load(), status.value?.status === 'running' ? 3_000 : 15_000) })
onUnmounted(() => { if (timer) globalThis.clearInterval(timer) })
</script>
<template><div class="page">
  <PageHeader title="Agent 状态" subtitle="本地模型、自动研究任务与 Scheduler 的实时视图。"><button class="button run-button" :disabled="busy || status?.status==='running' || status?.status==='disabled'" @click="run"><span v-if="busy" class="mini-spinner" />{{ busy ? '正在启动…' : status?.status === 'running' ? '研究进行中' : '立即研究' }}</button></PageHeader>
  <ErrorBanner v-if="error" :message="error" @retry="load" /><LoadingState v-else-if="loading" />
  <template v-else-if="status"><p v-if="message" class="notice">{{ message }}</p>
    <div class="agent-grid"><section class="panel agent-card"><p>LOCAL LLM</p><div class="state"><i :class="status.llm_connected?'idle':'error'" /><div><h2>{{ status.llm_connected?'已连接':'未连接' }}</h2><span>{{ status.llm_connected ? '本地推理服务可用' : '请在 LM Studio 启动 Local Server' }}</span></div></div><dl><div><dt>模型</dt><dd>{{ status.current_model||'未加载' }}</dd></div><div><dt>服务</dt><dd>LM Studio · localhost:1234</dd></div></dl></section>
    <section class="panel agent-card"><p>RESEARCH AGENT</p><div class="state"><i :class="status.status" /><div><h2>{{ statusLabel }}</h2><span>{{ status.enabled ? '自动调度已启用' : 'AGENT_ENABLED=false' }}</span></div></div><dl><div><dt>Scheduler</dt><dd>{{ status.enabled?'已启用':'已禁用' }}</dd></div><div><dt>上次运行</dt><dd>{{ formatDate(status.last_run) }}</dd></div><div><dt>下次运行</dt><dd>{{ formatDate(status.next_run) }}</dd></div></dl></section></div>
    <section class="panel run-summary"><div class="panel-heading"><div><p class="eyebrow">LAST RUN</p><h2>最近一次结果</h2></div><RouterLink to="/research-runs">查看历史 →</RouterLink></div><div class="summary-numbers"><span><b>{{ status.articles_found }}</b>候选</span><span><b>{{ status.articles_saved }}</b>已保存</span><span :class="{danger:status.errors.length}"><b>{{ status.errors.length }}</b>错误</span></div><details v-if="status.errors.length"><summary>查看错误详情</summary><p v-for="entry in status.errors" :key="entry">{{ entry }}</p></details></section>
  </template>
</div></template>
