<script setup lang="ts">
const props = defineProps<{ eventId: number }>()

const count = ref(0)
let es: EventSource | null = null

function connect() {
  es = new EventSource(`/api/live/events/${props.eventId}/viewers`)
  es.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data)
      count.value = data.viewers ?? 0
    } catch {}
  }
}

onMounted(connect)
onBeforeUnmount(() => {
  es?.close()
  es = null
})
</script>

<template>
  <p class="viewers">Сейчас смотрят: {{ count }}</p>
</template>
