# Research source coverage

The research directory contains all 23 requested sources. This is a catalog of implemented **discovery adapters**, not an affiliation claim, a guarantee of provider uptime, or a claim that every publisher's complete API is integrated.

`GET /api/validation/research/sources` returns configuration status; the frontend shows unknown status when that check fails. A configured adapter is not a successful retrieval. Experiment warnings report missing configuration, rate limits and failures without exposing credentials.

## Direct metadata discovery

OpenAlex, Crossref, Zenodo, Harvard Dataverse, Dryad, Semantic Scholar and PubMed have no-key metadata adapters. Optional `OPENALEX_API_KEY` and `SEMANTIC_SCHOLAR_API_KEY` are supported. CORE requires `CORE_API_KEY`; FRED requires `FRED_API_KEY`. These retrieve titles, links and available snippets/abstracts, not dataset downloads. PubMed supplies citation metadata. FRED supplies series discovery metadata rather than observations.

Official documentation: [OpenAlex](https://help.openalex.org/api/), [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/), [Zenodo](https://developers.zenodo.org/), [Dataverse](https://guides.dataverse.org/en/latest/api/search.html), [Dryad](https://datadryad.org/api/v2/docs/), [Semantic Scholar](https://api.semanticscholar.org/api-docs/), [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/home/develop/api/), [CORE](https://api.core.ac.uk/docs/v3), [FRED](https://fred.stlouisfed.org/docs/api/api_key.html).

## Site search

OpenAIRE Explore, UK Data Service ReShare, AfricArXiv, AJOL, World Bank Open Data, SSRN, Pew Research Center, OECD Data, Eurostat, US Census Bureau, Our World in Data, Google Dataset Search and NBER use site-restricted SearXNG discovery. CORE and FRED fall back to site search when their keys are absent. Results are labelled `site_search` and are constrained to the selected site's domain. All require an administrator-configured `SEARXNG_URL` with JSON search enabled. SearXNG itself can also run general search when explicitly selected. No public instance is assumed or selected automatically.

[Official SearXNG API](https://docs.searxng.org/dev/search_api.html). Several statistical publishers offer direct APIs, but those require deliberate dataset/indicator selection beyond the current keyword-discovery adapter: [World Bank](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation), [OECD](https://www.oecd.org/en/data/insights/data-explainers/2024/09/api.html), [Eurostat](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction), [Census](https://www.census.gov/data/developers/guidance/api-user-guide.html), [OWID](https://docs.owid.io/projects/etl/api/). [OpenAIRE documentation](https://graph.openaire.eu/docs/) likewise does not mean its complete Graph API is integrated. [Google Dataset Search](https://datasetsearch.research.google.com/help) is a dataset discovery website; no undocumented API is used.

## Verification and limits

Seven standard-library tests cover nine documented metadata response shapes, all 23 catalog entries, unsafe URLs, domain-restricted search, deduplication, empty queries and credential-safe errors. Live provider results are not represented as verified by these fixture tests. Requests are bounded to four workers, six-second request timeouts, three results per source, 500 query characters and 2 MB responses. Callers include the selected country explicitly in the public research query. Research snippets are leads for assessing simulated personas; they cannot establish an actual person's thoughts or represent measured Nigerian public opinion.

## Update — 27 November 2026 (Claude): direct adapters and verified status

Four catalog sources that previously required SearXNG now have direct, no-key adapters (`app/validation/research_sources.py`), verified live on 27 Nov 2026:

| Source | Route | Live check ("mobile payments small business Nigeria") |
|---|---|---|
| OpenAIRE Explore | OpenAIRE Graph API v2 `api.openaire.eu/graph/v2/researchProducts` | 3 records |
| African Journals Online | Crossref works filtered to AJOL's DOI prefix `10.4314` | 3 records |
| AfricArXiv | Crossref works filtered to AfricArXiv's DOI prefix `10.31730` | 3 records |
| UK Data Service ReShare | DataCite `api.datacite.org/dois?prefix=10.5255` | 0 records (honest "no match" warning) |

Same check for existing direct adapters: OpenAlex 3, Crossref 3, Harvard Dataverse 3, Zenodo 0, Dryad 0.

Lab research (`lab_common.evidence`) now queries OpenAlex, Crossref, Zenodo and OpenAIRE, plus AJOL and AfricArXiv when an African market is named (previously Crossref and Zenodo only). Up to 18 records go to the run (statistics prioritised). All are **metadata/abstract discovery leads**, not verified full text. SSRN, Pew, OECD, Eurostat, US Census, OWID, Google Dataset Search, NBER and the CORE/FRED fallbacks still require an administrator-configured `SEARXNG_URL` (not configured here) or keys; Semantic Scholar is rate-limited without a key. World Bank indicators are used directly by the Expansion lab.
