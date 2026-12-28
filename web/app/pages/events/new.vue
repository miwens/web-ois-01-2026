<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'
import type { EventFormData } from '~/components/EventForm.vue'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Новое мероприятие', robots: 'noindex' })

const { data: options } = await useFetch<{ clubs: Club[]; rooms: Room[] }>('/bff/event-form')

const onlyClub = options.value?.clubs.length === 1 ? options.value.clubs[0]!.id : null

const form = ref<EventFormData>({
  title: '',
  description: '',
  club_id: onlyClub,
  room_id: null,
  date: '',
  start: '18:00',
  end: '20:00',
  capacity: 30,
})

const error = ref('')
const pending = ref(false)
const tomsk = (date: string, time: string) => `${date}T${time}:00+07:00`

async function submit() {
  error.value = ''
  pending.value = true
  try {
    const created = await $fetch<EventItem>('/bff/events', {
      method: 'POST',
      body: {
        title: form.value.title,
        description: form.value.description,
        club_id: form.value.club_id,
        room_id: form.value.room_id,
        starts_at: tomsk(form.value.date, form.value.start),
        ends_at: tomsk(form.value.date, form.value.end),
        capacity: form.value.capacity,
      },
    })
    await navigateTo(`/events/${created.id}`)
  } catch (e) {
    error.value = apiErrorMessage(e)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <EventForm
    v-if="options"
    v-model="form"
    :options="options"
    submit-label="Создать"
    :pending="pending"
    :error="error"
    @submit="submit"
  >
    <template #title><h1>Новое мероприятие</h1></template>
  </EventForm>
</template>
