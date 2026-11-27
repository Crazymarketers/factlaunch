import Journey from '../views/Journey.vue'
import {createRouter,createMemoryHistory} from 'vue-router'
import {setup} from '@storybook/vue3-vite'
const router=createRouter({history:createMemoryHistory(),routes:[{path:'/',component:Journey},{path:'/validation/workspace',component:Journey}]})
setup(app=>app.use(router))
const story=(step,draft={})=>({loaders:[async()=>{sessionStorage.removeItem('mirofishJourneyDraft');localStorage.removeItem('validationHistory');if(Object.keys(draft).length)sessionStorage.setItem('mirofishJourneyDraft',JSON.stringify(draft));await router.replace(step?'/validation/workspace?step='+step:'/');return {}}]})
export default {title:'MiroFish/Journey',component:Journey,parameters:{layout:'fullscreen'}}
export const Homepage=story('')
export const ChooseExperiment=story('choose')
export const Discovery=story('discover')
export const DiscoveryQuestion=story('discover',{kind:'idea',brief:'A coffee subscription for commuters',details:{problem:'Coffee queues',solution:'Preordered pickup'},questions:[{id:'customer',label:'Who will use it, and who will pay for it?'}]})
const nigeriaProfiles=[{profile_id:'story-1',name:'Participant 1',role:'School proprietor',city:'Lagos',age:29,budget:'limited',life_stage:'early career',livelihood:'School proprietor',digital_access:'smartphone; intermittent mobile data',decision_criteria:'clear costs and easy setup',portrait_variant:0,portrait_group:'nigeria',profile_basis:'Illustrative assumptions for testing; not real-person data.'},{profile_id:'story-2',name:'Participant 2',role:'School administrator',city:'Abuja',age:43,budget:'moderate',life_stage:'established household',livelihood:'School administrator',digital_access:'smartphone and laptop',decision_criteria:'reliability and training',portrait_variant:3,portrait_group:'nigeria',profile_basis:'Illustrative assumptions for testing; not real-person data.'}]
export const Participants=story('people',{kind:'idea',market:'Nigeria',count:2,participants:nigeriaProfiles,selectedIds:nigeriaProfiles.map(p=>p.profile_id),roles:[{role:'School proprietor',reason:'Pays for school software'},{role:'School administrator',reason:'Manages fee records'}],approved:['School proprietor','School administrator']})
export const ResearchNetwork=story('research')
export const EmptyWorkbench=story('workbench')
