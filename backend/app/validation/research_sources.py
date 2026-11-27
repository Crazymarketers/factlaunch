"""Bounded research discovery. Metadata/snippets are evidence leads, never human opinions.

Catalog status describes this adapter, not every API the publisher may offer.
Structured statistical APIs require indicator/dataset selection; this keyword discovery
layer uses explicitly labelled site search for those sources rather than inventing data.
"""
import concurrent.futures
import html
import ipaddress
import json
import os
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

# id, name, official domain, adapter status, official documentation
_ROWS = [
 ('openalex','OpenAlex','openalex.org','api','https://help.openalex.org/api/'),
 ('crossref','Crossref','crossref.org','api','https://www.crossref.org/documentation/retrieve-metadata/rest-api/'),
 ('zenodo','Zenodo','zenodo.org','api','https://developers.zenodo.org/'),
 ('openaire','OpenAIRE Explore','explore.openaire.eu','api','https://graph.openaire.eu/docs/apis/graph-api/'),
 ('dataverse','Harvard Dataverse','dataverse.harvard.edu','api','https://guides.dataverse.org/en/latest/api/search.html'),
 ('dryad','Dryad','datadryad.org','api','https://datadryad.org/api/v2/docs/'),
 ('reshare','UK Data Service ReShare','reshare.ukdataservice.ac.uk','api','https://support.datacite.org/docs/api'),
 ('africarxiv','AfricArXiv','africarxiv.ubuntunet.net','api','https://www.crossref.org/documentation/retrieve-metadata/rest-api/'),
 ('ajol','African Journals Online (AJOL)','ajol.info','api','https://www.crossref.org/documentation/retrieve-metadata/rest-api/'),
 ('worldbank','World Bank Open Data','data.worldbank.org','search_only','https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation'),
 ('searxng','SearXNG','','api','https://docs.searxng.org/dev/search_api.html'),
 ('semantic_scholar','Semantic Scholar','semanticscholar.org','api','https://api.semanticscholar.org/api-docs/'),
 ('core','CORE','core.ac.uk','key_required','https://api.core.ac.uk/docs/v3'),
 ('ssrn','SSRN','ssrn.com','search_only','https://www.ssrn.com/'),
 ('pew','Pew Research Center','pewresearch.org','search_only','https://www.pewresearch.org/'),
 ('oecd','OECD Data','oecd.org','search_only','https://www.oecd.org/en/data/insights/data-explainers/2024/09/api.html'),
 ('eurostat','Eurostat','ec.europa.eu/eurostat','search_only','https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction'),
 ('census','US Census Bureau','census.gov','search_only','https://www.census.gov/data/developers/guidance/api-user-guide.html'),
 ('fred','FRED','fred.stlouisfed.org','key_required','https://fred.stlouisfed.org/docs/api/api_key.html'),
 ('owid','Our World in Data','ourworldindata.org','search_only','https://docs.owid.io/projects/etl/api/'),
 ('google_datasets','Google Dataset Search','datasetsearch.research.google.com','search_only','https://datasetsearch.research.google.com/help'),
 ('pubmed','PubMed','pubmed.ncbi.nlm.nih.gov','api','https://www.ncbi.nlm.nih.gov/books/NBK25501/'),
 ('nber','National Bureau of Economic Research (NBER)','nber.org','search_only','https://www.nber.org/'),
]
CATALOG = [dict(zip(('id','name','domain','status','documentation'), row)) for row in _ROWS]
KEY_ENV = {'core':'CORE_API_KEY','fred':'FRED_API_KEY'}
DEFAULT_SOURCES = ('openalex','crossref','zenodo','dataverse','semantic_scholar','pubmed')

def catalog():
    return [dict(s, configured=bool(os.getenv(KEY_ENV[s['id']])) if s['id'] in KEY_ENV else
                 bool(os.getenv('SEARXNG_URL')) if s['status']=='search_only' or s['id']=='searxng' else True,
                 retrieval='site_search' if s['status']=='search_only' else 'metadata_api') for s in CATALOG]

def _clean(value, limit=700):
    return html.unescape(re.sub('<[^>]*>', '', str(value or '')))[:limit].strip()

def _safe_url(url):
    try:
        p=urlsplit(str(url))
        if p.scheme!='https' or not p.hostname or p.username or p.password or p.port not in (None,443): return ''
        host=p.hostname.lower()
        if host=='localhost' or host.endswith(('.local','.localhost','.internal')) or '.' not in host: return ''
        try:
            if not ipaddress.ip_address(host).is_global: return ''
        except ValueError: pass
        return str(url)
    except (ValueError, TypeError): return ''

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def _get(url, headers=None):
    # URLs are built exclusively from fixed API hosts or the administrator's SearXNG URL.
    request=Request(url, headers={'User-Agent':'MiroFishResearch/1.0','Accept':'application/json', **(headers or {})})
    with build_opener(_NoRedirect).open(request, timeout=6) as response:
        raw=response.read(2_000_001)
    if len(raw)>2_000_000: raise ValueError('response too large')
    return json.loads(raw)

