import type { SeatsUpdate } from '~/types/api'

export default defineNuxtPlugin(() => {
  const live = useLiveSeats()
  const online = useState('sse-online', () => true)
  const statuses = useState<Record<number, string>>('live-status', () => ({}))

  let source: EventSource | null = null
  let hideTimer: ReturnType<typeof setTimeout> | null = null

  function connect() {
    if (source) source.close()
    source = new EventSource('/api/live/seats')

    source.onopen = () => { online.value = true }
    source.onerror = () => { online.value = false }

    source.addEventListener('snapshot', (message) => {
      const items: Array<SeatsUpdate & { status?: string }> = JSON.parse((message as MessageEvent).data)
      live.value = Object.fromEntries(items.map(i => [i.event_id, i.free_seats]))
      for (const i of items) {
        if (i.status) statuses.value[i.event_id] = i.status
      }
    })

    source.addEventListener('seats', (message) => {
      const data: SeatsUpdate & { status?: string } = JSON.parse((message as MessageEvent).data)
      live.value[data.event_id] = data.free_seats
      if (data.status) statuses.value[data.event_id] = data.status
    })
  }

  function onVisibility() {
    if (document.visibilityState === 'hidden') {
      hideTimer = setTimeout(() => {
        if (document.visibilityState === 'hidden') {
          source?.close()
          source = null
          online.value = false
        }
      }, 60_000)
    } else {
      if (hideTimer) { clearTimeout(hideTimer); hideTimer = null }
      if (!source) connect()
    }
  }

  onNuxtReady(() => {
    connect()
    document.addEventListener('visibilitychange', onVisibility)
  })

  if (import.meta.client) {
    window.addEventListener('beforeunload', () => source?.close())
  }
})
