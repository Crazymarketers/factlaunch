import {setup} from '@storybook/vue3'
import {createRouter,createMemoryHistory} from 'vue-router'
import LabPicker from './LabPicker.vue'
const router=createRouter({history:createMemoryHistory(),routes:[{path:'/:pathMatch(.*)*',component:{template:'<div/>'}}]})
setup(app=>{if(!app.config.globalProperties.$router)app.use(router)})
export default {title:'MiroFish/Lab journeys',component:LabPicker,parameters:{layout:'fullscreen'}}
export const FourLabs={render:()=>({components:{LabPicker},template:'<div style="background:#f4f2ed;padding:32px;min-height:100vh"><LabPicker/></div>'})}
export const Mobile={...FourLabs,globals:{viewport:{value:'mobile1',isRotated:false}}}
