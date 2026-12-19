<script setup>
import { onMounted, ref } from 'vue'
import SignalBoard from './components/SignalBoard.vue'

const signals = ref([])
const loading = ref(false)
const error = ref(null)

onMounted(async () => {
  loading.value = true
  try {
    const response = await fetch('/signals')
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`)
    }
    signals.value = await response.json()
  } catch (err) {
    error.value = err.message ?? String(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main>
    <h1>信号看板</h1>
    <SignalBoard :signals="signals" :loading="loading" :error="error" />
  </main>
</template>