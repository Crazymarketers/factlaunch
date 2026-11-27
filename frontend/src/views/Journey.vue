<template>
<div class="journey"><header><a class="skip-link" href="#journey-main">Skip to content</a><router-link class="brand" to="/">MiroFish<sup>®</sup></router-link><nav aria-label="Main navigation" v-if="['home','workbench','research'].includes(screen)"><button @click="go('workbench')">Experiments</button><button @click="go('workbench')">Workbench</button><button @click="go('research')">Research</button><router-link to="/classic">Original engine</router-link></nav><nav v-else aria-label="Experiment progress"><span v-for="(s,i) in phases" :key="s" :class="{active:phase===i,done:phase>i}" :aria-current="phase===i?'step':undefined"><span aria-hidden="true">{{phase>i?'✓':i+1}}</span> {{s}}</span></nav></header>
<main id="journey-main" :class="'page-'+screen"><button v-if="!['home','choose','workbench','research'].includes(screen)" class="workspace-link" @click="go('workbench')">← All experiments</button><p v-if="error" class="error" role="alert">{{error}}</p><p v-if="discoveryNotice && screen==='materials'" class="notice" role="status">{{discoveryNotice}}</p>
<section v-if="screen==='home'" class="hero"><div><h1 tabindex="-1">TEST<br>IDEAS<br>WITH<br>VIRTUAL<br>PEOPLE.</h1><p>An AI-powered focus group simulator for business, products, brands and advertising.</p><button class="lime" @click="newExperiment">Start an Experiment →</button><small>AI-simulated participants, not actual customer interviews.</small></div><img :src="art('hero')" alt="Joyful woman in a lime sweater"></section>
<section v-else-if="screen==='choose'"><button class="text-button" @click="go('home')">← Home</button><LabPicker/><details class="optional-details"><summary>AI screening & discussion (legacy)</summary><p>This journey uses direct AI evaluations and generated discussion. Choose a lab above to run its native simulation engine.</p><div class="choices"><button v-for="k in ['idea','ads']" :key="k" @click="kind=k;go('discover')">{{k==='idea'?'Business idea evaluation →':'Advertisement evaluation →'}}</button></div></details></section>
<section v-else-if="screen==='discover'" class="split discovery-layout">
<div><p class="eyebrow">{{kind==='idea'?'Business idea':'Advertisement'}} · Discovery</p><h1 tabindex="-1">LET’S EXPLORE<br>YOUR {{kind==='idea'?'IDEA':'AD'}}.</h1>
<p v-if="!questions.length">Tell me about it in your own words. We’ll fill in your brief.</p>
<div v-else class="question-card"><p class="eyebrow">A little more detail</p><h2>{{questions[0].label}}</h2><p class="captured-note">{{capturedCount?capturedCount+' details captured. No need to repeat them.':'Let’s fill in the missing details.'}}</p></div>
<label class="voice-language">Spoken English<select v-model="voiceLanguage" :disabled="listening || voiceFinishing"><option v-for="choice in englishOptions" :key="choice[0]" :value="choice[0]">{{choice[1]}}</option></select></label>
<div class="voice-row"><button class="mic lime" :aria-label="listening?'Stop recording':'Speak your answer'" :aria-pressed="listening" :disabled="voiceFinishing || discovering" @click="voice">{{listening?'■':'🎙'}}</button><small>{{voiceFinishing?'Finishing your transcript…':listening?'Listening… speak naturally, then tap to stop.':'Speak or type. Review the transcript before continuing.'}}</small></div>
<label class="sr-only" :for="questions.length?'discovery-answer':'discovery-brief'">{{questions.length?questions[0].label:'Describe your idea or advertisement'}}</label>
<textarea v-if="!questions.length" id="discovery-brief" v-model="brief" placeholder="What are you working on?" rows="4" :disabled="discovering" :readonly="listening || voiceFinishing"/>
<textarea v-else id="discovery-answer" v-model="answer" placeholder="Your answer…" rows="3" :disabled="discovering" :readonly="listening || voiceFinishing"/>
<p v-if="voiceInterim && listening" class="voice-caption" role="status">Hearing: {{voiceInterim}}</p><p v-if="voiceNotice" class="voice-caption" role="status">{{voiceNotice}}</p>
<p v-if="discoveryNotice" class="notice" role="status">{{discoveryNotice}}</p>
<div class="actions"><button @click="go('choose')">Back</button><button class="lime" :disabled="discovering || listening || voiceFinishing" @click="discover">{{discovering?'Building your brief…':listening?'Stop recording to continue':'Continue →'}}</button></div>
<button class="text-button" @click="go('define')">Review and edit the brief yourself →</button>
</div><img class="art discovery-art" :src="discoveryPhoto" alt="Thoughtful editorial portrait"/>
</section>
<section v-else-if="screen==='define'" class="split"><div><h1 tabindex="-1">YOUR EXPERIMENT<br>DOCUMENT.</h1><p>Here’s what we heard. Edit anything before continuing.</p><p class="muted">Your answers are kept as you move through the experiment.</p></div><div><label>The idea / ad<textarea v-model="brief"/></label><label>The goal<input v-model="goal"/></label><label>The market<input v-model="market"/></label><label v-for="f in requiredDetails" :key="f[0]">{{f[1]}}<textarea v-model="details[f[0]]" rows="2"/></label><details class="optional-details"><summary>Optional details</summary><label v-for="f in optionalDetails" :key="f[0]">{{f[1]}}<textarea v-model="details[f[0]]" rows="2"/></label></details><div class="actions"><button @click="go('discover')">Back</button><button class="lime" @click="define">Continue →</button></div></div></section>
<section v-else-if="screen==='materials'" class="split"><div><h1 tabindex="-1">ADD YOUR<br>MATERIALS.</h1><p>Give us what you want to test.</p><label class="tile upload-tile" @dragover.prevent @drop.prevent="addFiles($event.dataTransfer.files)">⇧ Upload files (up to 20)<small>Images, video, PDF or text · 190 MB total</small><input type="file" multiple accept=".pdf,.txt,.md,.markdown,.png,.jpg,.jpeg,.webp,.mp4,.mov,.webm" @change="upload"/></label><div v-for="(f,i) in files" :key="i" class="tile file-row"><span>{{f.name}}</span><button :aria-label="'Remove '+f.name" @click="removeFile(i)">Remove</button></div><label class="tile">↗ Add links (HTTPS, one per line)<textarea v-model="links"/></label><div class="actions"><button @click="go('define')">Back</button><button class="lime" @click="materials">Continue →</button></div></div><div class="material-preview"><template v-if="previews.length"><figure v-for="f in previews" :key="f.url"><video v-if="f.type==='video'" :src="f.url" controls/><img v-else :src="f.url" :alt="f.name"/><figcaption>{{f.name}}</figcaption></figure></template><div v-else class="preview-empty"><span aria-hidden="true">↗</span><h2>Your materials,<br>in the picture.</h2><p>{{kind==='ads'?'Upload a creative to preview it here.':'Add supporting material, or continue with your idea.'}}</p></div></div></section>
<section v-else-if="screen==='context'" class="split"><div><h1 tabindex="-1">RESEARCH<br>CONTEXT.</h1><p>Select sources and market context for your experiment.</p><img class="art short" :src="art('research')" alt="Research satellite dish"></div><div><label>Geographic focus<input v-model="market"/></label><h3>Research sources</h3><label class="check" v-for="s in sourceOptions" :key="s.id"><input type="checkbox" v-model="sources" :value="s.name" :disabled="!s.configured"/>{{s.name}}<span class="source-availability">{{s.configured===null?' · checking configuration':s.configured?' · available':' · setup required'}}</span></label><small>Public research services receive the query below. Avoid confidential information.</small><label>Public research query<input v-model="researchQuery" maxlength="500"/></label><small>Publication metadata only. Custom links are saved as references.</small><label>Participants (1–15)<input type="number" min="1" max="15" v-model.number="count"/></label><div class="actions"><button @click="go('materials')">Back</button><button class="lime" :disabled="busy" @click="recommend">{{busy?'Researching…':'Find focus group →'}}</button></div></div></section>
<section v-else-if="screen==='people'"><h1 tabindex="-1">MEET YOUR<br>FOCUS GROUP.</h1><p>Individual synthetic participants for your product and market. Portraits are illustrative.</p>
<div class="panel-controls"><label>Group size (1–15)<input type="number" min="1" max="15" v-model.number="count"/></label><p role="status">{{panelUpdating?'Updating your group…':selectedIds.length+' of '+participants.length+' participants selected'}}</p></div>
<div class="people-grid" :aria-busy="panelUpdating"><article class="person" v-for="(person,i) in participants" :key="person.profile_id"><span class="portrait" :class="'portrait-'+i%4" :style="portraitStyle(person,i)" role="img" aria-label="Illustrative synthetic participant portrait"></span><label class="participant-choice"><input type="checkbox" v-model="selectedIds" :value="person.profile_id" :disabled="panelUpdating"/>{{person.name}} · {{person.role}}</label><small>{{person.city}} · {{person.age}} years · {{person.budget}} budget</small><details><summary>View profile</summary><p>{{person.life_stage}} · {{person.livelihood}}</p><p><b>Access:</b> {{person.digital_access}}</p><p><b>Decision lens:</b> {{person.decision_criteria}}</p><p v-if="roles.find(r=>r.role===person.role)?.reason"><b>Why this role:</b> {{roles.find(r=>r.role===person.role).reason}}</p><p v-if="person.role_context">{{person.role_context}}</p><small>{{person.profile_basis}}</small></details></article></div>
<p v-if="!participants.length" class="notice">No participant profiles yet. Add a role below, or go back and find your focus group.</p>
<details class="role-help"><summary>How are roles and opinions created?</summary><p>A role describes someone directly involved with your product: a user, payer or adoption decision-maker. The same role can have several individuals with different contexts.</p><p>The model evaluates your product using each approved profile’s role, market, budget, access and decision criteria. It generates hypothetical reasons and objections—not a real person’s thoughts. Faces do not determine opinions.</p></details>
<div class="add-role-panel"><h2>Add a stakeholder</h2><label>Add roles (comma separated)<input v-model="manual" placeholder="e.g. School proprietor" maxlength="300"/></label><label>Who are they and what matters to them? <span class="muted">Optional</span><textarea v-model="manualContext" rows="2" maxlength="1000" placeholder="e.g. Chooses software for a school; needs clear costs and teacher training"/></label><button :disabled="panelUpdating" @click="addRole">Add role & create profile</button><small>Adds one participant per new role, up to 15. Review the generated profile before approving.</small></div>
<button v-if="error && participants.length!==count" :disabled="panelUpdating" @click="updatePanel()">Retry group update</button><p v-for="w in warnings" :key="w">{{w}}</p><div class="actions"><button @click="go('context')">Back</button><button class="lime" :disabled="panelUpdating || !selectedIds.length || participants.length!==count" @click="approve">Approve & Continue →</button></div></section>
<section v-else-if="screen==='overview'" class="split"><div><h1 tabindex="-1">AI SCREENING<br>& DISCUSSION.</h1><p>Direct AI evaluations and generated discussion help explore trade-offs. This journey does not run the native MiroFish/OASIS engine.</p><img class="art short" :src="art('eye')" alt="Close-up of an eye"></div><div><div class="tile" v-for="(s,i) in stages" :key="s" :class="{lime:i===0}"><b>{{i+1}} &nbsp; {{s}}</b></div><button @click="go('people')">Back</button> <button class="lime" :disabled="busy" @click="start">Start meeting →</button><router-link class="tile" to="/classic">Open original simulation engine ↗</router-link></div></section>
<section v-else-if="screen==='live'"><div class="meeting-page-heading"><div><p class="eyebrow">YOUR VIRTUAL FOCUS GROUP</p><h1 tabindex="-1">LIVE MEETING.</h1></div><div class="meeting-progress"><p role="status">{{loadingExperiment?'Loading your meeting…':state?.followup?.status==='running'?'Answering your question':state?.stage||state?.status||'Queued'}}</p><progress aria-label="Meeting progress" :value="state?.followup?.status==='running'?state.followup.progress:state?.progress||0" max="100"/><small>{{state?.followup?.status==='running'?state.followup.progress:state?.progress||0}}% of this task completed</small></div></div>
<MeetingRoom :meeting="reportMeeting" :profiles="meetingProfiles" :busy="meetingBusy" :portrait-style="portraitStyle" :initial-role="discussionScope" :initial-round="replayRound" @focus-role="discussionScope=$event" @ask="focusDiscussion"/>
<p v-if="state && ['failed','interrupted','cancelled'].includes(state.status)" class="notice">{{state.error||'This meeting stopped. Your brief is saved.'}} <button @click="go('define')">Review brief</button></p>
<p v-if="result?.meeting_error && !meeting?.summary" class="notice">{{result.meeting_error}} You can retry by asking the panel below.</p>
<div class="actions meeting-actions"><button v-if="meetingBusy && id" :disabled="cancelling" @click="cancel">{{cancelling?'Cancellation requested…':'Cancel current task'}}</button><button v-if="pollError" @click="poll">Retry connection</button><button @click="go('graph')">Explore insight graph ↗</button><button v-if="result" class="lime" @click="go('results')">View results →</button></div>
<DecisionWorkbench v-if="result" ref="workbenchPanel" :meeting="meeting" :profiles="meetingProfiles" :busy="meetingBusy" :followup="state?.followup" :initial-scope="discussionScope" :disabled="!!state?.legacy_runtime" @ask="askDiscussion" @replay="readRound"/>
</section>
<section v-else-if="screen==='graph'"><h1 tabindex="-1">INSIGHT GRAPH.</h1><InsightExplorer :meeting="reportMeeting" :profiles="meetingProfiles" :brief="brief" :evaluations="result?.ranking?.[0]?.individual_evaluations||[]" @ask="focusDiscussion"/><div class="actions"><router-link to="/classic">Original knowledge graph engine ↗</router-link><button @click="go(result?'results':'live')">Back to {{result?'results':'meeting'}}</button></div></section>
<section v-else-if="screen==='results'"><div class="meeting-page-heading"><div><p class="eyebrow">FROM OPINION TO YOUR NEXT TEST</p><h1 tabindex="-1">THE RESULTS.</h1></div><div class="result-actions"><button @click="go('live')">Meeting transcript</button><button @click="go('graph')">Explore insight graph ↗</button></div></div>
<template v-if="result"><DecisionWorkbench ref="workbenchPanel" :meeting="meeting" :profiles="meetingProfiles" :busy="meetingBusy" :followup="state?.followup" :initial-scope="discussionScope" :disabled="!!state?.legacy_runtime" @ask="askDiscussion" @replay="readRound"/>
<button v-if="meetingBusy" :disabled="cancelling" @click="cancel">{{cancelling?'Cancellation requested…':'Cancel current task'}}</button><button v-if="pollError" @click="poll">Retry connection</button>
<MeetingRoom :meeting="reportMeeting" :profiles="meetingProfiles" :busy="meetingBusy" :portrait-style="portraitStyle" :initial-role="discussionScope" :initial-round="replayRound" @focus-role="discussionScope=$event" @ask="focusDiscussion"/>
<details class="baseline-report"><summary>Original evaluation details · preserved for comparison</summary><div class="tile" v-for="r in result.ranking" :key="r.name"><h2>{{r.name}} · {{r.score}}/100</h2><p>Synthetic ordinal score, not a probability.</p><details><summary>Individual evaluation reasons</summary><template v-if="r.individual_evaluations?.length"><p v-for="x in r.individual_evaluations" :key="x.profile_id"><b>{{x.name}} · {{x.role}}:</b> {{x.reason}}</p></template><template v-else><p v-for="(x,i) in r.reasons" :key="i">{{i+1}}. {{x}}</p></template></details><details><summary>Objections</summary><p v-for="(x,i) in r.objections" :key="i">{{x}}</p></details><details><summary>Recommendations</summary><dl class="recommendations"><template v-for="(value,key) in r.improvements" :key="key"><dt>{{String(key).replaceAll('_',' ')}}</dt><dd>{{format(value)}}</dd></template></dl></details></div><p>{{result.recommendation}}</p><details><summary>Evidence and limitations</summary><p>{{result.method}}</p><p v-for="w in result.warnings" :key="w">{{w}}</p><p v-for="e in result.evidence" :key="e.url"><a :href="safe(e.url)" target="_blank" rel="noopener">{{e.title}}</a> · {{e.kind}}</p></details></details><div class="actions"><button @click="print">Print report</button><button class="lime" @click="go('workbench')">Save & open workbench →</button></div></template><p v-else>No completed evaluation yet.</p></section>
<section v-else-if="screen==='workbench'" class="split"><div><h1 tabindex="-1">YOUR<br>WORKBENCH.</h1><p>All your experiments in one place.</p><button class="lime" @click="newExperiment">New Experiment +</button></div><div><div v-if="!history.length" class="tile empty-state"><h2>Your next insight starts here.</h2><p>Create an experiment to build your workbench.</p></div><button class="tile history" v-for="x in history" :key="x.id" @click="load(x)"><span>{{x.title}}</span><small>{{x.kind==='ads'?'Advertisement':'Business idea'}} · {{x.status}}</small><span aria-hidden="true">→</span></button><router-link class="tile" to="/classic">Original MiroFish workbench ↗</router-link></div></section>
<section v-else><ValidationSources/></section>
</main></div>
</template>
<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api/index.js'
import {newSearchId} from '../utils/freshSearch.js'
import {createDictation} from '../utils/dictation.js'
import LabPicker from '../components/LabPicker.vue'
import ValidationSources from './ValidationSources.vue'
import '../assets/meeting-controls.css'
import MeetingRoom from '../components/MeetingRoom.vue'
import InsightExplorer from '../components/InsightExplorer.vue'
import DecisionWorkbench from '../components/DecisionWorkbench.vue'
const validationApi={get:(path,options={})=>api.get(path,{...(import.meta.env.DEV?{baseURL:''}:{}),...options,params:{...options.params,_request_id:newSearchId()}}),post:(path,data,options={})=>api.post(path,data,{...(import.meta.env.DEV?{baseURL:''}:{}),...options})}
import discoveryPhoto from '../assets/journey/discovery-portrait.png'
import nigeriaPortraits from '../assets/journey/nigeria/portraits.png'
import researchCatalog from '../utils/researchCatalog.js'

