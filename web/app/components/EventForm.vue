<script setup lang="ts">
import type { Club, Room } from '~/types/api'

export interface EventFormData {
  title: string
  description: string
  club_id: number | null
  room_id: number | null
  date: string
  start: string
  end: string
  capacity: number
}

const props = defineProps<{
  modelValue: EventFormData
  options: { clubs: Club[]; rooms: Room[] }
  submitLabel: string
  pending?: boolean
  error?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: EventFormData]
  submit: []
}>()

const form = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const room = computed(() => props.options.rooms.find(r => r.id === form.value.room_id))

function submit() {
  emit('submit')
}
</script>

<template>
  <form class="form form--wide" @submit.prevent="submit">
    <slot name="title" />

    <label class="field">
      <span>Название</span>
      <input v-model.trim="form.title" required minlength="3" maxlength="200">
    </label>

    <label class="field">
      <span>Описание</span>
      <textarea v-model.trim="form.description" rows="4" maxlength="5000" />
    </label>

    <div class="form__row">
      <label class="field">
        <span>Клуб</span>
        <select v-model.number="form.club_id" required>
          <option :value="null" disabled>Выберите клуб</option>
          <option v-for="club in options.clubs" :key="club.id" :value="club.id">{{ club.name }}</option>
        </select>
      </label>
      <label class="field">
        <span>Аудитория</span>
        <select v-model.number="form.room_id" required>
          <option :value="null" disabled>Выберите аудиторию</option>
          <option v-for="r in options.rooms" :key="r.id" :value="r.id">{{ r.name }} — до {{ r.capacity }} мест</option>
        </select>
      </label>
    </div>

    <div class="form__row">
      <label class="field">
        <span>Дата</span>
        <input v-model="form.date" type="date" required>
      </label>
      <label class="field">
        <span>Начало</span>
        <input v-model="form.start" type="time" required>
      </label>
      <label class="field">
        <span>Конец</span>
        <input v-model="form.end" type="time" required>
      </label>
      <label class="field">
        <span>Мест</span>
        <input v-model.number="form.capacity" type="number" required min="1" :max="room?.capacity ?? 1000">
      </label>
    </div>

    <p class="form__hint">Время — по Томску.</p>
    <p v-if="error" class="form__error" role="alert">{{ error }}</p>
    <button class="button" :disabled="pending">{{ pending ? 'Сохраняем…' : submitLabel }}</button>
  </form>
</template>
