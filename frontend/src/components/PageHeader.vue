<script setup lang="ts">defineProps<{eyebrow?: string; title: string; subtitle: string}>()</script>
<template><header class="page-header"><div><p>{{ eyebrow || 'RESEARCH INTELLIGENCE' }}</p><h1>{{ title }}</h1><span>{{ subtitle }}</span></div><slot /></header></template>
