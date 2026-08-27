<script setup lang="ts">
const nav: [string, string, string][] = [
  ['/', '概览', '⌁'], ['/articles', '文章', '▤'], ['/opportunities', '机会', '◇'],
  ['/research-runs', '研究运行', '↻'], ['/agent', 'Agent 状态', '●'], ['/settings', '设置', '⚙'],
]
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <RouterLink class="brand" to="/"><span class="brand-mark">R</span><span>AIStartupRadar<small>LOCAL INTELLIGENCE</small></span></RouterLink>
      <nav><RouterLink v-for="item in nav" :key="item[0]" :to="item[0]"><span>{{ item[2] }}</span>{{ item[1] }}</RouterLink></nav>
      <div class="local-note"><i /> 本地优先<br><small>数据与推理留在你的设备上</small></div>
    </aside>
    <main><RouterView /></main>
  </div>
</template>