const route = useRoute(), router = useRouter()
const allowedScreens = ['home','choose','discover','define','materials','context','people','overview','live','graph','results','workbench','research']
const read = (key, fallback) => { try { return JSON.parse(sessionStorage.getItem(key) || 'null') || fallback } catch { return fallback } }
const saved = read('mirofishJourneyDraft', {})
const searchId=ref(saved.searchId || newSearchId()), autoResearchQuery=ref(saved.autoResearchQuery || '')
const screen = ref('home'), kind = ref(saved.kind || 'idea')
const brief = ref(saved.brief || ''), goal = ref(saved.goal || ''), market = ref(saved.market || '')
const details = ref(saved.details || {}), files = ref([]), links = ref(saved.links || '')
const sources = ref(saved.sources || ['OpenAlex','Crossref','Zenodo']), count = ref(saved.count || 8)
const participants=ref(saved.participants || []), selectedIds=ref(saved.selectedIds || []), roleContext=ref(saved.roleContext || {}), manualContext=ref(''), panelUpdating=ref(false)
let panelRequest=0, panelTimer
const selectedParticipants=computed(()=>participants.value.filter(x=>selectedIds.value.includes(x.profile_id)))
const roles = ref(saved.roles || []), approved = ref(saved.approved || []), manual = ref('')
const warnings = ref([]), error = ref(''), busy = ref(false), state = ref(null), id = ref(saved.id || '')
const voiceFinishing=ref(false), voiceInterim=ref(''), voiceUncertain=ref(false), voiceNotice=ref('')
const englishOptions=[['en-US','English · US'],['en-GB','English · UK'],['en-NG','English · Nigeria'],['en-IN','English · India'],['en-AU','English · Australia'],['en-ZA','English · South Africa'],['en-CA','English · Canada']]
const preferredLanguage=read('mirofishVoiceLanguage','')
const deviceLanguage=navigator.language
const voiceLanguage=ref(englishOptions.some(x=>x[0]===preferredLanguage)?preferredLanguage:englishOptions.some(x=>x[0]===deviceLanguage)?deviceLanguage:'en-US')
watch(voiceLanguage,value=>{try{sessionStorage.setItem('mirofishVoiceLanguage',JSON.stringify(value))}catch{}})
const listening = ref(false), discovering = ref(false), questions = ref(saved.questions || []), answer = ref(saved.answer || ''), discoveryNotice = ref('')
const loadingExperiment = ref(false), cancelling = ref(false), pollError = ref(false), researchQuery = ref(saved.researchQuery || '')
const previews = ref([])
let timer, recognition, generation = 0, navigation = 0, disposed = false, hydrateOnPoll = false
const history = ref([])
try { const h = JSON.parse(localStorage.getItem('validationHistory') || '[]'); history.value = Array.isArray(h) ? h.filter(x => x && typeof x.id === 'string') : [] } catch { history.value = [] }
const result = computed(() => state.value?.result)
const discussionScope=ref(''), replayRound=ref('all'), discussionSubmitting=ref(false), workbenchPanel=ref(null)
const meeting=computed(()=>state.value?.meeting || result.value?.meeting || null)
const meetingProfiles=computed(()=>result.value?.personas || state.value?.config?.personas || selectedParticipants.value)
const meetingBusy=computed(()=>busy.value||discussionSubmitting.value)
const reportMeeting=computed(()=>meeting.value || (result.value?.ranking?.[0]?.individual_evaluations?.length?{messages:result.value.ranking[0].individual_evaluations.map((x,i)=>({...x,id:'baseline-'+i,text:x.reason,topic:'Other',round:0,kind:'opening'})),iterations:[]}:null))

