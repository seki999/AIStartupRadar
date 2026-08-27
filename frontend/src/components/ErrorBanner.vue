<script setup lang="ts">defineProps<{message: string}>(); defineEmits<{retry: []}>()</script>
<template><div class="error-banner"><div><b>数据加载失败</b><span>{{ message }}</span></div><button type="button" @click="$emit('retry')">重试</button></div></template>
