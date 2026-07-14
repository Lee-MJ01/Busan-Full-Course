const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })

  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {
      /* no json body */
    }
    const error = new Error(detail)
    error.status = res.status
    throw error
  }

  if (res.status === 204) return null
  return res.json()
}

export function listPosts(category) {
  const query = category ? `?category=${encodeURIComponent(category)}` : ''
  return request(`/posts${query}`)
}

export function getPost(id) {
  return request(`/posts/${id}`)
}

export function createPost(payload) {
  return request('/posts', { method: 'POST', body: JSON.stringify(payload) })
}

export function updatePost(id, payload) {
  return request(`/posts/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function deletePost(id, password) {
  return request(`/posts/${id}`, { method: 'DELETE', body: JSON.stringify({ password }) })
}
