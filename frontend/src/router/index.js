import { createRouter, createWebHistory } from 'vue-router'

const Home = () => import('../views/Home.vue')
const BoardList = () => import('../views/board/BoardList.vue')
const BoardWrite = () => import('../views/board/BoardWrite.vue')
const BoardDetail = () => import('../views/board/BoardDetail.vue')
const BoardEdit = () => import('../views/board/BoardEdit.vue')
const MapExplore = () => import('../views/MapExplore.vue')
const TravelPlan = () => import('../views/TravelPlan.vue')
const SavedTrips = () => import('../views/SavedTrips.vue')

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/board', name: 'BoardList', component: BoardList },
  { path: '/board/write', name: 'BoardWrite', component: BoardWrite },
  { path: '/board/:id', name: 'BoardDetail', component: BoardDetail, props: true },
  { path: '/board/:id/edit', name: 'BoardEdit', component: BoardEdit, props: true },
  { path: '/map', name: 'Map', component: MapExplore },
  { path: '/plan', name: 'Plan', component: TravelPlan },
  { path: '/plan/saved', name: 'SavedTrips', component: SavedTrips },
]

export default createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})
