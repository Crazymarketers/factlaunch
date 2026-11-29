<template>
<section class="lab-picker lp">
  <header class="lp-hero">
    <h1><span class="lp-h1a">Get a</span> <span class="lp-h1b">Clear answer.</span></h1>
    <p class="lp-lede">Choose a model, run a fast test with a virtual audience.</p>
  </header>

  <nav class="lp-models" aria-label="Choose a model">
    <router-link v-for="m in models" :key="m.id" :to="start(m.id)" class="lp-model" :class="'m-'+m.id">
      <span class="lp-model-in">
        <img :src="m.img" alt="" aria-hidden="true">
        <span class="lp-model-copy">
          <strong>{{m.word}}<br>Model</strong>
          <span>{{m.desc}}</span>
        </span>
        <span class="lp-arrow" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 12h15M13 5.5 19.5 12 13 18.5"/></svg></span>
      </span>
    </router-link>
  </nav>

  <template v-if="runs.length||drafts.length">
    <hr class="lp-rule">
    <div class="lp-panels">
      <section v-if="runs.length" class="lp-panel" aria-labelledby="lp-res-h">
        <h2 id="lp-res-h"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M12 6.5V12l3.5 2.5"/></svg>Recent results</h2>
        <router-link v-for="it in (allRuns?runs:runs.slice(0,3))" :key="it.key" :to="it.to" class="lp-row">
          <span class="lp-tile" :class="'t-'+it.lab"><img v-if="it.lab==='ad'" :src="thumb" alt=""><span v-else v-html="ICON[it.lab]"></span></span>
          <strong>{{it.title}}</strong>
          <span class="lp-type">{{LABEL[it.lab]}}</span>
          <span class="lp-when">{{it.when}}</span>
          <span class="lp-go" aria-hidden="true">→</span>
        </router-link>
        <button v-if="runs.length>3" class="lp-more" @click="allRuns=!allRuns">{{allRuns?'Show fewer':'Show all '+runs.length+' results'}}</button>
      </section>
      <section v-if="drafts.length" class="lp-panel" aria-labelledby="lp-dr-h">
        <h2 id="lp-dr-h"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4"/></svg>Unfinished briefs</h2>
        <router-link v-for="it in (allDrafts?drafts:drafts.slice(0,3))" :key="it.key" :to="it.to" class="lp-row lp-row-draft">
          <span class="lp-tile" :class="'t-'+it.lab"><span v-html="ICON[it.lab]"></span></span>
          <strong>{{it.title}}</strong>
          <span class="lp-pill">Not started</span>
          <span class="lp-go" aria-hidden="true">→</span>
        </router-link>
        <button v-if="drafts.length>3" class="lp-more" @click="allDrafts=!allDrafts">{{allDrafts?'Show fewer':'Show all '+drafts.length+' briefs'}}</button>
      </section>
    </div>
  </template>
</section>
</template>
<script setup>
import {ref} from 'vue'
import {savedLabDrafts} from '../utils/labs.js'
import adImg from '../assets/picker2/ad.png'
import ideaImg from '../assets/picker2/idea.png'
import reactionImg from '../assets/picker2/reaction.png'
import marketImg from '../assets/picker2/market.png'
import thumb from '../assets/picker2/thumb.png'
import '../assets/lab-journeys.css'

// lab ids stay as the routes expect: market = reaction study, expansion = market comparison
const models=[
  {id:'ad',word:'Ad',img:adImg,desc:'Find out which ad, headline or creative will win.'},
  {id:'idea',word:'Idea',img:ideaImg,desc:'Validate and refine a product, feature or business idea.'},
  {id:'market',word:'Reaction',img:reactionImg,desc:'See how people will react to your news, brand or plan.'},
  {id:'expansion',word:'Market',img:marketImg,desc:'Compare markets, audiences and growth opportunities.'}
]
const LABEL={ad:'Ad test',idea:'Idea check',market:'Reaction forecast',expansion:'Market comparison'}
const S='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
const ICON={
  ad:S+'<rect x="3" y="5" width="18" height="12" rx="1.5"/><path d="M2 19h20"/></svg>',
  idea:S+'<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>',
  market:S+'<path d="M3 11v2l13 5V6zM16 9a3 3 0 0 1 0 6M7 14l1 5h3l-1-4"/></svg>',
  expansion:S+'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/></svg>'
}
const freshId=crypto.randomUUID()
const start=id=>({path:'/labs/'+id,query:{fresh:freshId}})

