<script setup>
defineProps({
  report: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  error: { type: String, default: null },
})
</script>

<template>
  <section class="report-detail">
    <div v-if="error" class="state error">加载失败：{{ error }}</div>
    <div v-else-if="loading" class="state loading">加载中…</div>
    <div v-else-if="!report" class="state empty">暂无研报</div>
    <article v-else>
      <h2>{{ report.instrument }}</h2>
      <pre>{{ report.contentMd ?? report.content }}</pre>
    </article>
  </section>
</template>