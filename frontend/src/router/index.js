import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Process from '../views/MainView.vue'
import SimulationView from '../views/SimulationView.vue'
import SimulationRunView from '../views/SimulationRunView.vue'
import ReportView from '../views/ReportView.vue'
import InteractionView from '../views/InteractionView.vue'

const routes = [
  {path:'/diagnostics',component:()=>import('../views/Diagnostics.vue')},
  {path:'/labs/:lab(idea|market|expansion)/runs/:id([0-9a-f]{32})',component:()=>import('../views/LabResults.vue')},
  {path:'/labs/ad/runs/:id([0-9a-f]{32})',component:()=>import('../views/AdResults.vue')},
  {path:'/labs',component:()=>import('../views/LabJourney.vue')},
  {path:'/labs/:lab(ad|idea|market|expansion)',component:()=>import('../views/LabJourney.vue')},
  { path: "/validation/research", name: "ValidationResearch", component: () => import("../views/Journey.vue") },
  { path: "/validation/legacy", component: () => import("../views/Validation.vue") },
  { path: "/", alias: "/validation", name: "ValidationIntro", component: () => import("../views/Journey.vue") },
  { path: "/validation/workspace", name: "ValidationWorkspace", component: () => import("../views/Journey.vue") },
  {
    path: '/classic',
    name: 'Home',
    component: Home
  },
  {
    path: '/process/:projectId',
    name: 'Process',
    component: Process,
    props: true
  },
  {
    path: '/simulation/:simulationId',
    name: 'Simulation',
    component: SimulationView,
    props: true
  },
  {
    path: '/simulation/:simulationId/start',
    name: 'SimulationRun',
    component: SimulationRunView,
    props: true
  },
  {
    path: '/report/:reportId',
    name: 'Report',
    component: ReportView,
    props: true
  },
  {
    path: '/interaction/:reportId',
    name: 'Interaction',
    component: InteractionView,
    props: true
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
