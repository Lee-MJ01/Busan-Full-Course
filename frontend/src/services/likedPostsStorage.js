// 좋아요는 계정이 없는 익명 기능이라, 중복 클릭 방지를 이 브라우저의 localStorage로만 처리한다.
// 서버는 단순 카운터라 여기 기록이 지워지면 다시 좋아요를 누를 수 있다.

const STORAGE_KEY = 'liked-posts'

function readAll() {
  const raw = localStorage.getItem(STORAGE_KEY)

  if (!raw) {
    return []
  }

  try {
    return JSON.parse(raw)
  } catch {
    return []
  }
}

function writeAll(ids) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(ids))
}

export function isPostLiked(postId) {
  return readAll().includes(postId)
}

export function markPostLiked(postId) {
  const ids = readAll()
  if (!ids.includes(postId)) {
    writeAll([...ids, postId])
  }
}

export function markPostUnliked(postId) {
  writeAll(readAll().filter((id) => id !== postId))
}
