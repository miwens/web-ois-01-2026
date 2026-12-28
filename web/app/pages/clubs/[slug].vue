<script setup lang="ts">
import type { Club, EventPage } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const slug = String(route.params.slug)

const { data: club, error: clubError } = await useFetch<Club>(`/api/clubs/slug/${slug}`)

if (clubError.value || !club.value) {
  throw createError({ statusCode: 404, statusMessage: 'Клуб не найден', fatal: true })
}

const { data: events } = await useFetch<EventPage>('/api/events', {
  query: { club_id: club.value.id, size: 50 },
})

const description = club.value.description || `Мероприятия клуба «${club.value.name}»`
useSeoMeta({
  title: club.value.name,
  description,
  ogTitle: club.value.name,
  ogDescription: description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogUrl: `${config.public.siteUrl}/clubs/${club.value.slug}`,
  ogType: 'website',
})
</script>

<template>
  <div v-if="club">
    <NuxtLink to="/" class="back">← К афише</NuxtLink>
    <h1>{{ club.name }}</h1>
    <p v-if="club.description" class="event__description">{{ club.description }}</p>

    <p v-if="!events?.items.length" class="empty">У клуба пока нет мероприятий</p>
    <div v-else class="grid">
      <EventCard v-for="event in events.items" :key="event.id" :event="event" />
    </div>
  </div>
</template>
