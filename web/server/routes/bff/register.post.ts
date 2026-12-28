import { callApi } from '~~/server/utils/api'

export default defineEventHandler(async (event) => {
  const body = await readBody(event)

  const reg = await callApi(event, '/api/auth/register', { method: 'POST', body })
  if (reg.status >= 400) {
    setResponseStatus(event, reg.status)
    return reg.data
  }

  const login = await callApi(event, '/api/auth/login', {
    method: 'POST',
    body: { email: body.email, password: body.password },
  })
  setResponseStatus(event, login.status)
  return login.data
})
