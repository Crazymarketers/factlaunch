import MeetingRoom from './MeetingRoom.vue'
import DecisionWorkbench from './DecisionWorkbench.vue'
import InsightExplorer from './InsightExplorer.vue'
import '../assets/meeting-controls.css'
import nigeria from '../assets/journey/nigeria/portraits.png'
const profiles=[{profile_id:'p1',name:'Participant 1',role:'Cooperative treasurer',portrait_variant:0},{profile_id:'p2',name:'Participant 2',role:'Cooperative member',portrait_variant:3}]
const meeting={round:1,summary:'The panel sees value in simpler records but wants a lower upfront commitment.',candidate:'Cooperative software',scenario:'',open_questions:['Would a paid pilot demonstrate value?'],iterations:[{round:1,question:'What would prevent adoption?',summary:'The panel sees value in simpler records but wants a lower upfront commitment.',score:43,baseline_score:40,delta:3,scope:'All participants',participant_count:2}],messages:profiles.map((p,i)=>({...p,id:'m'+i,kind:'reply',round:1,topic:i?'Access':'Pricing',text:i?'I need mobile access and support for training.':'I want a smaller upfront commitment and clear annual costs.',objection:i?'Training time':'Upfront cost',score:43,reply_to:i?'m0':null}))}
const portraitStyle=p=>({backgroundImage:`url(${nigeria})`,backgroundSize:'400% 400%',backgroundPosition:`${(p.portrait_variant%4)*100/3}% 0`})
const wrapper={padding:'24px',background:'#f4f2ed',color:'#111',fontFamily:'Arial, sans-serif',minHeight:'100vh'}
export default {title:'MiroFish/Interactive meeting',parameters:{layout:'fullscreen'}}
export const Discussion={render:()=>({components:{MeetingRoom},setup:()=>({meeting,profiles,portraitStyle,wrapper}),template:'<div class="journey" :style="wrapper"><MeetingRoom :meeting="meeting" :profiles="profiles" :portrait-style="portraitStyle"/></div>'})}
export const Responding={render:()=>({components:{MeetingRoom},setup:()=>({meeting,profiles,portraitStyle,wrapper}),template:'<div class="journey" :style="wrapper"><MeetingRoom :meeting="meeting" :profiles="profiles" :portrait-style="portraitStyle" busy/></div>'})}
export const Conclusion={render:()=>({components:{DecisionWorkbench},setup:()=>({meeting,profiles,wrapper}),template:'<div class="journey" :style="wrapper"><DecisionWorkbench :meeting="meeting" :profiles="profiles"/></div>'})}
export const Graph={render:()=>({components:{InsightExplorer},setup:()=>({meeting,profiles,wrapper}),template:'<div class="journey" :style="wrapper"><InsightExplorer :meeting="meeting" :profiles="profiles" brief="Cooperative management software"/></div>'})}
