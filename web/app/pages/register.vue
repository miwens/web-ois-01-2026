<script setup lang="ts">
import type { User } from '~/types/api'

const route = useRoute()
const user = useUser()

const fullName = ref('')
const email = ref('')
const password = ref('')
const errors = reactive<{ full_name?: string; email?: string; password?: string; general?: string }>({})
const pending = ref(false)

const next = computed(() => {
  const value = String(route.query.next ?? '/')
  return value.startsWith('/') && !value.startsWith('//') && !value.startsWith('/\\') ? value : '/'
})

async function submit() {
  Object.keys(errors).forEach((k) => delete (errors as any)[k])
  pending.value = true
  try {
    user.value = await $fetch<User>('/bff/register', {
      method: 'POST',
      body: { full_name: fullName.value, email: email.value, password: password.value },
    })
    await navigateTo(next.value)
  } catch (e: any) {
    const status = e?.status ?? e?.statusCode
    const data = e?.data
    if (status === 409) {
      errors.email = 'Этот email уже зарегистрирован'
    } else if (status === 422 && Array.isArray(data?.detail)) {
      for (const d of data.detail) {
        const loc = d.loc?.at(-1)
        if (loc === 'password') errors.password = 'Пароль — не короче 15 символов'
        else if (loc === 'email') errors.email = 'Проверьте адрес почты'
        else if (loc === 'full_name') errors.full_name = 'Укажите имя'
        else errors.general = d.msg
      }
    } else {
      errors.general = apiErrorMessage(e)
    }
  } finally {
    pending.value = false
  }
}

useSeoMeta({ title: 'Регистрация', robots: 'noindex' })
</script>

<template>
  <form class="form" @submit.prevent="submit">
    <h1>Регистрация</h1>

    <label class="field">
      <span>Имя</span>
      <input v-model.trim="fullName" required minlength="2" maxlength="200" autocomplete="name">
      <small v-if="errors.full_name" class="form__error">{{ errors.full_name }}</small>
    </label>

    <label class="field">
      <span>Email</span>
      <input v-model.trim="email" type="email" required autocomplete="email">
      <small v-if="errors.email" class="form__error">{{ errors.email }}</small>
    </label>

    <label class="field">
      <span>Пароль</span>
      <input v-model="password" type="password" required minlength="15" autocomplete="new-password">
      <small v-if="errors.password" class="form__error">{{ errors.password }}</small>
    </label>

    <p v-if="errors.general" class="form__error" role="alert">{{ errors.general }}</p>
    <button class="button" :disabled="pending">{{ pending ? 'Создаём…' : 'Зарегистрироваться' }}</button>

    <p class="form__hint">Уже есть аккаунт? <NuxtLink to="/login">Войти</NuxtLink></p>
  </form>
</template>
