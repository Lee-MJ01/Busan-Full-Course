<template>
  <div class="map-container">
    <div ref="mapContainer" class="map-view"></div>
  </div>
</template>

<script setup>
import {
  onBeforeUnmount,
  onMounted,
  ref,
  watch,
} from 'vue'
import { loadKakaoMap } from '../utils/kakaoMapLoader'

const props = defineProps({
  center: {
    type: Object,
    default: () => ({
      lat: 35.1796,
      lng: 129.0756,
    }),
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

  // 여행 계획 화면에서는 1, 2, 3 순번 마커 표시
  numbered: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits([
  'spot-click',
  'bounds-change',
])

const mapContainer = ref(null)

let kakaoSdk = null
let map = null
let markers = []
let overlays = []
let polyline = null
let lastBoundsKey = ''

function emitBoundsChange() {
  if (!map || !kakaoSdk?.maps) {
    return
  }

  const bounds = map.getBounds()
  const southWest = bounds.getSouthWest()
  const northEast = bounds.getNorthEast()

  const nextBounds = {
    minLat: southWest.getLat(),
    maxLat: northEast.getLat(),
    minLng: southWest.getLng(),
    maxLng: northEast.getLng(),
  }

  const nextKey = [
    nextBounds.minLat.toFixed(4),
    nextBounds.maxLat.toFixed(4),
    nextBounds.minLng.toFixed(4),
    nextBounds.maxLng.toFixed(4),
  ].join(':')

  // 같은 지도 영역을 반복 전달하지 않음
  if (nextKey === lastBoundsKey) {
    return
  }

  lastBoundsKey = nextKey
  emit('bounds-change', nextBounds)
}

function clearMarkers() {
  markers.forEach((marker) => {
    marker.setMap(null)
  })

  markers = []

  overlays.forEach((overlay) => {
    overlay.setMap(null)
  })

  overlays = []
}

function clearRoute() {
  if (!polyline) {
    return
  }

  polyline.setMap(null)
  polyline = null
}

function clearMapObjects() {
  clearMarkers()
  clearRoute()
}

function renderMarkers() {
  if (!map || !kakaoSdk?.maps) {
    return
  }

  props.spots.forEach((spot, index) => {
    const latitude = Number(spot.latitude)
    const longitude = Number(spot.longitude)

    if (
      !Number.isFinite(latitude) ||
      !Number.isFinite(longitude)
    ) {
      return
    }

    const position = new kakaoSdk.maps.LatLng(
      latitude,
      longitude,
    )

    if (props.numbered) {
      const badge = document.createElement('button')

      badge.type = 'button'
      badge.className = 'spot-badge'
      badge.textContent = String(index + 1)
      badge.setAttribute(
        'aria-label',
        `${spot.title ?? '장소'} 상세 보기`,
      )

      const overlay =
        new kakaoSdk.maps.CustomOverlay({
          map,
          position,
          content: badge,
          yAnchor: 0.5,
          xAnchor: 0.5,
        })

      badge.addEventListener('click', () => {
        emit('spot-click', spot)
      })

      overlays.push(overlay)
      return
    }

    const marker = new kakaoSdk.maps.Marker({
      position,
      map,
    })

    kakaoSdk.maps.event.addListener(
      marker,
      'click',
      () => {
        emit('spot-click', spot)
      },
    )

    markers.push(marker)
  })
}

function renderRoute() {
  if (!map || !kakaoSdk?.maps) {
    return
  }

  let coordinates = []

  if (props.route?.coordinates?.length) {
    coordinates = props.route.coordinates
      .map(([longitude, latitude]) => {
        const lng = Number(longitude)
        const lat = Number(latitude)

        if (
          !Number.isFinite(lat) ||
          !Number.isFinite(lng)
        ) {
          return null
        }

        return new kakaoSdk.maps.LatLng(lat, lng)
      })
      .filter(Boolean)
  } else if (
    props.numbered &&
    props.spots.length >= 2
  ) {
    coordinates = props.spots
      .map((spot) => {
        const latitude = Number(spot.latitude)
        const longitude = Number(spot.longitude)

        if (
          !Number.isFinite(latitude) ||
          !Number.isFinite(longitude)
        ) {
          return null
        }

        return new kakaoSdk.maps.LatLng(
          latitude,
          longitude,
        )
      })
      .filter(Boolean)
  }

  if (coordinates.length < 2) {
    return
  }

  polyline = new kakaoSdk.maps.Polyline({
    map,
    path: coordinates,
    strokeWeight: 5,
    strokeColor: '#2ecc71',
    strokeOpacity: 0.95,
    strokeStyle: 'solid',
  })
}

function fitPlanBounds() {
  /*
   * 일반 지도 검색 화면에서는 사용자의 현재 지도 위치를 유지한다.
   * 여행 계획 화면에서만 전체 장소와 경로가 보이도록 조정한다.
   */
  if (
    !props.numbered ||
    props.spots.length === 0 ||
    !map ||
    !kakaoSdk?.maps
  ) {
    return
  }

  const bounds =
    new kakaoSdk.maps.LatLngBounds()

  let validSpotCount = 0

  props.spots.forEach((spot) => {
    const latitude = Number(spot.latitude)
    const longitude = Number(spot.longitude)

    if (
      !Number.isFinite(latitude) ||
      !Number.isFinite(longitude)
    ) {
      return
    }

    bounds.extend(
      new kakaoSdk.maps.LatLng(
        latitude,
        longitude,
      ),
    )

    validSpotCount += 1
  })

  if (validSpotCount > 0) {
    map.setBounds(bounds)
  }
}

function updateMap() {
  if (!map) {
    return
  }

  clearMapObjects()
  renderMarkers()
  renderRoute()
  fitPlanBounds()
}

onMounted(async () => {
  try {
    kakaoSdk = await loadKakaoMap()

    map = new kakaoSdk.maps.Map(
      mapContainer.value,
      {
        center: new kakaoSdk.maps.LatLng(
          props.center.lat,
          props.center.lng,
        ),
        level: props.zoom,
      },
    )

    kakaoSdk.maps.event.addListener(
      map,
      'idle',
      emitBoundsChange,
    )

    updateMap()
    emitBoundsChange()
  } catch (error) {
    console.error(
      'Kakao map loading failed:',
      error?.message ?? error,
    )
  }
})

onBeforeUnmount(() => {
  clearMapObjects()

  if (map && kakaoSdk?.maps) {
    kakaoSdk.maps.event.removeListener(
      map,
      'idle',
      emitBoundsChange,
    )
  }

  map = null
  kakaoSdk = null
})

watch(
  () => [props.spots, props.route],
  () => {
    updateMap()
  },
  {
    deep: true,
  },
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
  min-height: 520px;
}
</style>

<style>
.spot-badge {
  width: 34px;
  height: 34px;
  padding: 0;
  border: 3px solid #fff;
  border-radius: 50%;
  background: var(--primary, #1c7a93);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  font-weight: 700;
  box-shadow: 0 3px 8px rgba(11, 18, 32, 0.3);
  cursor: pointer;
}

.spot-badge:hover {
  transform: scale(1.08);
}
</style>