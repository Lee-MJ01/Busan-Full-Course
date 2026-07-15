<template>
  <div class="map-container">
    <div ref="mapContainer" class="map-view"></div>
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import { loadKakaoMap } from '../utils/kakaoMapLoader'

const props = defineProps({
  center: {
    type: Object,
    default: () => ({ lat: 35.1796, lng: 129.0756 }),
  },
  zoom: {
    type: Number,
    default: 8,
  },
  spots: {
    type: Array,
    default: () => [],
  },
  route: {
    type: Object,
    default: () => null,
  },
  // true 면 1,2,3 순번 배지 마커로 표시 (여행 계획 화면용)
  numbered: {
    type: Boolean,
    default: false,
  },
  // false면 spots가 바뀌어도 지도를 자동으로 맞추지 않음 (지도 이동으로 탐색하는 화면용)
  autoFit: {
    type: Boolean,
    default: true,
  },
})

const emit = defineEmits(['spot-click', 'bounds-change'])

const mapContainer = ref(null)
let kakaoSdk = null
let map = null
let markers = []
let overlays = []
let polyline = null
let lastBoundsKey = ''

function emitBoundsChange() {
  if (!map || !kakaoSdk?.maps) return

  const bounds = map.getBounds()
  const sw = bounds.getSouthWest()
  const ne = bounds.getNorthEast()
  const nextKey = `${sw.getLat().toFixed(4)}:${ne.getLat().toFixed(4)}:${sw.getLng().toFixed(4)}:${ne.getLng().toFixed(4)}`

  if (nextKey === lastBoundsKey) return

  lastBoundsKey = nextKey
  emit('bounds-change', {
    minLat: sw.getLat(),
    maxLat: ne.getLat(),
    minLng: sw.getLng(),
    maxLng: ne.getLng(),
  })
}

function clearMap() {
  markers.forEach((marker) => marker.setMap(null))
  markers = []
  overlays.forEach((overlay) => overlay.setMap(null))
  overlays = []
  if (polyline) {
    polyline.setMap(null)
    polyline = null
  }
}

function renderMarkers() {
  const kakao = kakaoSdk
  props.spots.forEach((spot, index) => {
    const position = new kakao.maps.LatLng(spot.latitude, spot.longitude)

    if (props.numbered) {
      const el = document.createElement('div')
      el.className = 'spot-badge'
      el.textContent = String(index + 1)
      const overlay = new kakao.maps.CustomOverlay({
        map,
        position,
        content: el,
        yAnchor: 0.5,
        xAnchor: 0.5,
      })
      el.addEventListener('click', () => emit('spot-click', spot))
      overlays.push(overlay)
      return
    }

    const marker = new kakao.maps.Marker({ position, map })
    kakao.maps.event.addListener(marker, 'click', () => emit('spot-click', spot))
    markers.push(marker)
  })
}

function renderRoute() {
  const kakao = kakaoSdk
  let coords

  if (props.route?.coordinates?.length) {
    coords = props.route.coordinates.map(([lng, lat]) => new kakao.maps.LatLng(lat, lng))
  } else if (props.numbered && props.spots.length >= 2) {
    coords = props.spots.map((spot) => new kakao.maps.LatLng(spot.latitude, spot.longitude))
  }

  if (!coords || coords.length < 2) return

  polyline = new kakao.maps.Polyline({
    map,
    path: coords,
    strokeWeight: 5,
    strokeColor: '#2ecc71',
    strokeOpacity: 0.95,
    strokeStyle: 'solid',
  })
}

function updateMap() {
  if (!map) return
  clearMap()
  renderMarkers()
  renderRoute()
  if (props.autoFit && props.spots.length > 0) {
    const bounds = new kakaoSdk.maps.LatLngBounds()
    props.spots.forEach((spot) => bounds.extend(new kakaoSdk.maps.LatLng(spot.latitude, spot.longitude)))
    map.setBounds(bounds)
  }
}

onMounted(async () => {
  try {
    kakaoSdk = await loadKakaoMap()
    map = new kakaoSdk.maps.Map(mapContainer.value, {
      center: new kakaoSdk.maps.LatLng(props.center.lat, props.center.lng),
      level: props.zoom,
    })

    kakaoSdk.maps.event.addListener(map, 'idle', emitBoundsChange)
    updateMap()
    emitBoundsChange()
  } catch (error) {
    console.error('Kakao map loading failed', error)
  }
})

watch(
  () => [props.spots, props.route],
  () => {
    updateMap()
  },
  { deep: true },
)
</script>

<style scoped>
.map-container {
  width: 100%;
  height: 100%;
}
.map-view {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>

<style>
.spot-badge {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--primary, #1c7a93);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.78rem;
  font-weight: 700;
  border: 2px solid #fff;
  box-shadow: 0 2px 6px rgba(11, 18, 32, 0.25);
  cursor: pointer;
}
</style>
