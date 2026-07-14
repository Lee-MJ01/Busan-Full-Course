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
    default: () => ({ lat: 35.1796, lng: 129.0756 })
  },
  zoom: {
    type: Number,
    default: 5
  },
  spots: {
    type: Array,
    default: () => []
  },
  route: {
    type: Object,
    default: () => null
  }
})

const mapContainer = ref(null)
let map = null
let markers = []
let polyline = null

function clearMap() {
  markers.forEach(marker => marker.setMap(null))
  markers = []
  if (polyline) {
    polyline.setMap(null)
    polyline = null
  }
}

function renderMarkers() {
  props.spots.forEach(spot => {
    const marker = new kakao.maps.Marker({
      position: new kakao.maps.LatLng(spot.latitude, spot.longitude),
      map
    })
    const infowindow = new kakao.maps.InfoWindow({
      content: `<div style="padding:8px;">${spot.order ? `${spot.order}. ` : ''}${spot.title}</div>`
    })
    kakao.maps.event.addListener(marker, 'click', () => {
      infowindow.open(map, marker)
    })
    markers.push(marker)
  })
}

function renderRoute() {
  const coords = props.route?.coordinates?.map(([lng, lat]) => new kakao.maps.LatLng(lat, lng))
  if (!coords || coords.length < 2) return

  polyline = new kakao.maps.Polyline({
    map,
    path: coords,
    strokeWeight: 5,
    strokeColor: '#ff0000',
    strokeOpacity: 0.8,
    strokeStyle: 'solid'
  })
}

function updateMap() {
  if (!map) return
  clearMap()
  renderMarkers()
  renderRoute()
  if (props.spots.length > 0) {
    const first = props.spots[0]
    map.setCenter(new kakao.maps.LatLng(first.latitude, first.longitude))
  }
}

onMounted(async () => {
  try {
    const kakao = await loadKakaoMap()
    map = new kakao.maps.Map(mapContainer.value, {
      center: new kakao.maps.LatLng(props.center.lat, props.center.lng),
      level: props.zoom
    })
    updateMap()
  } catch (error) {
    console.error('Kakao map loading failed', error)
  }
})

watch(
  () => [props.spots, props.route],
  () => {
    updateMap()
  },
  { deep: true }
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