def _endpoint(base, **params):
    return base+'?'+urlencode(params)

def parse(source, data):
    """Normalize documented metadata response fixtures. No fabricated abstracts."""
    rows=[]
    if source=='openalex':
        rows=[(x.get('title'), x.get('doi') or (x.get('primary_location') or {}).get('landing_page_url') or x.get('id'), '', x.get('publication_year')) for x in data.get('results',[])]
    elif source=='crossref':
        rows=[((x.get('title') or [''])[0], x.get('URL'),x.get('abstract'),(x.get('published') or {}).get('date-parts', [['']])[0][0]) for x in data.get('message',{}).get('items',[])]
    elif source=='zenodo':
        rows=[(x.get('metadata',{}).get('title'),x.get('links',{}).get('html'),x.get('metadata',{}).get('description'),x.get('metadata',{}).get('publication_date')) for x in data.get('hits',{}).get('hits',[])]
    elif source=='dataverse':
        rows=[(x.get('name'),x.get('url'),x.get('description'),x.get('published_at')) for x in data.get('data',{}).get('items',[])]
    elif source=='dryad':
        rows=[(x.get('title'),'https://doi.org/'+str(x.get('identifier','')).removeprefix('doi:'),x.get('abstract'),x.get('publicationDate')) for x in data.get('_embedded',{}).get('stash:datasets',[])]
    elif source=='semantic_scholar':
        rows=[(x.get('title'),x.get('url'),x.get('abstract'),x.get('year')) for x in data.get('data',[])]
    elif source=='core':
        rows=[(x.get('title'),(x.get('sourceFulltextUrls') or [None])[0] or 'https://core.ac.uk/works/'+str(x.get('id','')),x.get('abstract'),x.get('yearPublished')) for x in data.get('results',[])]
    elif source=='fred':
        rows=[(x.get('title'),'https://fred.stlouisfed.org/series/'+x.get('id',''),x.get('notes'),x.get('last_updated')) for x in data.get('seriess',[])]
    elif source in ('ajol','africarxiv'):
        # Crossref works restricted to the publisher's DOI prefix (AJOL 10.4314, AfricArXiv 10.31730).
        rows=[((x.get('title') or [''])[0], x.get('URL'),x.get('abstract'),(x.get('published') or x.get('issued') or {}).get('date-parts', [['']])[0][0]) for x in data.get('message',{}).get('items',[])]
    elif source=='openaire':
        rows=[]
        for x in data.get('results',[]):
            doi=next((p.get('value') for p in (x.get('pids') or []) if str(p.get('scheme','')).lower()=='doi'),'')
            inst=(x.get('instances') or [{}])[0]
            rows.append((x.get('mainTitle'),('https://doi.org/'+doi) if doi else (inst.get('urls') or [''])[0],' '.join(x.get('descriptions') or []),x.get('publicationDate')))
    elif source=='reshare':
        rows=[(((x.get('attributes') or {}).get('titles') or [{}])[0].get('title'),'https://doi.org/'+(x.get('attributes') or {}).get('doi',''),
               ' '.join(d.get('description','') for d in ((x.get('attributes') or {}).get('descriptions') or []) if isinstance(d,dict)),
               (x.get('attributes') or {}).get('publicationYear')) for x in data.get('data',[])]
    elif source=='pubmed':
        result=data.get('result',{})
        rows=[(result.get(uid,{}).get('title'),'https://pubmed.ncbi.nlm.nih.gov/'+uid+'/', '',result.get(uid,{}).get('pubdate')) for uid in result.get('uids',[])]
    else:
        rows=[(x.get('title'),x.get('url'),x.get('content'),x.get('publishedDate')) for x in data.get('results',[])]
    evidence=[]
    for title,url,snippet,date in rows:
        url=_safe_url(url)
        if url and _clean(title):
            evidence.append({'source':source,'title':_clean(title,250),'url':url,'snippet':_clean(snippet),'date':_clean(date,60),
                             'retrieval':'metadata_api' if source in {x['id'] for x in CATALOG if x['status']!='search_only'} and source!='searxng' else 'site_search'})
    return evidence[:3]

def _search_site(source, query):
    base=os.getenv('SEARXNG_URL','').rstrip('/')
    if not base: raise ValueError('SEARXNG_URL is not configured; site search unavailable')
    p=urlsplit(base)
    if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError('invalid configured SEARXNG_URL')
    domain=source['domain']
    payload=_get(_endpoint(base+'/search',q=(f'site:{domain} ' if domain else '')+query,format='json'))
    results=parse('searxng',payload)
    if domain:
        host,_,path=domain.partition('/')
        results=[x for x in results if (urlsplit(x['url']).hostname==host or urlsplit(x['url']).hostname.endswith('.'+host)) and (not path or urlsplit(x['url']).path.startswith('/'+path))]
    for item in results: item.update(source=source['id'],retrieval='site_search')
    return results

