<script setup lang="ts">defineProps<{title?: string; text?: string}>()</script>
<template><div class="empty"><div>⌁</div><h3>{{ title || '等待第一批研究结果' }}</h3><p>{{ text || '启动 Agent 后，自动发现的情报会出现在这里。无需输入任何 URL。' }}</p></div></template>
