<script setup>
defineProps({
  signals: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  error: { type: String, default: null },
})
</script>

<template>
  <section class="signal-board">
    <div v-if="error" class="state error">加载失败：{{ error }}</div>
    <div v-else-if="loading" class="state loading">加载中…</div>
    <div v-else-if="signals.length === 0" class="state empty">暂无信号</div>
    <table v-else>
      <thead>
        <tr>
          <th>标的</th>
          <th>周期</th>
          <th>评分</th>
          <th>结论</th>
          <th>置信度</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="signal in signals" :key="`${signal.instrument}-${signal.asOfDate}-${signal.horizon}`">
          <td>{{ signal.instrument }}</td>
          <td>{{ signal.horizon }}</td>
          <td>{{ signal.score }}</td>
          <td :class="signal.label">{{ signal.label }}</td>
          <td>{{ signal.confidence }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>