<script setup>
import { ref } from 'vue'
const value = ref(64)
</script>
<template>
<svg viewBox="0 0 640 420" color="#93f9ab" role="img" aria-label="A fan of radiant signals">
  <g transform="translate(320 210)" fill="none" stroke="currentColor">
    <line v-for="i in 120" :key="i" y1="28" :y2="130 + 56 * Math.sin(i * value / 250)"
      :transform="'rotate(' + i * 3 + ')'" stroke-width="3" />
  </g>
</svg>
<label>Frequency <input type="range" min="0" max="100" v-model.number="value"><output>{{ value }}</output></label>
</template>
