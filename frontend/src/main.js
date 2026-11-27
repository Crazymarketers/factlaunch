import { createApp } from 'vue'
import App from './App.vue'
import { installErrorLogging } from './utils/errorLogging.js'
import router from './router'
import './assets/usability.css'

import { resetDevelopmentStorage } from './utils/freshSearch.js'

const cleared = import.meta.env.DEV && resetDevelopmentStorage(localStorage, sessionStorage)
const app = createApp(App)

installErrorLogging(app,router)
app.use(router)

async function boot() {
  if (cleared) await router.replace('/')
  app.mount('#app')
}
boot()
