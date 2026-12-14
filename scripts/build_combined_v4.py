"""Build pinned original US Title2 snapshots; interface language does not translate bodies."""
from pathlib import Path
from datetime import datetime,timezone
from html import escape
import hashlib,json,os
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-02/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 tmp=p.with_name(p.name+'.build-tmp');assert not tmp.exists();tmp.write_bytes(raw);assert tmp.read_bytes()==raw;os.replace(tmp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents'];assert len(docs)==registry['totalDocuments']==3224
parts=[('catalog-shards/us-title2-pl119-154-20261214.json', '0d2dcf3ad9aaefc59e51fd5d4d0d007a24351e31974ad2f47c348961a4caf3b6'), ('catalog-shards/us-title12-pl119-154-20261214.json', 'af31bfc626119f07be979251a44f1fd0ac36425ba95acca1d981209cb82e5e1a'), ('catalog-shards/us-title13-pl119-154-20261214.json', '2b9143140132bc2521d57fef12018736fab4f3091fed6b27885249d265463a6f')];olddocs=[]
for name,digest in parts:
 raw=(ROOT/name).read_bytes();assert sha(raw)==digest;olddocs+=json.loads(raw)['documents']
new=load(ROOT/release['newCatalogPath']);newdocs=new['documents'];assert len(olddocs)==2778 and len(newdocs)==446 and docs==olddocs+newdocs
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='b24b95dada36d76d67f683e1cdfc5c241f1ce053fa06697bae357e9cf1e5bb06'
raw=(ROOT/release['protectedManifestPath']).read_bytes();assert sha(raw)==release['protectedManifestSha256'];protected=json.loads(raw)['files']
for name,expected in protected.items():assert sha((ROOT/name).read_bytes())==expected['sha256'],'Previously published source file changed: '+name
for name,digest in release['oldSourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title14.py').read_bytes())==release['newRendererSha256'] and sha((ROOT/'scripts/source_projection_us_title14-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8');pages={d['localPath']:(ROOT/d['localPath']).read_text(encoding='utf-8') for d in olddocs}
def page(title,url,language,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',language)+body+suffix
for j,d in enumerate(newdocs):
 assert d['codeTitle']==14 and d['repository']=='world-law-us-02' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+'">U.S. Code directory · Title 14</a>'
 if j:nav+='<a rel="prev" href="'+newdocs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(newdocs):nav+='<a rel="next" href="'+newdocs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata,not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">Official positive-law Title14 code. Title codification actAug4,1949,ch393,section1,63Stat495 is distinct from later own section enactments/amendments;not all current sections are asserted enacted1949. SourceXMLcreation,release,retrieval,individual commencement and current force are distinct;current force is not independently certified. <a href="https://uscode.house.gov/us/usc/119-154/t14/frontmatter/">Official codification note</a>.</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> Normative source tables are omitted. <a href="'+escape(d['sourcePage'])+'">Consult the official source for them.</a></p>'
 if d['retainedInlineFactualRepealNotices']:context+='<p class="scope">Marked code repeal labels are factual source annotations. Operative clauses following a label remain preserved; the whole mixed container is not classified as a repeal notice.</p>'
 same=d.get('crossExistingSameWordingDifferentContext')
 if same:context+='<p class="scope">The same statutory wording appears in separate legal contexts: '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in same['previousSources'])+'. Separate citations and statutory contexts are preserved; this is not additional unique wording.</p>'
 if d.get('retainedEmptyRepealedSubdivisionLabels'):context+='<p class="scope">The original XML contains empty repealed subdivision labels not displayed in official HTML. Their original numbers/headings remain here; the notes are omitted at marked positions. No missing operative text reconstructed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in distinct statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Separate source identities,citations and contexts are preserved; not extra unique wording.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes, figures, tables, formulas and external material omitted at marked source positions; factual citations retained separately. No missing wording reconstructed. No government endorsement. <a href="'+BASE+'LICENSE.md">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)
languages={'ko': ('', '미국 법령 · Title 2·12·13·14'), 'en': ('en/', 'United States legislation · Titles 2,12,13 and14'), 'zh': ('zh/', '美国法律 · 第2、12、13、14编'), 'es': ('es/', 'Legislación de Estados Unidos · Títulos 2,12,13 y14')}
scopes={'ko': '미국 연방법전 Title 2·12·13·14 영어 원문3,224건. Title2·12는 비실정법 편찬본,Title13·14는 실정법 편찬본입니다. 편의 제정 근거와 개별 후속 제정·개정 인용을 구별합니다. 표 생략 부분 재현5건,본문 없는 상태906블록·주석 내 조문110개는 본문 수에서 제외합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.', 'en': '3,224 original-English code snapshots from Titles2,12,13 and14. Titles2/12 are non-positive-law compilations;Titles13/14 are positive law,with codification distinct from later citations. Five table-partial pages;906empty status blocks and110note-contained sections are not body pages. Notes,figures,tables and formulas omitted at marked positions. No completeness/current-force certification.', 'zh': '美国法典第2、12、13、14编英语原文3,224份。第2、12编为非实定法编纂，第13、14编为实定法；整编制定与各条后续引文有别。5份省表部分再现；906个空状态区块及注释内110条不计为正文页。注释、图、表和公式在标示位置省略。不保证完整收录或当前效力。', 'es': '3.224 textos originales en inglés de los Títulos2,12,13 y14. Títulos2/12 no promulgados íntegramente como leyes únicas;Títulos13/14 positivos,con codificación distinta de citas posteriores. Cinco páginas parciales sin tablas;906bloques vacíos y110secciones dentro de notas no cuentan como texto. Notas y medios omitidos en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
for lang,(path,label) in languages.items():pages[path+'index.html']=page(label,BASE+path,lang,'<h1>'+escape(label)+'</h1><p class="scope">'+scopes[lang]+'</p><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Interface language does not translate the original English statutory body.</footer>')
assert len(pages)==3228
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
urls=[BASE+path for path,_ in languages.values()]+[d['canonicalUrl'] for d in docs];assert len(set(urls))==3228
put(ROOT/'sitemap.xml',('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode())
put(ROOT/'robots.txt',('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n').encode())
counts={'distinctCodeSections': 3224, 'sourceSnapshotRecords': 3224, 'sourceTitlePackages': 4, 'localNormativeBodyDocuments': 3219, 'sourceExcerptDocuments': 5, 'localLawDocuments': 3224, 'localHtmlPages': 3228, 'sitemapUrls': 3228, 'noteContainedSectionsNotCounted': 110, 'emptyStatusOnlySourceBlocksNotCounted': 906}
publication={'schemaVersion':1,'repository':'world-law-us-02','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{k:v[0] for k,v in languages.items()},'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry.get('sourceFamilies',[registry['sourceFamily']]),'officialRelease':'Online@119-154','textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'GTMNoscriptInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','nationalCompletenessCertified':False,'currentLegalForceCertified':False}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-02','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
print(json.dumps({'builtHTML':3228,'originalEnglishSourceSnapshots':3224,'sitemapURLs':3228,'machineTranslatedBodies':0}),flush=True)

for name,expected in protected.items():assert sha((ROOT/name).read_bytes())==expected['sha256'],'Previously published source bytes changed during build: '+name
