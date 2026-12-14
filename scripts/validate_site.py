"""Validate all published Title2 body bytes against exact reviewed original source trees."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin
from collections import Counter
import hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-02/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents'];assert len(docs)==registry['totalDocuments']==1028
raw=(ROOT/release['catalogPath']).read_bytes();assert len(raw)==release['catalogBytes'] and sha(raw)==release['catalogSha256'] and json.loads(raw)==registry
assert load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
spec=importlib.util.spec_from_file_location('title2',ROOT/'scripts/source_projection_us_title2.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
assert p.VERSION=='uslm-section-text-v10-title2' and sha((ROOT/'scripts/source_projection_us_title2.py').read_bytes())==release['rendererSha256'] and sha((ROOT/'scripts/source_projection_us_title2-pins.json').read_bytes())==release['pinsSha256']
manifest=load(ROOT/'site-manifest.json');htmlfiles={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert htmlfiles==set(manifest['pages']) and len(htmlfiles)==1032
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0
for name in sorted(htmlfiles):
 html=(ROOT/name).read_text(encoding='utf-8');assert sha(html)==manifest['pages'][name];q=HTML();q.feed(html);q.close()
 canonical=BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name);assert q.canon==[canonical]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(name,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html
 assert not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 for target in q.links:
  url=urljoin(canonical,target)
  if url.startswith(BASE):
   path=urlsplit(url).path[len(urlsplit(BASE).path):];local=ROOT/(path+'index.html' if not path or path.endswith('/') else path);assert local.is_file(),(name,target)
   if local.suffix=='.html':assert local.relative_to(ROOT).as_posix() in htmlfiles
   links+=1
assert len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==len({d['retainedStatutoryBodySha256'] for d in docs})==1028
private=None;elements={};authority={};fragments={}
if len(sys.argv)==2:
 private=Path(sys.argv[1]).resolve();assert sha((private/'title02-source.xml').read_bytes())==release['sourceXMLSha256'];assert sha((private/'source-review.json').read_bytes())==release['sourceReviewSha256']
 review=load(private/'source-review.json');assert review['passed'] and review['negativeCasesRejected']==60 and review['privateSourcesProjected']==1028 and load(private/'empty-source-classification.json')['passed']
 source=ET.fromstring((private/'title02-source.xml').read_bytes());elements={n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'};intake=load(private/'intake.json');sourcebykey={d['sourceSnapshotIdentityKey']:d for d in intake['documents'] if d['ownCodeSectionCandidate']};authority={d['sourceSnapshotIdentityKey']:d for d in review['documents']}
else:assert len(sys.argv)==1
partial=leaves=omissions=characters=tables=negative=0;aliases=[];factual=[]
for d in docs:
 assert re.fullmatch(r'us-usc-t2-s[0-9][a-z0-9]*(?:-[a-z0-9]+)*-pl119-154-9597fbec3ad2',d['id']) and d['country']=='US' and d['repository']=='world-law-us-02' and d['codeTitle']==2 and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['machineTranslation'] is False
 assert d['sourceIdentifier']=='/us/usc/t2/s'+d['sectionNumber'] and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'] and d['canonicalUrl']==BASE+d['localPath']
 assert d['sourceSha256']==release['sourceXMLSha256']=='9597fbec3ad28092b7ed17ff237857589db1dd1e2bc2f38ace99403d44ce09eb' and d['archiveSha256']=='3ad6672702c18ff48d05ff781442ed4169d3e975ecae820d9a193babedaea9fc'
 assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc02@119-154.zip' and d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['sourceXMLCreatedMetadata']=='2026-04-17T11:05:21'
 assert d['positiveLawTitleMetadataObserved'] is False and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
 assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['sourceIdentifier']==d['sourceIdentifier'] and d['sourceReuseReview']['sourceSha256']==d['sourceSha256'] and d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t2'
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text(encoding='utf-8');assert html.count(body)==1 and not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I)
 q=HTML();q.feed(html);visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible and all(str(c['heading'] or c['sourceIdentifier']) in visible for c in d['sourceContext'])
 count=sum(o['reason']=='table' for o in d['omissions']);assert bool(count)==d['officialSourceExcerpt'];partial+=bool(count);tables+=count
 if count:assert 'Partial reproduction.' in visible and 'PARTIAL REPRODUCTION' in visible
 if d['officialIndexAddressAlias']:aliases.append(d['sourceIdentifier'])
 if d['retainedInlineFactualRepealNotices']:factual.append(d['sourceIdentifier'])
 if private:
  key=d['sourceSnapshotIdentityKey'];r=authority[key];node=elements[sourcebykey[key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node)
  rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);assert rendered==body and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection']
  original=p.normative_body(node);assert sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters'] and d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext']
  assert body==load(private/r['projectedBodyPath'])['html'] and r['sourceCreditContainerMatched'] and r['retainedOwnCodeAndFactualNoticesReuseApproved']
  if d['sourceIdentifier'] in ['/us/usc/t2/s185','/us/usc/t2/s631','/us/usc/t2/s904','/us/usc/t2/s4108','/us/usc/t2/s4508','/us/usc/t2/s6314']:
   corrupted,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1
   try:p.verify_projection(tree,corrupted)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted body accepted')
  leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
 characters+=d['retainedStatutoryBodyNonWhitespaceCharacters']
assert partial==tables==2 and characters==1463270 and len(aliases)==5 and len(factual)==10
same=[d for d in docs if d.get('crossExistingSameWordingDifferentContext')];assert len(same)==1 and same[0]['sourceIdentifier']=='/us/usc/t2/s2281' and len(same[0]['crossExistingSameWordingDifferentContext']['previousSources'])==3
mixed=next(d for d in docs if d['sourceIdentifier']=='/us/usc/t2/s6314');assert any(n.get('hasOperativeTailOutsidePrefix') for n in mixed['retainedInlineFactualRepealNotices'])
if private:assert leaves==40668 and omissions==2059 and negative==6
maps=ET.fromstring((ROOT/'sitemap.xml').read_bytes());urls=[n.text for n in maps.findall('{*}url/{*}loc')];expected={BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n) for n in htmlfiles};assert len(urls)==len(set(urls))==1032 and set(urls)==expected
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
result={'passed':True,'sourceSnapshotRecords':1028,'distinctCodeIdentifiers':1028,'newNonWhitespaceCharacters':characters,'htmlPages':1032,'sitemapURLs':1032,'internalLinksChecked':links,'privateOfficialSourcesReprojected':1028 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'partialTableOmissionDocuments':2,'wholeNewSourceProjectionCorruptionChecks':60 if private else 0,'actualPublicBodyCorruptionChecks':negative,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'oldUSRepositoryModified':False,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:(private/'source-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result),flush=True)