const phases = ['Discover','Define','People','Simulate','Results']
const stages = ['Discovery','Exploration','Evaluation','Challenge','Recommendation']
const phase = computed(() => ({discover:0,define:1,materials:1,context:2,people:2,overview:3,live:3,graph:3,results:4}[screen.value] ?? 0))
const sourceOptions = ref(researchCatalog.map(s=>({...s,configured:null})))
onMounted(async()=>{try{const r=await validationApi.get('/api/validation/research/sources');if(!disposed && Array.isArray(r.sources))sourceOptions.value=r.sources}catch{/* Keep the documented catalog available offline. */}})
const fields = computed(() => kind.value === 'idea' ? [['problem','Problem'],['solution','Solution'],['customer','Customer and payer'],['revenue','Revenue model'],['pricing','Pricing'],['competition','Competitors'],['success','Success criteria']] : [['customer','Target audience'],['success','Success criteria']])
const requiredDetails = computed(() => fields.value.slice(0,kind.value === 'idea' ? 4 : 2))
const optionalDetails = computed(() => fields.value.slice(kind.value === 'idea' ? 4 : 2))
const capturedCount = computed(() => Object.values(known()).filter(x => x?.trim()).length)
const labels = {goal:'What would you like this experiment to help you decide?',market:'Which country or market are you focusing on?',problem:'What problem does your idea solve?',solution:'How does your solution work?',customer:'Who will use it, and who will pay for it?',revenue:'How will the business make money?',success:'What would a successful result look like?'}
const assets = import.meta.glob('../assets/journey/*.jpg', {eager:true,query:'?url',import:'default'})
const art = n => assets['../assets/journey/'+n+'.jpg']
const activeStatus = s => ['queued','pending','running','processing'].includes(s)
function persist() {
  try { sessionStorage.setItem('mirofishJourneyDraft', JSON.stringify({searchId:searchId.value,autoResearchQuery:autoResearchQuery.value,kind:kind.value,brief:brief.value,goal:goal.value,market:market.value,details:details.value,links:links.value,sources:sources.value,count:count.value,roles:roles.value,approved:approved.value,id:id.value,researchQuery:researchQuery.value,questions:questions.value,answer:answer.value,hadFiles:files.value.length>0,participants:participants.value,selectedIds:selectedIds.value,roleContext:roleContext.value})) } catch { /* Session storage is optional. */ }
}
watch([searchId,autoResearchQuery,kind,brief,goal,market,details,links,sources,count,roles,approved,id,researchQuery,questions,answer,participants,selectedIds,roleContext],persist,{deep:true})
function go(s) {
  if(screen.value==='people'&&s!=='people')invalidatePanel()
  if(s!==screen.value){recognition?.abort();voiceNotice.value='';voiceInterim.value=''}
  navigation++; error.value = ''; screen.value = s
  const query = s === 'home' ? {} : {step:s, ...(id.value && ['live','graph','results'].includes(s) ? {experiment:id.value} : {})}
  router.push({path:s === 'home' ? '/' : '/validation/workspace',query})
  window.scrollTo(0,0)
  nextTick(() => document.querySelector('#journey-main h1')?.focus({preventScroll:true}))
}
function routeScreen() {
  if (['idea','ads'].includes(route.query.test)) {
    if (busy.value && id.value) return fail('Cancel the current evaluation before starting a new experiment.')
    resetDraft(); kind.value=route.query.test
    router.replace({path:'/validation/workspace',query:{step:'discover'}})
    screen.value='discover'; return
  }
  const s = route.query.step
  if(screen.value==='people'&&s!=='people')invalidatePanel()
  screen.value = allowedScreens.includes(s) ? s : route.query.test === 'choose' ? 'choose' : ['idea','ads'].includes(route.query.test) ? 'discover' : route.path.includes('research') ? 'research' : route.path.includes('workspace') ? 'workbench' : 'home'
  if (saved.hadFiles && !files.value.length && ['context','people','overview','materials'].includes(screen.value)) { discoveryNotice.value='Please reselect your files after refreshing. Your text answers are saved.'; if (kind.value==='ads') screen.value='materials' }
  if (['idea','ads'].includes(route.query.test)) kind.value = route.query.test
  if (route.query.experiment && route.query.experiment !== id.value) load({id:String(route.query.experiment)}, false)
  else if (id.value && ['live','results','graph'].includes(screen.value) && !state.value && !loadingExperiment.value) {hydrateOnPoll=true;poll()}
}
watch(() => route.fullPath, routeScreen, {immediate:true})
function fail(e) { error.value = e?.response?.data?.error || e?.message || String(e) }
function newExperiment() {
  if (busy.value && id.value) return fail('Cancel the current evaluation before starting a new experiment.')
  resetDraft(); go('choose')
}
function resetDraft() {
  if (busy.value && id.value) return fail('An evaluation is still running. Open it from your workbench or cancel it first.')
  discussionScope.value='';replayRound.value='all';discussionSubmitting.value=false
  invalidatePanel();generation++; discovering.value=false; clearTimeout(timer); recognition?.abort(); releasePreviews()
  brief.value=''; goal.value=''; market.value=''; details.value={}; files.value=[]; links.value=''; sources.value=['OpenAlex','Crossref','Zenodo']; count.value=8
  roles.value=[]; participants.value=[];selectedIds.value=[];roleContext.value={};manualContext.value=''; approved.value=[]; manual.value=''; warnings.value=[]; state.value=null; id.value=''; answer.value=''; questions.value=[]; researchQuery.value=''; discoveryNotice.value=''; busy.value=false; cancelling.value=false; pollError.value=false
  searchId.value=newSearchId(); autoResearchQuery.value=''; saved.hadFiles=false; loadingExperiment.value=false; hydrateOnPoll=false
}
function known() { return {...details.value,goal:goal.value,market:market.value} }
function mergeFields(f) {
  if (!f || typeof f !== 'object') return
  if (!goal.value && typeof f.goal === 'string') goal.value = f.goal
  if (!market.value && typeof f.market === 'string') market.value = f.market
  for (const [k,v] of Object.entries(f)) if (fields.value.some(x => x[0]===k) && !details.value[k] && typeof v==='string') details.value[k]=v
}
function missingQuestions() {
  return ['goal','market',...requiredDetails.value.map(x=>x[0])].filter(k => !known()[k]?.trim()).map(k => ({id:k,label:labels[k]}))
}
async function discover() {
  if (discovering.value) return
  if(listening.value || voiceFinishing.value){await recognition?.stop();return}
  if (!brief.value.trim()) return fail('Describe your experiment first.')
  if (questions.value.length && !answer.value.trim()) return fail('Add a short answer, or review the brief yourself.')
  error.value=''; discovering.value=true; recognition?.stop()
  const token=generation, intent=navigation, q=questions.value[0], response=answer.value.trim()
  if (q && response) { if(q.id==='goal') goal.value=response; else if(q.id==='market') market.value=response; else details.value[q.id]=response }
  try {
    const r = await validationApi.post('/api/validation/discovery',{kind:kind.value,brief:brief.value,answer:response,question_ids:q?[q.id]:[],known:known()},{timeout:35000, ...(import.meta.env.DEV?{baseURL:''}:{})})
    if (disposed || token!==generation) return
    mergeFields(r.fields); discoveryNotice.value=r.warning || ''
  } catch {
    if (disposed || token!==generation) return
    discoveryNotice.value='Automatic discovery is unavailable. We’ll ask only for the missing details.'
  } finally { if(token===generation) discovering.value=false }
  if (disposed || token!==generation) return
  questions.value=missingQuestions().slice(0,1); answer.value=''
  if (intent!==navigation) return
  if (!questions.value.length) go('define')
  else nextTick(() => document.getElementById('discovery-answer')?.focus())
}
function define() {
  if (!brief.value.trim() || !goal.value.trim() || !market.value.trim() || requiredDetails.value.some(f => !details.value[f[0]]?.trim())) return fail('Complete the goal, market and required details.')
  if (!researchQuery.value || researchQuery.value===autoResearchQuery.value) researchQuery.value=(brief.value+' '+market.value).slice(0,500)
  autoResearchQuery.value=(brief.value+' '+market.value).slice(0,500)
  go('materials')
}
async function voice() {
  if(voiceFinishing.value) return
  if(listening.value){await recognition?.stop();return}
  const R=window.SpeechRecognition || window.webkitSpeechRecognition
  if(!R) return fail('Voice isn’t available in this browser. Use Chrome or Edge for dictation, or type your answer below.')
  error.value='';voiceNotice.value='';voiceInterim.value='';voiceUncertain.value=false
  const answering=questions.value.length>0, token=generation, intent=navigation
  recognition=createDictation({
    Recognition:R, language:voiceLanguage.value, initialText:answering?answer.value:brief.value,
    onChange:text=>{if(disposed||token!==generation||intent!==navigation)return;if(answering)answer.value=text;else brief.value=text},
    onState:status=>{
      listening.value=status.listening;voiceFinishing.value=status.finishing;voiceInterim.value=status.interim;voiceUncertain.value=status.uncertain
      if(!status.listening)voiceNotice.value=status.interim?'Recording stopped. The last words are provisional—please review them before continuing.':status.uncertain?'Recording stopped. Some words may need a quick check.':'Recording stopped. Review the text, then continue.'
    },
    onError:code=>{
      const messages={'not-allowed':'Microphone access was declined. Allow it in browser settings, or type below.','audio-capture':'No microphone is available. Check your input device, or type below.','no-speech':'No speech was detected. Move closer to the microphone and try again.','network':'The speech service lost its connection. Your captured text is saved. Try again or type below.','language-not-supported':'This English setting is unavailable. Choose another region and try again.'}
      fail(messages[code]||'Voice stopped. Your captured text is saved; review it below.')
    }
  })
}