def _retrieve(source, query):
    sid=source['id']; headers={}
    if source['status']=='search_only' or sid=='searxng': return _search_site(source,query)
    if sid in KEY_ENV and not os.getenv(KEY_ENV[sid]):
        return _search_site(source,query)
    if sid=='openalex':
        params={'search':query,'per_page':3}
        if os.getenv('OPENALEX_API_KEY'): headers['Authorization']='Bearer '+os.environ['OPENALEX_API_KEY']
        url=_endpoint('https://api.openalex.org/works',**params)
    elif sid=='crossref': url=_endpoint('https://api.crossref.org/works',query=query,rows=3)
    elif sid=='zenodo': url=_endpoint('https://zenodo.org/api/records',q=query,size=3)
    elif sid=='ajol': url=_endpoint('https://api.crossref.org/works',query=query,rows=3,filter='prefix:10.4314')
    elif sid=='africarxiv': url=_endpoint('https://api.crossref.org/works',query=query,rows=3,filter='prefix:10.31730')
    elif sid=='openaire': url=_endpoint('https://api.openaire.eu/graph/v2/researchProducts',search=query,pageSize=3)
    elif sid=='reshare': url=_endpoint('https://api.datacite.org/dois',query=query,prefix='10.5255',**{'page[size]':3})
    elif sid=='dataverse': url=_endpoint('https://dataverse.harvard.edu/api/search',q=query,type='dataset',per_page=3)
    elif sid=='dryad': url=_endpoint('https://datadryad.org/api/v2/search',q=query,per_page=3)
    elif sid=='semantic_scholar':
        url=_endpoint('https://api.semanticscholar.org/graph/v1/paper/search',query=query,limit=3,fields='title,url,abstract,year')
        if os.getenv('SEMANTIC_SCHOLAR_API_KEY'): headers['x-api-key']=os.environ['SEMANTIC_SCHOLAR_API_KEY']
    elif sid=='core':
        url=_endpoint('https://api.core.ac.uk/v3/search/works',q=query,limit=3)
        headers['Authorization']='Bearer '+os.environ['CORE_API_KEY']
    elif sid=='fred': url=_endpoint('https://api.stlouisfed.org/fred/series/search',search_text=query,api_key=os.environ['FRED_API_KEY'],file_type='json',limit=3)
    elif sid=='pubmed':
        root='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
        ids=_get(_endpoint(root+'esearch.fcgi',db='pubmed',term=query,retmode='json',retmax=3)).get('esearchresult',{}).get('idlist',[])
        if not ids: return []
        url=_endpoint(root+'esummary.fcgi',db='pubmed',id=','.join(ids),retmode='json')
    else: raise ValueError('unsupported connector')
    return parse(sid,_get(url,headers))

def research(query, selected=None):
    """Return (evidence, warnings). Defaults to six keyword metadata APIs.

    Callers should include explicit geography in query. Results are research leads;
    no claim is made that a title/snippet establishes an individual's beliefs.
    """
    query=_clean(query,500)
    if not query: return [], ['Research query is empty.']
    ids=list(dict.fromkeys(DEFAULT_SOURCES if selected is None else selected))[:23]
    sources={x['id']:x for x in CATALOG}; evidence=[]; warnings=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs={}
        for sid in ids:
            if sid not in sources: warnings.append(f'Unknown research source: {_clean(sid,60)}'); continue
            source=sources[sid]
            if (source['status']=='search_only' or sid=='searxng' or (sid in KEY_ENV and not os.getenv(KEY_ENV[sid]))) and not os.getenv('SEARXNG_URL'):
                missing=KEY_ENV.get(sid)
                warnings.append(f'{sid}: ' + (f'{missing} and ' if missing else '') + 'SEARXNG_URL not configured; source was not queried.')
                continue
            jobs[pool.submit(_retrieve,source,query)]=sid
        for future in concurrent.futures.as_completed(jobs):
            sid=jobs[future]
            try:
                records=future.result(); evidence.extend(records)
                if not records: warnings.append(f'{sid}: no matching research metadata found.')
                if sources[sid]['status']=='search_only': warnings.append(f'{sid}: site-search discovery only; no direct dataset retrieval.')
                if sid in KEY_ENV and not os.getenv(KEY_ENV[sid]): warnings.append(f'{sid}: {KEY_ENV[sid]} missing; using site search only.')
            except Exception as exc:
                # Do not leak request URLs containing API credentials.
                warnings.append(f'{sid}: research unavailable ({type(exc).__name__}).')
    evidence.sort(key=lambda x:(ids.index(x['source']),x['title']))
    seen=set(); dedup=[]
    for item in evidence:
        if item['url'] not in seen: dedup.append(item); seen.add(item['url'])
    return dedup, warnings