const read=k=>{try{const v=JSON.parse(localStorage.getItem(k)||'[]');return Array.isArray(v)?v:[]}catch{return []}}
const valid=x=>x&&/^[0-9a-f]{32}$/.test(x.id)&&typeof x.title==='string'
const clean=s=>String(s||'').replace(/[*_#`>]+/g,'').replace(/\s+/g,' ').trim()||'Untitled'
const when=d=>{const t=Date.parse(d);if(!t)return '';const m=Math.round((Date.now()-t)/6e4);if(m<60)return m<1?'just now':m+' min ago';const h=Math.round(m/60);if(h<24)return h+' h ago';const dd=Math.round(h/24);if(dd<7)return dd+(dd===1?' day ago':' days ago');const w=Math.round(dd/7);if(dd<30)return w+(w===1?' week ago':' weeks ago');return new Date(t).toLocaleDateString(undefined,{day:'numeric',month:'short'})}
const native=read('mirofishNativeRuns').filter(x=>valid(x)&&['idea','market','expansion'].includes(x.lab)).map(x=>({key:'n'+x.id,lab:x.lab,title:clean(x.title),at:x.created_at,to:'/labs/'+x.lab+'/runs/'+x.id}))
const ads=read('mirofishAdRuns').filter(valid).map(x=>({key:'a'+x.id,lab:'ad',title:clean(x.title),at:x.created_at,to:'/labs/ad/runs/'+x.id}))
const runs=[...native,...ads].sort((a,b)=>(Date.parse(b.at)||0)-(Date.parse(a.at)||0)).slice(0,50).map(x=>({...x,when:when(x.at)}))
const drafts=savedLabDrafts().map(d=>({key:'d'+d.id,lab:d.lab,title:clean(d.brief).slice(0,110),to:{path:'/labs/'+d.lab,query:{draft:d.id}}}))
const allRuns=ref(false), allDrafts=ref(false)
</script>
<style scoped>
.lp{--ink:#0b0b0b;--y:#ffe600;--muted:#55564f;--line:#e7e4dc;max-width:1560px;margin:0 auto;color:var(--ink);font-family:Arial,Helvetica,sans-serif}
.lp *{box-sizing:border-box}
.lp h1,.lp h2,.lp p{margin:0}

/* headline */
.lp-hero{padding:6px 0 44px 24px}
.lp-hero h1{font-family:Impact,Anton,Haettenschweiler,'Arial Narrow Bold','Arial Black',sans-serif!important;font-weight:400!important;font-style:italic;text-transform:uppercase;font-size:clamp(48px,7vw,112px)!important;line-height:1!important;letter-spacing:-2px!important;margin:0 0 14px!important;max-width:none!important;display:flex;flex-wrap:wrap;align-items:center;gap:0 .22em}
.lp-h1a,.lp-h1b{display:inline-block;transform:skewX(-9deg)}
.lp-h1b{position:relative;padding:0 .2em 0 .12em;z-index:0}
.lp-h1b::before{content:"";position:absolute;inset:.06em -.04em .02em -.02em;background:var(--y);z-index:-1}
.lp-lede{font-size:clamp(18px,1.9vw,28px);line-height:1.3}

/* model cards */
.lp-models{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;padding:0 34px}
.lp-model{--bg:#0b0b0b;--fg:#fff;--btn:var(--y);--btnfg:var(--ink);position:relative;display:block;height:clamp(340px,27vw,420px);border-radius:16px;overflow:hidden;transform:skewX(-9deg);text-decoration:none;color:var(--fg);background:var(--bg);transition:transform .2s,box-shadow .2s}
.lp-model:hover{transform:skewX(-9deg) translateY(-6px);box-shadow:0 24px 44px #00000030}
.lp-model:focus-visible{outline:3px solid var(--ink);outline-offset:4px}
.m-idea{--bg:linear-gradient(160deg,#ead7c3 0%,#d9bfa3 100%);--fg:var(--ink)}
.m-market{--bg:var(--y);--fg:var(--ink);--btn:var(--ink);--btnfg:#fff}
.lp-model-in{position:absolute;inset:0 -14%;transform:skewX(9deg);display:block}
.lp-model img{position:absolute;top:0;left:12%;width:80%;height:58%;object-fit:cover;object-position:center top;-webkit-mask-image:linear-gradient(#000 70%,transparent);mask-image:linear-gradient(#000 70%,transparent);transition:transform .4s}
.lp-model:hover img{transform:scale(1.04)}
.lp-model-copy{position:absolute;left:17%;right:17%;bottom:26px;display:flex;flex-direction:column;gap:12px}
.lp-model-copy span{padding-right:clamp(54px,4.6vw,70px)}
.lp-model-copy strong{font-family:'Arial Black',Arial,sans-serif;font-weight:900;font-style:italic;font-size:clamp(30px,2.9vw,46px);line-height:.98;letter-spacing:-1.5px}
.lp-model-copy span{font-size:clamp(14px,1.15vw,18px);line-height:1.3}
.lp-arrow{position:absolute;right:20%;bottom:26px;width:clamp(46px,3.8vw,58px);height:clamp(46px,3.8vw,58px);border-radius:50%;background:var(--btn);color:var(--btnfg);display:grid;place-items:center;transition:transform .2s}
.lp-arrow svg{width:55%;height:55%;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.lp-model:hover .lp-arrow{transform:translateX(4px)}

/* history */
.lp-rule{border:0;border-top:2px solid var(--ink);margin:48px 24px 26px}
.lp-panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:28px}
.lp-panel{background:#fff;border:1px solid var(--line);border-radius:24px;padding:18px 26px 20px;box-shadow:0 12px 30px #1111110f}
.lp-panel h2{display:flex;align-items:center;gap:16px;font-size:clamp(22px,2vw,28px);font-weight:800;letter-spacing:-.8px;margin-bottom:12px}
.lp-panel h2 svg{width:32px;height:32px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}
.lp-row{display:grid;grid-template-columns:66px minmax(0,2.2fr) minmax(0,1fr) auto 28px;align-items:center;gap:18px;padding:6px 4px;text-decoration:none;color:var(--ink);border-radius:10px}
.lp-row+.lp-row{border-top:1px solid #ecebe6}
.lp-row:hover{background:#faf9f4}
.lp-row-draft{grid-template-columns:66px minmax(0,1fr) auto 28px}
.lp-tile{width:66px;height:34px;border-radius:7px;display:grid;place-items:center;overflow:hidden}
.lp-tile img{width:100%;height:100%;object-fit:cover}
.lp-tile :deep(svg){width:20px;height:20px}
.t-ad{background:#ffe600}.t-idea{background:#dbe5fb;color:#14254d}.t-market{background:#fbc7c0;color:#5a120c}.t-expansion{background:#a9ecb0;color:#0e3d17}
.lp-row-draft .t-ad{background:#c9cdfb;color:#14185a}
.lp-row strong{font-size:16px;font-weight:800;letter-spacing:-.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lp-type,.lp-when{font-size:15px;color:#2b2c28;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lp-pill{font-size:14px;background:#e9ebf2;color:#3d4050;border-radius:999px;padding:4px 12px;white-space:nowrap}
.lp-go{font-size:22px;text-align:right;transition:transform .15s}
.lp-row:hover .lp-go{transform:translateX(3px)}
.lp-more{border:0;background:none;font:700 13px Arial,Helvetica,sans-serif;padding:10px 4px 0;cursor:pointer;text-decoration:underline;text-underline-offset:4px;color:var(--ink)}

@media (max-width:1100px){
  .lp-models{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
  .lp-model{height:360px}
  .lp-model-copy strong{font-size:40px}
  .lp-model-copy span{font-size:16px}
  .lp-arrow{width:54px;height:54px}
}
@media (max-width:620px){
  .lp-hero{padding:0 0 30px}
  .lp-hero h1{font-size:50px!important;letter-spacing:-1px!important}
  .lp-models{grid-template-columns:1fr;padding:0 14px}
  .lp-model{height:320px;transform:skewX(-5deg)}
  .lp-model:hover{transform:skewX(-5deg) translateY(-4px)}
  .lp-model-in{transform:skewX(5deg);inset:0 -8%}
  .lp-model img{left:8%;width:84%}
  .lp-model-copy{left:12%;right:28%}
  .lp-arrow{right:13%}
  .lp-rule{margin:36px 0 20px}
  .lp-panels{grid-template-columns:1fr}
  .lp-panel{padding:16px 14px}
  .lp-row{grid-template-columns:52px minmax(0,1fr) 20px;gap:12px}
  .lp-row-draft{grid-template-columns:52px minmax(0,1fr) 20px}
  .lp-pill{display:none}
  .lp-tile{width:52px}
  .lp-type,.lp-when{display:none}
}
@media (prefers-reduced-motion:reduce){.lp-model,.lp-model img,.lp-arrow,.lp-go{transition:none}}
</style>
