import { callApi, idParam } from '~~/server/utils/api'

export default defineEventHandler(async (event) => {
  const id = idParam(event)
  const res = await callApi<Array<{ user_id: number; full_name: string; email: string; created_at: string }>>(
    event,
    `/api/events/${id}/registrations`,
    { method: 'GET' },
  )
  if (res.status >= 400) {
    setResponseStatus(event, res.status)
    return res.data
  }
  return (res.data ?? []).map(({ user_id, full_name, created_at }) => ({ user_id, full_name, created_at }))
})
