<script setup lang="ts">defineProps<{score: number; label?: string}>()</script>
<template><span class="score" :class="{high: score >= 7}"><b>{{ score }}</b>/10 <small>{{ label }}</small></span></template>
