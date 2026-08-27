<script setup lang="ts">defineProps<{text?: string}>()</script>
<template><div class="loading-state"><i /><span>{{ text || '正在读取研究数据…' }}</span></div></template>
