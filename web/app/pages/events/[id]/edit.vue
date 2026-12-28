<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'
import type { EventFormData } from '~/components/EventForm.vue'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Изменение мероприятия', robots: 'noindex' })

const route = useRoute()
const id = String(route.params.id)
const user = useUser()

const { data: options } = await useFetch<{ clubs: Club[]; rooms: Room[] }>('/bff/event-form')
const { data: event, error } = await useFetch<EventItem>(`/api/events/${id}`)

if (error.value || !event.value) {
  throw createError({ statusCode: 404, statusText: 'Not Found', fatal: true })
}

const canManage = computed(() => {
  if (!user.value || !event.value) return false
  if (user.value.role === 'admin') return true
  return user.value.role === 'organizer'
    && user.value.clubs?.some(c => c.id === event.value!.club_id)
})

if (!canManage.value) {
  throw createError({ statusCode: 403, statusText: 'Forbidden', fatal: true })
}

function tomskParts(iso: string) {
  const d = new Date(iso)
  const date = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Tomsk' }).format(d)
  const time = new Intl.DateTimeFormat('ru-RU', {
    timeZone: 'Asia/Tomsk', hour: '2-digit', minute: '2-digit', hour12: false,
  }).format(d)
  return { date, time }
}

const s = tomskParts(event.value.starts_at)
const e = tomskParts(event.value.ends_at)

const form = ref<EventFormData>({
  title: event.value.title,
  description: event.value.description,
  club_id: event.value.club_id,
  room_id: event.value.room_id,
  date: s.date,
  start: s.time,
  end: e.time,
  capacity: event.value.capacity,
})

const errorMsg = ref('')
const pending = ref(false)
const tomsk = (date: string, time: string) => `${date}T${time}:00+07:00`

async function submit() {
  errorMsg.value = ''
  pending.value = true
  try {
    const updated = await $fetch<EventItem>(`/bff/events/${id}`, {
      method: 'PATCH',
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
    await navigateTo(`/events/${updated.id}`)
  } catch (err) {
    errorMsg.value = apiErrorMessage(err)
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
    submit-label="Сохранить"
    :pending="pending"
    :error="errorMsg"
    @submit="submit"
  >
    <template #title><h1>Изменение мероприятия</h1></template>
  </EventForm>
</template>
