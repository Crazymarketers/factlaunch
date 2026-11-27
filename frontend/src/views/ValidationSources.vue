<template>
  <section class="network" aria-labelledby="research-title">
    <p class="eyebrow">THE RESEARCH NETWORK</p>
    <h2 id="research-title">Evidence comes first.</h2>
    <p>Discover research relevant to your product and market.</p>
    <p class="fine">Metadata and search results help locate evidence. Dataset files and individual opinions are not retrieved or inferred here.</p>
    <p v-if="loading" role="status" class="connection">Checking connector configuration…</p>
    <div v-else-if="error" class="connection" role="status">{{ error }} <button @click="loadCatalog">Check again</button></div>
    <p v-else class="connection" role="status">Configuration checked. Availability still depends on each provider.</p>
    <div class="filters" aria-label="Filter research sources by region">
      <button v-for="r in regions" :key="r" :class="{active:region===r}" :aria-pressed="region===r" @click="region=r">{{ r }}</button>
    </div>
    <div class="directory">
      <article v-for="s in filtered" :key="s.id">
        <a :href="s.documentation" target="_blank" rel="noopener noreferrer">{{ s.name }} <span aria-hidden="true">↗</span></a>
        <p>{{ s.region }} · {{ s.status==='search_only' || s.id==='searxng' ? 'Search discovery' : 'Publication and dataset metadata' }}</p>
        <span class="availability" :class="{available:s.configured===true}">{{ availability(s) }}</span>
        <small>{{ requirements(s) }}</small>
      </article>
    </div>
    <p class="fine">A configured connector is not proof of successful research. Actual evidence links and retrieval warnings appear in your experiment. Statistical sources use site search in this discovery workflow; selecting one does not download its datasets.</p>
  </section>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api/index.js'
import researchCatalog from '../utils/researchCatalog.js'
const sources=ref(researchCatalog.map(s=>({...s,configured:null})))
const regions=['All','Global','Europe','UK','US','Africa']
const region=ref('All')
const loading=ref(true)
const error=ref('')
const filtered=computed(()=>sources.value.filter(s=>region.value==='All'||s.region===region.value))
const keyName=s=>s.id==='core'?'CORE_API_KEY':'FRED_API_KEY'
function availability(s) {
  if (s.configured===null || s.configured===undefined) return 'Configuration not verified'
  if (s.configured) return s.status==='key_required' ? 'API key configured' : s.status==='search_only' || s.id==='searxng' ? 'Search configured' : 'Metadata connector available'
  return s.status==='key_required' ? 'API key required' : 'Search setup required'
}
function requirements(s) {
  if(s.status==='key_required') return `${keyName(s)} enables metadata search. Without it, site search needs SEARXNG_URL.`
  if(s.status==='search_only') return 'Site search through SEARXNG_URL. No direct dataset retrieval.'
  if(s.id==='searxng') return 'Requires SEARXNG_URL with JSON search enabled.'
  if(s.id==='openalex') return 'Basic metadata search needs no key. OPENALEX_API_KEY raises provider limits.'
  if(s.id==='semantic_scholar') return 'Public metadata search; optional SEMANTIC_SCHOLAR_API_KEY. Provider rate limits apply.'
  return 'Public metadata search; provider access and rate limits apply.'
}
async function loadCatalog() {
  loading.value=true; error.value=''
  try {
    const response=await api.get('/api/validation/research/sources', { ...(import.meta.env.DEV?{baseURL:''}:{}), timeout:10000 })
    const live=response.sources || response.data?.sources
    if(!Array.isArray(live)||!live.length) throw new Error('Invalid catalog')
    const byId=new Map(live.map(s=>[s.id,s]))
    sources.value=researchCatalog.map(s=>({...s,configured:typeof byId.get(s.id)?.configured==='boolean'?byId.get(s.id).configured:null}))
  } catch {
    sources.value=researchCatalog.map(s=>({...s,configured:null}))
    error.value='Could not verify configuration. Showing the source directory.'
  } finally { loading.value=false }
}
onMounted(loadCatalog)
</script>
<style scoped>
.network{padding:48px 0;color:#111}.network h2{font-size:clamp(30px,4vw,48px);letter-spacing:-.04em;margin:10px 0}.eyebrow{font-size:12px;letter-spacing:2px;font-weight:800}.filters{display:flex;flex-wrap:wrap;gap:8px;margin:24px 0}.filters button,.connection button{background:transparent;border:1px solid #bbb;border-radius:8px;padding:10px 16px;font:inherit;cursor:pointer}.filters .active{background:#d5f500;border-color:#111}button:focus-visible,a:focus-visible{outline:3px solid #111;outline-offset:4px}.directory{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px}.directory article{background:#fff;border:1px solid #ddd;border-radius:10px;padding:20px;min-width:0}.directory a{font-size:19px;font-weight:800;color:#111;text-decoration:none;overflow-wrap:anywhere}.directory p,.fine,.connection{font-size:14px;color:#555;line-height:1.5}.directory small{display:block;font-size:12px;color:#555;line-height:1.6;margin-top:10px;overflow-wrap:anywhere}.availability{display:inline-block;font-size:12px;line-height:1.5;background:#f1f1ed;padding:4px 8px;border-radius:6px}.availability.available{background:#eff5cc}.fine{margin-top:20px;max-width:75ch}.connection{min-height:24px}.connection button{padding:4px 9px;margin-left:8px}
</style>