function releasePreviews() { previews.value.forEach(x => URL.revokeObjectURL(x.url)); previews.value=[] }
function refreshPreviews() { releasePreviews(); previews.value=files.value.filter(f=>/^(image|video)\//.test(f.type)).map(f=>({name:f.name,type:f.type.startsWith('video/')?'video':'image',url:URL.createObjectURL(f)})) }
function addFiles(list) {
  const next=[...files.value,...Array.from(list || [])]
  if (next.length>20 || next.reduce((a,f)=>a+f.size,0)>190*1024*1024) return fail('Maximum 20 files and 190 MB total.')
  if (next.some(f => !/\.(pdf|txt|md|markdown|png|jpg|jpeg|webp|mp4|mov|webm)$/i.test(f.name))) return fail('Choose an image, video, PDF or text file.')
  files.value=next; refreshPreviews(); error.value=''
}
function upload(e) { addFiles(e.target.files); e.target.value='' }
function removeFile(i) { files.value.splice(i,1); refreshPreviews() }
function materials() {
  if (kind.value==='ads' && !files.value.length) return fail('Upload at least one advertisement.')
  if (links.value.split('\n').filter(x=>x.trim()).some(x=>!safe(x.trim()))) return fail('Use HTTPS links.')
  go('context')
}
function safe(x) { try { const u=new URL(x); return u.protocol==='https:'?u.href:undefined } catch { return undefined } }
function config() { return {run_id:searchId.value,interactive:true,personas:selectedParticipants.value,role_context:roleContext.value,kind:kind.value,title:brief.value,brief:brief.value,goal:goal.value,objective:brief.value+' — '+goal.value,research_query:researchQuery.value.trim() || (brief.value+' '+market.value).slice(0,500),market:market.value,count:count.value,sources:sources.value,discovery:details.value,audience_mode:'manual',audience:approved.value.join(','),custom_sources:links.value.split('\n').map(x=>x.trim()).filter(Boolean)} }
async function recommend() {
  if (busy.value) return
  if (!Number.isInteger(count.value) || count.value<1 || count.value>15) return fail('Choose 1–15 participants.')
  if (!researchQuery.value.trim()) return fail('Add a public research query.')
  busy.value=true; const token=generation, intent=navigation
  try { const r=await validationApi.post('/api/validation/stakeholders',{...config(),audience_mode:'auto',audience:[],personas:undefined}); if(token!==generation||disposed)return; roles.value=(r.roles||r.role_details||[]).filter(x=>x?.role); approved.value=roles.value.slice(0,count.value).map(x=>x.role); participants.value=r.personas||[];selectedIds.value=participants.value.map(x=>x.profile_id); warnings.value=r.warnings||[]; if(intent===navigation)go('people') } catch(e) { if(token===generation&&!disposed)fail(e) } finally { if(token===generation)busy.value=false }
}
onMounted(()=>{if(screen.value==='people'&&!participants.value.length&&roles.value.length)updatePanel()})
function invalidatePanel(){clearTimeout(panelTimer);panelRequest++;panelUpdating.value=false}
async function updatePanel(newRoles=[]) {
  if(!Number.isInteger(count.value)||count.value<1||count.value>15)return fail('Choose 1–15 participants.')
  const available=[...new Set([...participants.value.map(x=>x.role),...newRoles,...roles.value.map(x=>x.role)])].slice(0,count.value)
  if(!available.length)return fail('Add a stakeholder role, or go back and find your focus group.')
  const request=++panelRequest, token=generation;panelUpdating.value=true;error.value=''
  const previous=participants.value.slice(), priorSelection=new Set(selectedIds.value)
  try{
    const response=await validationApi.post('/api/validation/panel',{...config(),count:count.value,personas:undefined,audience:available,audience_mode:'manual'})
    if(request!==panelRequest||token!==generation||disposed)return
    const retained=previous.filter(x=>available.includes(x.role)).slice(0,count.value)
    const generated=response.personas||[]
    const added=[]
    for(const role of newRoles){const profile=generated.find(x=>x.role===role);if(profile && !retained.some(x=>x.role===role))added.push(profile)}
    for(const profile of generated){if(retained.length+added.length>=count.value)break;if(!retained.some(x=>x.profile_id===profile.profile_id)&&!added.some(x=>x.profile_id===profile.profile_id))added.push(profile)}
    const usedPortraits=new Set(retained.map(x=>x.portrait_variant)), usedNames=new Set(retained.map(x=>x.name))
    for(const person of added){let i=person.portrait_variant;if(!Number.isInteger(i)||usedPortraits.has(i)){const ages=[29,37,56,43,48,34,26,31,22,40,61,24,52,30,33,46];i=ages.map((age,index)=>({index,d:Math.abs(age-person.age)})).filter(x=>!usedPortraits.has(x.index)).sort((a,b)=>a.d-b.d)[0]?.index??0;}person.portrait_variant=i;usedPortraits.add(i);let n=1;while(usedNames.has('Participant '+n))n++;person.name='Participant '+n;usedNames.add(person.name)}
    participants.value=[...retained,...added].slice(0,count.value);selectedIds.value=participants.value.filter(x=>priorSelection.has(x.profile_id)||!previous.some(p=>p.profile_id===x.profile_id)).map(x=>x.profile_id)
    approved.value=[...new Set(participants.value.map(x=>x.role))]
  }catch(e){if(request===panelRequest&&token===generation&&!disposed)fail(e)}finally{if(request===panelRequest)panelUpdating.value=false}
}
watch(count,()=>{if(screen.value==='people'){invalidatePanel();if(Number.isInteger(count.value)&&count.value>=1&&count.value<=15){panelUpdating.value=true;panelTimer=setTimeout(()=>{panelUpdating.value=false;updatePanel()},250)}}})
async function addRole(){
  const additions=[...new Set(manual.value.split(',').map(x=>x.trim()).filter(Boolean))]
  if(!additions.length)return fail('Enter a stakeholder role first.')
  if(additions.some(x=>x.length>100)||manualContext.value.length>1000)return fail('Keep role names under 100 characters and context under 1,000.')
  const fresh=additions.filter(x=>!roles.value.some(r=>r.role.toLowerCase()===x.toLowerCase()))
  if(!fresh.length)return fail('That role is already in this group.')
  if(count.value+fresh.length>15)return fail('The group limit is 15. Reduce the group size before adding another role.')
  fresh.forEach(role=>{roles.value.push({role,reason:manualContext.value||'Added by you',relationship:'user-specified'});roleContext.value[role]=manualContext.value})
  clearTimeout(panelTimer);count.value+=fresh.length;manual.value='';manualContext.value='';await nextTick();clearTimeout(panelTimer);await updatePanel(fresh)
}
function portraitStyle(person,i){
  if(person.portrait_group!=='nigeria'){const v=(Number.isInteger(person.portrait_variant)?person.portrait_variant:i)%4;return {backgroundPosition:`${v%2?100:0}% ${v>=2?100:0}%`}}
  const index=Number.isInteger(person.portrait_variant)?person.portrait_variant:i
  return {backgroundImage:`url(${nigeriaPortraits})`,backgroundSize:'400% 400%',backgroundPosition:`${(index%4)*100/3}% ${Math.floor((index%16)/4)*100/3}%`}
}
function approve() {
  if(panelUpdating.value||participants.value.length!==count.value)return
  clearTimeout(panelTimer)
  if(manual.value.trim())return fail('Use Add role to create its profile before continuing.')
  if(!selectedParticipants.value.length)return fail('Select at least one participant.')
  const selected=selectedParticipants.value;participants.value=selected;count.value=selected.length;approved.value=[...new Set(selectedParticipants.value.map(x=>x.role))];go('overview')
}

async function start() {
  if (busy.value) return
  if(kind.value==='ads' && !files.value.length) {go('materials');return fail('Please reselect your advertisement files before starting.')}
  generation++; clearTimeout(timer); state.value=null; busy.value=true; cancelling.value=false; pollError.value=false
  const token=generation
  try {
    const f=new FormData(); f.append('config',JSON.stringify(config())); files.value.forEach(x=>f.append('files',x))
    const r=await validationApi.post('/api/validation/experiments',f,{headers:{'Content-Type':'multipart/form-data'}})
    if(token!==generation||disposed)return
    id.value=r.id; state.value={status:'queued',progress:0,config:config()}; go('live'); await poll()
  } catch(e) { if(token===generation) {busy.value=false;fail(e)} }
}
function restore(c) {
  if(!c) return
  kind.value=c.kind || 'idea'; brief.value=c.brief || c.title || c.objective?.split(' — ')[0] || ''; goal.value=c.goal || c.objective?.split(' — ').slice(1).join(' — ') || ''
  market.value=c.market || ''; details.value=c.discovery || {}; count.value=c.count || 8; sources.value=c.sources || []; researchQuery.value=c.research_query || ''; links.value=(c.custom_sources || []).join('\n')
  participants.value=Array.isArray(c.personas)?c.personas:[];selectedIds.value=participants.value.map(x=>x.profile_id);roleContext.value=c.role_context||{}
  approved.value=Array.isArray(c.audience)?c.audience:typeof c.audience==='string'?c.audience.split(',').filter(Boolean):[]; roles.value=approved.value.map(role=>({role,reason:'Approved stakeholder role'}))
  if(!participants.value.length && approved.value.length && !state.value?.legacy_runtime)updatePanel()
}
async function poll() {
  if (!id.value || disposed) return
  clearTimeout(timer); const token=generation, current=id.value; pollError.value=false
  try {
    const s=await validationApi.get('/api/validation/experiments/'+current)
    if(disposed||token!==generation||id.value!==current)return
    state.value=s; loadingExperiment.value=false; if(hydrateOnPoll){restore(s.config);hydrateOnPoll=false}; busy.value=activeStatus(s.status)||s.followup?.status==='running'
    const old=history.value.find(x=>x.id===current)
    history.value=[{id:current,title:s.config?.brief || s.config?.objective || brief.value,status:s.status,kind:s.config?.kind || kind.value,date:old?.date || new Date().toISOString()},...history.value.filter(x=>x.id!==current)]
    try {localStorage.setItem('validationHistory',JSON.stringify(history.value))} catch { discoveryNotice.value='Browser history could not be saved. Keep this experiment link.' }
    if(busy.value)timer=setTimeout(poll,2000)
    else {cancelling.value=false;if(s.error)fail(s.error)}
  } catch(e) { if(disposed||token!==generation)return; loadingExperiment.value=false; pollError.value=true; fail('Connection lost. Retry to check your saved experiment.'); timer=setTimeout(poll,5000) }
}
async function cancel() { if(cancelling.value)return; try {await validationApi.post('/api/validation/experiments/'+id.value+'/cancel');cancelling.value=true;await poll()} catch(e){fail(e)} }
function load(x,navigate=true) {
  discussionScope.value='';replayRound.value='all';discussionSubmitting.value=false
  invalidatePanel();generation++;clearTimeout(timer);releasePreviews(); files.value=[];state.value=null;brief.value='';goal.value='';details.value={};roles.value=[];participants.value=[];selectedIds.value=[];approved.value=[];manual.value='';questions.value=[];answer.value=''
  id.value=x.id;hydrateOnPoll=true;loadingExperiment.value=true;cancelling.value=false;busy.value=false
  if(navigate)go('live');poll()
}
async function askDiscussion(payload){
  if(meetingBusy.value||!id.value||state.value?.legacy_runtime)return
  const token=generation,current=id.value;discussionScope.value=payload.role||'';replayRound.value='all';discussionSubmitting.value=true;error.value=''
  try{
    const response=await validationApi.post('/api/validation/experiments/'+current+'/discussion',payload)
    if(token!==generation||current!==id.value||disposed)return
    state.value={...state.value,followup:{id:response.id,status:'running',progress:0}};busy.value=true
    await poll()
  }catch(e){if(token===generation&&!disposed)fail(e)}finally{if(token===generation)discussionSubmitting.value=false}
}
async function focusDiscussion(scope){
  discussionScope.value=scope||''
  if(!result.value){fail('Wait for the opening evaluation to finish before asking a question.');return}
  if(screen.value==='graph')go('results')
  await nextTick();workbenchPanel.value?.focus()
}
async function readRound(round){replayRound.value=String(round);await nextTick();document.querySelector('.meeting-room')?.scrollIntoView({behavior:'smooth',block:'start'})}
function format(value) { return Array.isArray(value)?value.map(format).join(' · '):value && typeof value==='object'?Object.entries(value).map(([k,v])=>k.replaceAll('_',' ')+': '+format(v)).join('\n'):String(value ?? '') }
function print() { window.print() }
onUnmounted(()=>{clearTimeout(panelTimer);panelRequest++;disposed=true;generation++;clearTimeout(timer);recognition?.abort();releasePreviews()})
</script>

<style scoped>
.journey{--lime:#e5ff00;min-height:100vh;background:#f4f2ed;color:#111;font:16px/1.4 Arial,Helvetica,sans-serif}.journey *{box-sizing:border-box}.journey header{display:flex;justify-content:space-between;align-items:center;padding:18px 4vw;border-bottom:1px solid #ddd;gap:20px}.brand{font-size:36px;font-weight:950;letter-spacing:-2px;text-decoration:none;color:#111}.brand sup{font-size:10px}.journey nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap;font-size:13px;font-weight:bold}.journey nav span{padding:8px 12px;border-radius:30px;background:#e8e6e1}.journey nav .active,.lime{background:var(--lime)!important;color:#111!important}.journey nav button{border:0;padding:8px}.journey a{color:inherit}.journey main{max-width:1440px;margin:auto;padding:36px 4vw}.journey main.page-home{padding:0;max-width:none}.journey h1{font-family:Impact,'Arial Narrow',sans-serif;font-size:clamp(48px,6.6vw,100px);font-weight:900;letter-spacing:-.035em;line-height:.96;margin:0 0 22px}.journey h2{font-size:30px;line-height:1.1;margin:12px 0}.journey p{max-width:580px}.journey button{font:inherit;font-weight:750;color:#111;background:transparent;border:1px solid #c9c7c1;border-radius:10px;padding:13px 22px;cursor:pointer}.journey button:disabled{opacity:.5;cursor:wait}.journey .lime{border-color:var(--lime)}.hero{display:grid;grid-template-columns:43% 57%;min-height:calc(100vh - 87px);align-items:stretch;background:#f8f1e7}.hero>div{padding:5vh 0 4vh 4vw;z-index:1}.hero h1{font-size:clamp(54px,7vw,110px)}.hero img{width:100%;height:100%;max-height:calc(100vh - 87px);object-fit:cover;object-position:center}.hero small,.journey small{display:block;margin:10px 0;color:#555}.split{display:grid;grid-template-columns:1fr 1fr;gap:5vw;align-items:start}.art{width:100%;max-height:65vh;object-fit:cover;border-radius:12px}.short{max-height:36vh}.choices{display:grid;grid-template-columns:1fr 1fr;gap:24px;max-width:1000px}.choices button{text-align:left;min-height:260px;background:#fff;position:relative;padding:32px}.choices b{position:absolute;bottom:20px;right:24px;background:#111;color:white;border-radius:50%;padding:8px 14px}.symbol{font-size:50px}.journey label{display:block;font-weight:bold;margin:14px 0}.journey input:not([type=checkbox]),.journey textarea{display:block;width:100%;padding:12px;border:1px solid #c9c7c1;border-radius:8px;background:#fff;font:inherit;margin-top:8px;color:#111}.journey input[type=checkbox]{accent-color:#c9ed00;margin-right:10px}.mic{border-radius:50%!important;font-size:32px!important;width:80px;height:80px}.tile{display:block;background:#faf9f6!important;border:1px solid #d8d6d0;border-radius:10px;padding:18px;margin:10px 0;text-decoration:none;box-shadow:0 2px 4px #0000000a}.tile.lime{background:var(--lime)!important}.actions{display:flex;justify-content:flex-end;gap:10px;margin-top:24px}.people-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.person{background:#fff;border:1px solid #ddd;border-radius:10px;overflow:hidden;padding:8px}.person img{width:100%;aspect-ratio:1.2;object-fit:cover;border-radius:6px}.person b{display:block}.journey progress{width:100%;accent-color:#b9db00}.insight-preview{background:#101416;color:white;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:24px;padding:50px;border-radius:12px}.node{background:#244b3b;border-radius:50%;padding:25px;max-width:220px;text-align:center}.node.center{background:var(--lime);color:#111}.history{width:100%;text-align:left}.error{background:#ffe4e1;padding:12px;border-radius:8px}.journey pre{white-space:pre-wrap;overflow-wrap:anywhere}.journey :focus-visible{outline:3px solid #758500;outline-offset:3px}@media(max-width:700px){.split,.choices,.hero{grid-template-columns:1fr}.hero img{max-height:45vh}.people-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.journey header{flex-wrap:wrap}.journey nav{gap:4px}.journey main{padding:24px 5vw}.hero>div{padding:24px 5vw}.journey h1{font-size:clamp(44px,12vw,70px)}}
/* Page classes and card classes are deliberately distinct. */
.journey { --lime:#e5ff00; --paper:#f4f2ed; --ink:#111; --line:#d8d6d0; }
.journey main { padding-top:32px; padding-bottom:64px; }
.journey main>section { width:100%; min-width:0; }
.journey h1 { font-size:clamp(48px,5.6vw,80px); line-height:1; max-width:100%; overflow-wrap:normal; }
.journey h1:focus { outline:none; }
.journey h2 { font-size:clamp(22px,2.4vw,30px); }
.journey p { margin:12px 0 20px; line-height:1.5; }
.journey button,.journey input,.journey textarea { min-height:44px; }
.journey button { transition:background .15s,border-color .15s; }
.journey button:hover:not(:disabled) { border-color:#111; background:#eeede7; }
.journey button:disabled { cursor:progress; }
.journey nav>span { display:flex; align-items:center; gap:6px; white-space:nowrap; }
.journey nav>span>span { background:none; padding:0; }
.journey nav .done { background:#e7ead7; }
.journey nav { gap:8px; }
.journey .workspace-link,.journey .text-button { border:0; padding:8px 0; background:transparent; font-size:14px; }
.journey .workspace-link { margin:0 0 24px; }
.journey .eyebrow { font-size:12px; text-transform:uppercase; letter-spacing:.12em; font-weight:750; margin:8px 0 18px; }
.journey .split { grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:clamp(24px,5vw,72px); }
.journey .split>div { min-width:0; }
.journey .hero { min-height:calc(100svh - 87px); grid-template-columns:43% 57%; align-items:center; }
.journey .hero h1 { font-size:clamp(62px,7vw,110px); }
.journey .hero>div { padding:36px 24px 40px 4vw; }
.journey .hero p { max-width:350px; }
.journey .hero img { display:block; width:100%; height:auto; max-height:calc(100svh - 87px); aspect-ratio:1; object-fit:cover; }
.journey .hero .lime { border-radius:40px; }
.journey .art { display:block; height:auto; max-height:600px; object-fit:contain; border-radius:12px; }
.journey .discovery-art { max-height:650px; width:100%; object-fit:contain; object-position:center top; }
.journey .art.short { max-height:280px; width:auto; max-width:100%; margin-top:24px; }
.journey .voice-row { display:flex; align-items:center; gap:16px; margin:24px 0; }
.journey .mic { flex:0 0 72px; width:72px; height:72px; }
.journey .question-card { padding:20px; border:1px solid var(--line); border-radius:12px; background:#faf9f6; margin-top:24px; }
.journey .question-card p { margin:0 0 12px; }
.journey .question-card .captured-note { margin:16px 0 0; color:#555; font-size:14px; }
.journey .notice { padding:16px; border-radius:10px; background:#eeede5; font-size:14px; }
.journey .muted { color:#555; font-size:14px; }
.journey .optional-details { margin:24px 0; }
.journey summary { cursor:pointer; padding:12px 0; font-weight:700; }
.journey .material-preview { border-radius:14px; background:#e9e7df; min-height:380px; padding:24px; }
.journey .material-preview figure { margin:0 0 20px; }
.journey .material-preview img,.journey .material-preview video { display:block; width:100%; max-height:480px; object-fit:contain; border-radius:8px; }
.journey figcaption { margin-top:10px; overflow-wrap:anywhere; color:#555; font-size:13px; }
.journey .preview-empty { padding:36px 10px; }
.journey .preview-empty>span { display:block; font-size:64px; margin-bottom:50px; }
.journey .file-row { display:flex; align-items:center; justify-content:space-between; gap:16px; }
.journey .file-row>span { overflow-wrap:anywhere; min-width:0; }
.journey .upload-tile { border:1px dashed #929183; padding:24px; }
.journey .people-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,280px)); gap:20px; margin:24px 0; max-width:1200px; }
.journey .person { margin:0; padding:12px; position:relative; min-width:0; }
.journey .person .portrait { display:block; width:100%; aspect-ratio:1; border-radius:7px; background-image:url('../assets/journey/participant-portraits.png'); background-size:200% 200%; background-repeat:no-repeat; }
.journey .portrait-0 { background-position:0 0; }
.journey .portrait-1 { background-position:100% 0; }
.journey .portrait-2 { background-position:0 100%; }
.journey .portrait-3 { background-position:100% 100%; }
.journey .person input { position:absolute; top:20px; right:14px; width:22px; height:22px; }
.journey .person b { margin-top:14px; font-size:18px; overflow-wrap:anywhere; }
.journey .person small { line-height:1.5; }
.journey .selection-count { color:#555; font-size:14px; }
.journey .page-live .people-grid { grid-template-columns:repeat(2,minmax(0,1fr)); margin-top:0; }
.journey .page-live .person b { font-size:16px; }
.journey .insight-preview { min-height:340px; padding:32px; margin:24px 0; }
.journey .page-graph>section>.actions { justify-content:flex-start; }
.journey .node { border-radius:100px; overflow-wrap:anywhere; }
.journey .result-summary { margin:32px 0; padding:36px; border:1px solid var(--line); border-left:8px solid var(--lime); border-radius:12px; }
.journey .result-summary strong { font-size:72px; letter-spacing:-.06em; line-height:1; }
.journey .result-summary strong span { font-size:22px; color:#666; letter-spacing:0; }
.journey .result-summary p { margin:12px 0; }
.journey .recommendations dt { text-transform:capitalize; font-weight:750; margin-top:14px; }
.journey .recommendations dd { margin:6px 0 14px; white-space:pre-line; line-height:1.5; overflow-wrap:anywhere; }
.journey .history { display:grid; grid-template-columns:minmax(0,1fr) auto; gap:8px 16px; }
.journey .history>span:first-child { overflow-wrap:anywhere; }
.journey .history>small { grid-column:1; margin:0; font-weight:400; }
.journey .history>span:last-child { grid-column:2; grid-row:1/3; align-self:center; }
.journey .empty-state { padding:28px; }
.journey .sr-only,.journey .skip-link:not(:focus) { position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip-path:inset(50%); white-space:nowrap; }
.journey .skip-link:focus { position:absolute; top:10px; left:10px; z-index:10; background:var(--lime); padding:12px; }
@media(max-width:900px) {
 .journey header { align-items:flex-start; flex-wrap:wrap; padding:16px 5vw; }
 .journey .brand { font-size:32px; }
 .journey nav { font-size:12px; }
 .journey nav>span { padding:6px 8px; }
 .journey .hero h1 { font-size:clamp(54px,8vw,80px); }
 .journey .people-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
}
@media(max-width:700px) {
 .journey main { padding:24px 5vw 40px; }
 .journey header { gap:16px; }
 .journey nav { width:100%; }
 .journey nav>span { font-size:11px; gap:3px; }
 .journey h1 { font-size:clamp(40px,11.8vw,64px); }
 .journey .split,.journey .choices,.journey .hero { grid-template-columns:1fr; gap:24px; }
 .journey .hero { gap:0; min-height:auto; }
 .journey .hero>div { padding:28px 5vw; }
 .journey .hero h1 { font-size:64px; line-height:.96; }
 .journey .hero img { width:100%; height:auto; max-height:none; aspect-ratio:1.35; object-position:center 35%; }
 .journey .discovery-art { max-height:340px; width:auto; max-width:100%; margin:auto; }
 .journey .art.short { max-height:180px; }
 .journey .people-grid { gap:12px; }
 .journey .person { padding:8px; }
 .journey .person b { font-size:16px; }
 .journey .person small { font-size:13px; }
 .journey .actions { flex-wrap:wrap; gap:10px; }
 .journey .actions button { flex:1; }
 .journey .material-preview { min-height:220px; }
 .journey .preview-empty { padding:10px; }
 .journey .preview-empty>span { margin-bottom:20px; font-size:40px; }
 .journey .insight-preview { padding:24px; }
 .journey .page-results .tile h2 { overflow-wrap:anywhere; }
}
@media(prefers-reduced-motion:reduce) { .journey * { transition:none!important; scroll-behavior:auto!important; } }
@media print { .journey header,.journey button,.journey .workspace-link { display:none!important; } .journey main { padding:0; } .journey details { break-inside:avoid; } .journey .split { display:block; } }

.journey .voice-language{font-size:13px;max-width:280px;margin:20px 0 0}.journey .voice-language select{display:block;width:100%;font:inherit;color:#111;background:#faf9f6;border:1px solid #c9c7c1;border-radius:8px;padding:10px;min-height:44px;margin-top:6px}.journey .voice-caption{font-size:14px;color:#555;line-height:1.5}.journey textarea[readonly]{background:#faf9f6}
.journey .panel-controls{display:flex;align-items:center;gap:24px;flex-wrap:wrap}.journey .panel-controls label{max-width:220px}.journey .participant-choice{margin:12px 0 4px;font-size:16px;line-height:1.4;padding-right:2px}.journey .participant-choice input{position:static;vertical-align:middle}.journey .person details p{font-size:14px}.journey .add-role-panel{max-width:680px;padding:24px;border:1px solid #d8d6d0;border-radius:12px;background:#faf9f6;margin:24px 0}.journey .role-help{max-width:800px;margin:24px 0}
.journey .source-availability{font-size:12px;font-weight:400;color:#555}.journey .person details{font-size:14px}.journey .person summary{cursor:pointer;font-weight:700}
.journey .meeting-page-heading{display:flex;justify-content:space-between;align-items:end;gap:28px;flex-wrap:wrap;margin-bottom:26px}.journey .meeting-page-heading h1{margin:0}.journey .meeting-progress{min-width:240px;max-width:360px;flex:1}.journey .meeting-progress p{margin:0 0 8px}.journey .meeting-progress small{font-size:12px}.journey .result-actions{display:flex;gap:10px;flex-wrap:wrap}.journey .baseline-report{border:1px solid #d8d6d0;border-radius:10px;padding:20px;margin:28px 0}.journey .baseline-report>summary{cursor:pointer;font-weight:750}.journey .meeting-actions{flex-wrap:wrap}.journey .page-results section{min-width:0}@media(max-width:700px){.journey .meeting-page-heading{display:block}.journey .meeting-progress{margin-top:20px;max-width:none}.journey .result-actions{margin-top:20px}.journey .result-actions button{font-size:13px;padding:10px 14px}}
</style>
