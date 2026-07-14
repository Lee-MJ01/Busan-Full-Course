const KAKAO_SDK_URL = 'https://dapi.kakao.com/v2/maps/sdk.js'

export function loadKakaoMap() {
  const key = import.meta.env.VITE_KAKAO_KEY
  if (!key) {
    return Promise.reject(new Error('VITE_KAKAO_KEY is not defined'))
  }

  const src = `${KAKAO_SDK_URL}?appkey=${key}&autoload=false&libraries=services`
  const existing = document.querySelector(`script[src^="${KAKAO_SDK_URL}"]`)
  if (existing) {
    return existing.dataset.loaded === 'true'
      ? Promise.resolve(window.kakao)
      : new Promise((resolve, reject) => {
          existing.addEventListener('load', () => resolve(window.kakao))
          existing.addEventListener('error', reject)
        })
  }

  return new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = src
    script.async = true
    script.onload = () => {
      window.kakao.maps.load(() => resolve(window.kakao))
      script.dataset.loaded = 'true'
    }
    script.onerror = reject
    document.head.appendChild(script)
  })
}