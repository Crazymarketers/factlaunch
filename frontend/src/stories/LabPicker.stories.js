import {setup} from '@storybook/vue3-vite'
import {createRouter,createMemoryHistory} from 'vue-router'
import LabPicker from '../components/LabPicker.vue'
import '../assets/lab-journeys.css'

const router=createRouter({history:createMemoryHistory(),routes:[{path:'/:pathMatch(.*)*',component:{template:'<div />'}}]})
setup(app=>{if(!app.config.globalProperties.$router)app.use(router)})

export default {
  title: 'MiroFish/Lab Picker',
  component: LabPicker,
  parameters: { layout: 'fullscreen' },
}
export const FourLabs = {
  render: () => ({
    components: { LabPicker },
    template: '<div class="lab-shell"><main><LabPicker /></main></div>',
  }),
}
