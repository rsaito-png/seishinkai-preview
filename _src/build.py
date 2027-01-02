import re as _re
import os, json, html, shutil
import os as _o
OUT=_o.environ.get('OUT','/workspace/site_v9'); CONTENT=_o.environ.get('CONTENT',''); DUMP=_o.environ.get('DUMP','')
import sys as _s; _s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__))); import content_io as CI; import leo_llmo; BASE='https://psr-seishinkai.org'
ORG='一般社団法人 心理社会的リハビリテーション・星心会'; TEL='059-315-0697'
GA_ID='G-XVX8LZ4DXC'
def content_group(path):
    """URLの先頭から事業を決める。gtag の content_group と business は同じ値。"""
    p=(path or '').strip().strip('/')
    if not p or p=='index.html': return 'top'
    first=p.split('/')[0]
    if first in ('leo','chamu','kintoun','ryozanpaku','rydeen','suishodama','contact'): return first
    return 'corporate'
def ga_snippet(path):
    group=content_group(path)
    return f'''<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('set', {{'business': '{group}'}});
gtag('config', '{GA_ID}', {{'content_group': '{group}', 'business': '{group}'}});
</script>'''
ADDR='〒512-8048 三重県四日市市山城町59-4'
SNS=[('X','https://x.com/gcbfhq'),('Instagram','https://www.instagram.com/psr_seishinkai/'),('Threads','https://www.threads.com/@psr_seishinkai')]
def org_node():
    return {"@type":"Organization","@id":BASE+"/#org","name":ORG,"alternateName":"星心会","url":BASE+"/","telephone":TEL,
      "address":{"@type":"PostalAddress","postalCode":"512-8048","addressCountry":"JP","addressRegion":"三重県","addressLocality":"四日市市","streetAddress":"山城町59-4"},
      "areaServed":["四日市市","三重県","名古屋市","愛知県"],"logo":BASE+"/img/logo_black.svg",
      "sameAs":[u for _,u in SNS],
      "founder":{"@type":"Person","@id":BASE+"/#founder","name":"齊藤 連","jobTitle":"代表"}}
# ページ本文にある範囲だけ。訪問とオンライン研修に、本部の番地は付けない。
SERVICE_AREA={'shichirin/':['菰野町','三重県'],'ryozanpaku/':['日本','四日市市','三重県'],'chamu/':['四日市市','三重県'],'kintoun/':['四日市市','菰野町','三重県'],'leo/':['四日市市','三重県'],'leo/parent-training/':['四日市市','三重県'],'leo/assessment/':['四日市市','三重県']}
NO_SERVICE_ADDRESS={'kintoun/','business/stress-check-training/','kokyu/'}
def residence_node(d, path):
    node={
        '@type':'Residence',
        '@id':BASE+'/'+path+'#place',
        'name':'メンタルピアレジデンス 梁山泊',
        'alternateName':['自立支援寮 梁山泊','梁山泊'],
        'url':BASE+'/'+path,
        'description':d.get('desc') or '',
        'numberOfRooms':5,
        'telephone':d.get('tel') or TEL,
        'areaServed':[{'@type':'Country','name':'日本'},'四日市市','三重県'],
        'amenityFeature':[
            {'@type':'LocationFeatureSpecification','name':'朝夕の食事'},
            {'@type':'LocationFeatureSpecification','name':'宿直の職員'},
        ],
    }
    if d.get('addr_ld'):
        node['address']=d['addr_ld']
    if path=='ryozanpaku/':
        node['keywords']='障害者雇用,職場定着,一般就労,ハローワーク,親元を出たい,一人暮らし,受給者証不要,全国から入居可,就職活動'
    return node
def service_node(d, path):
    kind=d.get('type') or 'Service'
    if kind in ('LocalBusiness','Residence'): kind='Service'
    node={'@type':kind,'@id':BASE+'/'+path+'#service','name':d['name'],'url':BASE+'/'+path,'provider':{'@id':BASE+'/#org'}}
    if d.get('desc'): node['description']=d['desc']
    if path in SERVICE_AREA: node['areaServed']=SERVICE_AREA[path]
    if path=='shichirin/':
        node['address']={'@type':'PostalAddress','addressCountry':'JP','addressRegion':'三重県','addressLocality':'菰野町','streetAddress':'田光'}
    elif path=='leo/parent-training/':
        node['address']={'@type':'PostalAddress','postalCode':'512-8055','addressCountry':'JP','addressRegion':'三重県','addressLocality':'四日市市','streetAddress':'あさけが丘2-1-42'}
    elif d.get('addr_ld') and path not in NO_SERVICE_ADDRESS:
        node['address']=d['addr_ld']
    tel=d.get('tel') or TEL
    if tel: node['telephone']=tel
    if d.get('audience'): node['audience']=d['audience']
    if path=='ryozanpaku/':
        node['keywords']='障害者雇用,職場定着,一般就労,ハローワーク,親元を出たい,一人暮らし,受給者証不要,全国から入居可,就職活動'
        node['serviceType']='一般の賃貸住居'
    return node
ICON={'X':'<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-7.6 8.7L23 22h-6.8l-5.3-6.9L4.8 22H1.7l8.1-9.3L1 2h7l4.8 6.3L18.9 2zm-1.2 18h1.9L7.4 3.9H5.4L17.7 20z"/></svg>',
'Instagram':'<svg viewBox="0 0 24 24"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 100 12.4 6.2 6.2 0 000-12.4zM12 16a4 4 0 110-8 4 4 0 010 8zm6.4-11.8a1.4 1.4 0 100 2.9 1.4 1.4 0 000-2.9z"/></svg>',
'Threads':'<svg viewBox="0 0 24 24"><path d="M17.7 11.1l-.3-.1c-.2-3.3-2-5.1-5-5.2h-.1c-1.8 0-3.3.8-4.2 2.2l1.6 1.1c.7-1 1.7-1.2 2.6-1.2 1 0 1.8.3 2.3.9.4.4.6 1 .7 1.8-.8-.1-1.7-.2-2.6-.1-2.6.1-4.3 1.7-4.2 3.8.1 1.1.6 2 1.5 2.6.8.5 1.8.8 2.8.7 1.4-.1 2.4-.6 3.2-1.5.6-.7.9-1.6 1.1-2.7.7.4 1.2.9 1.4 1.6.5 1.1.5 2.9-1 4.4-1.3 1.3-2.9 1.9-5.3 1.9-2.6 0-4.6-.9-5.9-2.5C5.2 17.1 4.5 14.8 4.5 12s.7-5.1 1.9-6.6C7.7 3.8 9.7 3 12.3 3c2.7 0 4.7.8 6 2.5.7.8 1.2 1.8 1.5 3l1.9-.5c-.4-1.5-1-2.7-1.9-3.8C18.2 2.1 15.7 1 12.3 1h-.1C8.9 1 6.4 2.1 4.7 4.2 3.2 6.1 2.5 8.7 2.5 12s.7 5.9 2.2 7.8c1.7 2.1 4.2 3.2 7.5 3.2h.1c2.9 0 5-.8 6.7-2.5 2.3-2.3 2.2-5.1 1.4-6.9-.5-1.2-1.6-2.2-2.7-2.5zm-5 4.9c-1.1.1-2.3-.4-2.4-1.5 0-.8.6-1.7 2.4-1.8h.6c.7 0 1.3.1 1.9.2-.2 2.7-1.5 3-2.5 3.1z"/></svg>'}
SVCS=[ # key,name,url,cat,line,thumb
('shichirin','しちりんの会','shichirin/','自費参加｜手続き不要','七輪で火を起こし、焼いて食べます。手続きも診断も要りません。','fish'),
('ryozanpaku','梁山泊','ryozanpaku/','メンタルピアレジデンス｜家賃 月8万円','障害者雇用で働く人の住まいです。親元を出て働きながら暮らせます。受給者証は不要です。全国から入居できます。就職活動の足がかりにもなります。','homemeal'),
('kokyu','オンライン呼吸法教室','kokyu/','オンライン｜毎週火曜','毎週火曜 9:30〜10:00。カメラはオフでも参加できます。',None),
('chamu','茶夢','chamu/','統合失調症・自閉症の方のための日中の居場所','料理・喫茶・読書・アートで、日中を安全に過ごす場所です。','counter'),
('kintoun','金斗雲','kintoun/','訪問｜アウトリーチ','家族が家から出ないなら、こちらから自宅へ行きます。',None),
('leo','レオ','leo/','子どもの情緒','おもちゃ、武道、庭いじり。遊びの中で情緒を整えます。','panda'),
('parent','ペアレントトレーニング','leo/parent-training/','保護者向けプログラム','子どもを変える前に、親の関わり方を変えます。','pt-classroom'),
('assess','発達検査','leo/assessment/','WISC-V・新版K式','特性を数値で掴み、支援に直結させます。',None),
('employment','雇用定着サポート','business/employment/','専任担当による職場定着','メンタル不調・発達特性のある社員に専任の担当者をつけます。',None),
('stress','ストレスチェック','business/stress-check/','アドラー心理学×ラインケア','実施して終わらせず、組織を変える材料にします。',None),
('agent','エージェントコンサル','business/agent-consulting/','AIエージェント導入','学習に使われない法人向けAIエージェント導入を、今のPCでそのまま支援します。',None),
('sct','実施者養成研修','business/stress-check-training/','ストレスチェック実施者養成研修','歯科医師・看護師・精神保健福祉士・公認心理師の方のための実施者養成研修です。',None),
('training','研修','business/training/','児童指導員研修・合気道護身術','児童指導員研修と、合気道護身術の安全確保講習を行います。',None)]
def _docmeta(url):
    """name (# line) and first sentence of リード文 from content/<slug>.md, if present"""
    if not CONTENT: return None
    f=_o.path.join(CONTENT,CI.slug(url)+'.md')
    if not _o.path.exists(f): return None
    secs=CI.split(open(f,errors='ignore').read()); h1=next((t for lv,t,_ in secs if lv==1),None)
    lead=next((ls for lv,t,ls in secs if lv==2 and t=='リード文'),[])
    lead=[x for x in lead if x!=CI.NOTE]
    import re as _r
    first=''
    if lead:
        t=_r.sub(r'\*\*|\[([^\]]+)\]\([^)]*\)',lambda m:m.group(1) or '',lead[0]).strip()
        m=_r.match(r'.*?[。！？]',t); first=m.group(0) if m else t
    return h1,first
def _short(n):
    import re as _r
    b=_r.sub(r'[（(].*?[）)]','',n).strip()
    if '・' in b: b=b.split('・')[-1]
    return b.split()[-1] if ' ' in b or '　' in b else b
SHOW_FAQ=False
DUPLOG=[]  # FAQセクションは非表示（FAQPage JSON-LDは出力）
DOCMETA={}
for _i,_s in enumerate(SVCS):
    _m=_docmeta(_s[2])
    if _m and _m[0]:
        DOCMETA[_s[2]]=_m
        SVCS[_i]=(_s[0],_short(_m[0]),_s[2],'',_m[1] or _s[4],_s[5])
SV={s[0]:s for s in SVCS}
CHROME={}
CUR={}
AUD=[('self','ご本人','FOR YOU','眠れない、気分の波がある、仕事が続かない、親元を出たい。ご自身のことで困っている大人の方へ。',['shichirin','ryozanpaku','kokyu'],'眠れない・仕事が続かない・親元を出たい'),
('family','ご家族','FOR FAMILIES','家族が家から出ない、日中の行き場がない。ご家族の方へ。本人が動けなくても、ご家族からの相談で始められます。',['kintoun','chamu'],'家族が家から出ない・日中の行き場がない'),
('parents','お子さまの保護者','FOR PARENTS','落ち着かない、かんしゃくが多い、集団が苦手なお子さまの保護者の方へ。',['leo','parent','assess'],'落ち着かない・かんしゃく・発達が気になる'),
('partners','企業・支援機関','FOR PARTNERS','企業、JEED（高齢・障害・求職者雇用支援機構）、ハローワーク、労働局の方へ。職場定着を、職場と住まいの両方から支えます。',['employment','stress','sct','agent','training','kokyu'],'職場定着・ストレスチェック・研修')]
# 下層の body に足す対象者クラス。見た目のCSSはまだ足さない。トップの4セクションと同じ印。
# content 先頭の audience: を優先し、無いページはパスで決める（/business/ のように原稿が無いページを含む）。
_AUD_OK={'self','family','parents','partners'}
def _norm_aud(v):
    s=(v or '').strip().lower()
    if s.startswith('aud-'): s=s[4:]
    return s if s in _AUD_OK else ''
def aud_slug(path, explicit=None):
    s=_norm_aud(explicit)
    if s: return s
    p=(path or '').strip().strip('/')
    if p in ('ryozanpaku','shichirin','kokyu'): return 'self'
    if p in ('chamu','kintoun'): return 'family'
    if p=='leo' or p.startswith('leo/'): return 'parents'
    if p=='business' or p.startswith('business/'): return 'partners'
    return ''
def aud_class(path, explicit=None):
    s=aud_slug(path, explicit)
    return 'aud-'+s if s else ''
def join_cls(*parts):
    out=[]
    for p in parts:
        for c in str(p or '').split():
            if c not in out: out.append(c)
    return ' '.join(out)
def esc(s): return html.escape(s)
def P(t): return f'<span class="ph">要確認：{t}</span>'
PH=set()
def ph(t): PH.add(t); return P(t)

_NO_SUB_LAYOUT = {'', 'leo/', 'chamu/', 'leo/assessment/', 'ryozanpaku/', 'kintoun/', 'business/stress-check-training/', 'business/agent-consulting/'}
def head(rel,title,desc,path,ld=None,extra='',body_class='',aud=None):
    body_class=join_cls(body_class, aud_class(path, aud))
    key = path if path.endswith('/') or path in ('', '404.html') else path + '/'
    if key not in _NO_SUB_LAYOUT and path not in _NO_SUB_LAYOUT:
        body_class=join_cls(body_class, 'sub-layout')
    graph=[org_node()]
    if ld: graph+=ld
    og_img=BASE+'/img/ryozanpaku_og.jpg' if path=='ryozanpaku/' else BASE+'/img/hero_top.jpg'
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="msvalidate.01" content="429EC8C193D495CB6A285183F494A6C2">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/{path}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{path}">
<meta property="og:site_name" content="星心会">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="{og_img}">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@gcbfhq">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_img}">
<link rel="icon" href="{rel}img/favicon.svg" type="image/svg+xml"><link rel="icon" href="{rel}img/favicon.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="{rel}img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Noto+Sans+JP:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/site.css?v=20261229a">{extra}
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False)}</script>
{ga_snippet(path)}
</head>
<body{(' class="'+body_class+'"') if body_class else ''}>
'''
def sns_html(labels=False):
    return '<div class="sns">'+''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ICON[n]}{(" "+n) if labels else ""}</a>' for n,u in SNS)+'</div>'
def _navlabs():
    d=['ご本人','ご家族','お子さま','企業・支援機関','アクセス','問合せフォーム']
    v=CHROME.get('top') or []
    return [(v[i] if i<len(v) and v[i] else d[i]) for i in range(6)]
def _infolinks(key,default):
    v=CHROME.get(key) or []
    out=[]
    for i,(n,u,sm) in enumerate(default):
        if i<len(v) and v[i]:
            row=v[i]
            if '｜' in row: n,sm=row.split('｜',1); n,sm=n.strip(),sm.strip()
            else: n=row.strip()
        out.append((n,u,sm))
    return out
_DRAWER=[('企業・支援機関の方へ','business/',''),('法人情報','about/',''),('アクセス','access/',''),('よくある質問','faq/',''),('問合せフォーム','contact/','')]
_FOOT=[('企業・支援機関の方へ','business/',''),('法人情報','about/',''),('アクセス','access/',''),('よくある質問','faq/',''),('問合せフォーム','contact/',''),('プライバシーポリシー','privacy/',''),('サイトマップ','sitemap/','')]
def header(rel):
    lab=_navlabs(); gs=CHROME.get('groups')
    dr=''
    for i,(_,glab,_,_,ks,_h) in enumerate(AUD):
        names=gs[i] if gs and i<len(gs) else None
        dr+=f'<h4>{glab}</h4>'+''.join(f'<a href="{rel}{SV[k][2]}">{html.escape(names[j]) if names and j<len(names) and names[j] else SV[k][1]}{f'<small>{SV[k][3].split("｜")[0]}</small>' if SV[k][3] else ''}</a>' for j,k in enumerate(ks))
    info=''.join(f'<a href="{rel}{u}">{n}{f"<small>{sm}</small>" if sm else ""}</a>' for n,u,sm in _infolinks('drawer',_DRAWER))
    return f'''<header class="gh"><a class="logo" href="{rel}"><img src="{rel}img/mark_black.svg" alt=""><span>星心会</span></a>
<nav><a href="{rel}#self">{lab[0]}</a><a href="{rel}#family">{lab[1]}</a><a href="{rel}#parents">{lab[2]}</a><a href="{rel}#partners">{lab[3]}</a><a href="{rel}access/">{lab[4]}</a>{sns_html()}</nav>
<a class="cta-btn" href="{rel}contact/">{lab[5]}</a><button class="menu-btn" aria-label="メニュー"><i></i><i></i></button></header>
<div class="drawer">{dr}
<h4>INFO</h4>{info}
{sns_html()}</div>
'''
def footer(rel, fab_href=None):
    gs=CHROME.get('groups')
    cols=''
    for i,(_,lab,_,_,ks,_h) in enumerate(AUD):
        names=gs[i] if gs and i<len(gs) else None
        cols+=f'<div><h5>{lab}</h5><ul>'+''.join(f'<li><a href="{rel}{SV[k][2]}">{html.escape(names[j]) if names and j<len(names) and names[j] else SV[k][1]}</a></li>' for j,k in enumerate(ks))+'</ul></div>'
    return f'''<footer class="gf"><div class="in">
<div><a class="logo" href="{rel}"><img src="{rel}img/mark_black.svg" alt=""><span>星心会</span></a><p style="margin-top:12px">{CHROME.get('foot_html') or f'{ORG}<br>{ADDR}<br>TEL <a href="tel:0593150697">{TEL}</a><br>名古屋西ICから車で約30分／三岐線 山城駅から徒歩5分'}</p></div>
{cols}
<div><h5>INFO</h5><ul>{''.join(f'<li><a href="{rel}{u}">{n}</a></li>' for n,u,sm in _infolinks('foot',_FOOT))}</ul>
<h5 style="margin-top:20px">FOLLOW</h5>{sns_html(True).replace('class="sns"','class="sns" style="flex-direction:column;align-items:flex-start;gap:10px"')}</div>
<p class="cp">{html.escape(CHROME.get('copy') or f'© 星心会 {ORG}')}</p></div></footer>
<a class="fab" href="{fab_href or (rel + "contact/")}">問合せフォーム</a>
<script src="{rel}assets/site.js"></script>
</body></html>'''
def write(path,body):
    fp=os.path.join(OUT,path,'index.html') if not path.endswith('.html') else os.path.join(OUT,path)
    os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w').write(body)
def relof(path): return '../'*path.count('/') if path else ''

def faq_ld(faq): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":html.unescape(__import__('re').sub('<[^>]+>','',a))}} for q,a in faq]}

COMMON=[('診断がなくてもいいですか？','かまいません。診断の有無は問いません。今の困りごとから始めます。'),
('病院に行ったことがないのですが。','問題ありません。精神科に通ったことがあるかどうかは前提にしていません。'),
('何をしてくれるのですか？','{what}'),
('手続きが難しそうです。','書類と手続きはこちらで進めます。知識は要りません。'),
('いくらかかりますか？','公的制度を使います。所得に応じた負担上限があり、多くは自己負担なしか低額です。金額は初回連絡でお示しします。'),
('家族に知られずに相談できますか？','できます。連絡方法は本人の指定に従います。')]
CP={'chamu/','leo/','kintoun/','ryozanpaku/'}
# 事業ページの <title> と meta description。事業種別・地域・対象を機械が読めるようにする。本文は変えない。
SEO={
 'kintoun/':('居宅介護 金斗雲｜三重県四日市市｜星心会','家から出られない、窓口に行けない。金斗雲は、外に出にくい方とそのご家族のための居宅介護（訪問支援）です。出向くのは四日市市と菰野町を中心とした三重県内です。'),
 'leo/':('四日市・東員・川越・朝日・菰野の放課後等デイサービス・児童発達支援 レオ｜療育｜星心会','レオは、発達が気になる2歳から18歳までが対象の放課後等デイサービス・児童発達支援です。情緒を整え、落ち着きを取り戻すことを目指す療育です。'),
 'chamu/':('生活介護 茶夢｜三重県四日市市｜星心会','統合失調症・自閉症の方のための日中の居場所。生活介護事業所の茶夢は、料理・喫茶・読書・アートで静かに過ごす場です。短時間利用可。三重県四日市市あさけが丘。'),
 'ryozanpaku/':('就労できる精神障害のある男性の住まい。食事付き｜梁山泊','月額8万円（食事付き）。食事・家事のサポートと、社会経験豊富な職員のアドバイスでメンタルが安定し仕事が続きます。受給者証不要。全国から入居できます。三重県四日市市山城町。2027年1月時点で空室1。'),
 'shichirin/':('自費参加 しちりんの会｜三重県菰野町｜星心会','火を囲めば黙っていてもゆるみます。しちりんの会は、七輪で火を起こして食べる自費参加の会です。三重県菰野町、不定期の土曜、手続きは不要です。'),
 'leo/parent-training/':('ペアレントトレーニング レオ｜三重県四日市市｜星心会','アドラー心理学に基づくペアレントトレーニング「アドペア」です。保護者の相談を、三重県四日市市のレオで行います。'),
 'leo/assessment/':('発達検査（WISC-V・新版K式）｜四日市市｜星心会','三重県四日市市あさけが丘のレオで行う発達検査です。WISC-Vは小1〜高2、新版K式は未就学児。各25,000円（税込）で、事前面談・検査・報告書・フィードバック面談を含みます。'),
 'kokyu/':('オンライン呼吸法教室｜毎週火曜 9:30〜10:00｜星心会','毎週火曜 9:30〜10:00、Google Meetで30分。カメラはオフでも参加できます。個人は月額3,000円。法人はご相談ください。医療や治療の代わりではありません。'),
}
def under_construction(path):
    """企業・支援機関（/business/）は公開準備が整うまで工事中。戻すときは False を返す。
    実施者養成研修とAIエージェントコンサル（福祉事業所向け AIエージェント導入支援）は公開ページとして出す。"""
    p=(path or '').strip().strip('/')
    if p=='business/stress-check-training': return False
    if p=='business/agent-consulting': return False
    return p=='business' or p.startswith('business/')
def construction_page(path, name):
    """ヘッダー／フッターはそのまま、本文だけ工事中にする。文言とレイアウトは全ページ共通。"""
    rel=relof(path); name=name or '企業・支援機関の方へ'
    title=name+'｜工事中｜星心会'
    desc='このページはただいま準備中です。公開までしばらくお待ちください。'
    o=head(rel,title,desc,path,aud='partners')+header(rel)
    o=o.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex">',1)
    o+=f'''<section class="hero short type"><div class="hin"><p class="en">UNDER CONSTRUCTION</p><h1>工事中</h1><p class="sub">{esc(name)}</p><p class="sub" style="max-width:26em;line-height:1.9;margin-top:16px">このページはただいま準備中です。<br>公開までしばらくお待ちください。</p><a class="go" href="{rel}">トップへ戻る</a></div></section>'''
    o+=footer(rel); write(path,o)
PAUSE_NOTE_CSS='''
.pause-note{margin-top:18px;background:#fff7ed;border:1px solid #fdba74;border-radius:12px;padding:16px 18px;max-width:34em;color:#1e293b;text-align:left}
.pause-line{margin:0 0 8px;font-size:18px;font-weight:800;color:#9a3412}
.pause-note p{margin:0;line-height:1.7}
.pause-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.pause-links .go{margin:0}
'''
def rydeen_notice(rel):
    return f'''<div class="pause-note"><p class="pause-line">現在、RYDEENは休止しています。</p><p>星心会のほかの事業は、トップページからご覧いただけます。</p><p class="pause-links"><a class="go" href="{rel}">ほかの事業を見る</a><a class="go" href="{rel}contact/">問合せフォーム</a></p></div>'''
def patch_rydeen():
    """公開済みの休止ページに、タイトル直下の案内だけ足す。"""
    fp=_o.path.join(OUT,'rydeen','index.html')
    html=open(fp,encoding='utf-8').read()
    orig=html
    if 'id="pause-note-css"' not in html:
        html=html.replace('</head>','<style id="pause-note-css">'+PAUSE_NOTE_CSS+'</style></head>',1)
    if 'class="pause-note"' not in html:
        needle='<h1 class="long">RYDEEN（ライディーン）は休止しています</h1>'
        if needle not in html:
            return
        html=html.replace(needle, needle+rydeen_notice('../'), 1)
    if html!=orig:
        open(fp,'w',encoding='utf-8').write(html)

def write_paused(path, name):
    # 休止案内は公開済みの HTML を正とする。代表者名の置換対象にしない。
    fp=os.path.join(OUT, path, 'index.html') if not str(path).endswith('.html') else os.path.join(OUT, path)
    if os.path.isfile(fp):
        if path=='rydeen/':
            patch_rydeen()
        return
    rel=relof(path)
    title=name+'は休止しています｜星心会'
    desc=name+'は休止しています。現在、利用の申し込みは受け付けていません。'
    o=head(rel,title,desc,path)
    o=o.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex">',1)
    if path=='rydeen/':
        o=o.replace('</head>','<style id="pause-note-css">'+PAUSE_NOTE_CSS+'</style></head>',1)
    o+=header(rel)
    note=rydeen_notice(rel) if path=='rydeen/' else ''
    o+=f'''<section class="hero short type" style="min-height:42svh"><div class="hin"><p class="en">PAUSED</p><h1 class="long">{esc(name)}は休止しています</h1>{note}
<p class="sub" style="max-width:28em;line-height:1.9;margin-top:16px">現在、この事業の利用申し込みは受け付けていません。</p>
<p class="sub" style="margin-top:18px"><a class="go" href="{rel}contact/">問合せフォーム</a></p>
<p class="sub"><a href="tel:0593150697">059-315-0697</a></p>
<p class="sub"><a href="{rel}">トップへ戻る</a></p></div></section>'''
    o+=footer(rel)
    write(path,o)

def _sct_parts(fragment):
    return [_re.sub(r'^-\s*','',p.strip()) for p in _re.split(r'<br\s*/?>', fragment or '') if p.strip()]
def _sct_bits(fragment):
    return ''.join(f'<p>{p}</p>' for p in _sct_parts(fragment))


def agent_consulting_page(d, rel, ld):
    """AIエージェントコンサル。AI道場 雷電庵スライド資料のテイストで組む「福祉事業所向け AIエージェント導入支援」。
    本文は _src/agent_consulting/main.html、専用CSSは _src/agent_consulting/page.css。画像は img/dojo/。"""
    base=os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_consulting')
    css=open(os.path.join(base,'page.css'),encoding='utf-8').read()
    main=open(os.path.join(base,'main.html'),encoding='utf-8').read()
    title='【全国対応】福祉事業所向け AIエージェント導入支援｜AIエージェントコンサル｜星心会'
    desc='日本全国へ出張・オンライン対応（月10社限定）。入力データが学習に使われない法人契約のAIエージェントを、事業所の既存PCでそのまま導入。現役の障害福祉法人が約60業務を自動化した仕組みと社内ルールづくりを支援。128,000円／245,000円／498,000円（税別・月額課金なし）。補助金相談可。'
    _plain=lambda v: html.unescape(_re.sub('<[^>]+>','',v)).strip()
    _plans=[(label,_plain(name)) for label,name in _re.findall(r'<p class="pn"><span class="pl">(梅|竹|松)</span>(.*?)</p>',main,_re.S)]
    assert [label for label,_ in _plans]==['梅','竹','松']
    _svc=dict(service_node(d,'business/agent-consulting/'),name='福祉事業所向け AIエージェント導入支援',description=desc,
        areaServed={'@type':'Country','name':'日本'},
        offers=[{'@type':'Offer','name':label+' '+name,'price':price,'priceCurrency':'JPY',
                 'description':'税別・既存PC対応・当法人への月額費用なし'} for (label,name),price in zip(_plans,[128000,245000,498000])])
    _faq_html=_re.search(r'<div class="dj-faq">(.*?)</div>',main,_re.S)
    _faq=[(_plain(q),_plain(a)) for q,a in _re.findall(r'<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>',_faq_html.group(1) if _faq_html else '',_re.S)]
    ld=[_svc]
    if _faq: ld.append(faq_ld(_faq))
    o=head(rel,title,desc,'business/agent-consulting/',ld,aud='partners')+header(rel)
    o=o.replace('family=Noto+Sans+JP:wght@400;500;600','family=Noto+Sans+JP:wght@400;500;700',1)
    o=o.replace('</head>','<style>\n'+css+'\n</style>\n</head>',1)
    o=_re.sub(r'<body class="([^"]*)">', lambda m: '<body class="'+join_cls(m.group(1).replace('sub-layout','').strip(),'dj-page')+'">', o, count=1)
    o+=main+footer(rel)
    write('business/agent-consulting/',o)
def sct_page(d, rel, ld):
    """実施者養成研修。相談のイラストと、その部屋の黄・赤で組む。"""
    style='''<style>
body.sct-page{background:#fff8ec;color:#241910}
body.sct-page .gh .logo,body.sct-page .gh .logo span{white-space:nowrap}
body.sct-page .gh .logo{flex:0 0 auto}
body.sct-page .fab{display:none}
.sct-stage{background:#f2cb4d;color:#241910}
.sct-split{max-width:1180px;margin:0 auto;padding:28px 32px 32px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);grid-template-areas:"copy fig" "main opt";column-gap:40px;row-gap:0;align-items:start}
.sct-copy{grid-area:copy;padding-bottom:20px}
.sct-open{margin:0 0 16px}
.sct-open span{display:inline-block;background:#b93812;color:#fff8ec;font-family:"Noto Sans JP","Inter",sans-serif;font-weight:700;font-size:clamp(1rem,2.2vw,1.18rem);letter-spacing:.22em;text-indent:.22em;line-height:1.2;padding:.48em 1.15em;box-shadow:inset 0 0 0 1px rgba(255,248,236,.45)}
.sct-kicker{margin:0 0 12px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-size:13px;font-weight:500;letter-spacing:.18em;color:#9a3412}
.sct h1{position:relative;margin:0;padding-left:22px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-weight:700;font-size:clamp(1.9rem,3.6vw,3.05rem);line-height:1.2;letter-spacing:.04em}
.sct h1::before{content:"";position:absolute;left:0;top:.32em;width:14px;height:14px;background:linear-gradient(#b93812,#b93812) center/14px 3px no-repeat,linear-gradient(#b93812,#b93812) center/3px 14px no-repeat}
.sct h1 .ln{display:block;white-space:nowrap}
.sct h1 .ln.sct-title-b{display:inline-block;margin-top:.12em;padding-bottom:.5em;background-image:radial-gradient(circle,#9a3412 2.2px,transparent 2.35px);background-size:9px 12px;background-repeat:repeat-x;background-position:left bottom}
.sct-lead{margin:16px 0 0;font-size:1.05rem;line-height:1.75;max-width:28em}
.sct-glance{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:18px 0 0}
.sct-glance div{background:rgba(255,248,236,.72);border-radius:10px;padding:10px 12px}
.sct-glance dt{font-size:12px;font-weight:700;letter-spacing:.08em;color:#9a3412}
.sct-glance dd{margin:4px 0 0;font-size:.95rem;line-height:1.65}
.sct-acts{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 0}
.sct-btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none;border:2px solid #241910}
.sct-btn-go{background:#241910;color:#fff8ec}
.sct-btn-talk{background:transparent;color:#241910}
.sct-quiet{margin:8px 0 0;font-size:13px;line-height:1.6}
.sct-quiet a{color:inherit;border-bottom:1px solid currentColor}
.sct-end{max-width:1080px;margin:0 auto;padding:8px 32px 72px}
.sct-end h2{margin:0 0 8px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-weight:700;font-size:clamp(1.5rem,3vw,2rem);letter-spacing:.06em}
.sct-end h2::before{content:"";display:block;width:2.4em;height:10px;margin:0 0 .35em;background-image:radial-gradient(circle,#b93812 2.1px,transparent 2.25px);background-size:8px 10px;background-repeat:repeat-x}
.sct-fig{grid-area:fig;margin:0}
.sct-fig img{display:block;width:100%;height:auto}
.sct-main{grid-area:main;padding:8px 0 4px}
.sct-opt{grid-area:opt;background:#b93812;color:#fff7ea;padding:22px 22px 24px}
.sct-rate-k{margin:0;font-size:13px;font-weight:700;letter-spacing:.12em}
.sct-main .sct-rate-k{color:#9a3412}
.sct-rate-n{margin:6px 0 0;font-weight:700;font-size:clamp(2.4rem,4.6vw,3.6rem);line-height:1;letter-spacing:-.03em}
.sct-rate-d{margin:12px 0 0;font-size:.98rem;line-height:1.7;max-width:36em}
.sct-go{display:inline-block;margin-top:14px;font-weight:700;border-bottom:2px solid currentColor;line-height:1.4}
.sct-nw{white-space:nowrap}
.sct-main .sct-go{color:#241910}
.sct-opt .sct-go{color:#fff7ea}
.sct-body{max-width:1080px;margin:0 auto;padding:40px 32px 88px}
.sct-body>.sct-sec:first-child{margin-top:0}
.sct-sec{margin-top:76px}
.sct-sec h2,.sct-follow h2{font-family:"Kaisei Decol","Noto Sans JP",serif;font-weight:700;letter-spacing:.08em}
.sct-sec h2{margin:0 0 14px;font-size:clamp(1.7rem,3vw,2.35rem);line-height:1.35}
.sct-sec h2::before,.sct-follow h2::before{content:"";display:block;width:2.4em;height:10px;margin:0 0 .35em;background-image:radial-gradient(circle,#b93812 2.1px,transparent 2.25px);background-size:8px 10px;background-repeat:repeat-x}
.sct-sec>.sct-leadish{margin:0 0 8px;color:#5c4a38}
.sct-item{display:grid;grid-template-columns:64px minmax(0,1fr);gap:4px 16px;margin-top:32px}
.sct-idx{margin:0;font-family:"Kaisei Decol","Noto Sans JP",serif;font-size:2.5rem;font-weight:700;line-height:.9;color:#b93812}
.sct-item h3{margin:6px 0 8px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-size:1.2rem;font-weight:700;line-height:1.5;letter-spacing:.04em}
.sct-item p,.sct-sec p,.sct-sec li{line-height:1.9}
.sct-item p,.sct-sec p{margin:0 0 .8em}
.sct-facts h3{margin:28px 0 6px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-size:1.12rem;font-weight:700;color:#9a3412;letter-spacing:.08em}
.sct-sec a{color:var(--hi);border-bottom:1px solid currentColor}
.sct-follow{background:#f2cb4d}
.sct-follow-in{max-width:1080px;margin:0 auto;padding:56px 32px 64px}
.sct-follow h2{margin:0 0 16px;font-size:clamp(1.7rem,3vw,2.35rem);line-height:1.35}
.sct-follow h3{margin:28px 0 8px;font-family:"Kaisei Decol","Noto Sans JP",serif;font-size:1.2rem;font-weight:700;letter-spacing:.04em;line-height:1.5}
.sct-follow p{margin:0 0 .85em;line-height:1.9}
.sct-follow a{color:#9a3412;font-weight:700;border-bottom:2px solid currentColor}
@media(max-width:700px){
 body.sct-page .gh{gap:8px;padding-left:12px;padding-right:12px}
 body.sct-page .gh .cta-btn{height:36px;padding:0 12px;font-size:13px}
 .sct-split{grid-template-columns:1fr;grid-template-areas:"copy" "fig" "main" "opt";padding:22px 20px 24px;row-gap:18px}
 .sct-copy{padding-bottom:0}
 .sct-body,.sct-follow-in{padding-left:20px;padding-right:20px}
 .sct-body{padding-top:40px}
 .sct-item{grid-template-columns:42px minmax(0,1fr);gap:2px 12px}
 .sct-idx{font-size:1.8rem}
 .sct h1{font-size:1.85rem;padding-left:18px}
 .sct h1::before{top:.28em;width:12px;height:12px;background:linear-gradient(#b93812,#b93812) center/12px 3px no-repeat,linear-gradient(#b93812,#b93812) center/3px 12px no-repeat}
 .sct-sec h2,.sct-follow h2{letter-spacing:.05em}
 .sct-follow h2{font-size:1.65rem}
 .sct-glance{grid-template-columns:1fr}
 .sct-acts{flex-direction:column}
 .sct-btn{width:100%}
 .sct-end{padding-left:20px;padding-right:20px}
}
</style>'''
    o=head(rel,d['title'],d['desc'],d['path'],ld,aud=d.get('body_aud'))+header(rel)
    o=o.replace('<body class="aud-partners">','<body class="aud-partners sct-page">',1)
    o=o.replace('<body>','<body class="sct-page">',1)
    o=o.replace('</head>','<link href="https://fonts.googleapis.com/css2?family=Kaisei+Decol:wght@500;700&display=swap" rel="stylesheet">'+style+'</head>',1)
    g=(d.get('gal') or [('sct_soudan','相談の様子のイラスト')])[0]
    acts=f'''<div class="sct-acts" data-track="sct"><a class="sct-btn sct-btn-go" href="https://training.psr-seishinkai.org/">申し込む</a><a class="sct-btn sct-btn-talk" href="{rel}contact/">問合せフォーム</a></div><p class="sct-quiet">電話 <a href="tel:0593150697">059-315-0697</a></p>'''
    glance='''<dl class="sct-glance"><div><dt>対象</dt><dd>歯科医師・看護師・精神保健福祉士・公認心理師</dd></div><div><dt>日程・形式</dt><dd>Google Meetのリアルタイム開催。3科目・合計5時間（科目1が2時間、科目2と科目3が各1.5時間）。開催日は申込ページの募集回です。定員はお問い合わせください。</dd></div><div><dt>費用</dt><dd>3科目一括 12,800円（税込）。科目1の免除が承認された場合は10,800円（税込）。</dd></div><div><dt>申し込み</dt><dd>申込ページでアカウントを作り、資格を確認し、開催回を選んで、Squareのカード決済をします。</dd></div></dl>'''
    subjects=''.join(f'<article class="sct-item"><p class="sct-idx">{i}</p><div><h3>{html.escape(n)}</h3>{_sct_bits(a)}</div></article>' for i,(n,s,a) in enumerate(d.get('what') or [],1))
    steps=''.join(f'<article class="sct-item"><p class="sct-idx">{i}</p><div><h3>{html.escape(t)}</h3>{_sct_bits(x)}</div></article>' for i,(en,t,x) in enumerate(d.get('flow') or [],1))
    facts=''.join(f'<h3>{html.escape(k)}</h3>{_sct_bits(v)}' for k,v in d.get('info') or [])
    faqs=''.join(f'<h3>{q}</h3>{_sct_bits(a)}' for q,a in d.get('faq') or [])
    follow=_re.sub(r'<br\s*/?>', '</p><p>', d.get('followup') or '')
    o+=f'''<main class="sct">
<section class="sct-stage"><div class="sct-split">
<div class="sct-copy">
<p class="sct-open"><span>1月開講</span></p>
<p class="sct-kicker">労働安全衛生法に基づく実施者養成研修</p>
<h1><span class="ln">ストレスチェック</span><span class="ln sct-title-b">実施者養成研修</span></h1>
<p class="sct-lead">{d.get("sub") or ""}</p>
{glance}{acts}
</div>
<figure class="sct-fig"><img src="{rel}img/{html.escape(g[0])}.jpg" alt="{html.escape(g[1])}" width="1024" height="572"></figure>
<div class="sct-main">
<p class="sct-rate-k">法定の養成研修</p>
<p class="sct-rate-n">12,800円</p>
<p class="sct-rate-d">税込・3科目一括・合計5時間。<br>Google Meetでリアルタイムに受講します。<br>科目1の免除が承認された場合は<span class="sct-nw">10,800円（税込）です。</span></p>
<p><a class="sct-go" href="https://training.psr-seishinkai.org/">申込ページへ</a></p>
</div>
<div class="sct-opt">
<p class="sct-rate-k">任意の実務研修</p>
<p class="sct-rate-n">30,000円</p>
<p class="sct-rate-d">個別・90分×2コマ（計3時間）。<br>法定の実施者養成研修とは別です。<br>資格の付与や、法定の修了にはあたりません。</p>
<p><a class="sct-go" href="#follow-up">内容を見る</a></p>
</div>
</div></section>
<div class="sct-body">
<section class="sct-sec" id="subjects"><h2>三つの科目</h2><p class="sct-leadish">科目は3つで、合計5時間です。</p>{subjects}</section>
<section class="sct-sec" id="apply"><h2>申し込みの流れ</h2>{steps}</section>
<section class="sct-sec sct-facts" id="facts"><h2>受講の条件</h2>{facts}</section>
<section class="sct-sec" id="faq"><h2>よくある質問</h2>{faqs}</section>
</div>
<section class="sct-follow" id="follow-up"><div class="sct-follow-in"><h2>個別フォローアップ研修</h2>{follow}</div></section>
<section class="sct-end" id="ask-end"><h2>申し込み・相談</h2><p>法定の養成研修は申込ページから進めます。内容の相談は相談ページ、または電話です。</p>{acts}</section>
</main>'''
    o+=footer(rel)
    write(d['path'], o)

def _ky_parts(fragment):
    return [p.strip() for p in _re.split(r'<br\s*/?>', fragment or '') if p.strip()]
def kokyu_letter():
    """会長の文。改行と署名の字は原稿のまま出す。"""
    fallback=('医療でも呼吸法を勧められることは多いですが、それを実践する人に出会ったことがありません。\n'
              'しかし数々のエビデンスが存在するように、呼吸法は確かに役立ちます。\n'
              '長年に渡ってメンタルと呼吸の関係について探求してきた講師が、誰でもできるやり方でお伝えします。\n'
              'あなたの大切なセルフケアになりますよう。\n'
              '\n'
              '星心会\u3000会長')
    text=fallback
    if CONTENT:
        f=_o.path.join(CONTENT,'kokyu.md')
        if _o.path.isfile(f):
            raw=open(f,encoding='utf-8').read().replace('\r\n','\n').replace('\r','\n')
            m=_re.search(r'(?m)^## 会長のことば[ \t]*\n(.*?)(?=^## |\Z)', raw, _re.S)
            if m and m.group(1).strip():
                text=m.group(1).strip('\n')
    lines=text.split('\n')
    sign=lines[-1]
    body='\n'.join(lines[:-1])
    return body, sign
def kokyu_page(d, rel, ld):
    """オンライン呼吸法教室。対象・日時・形式・料金・申込をカードで見せる。"""
    style='''<style>
body.kokyu-page{background:linear-gradient(180deg,#e7f7f4 0%,#eef6fb 42%,#fff4ea 100%)}
.ky{max-width:760px;margin:0 auto;padding:22px 16px 80px}
.ky-hero{position:relative;overflow:hidden;border-radius:22px;padding:28px 22px 26px;background:linear-gradient(125deg,#0f6e6b 0%,#2f8f9a 46%,#f0b27a 100%);color:#fff;box-shadow:0 16px 40px rgba(15,110,107,.22)}
.ky-hero h1{position:relative;z-index:1;margin:8px 0 0;font-size:clamp(1.55rem,5vw,2.15rem);font-weight:800;line-height:1.3;letter-spacing:.03em;color:#fff}
.ky-mark{display:block;width:74px;height:12px}
.ky-note{position:relative;z-index:1;margin:10px 0 0;font-size:12px;line-height:1.6;color:rgba(255,255,255,.88)}
.ky-ripples{position:absolute;right:-18px;top:-28px;width:210px;height:210px;pointer-events:none}
.ky-ring{fill:none;stroke:#fff;transform-origin:100px 100px;animation:ky-breathe 8s ease-in-out infinite}
.ky-ring.r2{animation-delay:-2.6s;stroke:#f6d7b8}
.ky-ring.r3{animation-delay:-5.2s;stroke:#b7efe4}
@keyframes ky-breathe{0%,100%{transform:scale(.82);opacity:.35}50%{transform:scale(1);opacity:.85}}
.ky-intro{display:flex;flex-direction:column;gap:14px;margin-top:18px}
.ky-photo{margin:0 auto;width:60%;max-width:220px}
.ky-photo img{display:block;width:100%;height:auto;border-radius:18px;box-shadow:0 14px 32px rgba(15,110,107,.16)}
.ky-photo figcaption{margin:8px 0 0;font-size:12px;line-height:1.5;text-align:center;color:#5c6f74}
.ky-letter{margin:0;padding:16px 16px 8px;background:rgba(255,255,255,.78);border:1px solid rgba(47,143,154,.18);border-radius:16px;font-size:1rem;line-height:1.85;white-space:pre-line;box-shadow:0 8px 24px rgba(15,110,107,.06)}
.ky-sign{margin:0;padding:0 16px 4px;text-align:right;font-size:1rem;line-height:1.85}
.ky-wave{display:block;width:100%;height:36px;margin:8px 0 0}
.ky-grid{display:grid;gap:12px;margin-top:8px}
.ky-card{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid rgba(47,143,154,.16);border-radius:16px;padding:12px 14px;box-shadow:0 8px 20px rgba(15,110,107,.05)}
.ky-card.wide{grid-column:auto}
.ky-ico{flex:0 0 36px;width:36px;height:36px;border-radius:12px;display:grid;place-items:center}
.ky-ico svg{width:22px;height:22px;display:block}
.ky-who .ky-ico{background:#d8f3ee;color:#0f6e6b}
.ky-when .ky-ico{background:#d7f0f8;color:#1d7f96}
.ky-how .ky-ico{background:#ffe8d2;color:#c56a2d}
.ky-fee .ky-ico{background:#d8f3ee;color:#0f6e6b}
.ky-ask .ky-ico{background:#ffe8d2;color:#c56a2d}
.ky-card dt{font-size:12px;font-weight:700;letter-spacing:.08em}
.ky-who dt{color:#0f6e6b}
.ky-when dt{color:#1d7f96}
.ky-how dt,.ky-ask dt{color:#c56a2d}
.ky-fee dt{color:#0f6e6b}
.ky-card dd{margin:4px 0 0;font-size:1rem;line-height:1.65;color:#1e293b}
.ky-card dd p{margin:0}
.ky-card dd p+p{margin-top:4px}
.ky-acts{display:flex;flex-direction:column;gap:8px;margin-top:10px}
.ky-acts a{display:flex;align-items:center;justify-content:center;min-height:48px;padding:10px 14px;border-radius:999px;font-weight:700;text-align:center}
.ky-go{background:linear-gradient(90deg,#0f6e6b,#2f8f9a);color:#fff}
.ky-tel{background:#fff;color:#0f6e6b;border:1.5px solid #f0b27a}
.ky-org{position:relative;overflow:hidden;margin-top:18px;padding:18px 16px 16px;border-radius:20px;background:linear-gradient(135deg,#fff7ee 0%,#e7f7fb 55%,#e5f6f1 100%);border:1px solid rgba(197,106,45,.28);box-shadow:0 12px 28px rgba(197,106,45,.12)}
.ky-org h2{margin:0;font-size:1.15rem;line-height:1.4;color:#0f6e6b}
.ky-org ul{margin:12px 0 0;padding:0;list-style:none}
.ky-org li{position:relative;margin:0 0 8px;padding-left:1.15em;line-height:1.65;color:#1e293b}
.ky-org li::before{content:"";position:absolute;left:0;top:.55em;width:8px;height:8px;border-radius:50%;background:linear-gradient(135deg,#0f6e6b,#f0b27a)}
.ky-org-go{display:flex;align-items:center;justify-content:center;min-height:48px;margin-top:12px;padding:10px 16px;border-radius:999px;background:linear-gradient(90deg,#b4531d,#d9783a);color:#fff;font-weight:700;text-align:center}
@media(min-width:700px){
 .ky{padding:32px 24px 88px}
 .ky-hero{padding:34px 32px 30px}
 .ky-intro{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);align-items:start;gap:18px}
 .ky-photo{width:100%;max-width:220px;margin:0}
 .ky-grid{grid-template-columns:1fr 1fr}
 .ky-card.wide{grid-column:1 / -1}
 .ky-acts{flex-direction:row}
 .ky-acts a{flex:1}
 .ky-org{padding:22px 22px 18px}
 .ky-org-go{max-width:280px}
}
@media(prefers-reduced-motion:reduce){
 .ky-ring{animation:none}
}
</style>'''
    info={k:v for k,v in (d.get('info') or [])}
    who=next((a for n,s,a in (d.get('what') or []) if '対象' in n), '')
    who_html=''.join(f'<p>{p}</p>' for p in _ky_parts(who))
    ICO={
     'who':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="12" r="7" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="12" r="10.2" fill="none" stroke="currentColor" stroke-width="1.1"/></svg>',
     'when':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 8v4.5l3 2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>',
     'how':'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="6" width="16" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M8 20h8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>',
     'fee':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="15" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>',
     'ask':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 16.5V7.5A2.5 2.5 0 017.5 5h9A2.5 2.5 0 0119 7.5v6A2.5 2.5 0 0116.5 16H9L5 19z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
    }
    TONE={'日時':'when','形式':'how','料金':'fee','申し込み':'ask'}
    def card(key, wide=False):
        if not info.get(key): return ''
        bits=''.join(f'<p>{p}</p>' for p in _ky_parts(info[key]))
        tone=TONE.get(key,'who')
        ico=ICO['ask' if key=='申し込み' else tone if tone in ICO else 'who']
        if key=='日時': ico=ICO['when']
        elif key=='形式': ico=ICO['how']
        elif key=='料金': ico=ICO['fee']
        return f'<div class="ky-card ky-{tone}{" wide" if wide else ""}"><span class="ky-ico">{ico}</span><div><dt>{html.escape(key)}</dt><dd>{bits}</dd></div></div>'
    note=''.join(_ky_parts(info.get('注意')))
    letter, sign=kokyu_letter()
    o=head(rel,d['title'],d['desc'],d['path'],ld,aud=d.get('body_aud'))+header(rel)
    o=o.replace('<body class="aud-self sub-layout">','<body class="aud-self kokyu-page sub-layout">',1)
    o=o.replace('<body class="aud-self">','<body class="aud-self kokyu-page">',1)
    o=o.replace('<body>','<body class="kokyu-page">',1)
    o=o.replace('</head>',style+'</head>',1)
    wave='''<svg class="ky-wave" viewBox="0 0 720 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0 24 C120 6 200 38 320 22 S520 6 720 26" fill="none" stroke="#2f8f9a" stroke-width="2.2"/><path d="M0 32 C140 14 240 42 380 28 S560 16 720 34" fill="none" stroke="#f0b27a" stroke-width="2"/></svg>'''
    ripples='''<svg class="ky-ripples" viewBox="0 0 200 200" aria-hidden="true"><circle class="ky-ring" cx="100" cy="100" r="26" stroke-width="1.4"/><circle class="ky-ring r2" cx="100" cy="100" r="48" stroke-width="1.3"/><circle class="ky-ring r3" cx="100" cy="100" r="72" stroke-width="1.2"/></svg>'''
    mark='''<svg class="ky-mark" viewBox="0 0 74 12" aria-hidden="true"><path d="M1 8c8-8 16 8 24 0s16 8 24 0 16 8 24 0" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>'''
    o+=f'''<main class="ky">
<section class="ky-hero">{ripples}{mark}
<h1>{html.escape(d["name"])}</h1>
{f'<p class="ky-note">{html.escape(note)}</p>' if note else ''}
</section>
<div class="ky-intro">
<figure class="ky-photo"><img src="{rel}img/kokyu-practice.jpg" alt="呼吸法の練習風景" width="960" height="1200" loading="lazy"><figcaption>練習のようす</figcaption></figure>
<div>
<div class="ky-letter">{html.escape(letter)}</div>
<p class="ky-sign">{html.escape(sign)}</p>
</div>
</div>
{wave}
<dl class="ky-grid">
<div class="ky-card ky-who wide"><span class="ky-ico">{ICO['who']}</span><div><dt>対象</dt><dd>{who_html}</dd></div></div>
{card('日時')}{card('形式')}{card('料金', True)}
<div class="ky-card ky-ask wide"><span class="ky-ico">{ICO['ask']}</span><div><dt>申し込み</dt><dd>{''.join(f'<p>{p}</p>' for p in _ky_parts(info.get('申し込み')))}
<div class="ky-acts"><a class="ky-go" href="{rel}contact/?service=kokyu">問合せフォーム</a><a class="ky-tel" href="tel:0593150697">電話 059-315-0697</a></div></dd></div></div>
</dl>
<section class="ky-org">
<h2>企業・団体の方へ</h2>
<ul>
<li>業務時間内の研修として導入できます（毎週火曜 9:30〜10:00・30分・Google Meet）。</li>
<li>障害者雇用で働く社員のセルフケアと、職場定着の支えになります。</li>
<li>社員の方は、職場や自宅からオンラインで参加できます。</li>
<li>料金と人数は、法人ご相談です。</li>
</ul>
<a class="ky-org-go" href="{rel}contact/?service=kokyu">企業として相談する</a>
</section>
</main>'''
    o+=footer(rel)
    write(d['path'], o)

LEO_IG_POST='https://www.instagram.com/p/Dfsq9UBFMva/'
LEO_THREAD_POST='https://www.threads.com/@psr_seishinkai/post/Dfrn9VHgTnI'
LEO_CONSULT_CSS='''
.leo-consult{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 4px;max-width:520px}
.leo-consult a{flex:1 1 40%;min-height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;font-weight:700;padding:10px 8px;font-size:15px}
.leo-consult .w{background:var(--hi,#2e7d32);color:#fff}
.leo-consult .o{background:#fff;color:#1e293b}
'''
LEO_EXTRA_CSS=LEO_CONSULT_CSS+'''.leo-days{max-width:880px;margin:0 auto;padding:28px 20px 8px}
.leo-days-grid{display:grid;grid-template-columns:minmax(0,400px);gap:20px;justify-content:center}
@media(min-width:800px){.leo-days-grid{grid-template-columns:repeat(2,minmax(0,400px))}}
.leo-days iframe,.leo-days .instagram-media{display:block;margin:0 auto!important;width:100%!important;max-width:400px!important;min-width:0!important}
.leo-days blockquote.text-post-media,.leo-days blockquote.text-post-media-registered{position:absolute!important;width:1px!important;height:1px!important;margin:0!important;padding:0!important;overflow:hidden!important;clip:rect(0,0,0,0)!important;border:0!important}
.leo-days-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;justify-content:center}
.leo-days-links a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 16px;border-radius:8px;background:#2e7d5b;color:#fff;font-weight:700}
.leo-soudan{margin:0 0 56px}
.leo-soudan-lead{font-size:15.5px;line-height:1.85;color:var(--leo-ink);margin:0 0 12px}
.leo-soudan-tel{margin:0 0 18px}
.leo-soudan-tel a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 18px;border-radius:12px;background:#fff;border:2px solid var(--leo-green);color:var(--leo-green);font-weight:800;font-size:18px}
.leo-soudan-flyer{margin:0;max-width:360px}
.leo-soudan-flyer img{display:block;width:100%;height:auto;border-radius:16px;border:1px solid var(--leo-line);box-shadow:var(--leo-shadow)}
.leo-soudan-flyer figcaption{margin:12px 0 0}
.leo-soudan-flyer figcaption a{font-weight:700;color:var(--leo-green);font-size:14.5px}
.leo-facts{max-width:720px;margin:0 auto;padding:8px 20px 48px}
.leo-facts .leo-info-card{margin-bottom:20px}
.leo-faq-link{text-align:center;margin:0}
.leo-maps-reviews{text-align:center;margin:0 0 12px;font-size:14.5px;line-height:1.8}
.leo-faq-link a,.leo-maps-reviews a{color:var(--leo-green);font-weight:700}
'''
def leo_consult_html(rel):
    return f'<div class="leo-consult" id="leo-consult" data-track="leo"><a class="o" href="tel:07069670011">電話</a><a class="w" href="{rel}contact/">問合せフォーム</a></div>'
def leo_days_html():
    ig='<blockquote class="instagram-media" data-instgrm-permalink="%s" data-instgrm-version="14"><a href="%s" target="_blank" rel="noopener">Instagramでこの投稿を見る</a></blockquote>'%(LEO_IG_POST,LEO_IG_POST)
    th='<blockquote class="text-post-media" data-text-post-permalink="%s" data-text-post-version="0"><a href="%s" target="_blank" rel="noopener">Threadsでこの投稿を見る</a></blockquote>'%(LEO_THREAD_POST,LEO_THREAD_POST)
    script='''<script>
(function(){
  var root=document.getElementById("leo-days");
  if(!root) return;
  function load(){
    if(document.querySelector("script[data-leo-embed]")) return;
    ["//www.instagram.com/embed.js","https://www.threads.com/embed.js"].forEach(function(src){
      var s=document.createElement("script");
      s.async=true;
      s.src=src;
      s.setAttribute("data-leo-embed","1");
      document.body.appendChild(s);
    });
  }
  if(!("IntersectionObserver" in window)){load();return;}
  var io=new IntersectionObserver(function(es){
    for(var i=0;i<es.length;i++){if(es[i].isIntersecting){load();io.disconnect();return;}}
  },{rootMargin:"240px 0px"});
  io.observe(root);
})();
</script>'''
    return '<section class="leo-days" id="leo-days"><div class="leo-sec-head"><span class="en">DAILY</span><h2>日々の様子</h2></div><div class="leo-days-grid">'+ig+th+'</div><div class="leo-days-links" data-track="leo-sns"><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener">インスタグラムで見る</a><a href="https://www.threads.com/@psr_seishinkai" target="_blank" rel="noopener">Threadsで見る</a></div></section>\n'+script
def leo_soudan_html(rel):
    return (
        '<section class="leo-soudan" id="leo-soudan">\n'
        '  <div class="leo-sec-head">\n'
        '    <span class="en">FREE CONSULT</span>\n'
        '    <h2>発達のお悩み相談（無料）</h2>\n'
        '  </div>\n'
        '  <p class="leo-soudan-lead">月曜・金曜 13:00〜14:00。相談無料。診断の有無は問いません。</p>\n'
        '  <p class="leo-soudan-tel"><a href="tel:070-6967-0011">070-6967-0011</a></p>\n'
        '  <figure class="leo-soudan-flyer">\n'
        f'    <a href="{rel}img/leo-soudan-flyer.pdf">\n'
        f'      <img src="{rel}img/leo-soudan-flyer.jpg" alt="児童発達支援レオの発達のお悩み相談チラシ。月曜・金曜 13時から14時、相談無料。" width="794" height="1123" loading="lazy">\n'
        '    </a>\n'
        f'    <figcaption><a href="{rel}img/leo-soudan-flyer.pdf">チラシをダウンロード（PDF）</a></figcaption>\n'
        '  </figure>\n'
        '</section>'
    )
def patch_preserved_leo():
    """手置きの /leo/ に、相談ボタン・相談チラシ・日々の様子を足す。再ビルドしても二重にはしない。"""
    fp=_o.path.join(OUT,'leo','index.html')
    html=open(fp,encoding='utf-8').read()
    orig=html
    is_tsumiki='/* managed by leo-tsumiki theme */' in html
    if not is_tsumiki:
        style='<style id="leo-extra-css">'+LEO_EXTRA_CSS+'</style>'
        if 'id="leo-extra-css"' in html:
            html=_re.sub(r'<style id="leo-extra-css">.*?</style>', style, html, count=1, flags=_re.S)
        else:
            html=html.replace('</head>', style+'</head>', 1)
    if 'id="leo-consult"' not in html:
        needle='<p class="leo-lead">情緒を整え、落ち着きを取り戻すことを目指します</p>'
        if needle not in html: raise SystemExit('leo consult anchor missing')
        html=html.replace(needle, needle+leo_consult_html('../'), 1)
    days=leo_days_html().rstrip('\n')
    pat=r'<section class="leo-days" id="leo-days">[\s\S]*?</section>\s*<script>[\s\S]*?</script>'
    if _re.search(pat, html):
        html=_re.sub(pat, days, html, count=1)
    elif '</main>' not in html:
        raise SystemExit('leo main missing')
    else:
        html=html.replace('</main>', '</main>\n'+days, 1)
    if not is_tsumiki:
        soudan=leo_soudan_html('../')
        spat=r'<section class="leo-soudan" id="leo-soudan">[\s\S]*?</section>'
        if _re.search(spat, html):
            html=_re.sub(spat, soudan, html, count=1)
        else:
            anchor=_re.search(r'<div class="leo-sub-programs">[\s\S]*?</div>\s*', html)
            if anchor:
                html=html[:anchor.end()]+'\n'+soudan+'\n'+html[anchor.end():]
    html=leo_llmo.replace_jsonld(html)
    html=html.replace('発達が気になる満1歳から18歳までが対象です。', '発達が気になる2歳から18歳までが対象です。')
    html=html.replace('対象：1歳〜18歳', '対象：2歳〜18歳')
    if html!=orig:
        open(fp,'w',encoding='utf-8').write(html)

def service_page(d):
    path=d['path']
    if path=='suishodama/':
        write_paused(path,'水晶玉'); return
    if path=='rydeen/':
        write_paused(path,'RYDEEN（ライディーン）'); return
    if path=='leo/' and os.path.isfile(os.path.join(OUT,'leo','index.html')):
        patch_preserved_leo(); return
    if path=='leo/assessment/' and os.path.isfile(os.path.join(OUT,'leo','assessment','index.html')): return
    if path=='chamu/' and os.path.isfile(os.path.join(OUT,'chamu','index.html')): return
    if path in DOCMETA and DOCMETA[path][0]: d['name']=DOCMETA[path][0]
    if under_construction(path):
        construction_page(path, d.get('name')); return
    rel=relof(path); d['_old']=path in OLD; ovr=False
    cf=CONTENT and _o.path.join(CONTENT,CI.slug(path)+'.md')
    if cf and _o.path.exists(cf) and not DUMP:
        r=CI.parse_page(open(cf,errors='ignore').read(),d,ph); ovr=True
        if 'old' in r: OLD[path]=r.pop('old')
        d.update(r)
    if path in DOCMETA:
        h1,first=DOCMETA[path]
        d['name']=h1
        d.pop('_pre','')
        if not d.get('keep_desc'):
            d['title']=h1+'｜星心会'
            if first: d['desc']=first
        d['rel']=[(SV[k][1] if (k:=next((x[0] for x in SVCS if x[2]==u),None)) else n,u) for n,u in d.get('rel',[])]
    apply_page_misc(d)
    # 検索用の title / description。本文の見出し（name）は変えない。原稿の先頭文で上書きされたあとに戻す。
    if path in SEO:
        d['title'], d['desc']=SEO[path]
    slug=aud_slug(path, d.get('body_aud'))
    if slug: d['body_aud']=slug
    global CUR; CUR=d
    if path in CP and not ovr:
        have=' '.join(q for q,a in d['faq'])
        add=[(q,a.format(what=__import__('re').sub('<[^>]+>','',d['sub']))) for q,a in COMMON if (q.startswith('診断') or q[:4] not in have and not (path=='chamu/' and q.startswith('家族に'))) and not (path=='leo/' and q.startswith('家族')) and not (q.startswith('いくら') and ('費用' in have or '料金' in have or path in ('ryozanpaku/','chamu/')))]
        d['faq']=add+[f for f in d['faq'] if not f[0].startswith('診断がなくても')]
    if DUMP: _o.makedirs(DUMP,exist_ok=True); open(_o.path.join(DUMP,CI.slug(path)+'.md'),'w').write(CI.page_md(d,OLD.get(path)))
    _svc=service_node(d,path)
    if path=='ryozanpaku/':
        _svc['serviceType']='一般の賃貸住居'
        ld=[residence_node(d,path),_svc,faq_ld(d['faq'])]
    else:
        ld=[_svc,faq_ld(d['faq'])]
    if path=='kokyu/':
        kokyu_page(d, rel, [service_node(d,path)]); return
    if path=='business/stress-check-training/':
        sct_page(d, rel, ld); return
    if path=='business/agent-consulting/':
        agent_consulting_page(d, rel, ld); return
    if path=='chamu/':
        # 茶夢は承認済みの手置き HTML を正とする
        if os.path.isfile(os.path.join(OUT,'chamu','index.html')): return
        chamu_page(d,rel,ld); return
    if path=='kintoun/':
        kintoun_page(d,rel,ld); return
    o=head(rel,d['title'],d['desc'],path,ld,aud=d.get('body_aud'))+header(rel)
    if path=='leo/':
        # 案02「見開き絵本」。共通ヘッダー／フッターはそのまま。FAQの見えるUIは出さない。
        # leo-book は残し、対象者クラスは後ろに足す。
        def _leo_body(m):
            return '<body class="'+join_cls('leo-book', m.group(1))+'">\n<a class="skip" href="#book">本文へ</a>'
        if '<body class="' in o:
            o=_re.sub(r'<body class="([^"]*)">', _leo_body, o, count=1)
        else:
            o=o.replace('<body>','<body class="leo-book">\n<a class="skip" href="#book">本文へ</a>',1)
        o=o.replace('</head>','<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;700;900&display=swap" rel="stylesheet">\n<link rel="stylesheet" href="'+rel+'assets/leo.css?v=20261031b">\n<style id="leo-extra-css">'+LEO_EXTRA_CSS+'</style></head>',1)
        o+=leo_book_html(d,rel)+footer(rel); write(path,o); return
    if path=='leo/assessment/':
        o=o.replace('</head>','<style>.assess-plain{min-height:0;background:#f8fafc;color:#1e293b}.assess-plain::after{content:none}.assess-plain .en{color:#2e7d32}.assess-plain h1{color:#1e293b!important}.assess-plain .copy,.assess-plain .sub,.assess-plain .acc{color:#334155}</style></head>',1)
        o+='<section class="hero short assess-plain">'
    elif d.get('ink'):
        o+=f'<section class="hero type"><div class="bg" style="background:#fff"></div>'
    elif d.get('photo'):
        ryo=' ryo-hero' if path=='ryozanpaku/' else ''
        o+=f'<section class="hero{ryo}{" short" if d.get("short") else ""}"><div class="bg" style="background-image:url({rel}img/{d["photo"]}.jpg);background-position:{d.get("pos","50% 50%")}"></div>'
    else:
        o+=f'<section class="hero type{" short" if d.get("short") else ""}"><div class="big">{d["big"]}</div>'
    mark=f'<img class="mark" src="{rel}img/{d["mark"]}" alt="">' if d.get('mark') else ''
    ryo_top=''
    pt_consult=''
    if path=='ryozanpaku/':
        o=o.replace('</head>','''<style>
.hero.ryo-hero{min-height:auto;overflow:visible}
.hero.ryo-hero::after{background:linear-gradient(180deg,rgba(15,23,42,.62) 0%,rgba(15,23,42,.55) 55%,rgba(15,23,42,.28) 100%)}
.hero.ryo-hero .hin{padding-top:28px}
.hero.ryo-hero .hin .en{display:inline-block;color:#dcfce7;background:rgba(15,23,42,.72);border-radius:999px;padding:4px 12px;font-size:13px;font-weight:700;letter-spacing:.16em}
.hero.ryo-hero .hin h1,.hero.ryo-hero .hin h1.deco{color:#fff!important;font-size:clamp(42px,8.2vw,72px)!important;font-weight:900!important;line-height:1.1!important;margin:12px 0 6px!important;text-shadow:0 2px 10px rgba(0,0,0,.55)}
.hero.ryo-hero .hin h1 .ryo-name{display:inline-block;background:rgba(15,23,42,.78);padding:2px 14px 8px;border-bottom:6px solid #2e7d32;letter-spacing:.08em}
.hero.ryo-hero .hin h1 .ryo-yomi{display:block;margin-top:8px;font-size:.34em;font-weight:600;letter-spacing:.16em;color:#e2e8f0;text-shadow:0 1px 4px rgba(0,0,0,.7)}
.hero.ryo-hero .copy{font-size:clamp(16px,2.2vw,20px);font-weight:500;line-height:1.55;margin-top:12px;color:#e2e8f0;text-shadow:0 1px 4px rgba(0,0,0,.65)}
.hero.ryo-hero .sub{font-size:14px;font-weight:400;color:#e2e8f0;text-shadow:0 1px 3px rgba(0,0,0,.65)}
.hero.ryo-hero .copy.ryo-catch{display:inline-block;width:fit-content;max-width:100%;margin:14px 0 0;padding:0 0 0 12px;box-sizing:border-box;background:none;border:0;border-left:2px solid #fbbf24;color:#fff;font-family:"Noto Serif JP",serif;font-weight:600;line-height:1.65;letter-spacing:.06em;text-shadow:0 1px 2px rgba(0,0,0,.92),0 2px 8px rgba(0,0,0,.78),0 0 18px rgba(0,0,0,.55)}
.hero.ryo-hero .ryo-catch-main{display:block;font-size:clamp(16px,2.2vw,22px);font-weight:600}
.hero.ryo-hero .ryo-catch-nowrap{white-space:nowrap}
.hero.ryo-hero .ryo-catch-sub{display:inline-block;position:relative;margin-top:8px;padding:0 .04em .12em;font-size:clamp(15px,2vw,20px);letter-spacing:.12em;color:#fff;font-weight:600}
.hero.ryo-hero .ryo-catch-sub::after{content:'';position:absolute;left:0;right:0;bottom:.06em;height:3px;background:#f59e0b;border-radius:1px 2px 2px 1px;transform:skewX(-10deg);opacity:.92;pointer-events:none}
.ryo-vac{margin-top:16px;background:rgba(255,255,255,.96);color:#1e293b;border-radius:12px;padding:14px 16px;max-width:560px}
.ryo-badge{display:inline-block;background:#c2410c;color:#fff;font-weight:800;letter-spacing:.08em;border-radius:999px;padding:8px 18px;font-size:20px;line-height:1.35;box-shadow:0 2px 0 #7c2d12}
.ryo-vac .ryo-lead{margin:8px 0 0;font-size:15px;font-weight:700}
.ryo-vac .row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.ryo-vac .row a{flex:1 1 40%;min-height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;font-weight:700;padding:10px 8px}
.ryo-vac .w{background:var(--hi,#2e7d32);color:#fff}
.ryo-vac .o{background:#fff;border:1px solid #e2e8f0;color:#1e293b}
.cta .ryo-badge{margin:8px 0 0}
</style></head>''',1)
        ryo_top=f'''<div class="ryo-vac" data-track="ryozanpaku"><p class="ryo-badge">空室 残りわずか</p><p class="ryo-lead">見学・入居のご相談を受け付けています</p><div class="row"><a class="o" href="tel:0593150697">電話</a><a class="w" href="{rel}contact/">問合せフォーム</a></div></div>'''
    if path=='leo/parent-training/':
        o=o.replace('</head>','<style id="leo-consult-css">'+LEO_CONSULT_CSS+'</style></head>',1)
        pt_consult=leo_consult_html(rel)
    shown=d["name"].replace("ストレスチェック実施者","ストレスチェック<wbr>実施者<wbr>").replace("<wbr>養成研修","養成<wbr>研修") if d.get("deco") else d["name"]
    if path=='ryozanpaku/' and '（' in shown:
        nm,yomi=shown.split('（',1)
        shown=f'<span class="ryo-name">{nm}</span><span class="ryo-yomi">（{yomi}</span>'
    h1_cls=(('long' if len(d["name"])>5 else '')+(' deco' if d.get('deco') else '')).strip()
    o+=f'''<div class="hin">{mark}{f'<img class="plogo" src="{rel}img/{d["logo"]}" alt="RYDEEN ロゴ" width="120" height="120">' if d.get('logo') else ''}<p class="en">{d["en"]}</p><h1 class="{h1_cls}">{shown}</h1>{f'<p class="svc">{d["cat"]}</p>' if d.get("cat") and path!='ryozanpaku/' else ''}
<p class="copy">{''.join(f"<span>{x}</span>" for x in d["copy"])}</p><p class="sub">{d["sub"]}</p>{d.get("badge","")}{ryo_top}{pt_consult}{f'<a class="go" href="#what">{d["go"]}</a>' if d.get("go") else ''}</div>
<p class="acc">{d["acc"]}</p></section>'''
    if path in OLD:
        if d.get('gal'): o+=(f'<div style="max-width:1040px;margin:0 auto;padding:24px 24px 56px"><img src="{rel}img/{d["gal"][0][0]}.jpg" alt="{esc(d["gal"][0][1])}" loading="lazy" style="display:block;width:100%;max-width:1040px;height:auto;margin:0 auto"></div>' if len(d['gal'])==1 else '<div class="gal">'+''.join(f'<img src="{rel}img/{g}.jpg" alt="{esc(a)}" loading="lazy">' for g,a in d['gal'])+'</div>')
        o+=old_html(OLD[path],rel)
        if d.get('extra'): o+=d['extra'](rel)
    else:
        chips=''.join(f'<button data-a="{esc(a.replace('<br>','\n'))}">{n}{f"<small>{s}</small>" if s else ""}</button>' for n,s,a in d['what'])
        o+=f'''<div class="dark"><section class="blk wide" id="what"><div class="h"><span class="en">WHAT</span><h2>{_re.sub(r"[0-9０-９]+つの",f"{len(d.get('what') or [])}つの",d["what_h"],count=1) if d.get("what") else d["what_h"]}</h2><p>{html.escape(CHROME.get('what_hint') or '押すと内容が表示されます。')}</p></div>
    <div>{f'<p class="intro" style="margin:0 0 1.2em;font-size:1.05rem;line-height:1.9">{d["what_intro"]}</p>' if d.get("what_intro") else ""}<div class="chips">{chips}</div><p class="ans" style="white-space:pre-line">{html.escape(CHROME.get('what_hint') or '押すと内容が表示されます。')}</p></div></section></div>'''
        if d.get('gal'): o+=(f'<div style="max-width:1040px;margin:0 auto;padding:24px 24px 56px"><img src="{rel}img/{d["gal"][0][0]}.jpg" alt="{esc(d["gal"][0][1])}" loading="lazy" style="display:block;width:100%;max-width:1040px;height:auto;margin:0 auto"></div>' if len(d['gal'])==1 else '<div class="gal">'+''.join(f'<img src="{rel}img/{g}.jpg" alt="{esc(a)}" loading="lazy">' for g,a in d['gal'])+'</div>')
        if d.get('extra'): o+=d['extra'](rel)
        o+=f'''<section class="blk" id="flow"><div class="h"><span class="en">PROCESS</span><h2>進め方</h2><p>{html.escape(CHROME.get('flow_hint') or 'ボタンで一段ずつ進みます。')}</p></div>
    <div class="steps" data-cta="#contact"><script type="application/json">{json.dumps(d["flow"],ensure_ascii=False)}</script><div class="sbar"></div>
    <div class="card"><div class="num"></div><div class="k"></div><h3></h3><p></p><div class="ctl"><button class="ghost prev">{html.escape(CHROME.get('prev') or 'もどる')}</button><button class="btn next">{html.escape(CHROME.get('next') or '次へ')}</button></div></div></div></section>'''
    if d.get('voice'):
        _v=d['voice']; _by=_v[-1] if _v and _v[-1].lstrip('<p>').startswith('—') else ''; _q=_v[:-1] if _by else _v
        o+='<section class="blk wide" id="voice"><div class="h"><span class="en">VOICE</span><h2>保護者の声</h2></div><blockquote style="margin:0;padding:0 0 0 1.2em;border-left:3px solid currentColor;line-height:1.9">'+''.join(f'<div style="margin:0 0 1em">{x}</div>' for x in _q)+(f'<div style="opacity:.7;font-size:14px">{_by}</div>' if _by else '')+'</blockquote></section>'
    _bt=lambda h:_re.sub(r'\s|　','',_re.sub('<[^>]+>','',h))
    B=_bt(o.split('<p class="acc">')[1].split('</section>',1)[1]) if '<p class="acc">' in o else ''
    def _dup(v):
        t=_bt(v.replace('<br>',''))
        if len(t)>=4 and t in B: return True
        m=_re.search(r'([^\s　、（(]+駅).*?(徒歩\d+分)',t)
        if m and m.group(1).replace('三岐線','') in B and _re.search(_re.escape(m.group(1).replace('三岐線',''))+r'.{0,4}'+m.group(2),B): return True
        return False
    if path in OLD and d['info']:
        _n=[(k,v) for k,v in d['info'] if not _dup(v)]
        if len(_n)<len(d['info']): DUPLOG.append((path,'info',[k for k,v in d['info'] if (k,v) not in _n])); d['info']=_n
    if d['info']:
        def _dd(k,v):
            st=d.get('staff')
            if st and k=='担当' and st['name'] in v:
                n=esc(st['name'])
                return f'<dd class="who"><img src="{rel}img/{st["img"]}" alt="{n}" width="640" height="640"><span class="cap">{n}</span><span class="bio">{v}</span></dd>'
            return f'<dd>{v}</dd>'
        o+='<section class="blk wide" id="info"><div class="h"><span class="en">INFORMATION</span><h2>'+(d.get("info_h") or "対象・費用・場所")+'</h2></div><dl class="info">'+''.join(f'<dt>{k}</dt>{_dd(k,v)}' for k,v in d['info'])+'</dl></section>'
    if SHOW_FAQ: o+='<section class="blk wide" id="faq" style="padding-top:0"><div class="h"><span class="en">FAQ</span><h2>よくある質問</h2></div><div>'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in d['faq'])+'</div></section>'
    if d.get('followup'):
        o+=f'''<section class="blk wide" id="follow-up"><div class="h"><span class="en">FOLLOW-UP</span><h2>個別フォローアップ研修</h2></div><div class="prose" style="font-size:15px;line-height:1.9">{d["followup"]}</div></section>'''
    o+='<div class="rel"><span class="en">RELATED</span><div class="two">'+''.join(f'<a class="btn" style="text-align:center;letter-spacing:.1em" href="{rel}{u}">{n} →</a>' for n,u in d['rel'])+'</div></div>'
    tel=d.get('tel',TEL); form=f'{rel}contact/'
    B=_bt(o.split('<p class="acc">')[1].split('</section>',1)[1].split('class="rel"')[0]) if '<p class="acc">' in o else ''
    if d.get('acc'):
        _ap=d['acc'].split('／'); _keep=[x for x in _ap if not _dup(x)]
        if len(_keep)<len(_ap):
            DUPLOG.append((path,'acc',[x for x in _ap if x not in _keep]))
            o=o.replace(f'<p class="acc">{d["acc"]}</p>',f'<p class="acc">{"／".join(_keep)}</p>' if _keep else '',1)
    _tdup=path in OLD and _bt(tel) in B
    if _tdup: DUPLOG.append((path,'tel',[tel]))
    cm=f'<img class="mark" src="{rel}img/{d["mark"]}" alt="">' if d.get('mark') else ''
    ryo_cta='<p class="ryo-badge">空室 残りわずか</p>' if path=='ryozanpaku/' else ''
    o+=f'''<section class="cta" id="contact">{cm}<p class="en" style="color:var(--hi)">CONTACT</p><h2>{d.get("cta_h","相談する")}</h2>{ryo_cta}
<div class="row"><a class="o" href="tel:{tel.replace("-","")}">{html.escape(CHROME.get('tel_label') or '電話')}</a><a class="w" href="{form}">{html.escape(CHROME.get('line_label') or '問合せフォーム')}</a></div>{'' if _tdup else f'<a class="tnum" href="tel:{tel.replace("-","")}">{tel}</a>'}{d.get("cta_note","")}</section>'''
    o+=footer(rel); write(path,o)

def simple_page(path,title,desc,h1,en,body,photo=None,ld=None,sub='',hero_min=None,fab_href=None,hero_extra_class=''):
    rel=relof(path); o=head(rel,title,desc,path,ld)+header(rel)
    bg=f'<div class="bg" style="background-image:url({rel}img/{photo}.jpg)"></div>' if photo else f'<div class="big">{en.split()[0][:2]}</div>'
    min_h = hero_min if hero_min is not None else ("46svh" if photo else "34svh")
    extra = f' {hero_extra_class}' if hero_extra_class else ''
    o+=f'<section class="hero short{"" if photo else " type"}{extra}" style="min-height:{min_h}">{bg}<div class="hin"><p class="en">{en}</p><h1 class="long">{h1}</h1>{f"<p class=sub>{sub}</p>" if sub else ""}</div></section>'
    o+=body(rel)+footer(rel, fab_href=fab_href); write(path,o)

ACC='四日市市山城町／三岐線 山城駅から徒歩5分／名古屋西ICから車で約30分'
ACC2='四日市市あさけが丘／三岐線 山城駅から徒歩12分／名古屋西ICから車で約30分'
YAMA={"@type":"PostalAddress","postalCode":"512-8048","addressCountry":"JP","addressRegion":"三重県","addressLocality":"四日市市","streetAddress":"山城町59-4"}
ASAKE={"@type":"PostalAddress","postalCode":"512-8055","addressCountry":"JP","addressRegion":"三重県","addressLocality":"四日市市","streetAddress":"あさけが丘2-1-42"}
PLACE_Y='三重県四日市市山城町59-4<br>三岐線 山城駅から徒歩5分<br>名古屋西ICから車で約30分／四日市駅から三岐バス「団地下」'
PLACE_A='三重県四日市市あさけが丘2-1-42<br>三岐線 山城駅から徒歩12分<br>名古屋西ICから車で約30分'
NAGOYA=('名古屋在住でも利用できますか？','相談はできます。居住地によって使える制度が異なるため、初回連絡時に確認し、手続きはこちらで進めます。')

PAGES=[]
def _slot(name):
    return ((CUR or {}).get('_slots') or {}).get(name) or {}
def _slines(b):
    return [x.strip() for x in (b or {}).get('lines') or [] if x and str(x).strip()]
def _soft(s):
    return html.escape(s or '').replace('&lt;br&gt;','<br>').replace('&lt;br/&gt;','<br>')
def partners(rel):
    b=_slot('partners'); lines=_slines(b)
    h=_soft(b.get('title') or '企業・支援機関の方へ')
    p=_soft(lines[0]) if lines else '企業、JEED（高齢・障害・求職者雇用支援機構）、ハローワーク、労働局の方へ。'
    if b.get('h4'):
        ul='<ul class="lst">'+''.join(f'<li><b>{_soft(t)}</b>{_soft(" ".join(ls))}</li>' for t,ls in b['h4'])+'</ul>'
    else:
        ul=f'''<ul class="lst"><li><b>働きながら暮らせる住まい</b>メンタルピアレジデンス・梁山泊は、一般の賃貸住居で、居宅介護を利用できます。現在、入居者のうち3人が障害者枠で一般就労しています。家賃は月8万円で、朝夕食事付きです。</li>
<li><b>紹介・連携の窓口</b>入居の紹介、職場との情報共有の方法は、星心会本部が一本で受けます。本人の同意を前提に進めます。</li>
<li><b>雇用定着サポートと組み合わせて</b>専任担当による<a href="{rel}business/employment/" style="display:inline;color:var(--hi)">雇用定着サポート</a>と住まいを組み合わせて提供できます。</li></ul>'''
    return f'''<section class="blk wide" id="partners"><div class="h"><span class="en">FOR PARTNERS</span><h2>{h}</h2><p>{p}</p></div><div>
{ul}
<div class="cta" style="padding:28px 20px;margin-top:22px;text-align:left"><p class="en" style="color:var(--hi)">CONTACT</p><p style="margin:6px 0 14px">紹介・連携の問い合わせ</p><div class="row" style="margin:0;max-width:none"><a class="o" href="tel:0593150697" style="text-align:center">電話 059-315-0697</a><a class="w" href="{rel}contact/" style="text-align:center">問合せフォーム</a></div></div></div></section>'''
AUD_P=[{"@type":"Audience","audienceType":"企業の人事・雇用担当"},{"@type":"Audience","audienceType":"JEED（高齢・障害・求職者雇用支援機構）"},{"@type":"Audience","audienceType":"ハローワーク"},{"@type":"Audience","audienceType":"労働局"},{"@type":"Audience","audienceType":"働き続けたい社会人・親元を出たい人"},{"@type":"Audience","audienceType":"障害者雇用で働いている方"},{"@type":"Audience","audienceType":"障害者雇用での就職を目指す方"},{"@type":"Audience","audienceType":"精神障害のある人で、働き続けたい方"}]
TEJUN='書類と手続きはこちらで進めます。'
OLD={}
OLD['ryozanpaku/']=[('h','サポート内容'),('dl',[('ご相談','まずは今のお気持ちや不安をお伺いします'),('住まい探し','一人暮らしの準備と住まいの確保'),('生活サポート','ヘルパーによる日常の支援'),('居場所づくり','日中に安心して過ごせる場所などのご案内')]),
('h','費用・住まいについての安心ポイント'),('dl',[('公的制度の活用','公的制度を利用し、自己負担を大きく抑えます。'),('各種申請の相談','お金に関する各種申請のご相談も承ります。'),('住まいの紹介','面談後に一人暮らしが可能と判断された方には、格安物件をご案内します。')]),
('p','「まだ決める段階じゃない…」という方も大歓迎です。<br>専門の相談員がご対応します。'),
('note','メンタルピアレジデンス・梁山泊は、一般の賃貸住居で、居宅介護を利用できます。家賃は月8万円で、朝夕食事付きです。')]
OLD['kintoun/']=[('h','アウトリーチってなに？'),('p','「困っているのに、自分から相談できない人」のところへ、私たちから積極的に関わっていくことです。'),('p','特に、精神的な不調から外に出にくくなっている人。いわゆる「ひきこもり」の状態にある人や、そのご家族。'),('p','「誰にも会いたくない」「窓口に行く気力がない」そんなときでも、こちらから手を差し伸べます。'),
('h','私たちが大切にしていること'),('p','相談の窓口と訪問の支援を一緒に運営しています。'),('ul',['まずは話を聞くことから始める','無理に外に出そうとしない','「誰かが気にかけてくれている」と感じてもらえる関係をつくる']),('p','「利用するかわからない」という段階でも大丈夫です。'),
('h','費用の心配も少なくできます'),('p','公的制度を利用すると、自己負担を大きく抑えることができます。<br>（所得に応じて負担上限が設定されており、多くの方が無料または低額で利用されています）<br>まずは制度の説明からでも構いません。'),
('h','こんなときにご相談ください'),('ul',['家族が長く家から出られなくなっている','精神的な不調で、相談に行けない','どこに相談していいかわからない','費用が心配でサービスをためらっている']),('p','まずはお話だけでも大丈夫です。'),('h','スタッフ'),('p','精神保健福祉士など有資格者がご対応いたします')]
OLD['chamu/']=[('note','統合失調症・自閉症の方のための日中の居場所です。'),('h','社会参加への第一歩はこちらからどうぞ。'),('p','似た者同士で安心できる喫茶スペースです。人が苦手でも静かで安全な外出をお楽しみいただけます。'),('p','なお一部スタッフは当施設利用者です。ご希望の方には各種相談もお受けできます。'),
('dl',[('営業時間','土・日・祝 定休　11～15時'),('申込み方法','不在のこともありますので必ず予約をお願いします。'),('アクセス','四日市市あさけが丘2-1-42（三岐鉄道三岐線 山城駅 徒歩12分）')])]
OLD['shichirin/']=[('p','七輪を使った簡易バーベキューを行なっております。'),('p','火をつけるところからみなさんに体験いただいております。'),('p','火に癒されると評判のプログラムに参加してみませんか？'),('dl',[('日時','不定期土曜日 11:00～'),('場所','菰野町田光'),('参加費用','食材費込み3,000円')]),('note','自費参加です。手続きは要りません。')]
OLD['leo/']=[('ul',['日常生活に必要な動作の指導をしたり、人や物を通して情緒の安定を図ったりします。','集団療育をしています。<br>１部：10:30～14:30<br>２部：放課後～17:00','昼食を提供します。（１回３００円）<br>手作りの和定食で情緒を養い、偏食指導にも取り組んでいます。','対象年齢は、満１歳から小学校に上がるまでのお子様です。','主に発達障害のお子様をお預かりします。','地域によっては、送迎のご相談も承ります。']),
('p','たくさんのおもちゃの中から、自分の好きなものを見つけたり、一緒に少し難しいものにもチャレンジしたりします。（「認知・行動」「言語・コミュニケーション」「人間関係・社会性」）'),('p','武道やヨガ、農作業を通じて心身を鍛えます（「健康・生活」「運動・感覚」）。格闘家や農家さんのところへ行き<b>地域連携</b>を行なっています。'),
('h','【行事】'),('p','菰野町のフィールドにお出かけして、遊びながら自然観察をしたり、七輪で火を起こしをしたりします。'),('h','家族支援・進路相談（移行支援）'),('p','※経験豊富な加藤が当事業所の研修講師も担当し、職員の質の向上に取り組んでいます。'),('p','建物の２階です。看板のあるドアからお入りください。')]
OLD['leo/assessment/']=[('h','当施設の特徴：検査から学習支援への直結'),('p','検査で「特性」を可視化するだけでなく、そのデータを日々の学習指導に反映させます。高い専門性を持つ講師陣が子どもの支援現場での長い経験に基づいた具体的な学習アプローチ（視覚・聴覚特性に応じた指導など）を設計します。'),
('dl',[('WISC-V（ウィスク・ファイヴ）','対象：小1 ～ 高2'),('新版K式発達検査','対象：未就学児'),('料金','各 25,000円（税込）<br>※事前面談、検査実施、結果報告書作成、フィードバック面談を含みます。'),('担当','あんどう（公認心理師、滋賀大学教育学部卒業）')]),
('h','⚠️ 公的機関への提出に関するご注意'),('p','当施設は公式マニュアルに則り厳密に検査を実施しますが、市役所の福祉窓口や教育委員会などの公的機関によっては、民間施設が実施した結果を「公的な判定基準（支援学級への入級判定など）」として受理しない（有効と認めない）場合があります。'),('p','自治体により「医療機関での検査に限る」等の規定があるため、特定の申請手続きを目的とされる場合は、必ず事前に提出先窓口へ有効性をご確認の上お申し込みください。')]
OLD['business/stress-check/']=[('h','ストレスチェックを、組織が変わる最強のきっかけに。'),('p','アドラー心理学 × ラインケア支援'),('h','⚠️ 貴社でこんな「形式だけ」のストレスチェックになっていませんか？'),('ul',['✕ 実施しても、データが集まるだけで職場は何も変わらない','✕ 産業医面談は「休職の判定」のみ。予防や復職フォローがない','✕ 管理職が部下のメンタル対応に悩み、一人で抱え込んでいる']),
('h','OUR SOLUTION　診断から現場改善・定着まで、プロフェッショナルが一社完結で支援。'),('dl',[('01 実効性のある「管理職研修」','単なる座学ではありません。<b>自社の診断データを題材</b>に、具体的なケーススタディやグループワークを実施。現場ですぐに使える部下との接し方やラインケアの実践力を養います。'),('02 意識を変えるアドラー流「個別面談」','高ストレス者や悩める管理職への1on1を実施。アドラー心理学に基づき、環境や他人のせいに（他責）するのではなく、<b>「今、自分にできることは何か」</b>へ意識を向けさせ、自律的な解決を促す心理支援を行います。'),('03 組織全体で支える「ラインケア定着支援」','個人の面談記録を残すだけでなく、許可を得た上で現場の管理職へ具体的な対応策をフィードバック。人事に報告して終わらせず、<b>チーム全体で支え合う体制</b>をつくり、特定の管理職への負担集中を防ぎます。')]),
('h','「休職者を出さない」強い組織へ。'),('p','まずは無料相談でお悩みをお聞かせください。<br>貴社の現在の状況、過去の診断結果をもとに、最適な解決プランをご提案します。強引な営業は一切いたしません。')]
OLD['business/employment/']=[('h','精神・発達障害専門　現場に任せない。一人ひとりに、就労支援のプロが担当'),('h','【こんなお悩みはありませんか？】'),('ul',['❌ 突発的な欠勤にどう対応すべきかわからない','❌ 業務の教え方やコミュニケーションに配慮が必要で、管理職が疲弊している','❌ せっかく採用したのに定着せず、すぐに離職してしまう']),
('h','【当社の強み】'),('dl',[('① 労働現場だけでなく「生活空間での実態」まで熟知！','住まい（メンタルピアレジデンス・梁山泊）の運営を通じて24時間体制で当事者と向き合っているため、職場で見せる姿だけでなく<b>「日常の生活空間における行動・メンタルの波・特性（生態）」</b>まで知り尽くしています。職場の面談だけでは見えない体調変化や崩れのサインを早期に察知します。'),('② 精神保健福祉士など有資格者が専任担当！','就労支援の現場で支援計画策定・管理を担ってきたスタッフや精神保健福祉士・公認心理師が本人の専任担当として伴走。本人と企業の「クッション役」となり、トラブルを未然に防ぎます。'),('③ 企業側の負担を軽減するビジネス感覚！','代表者が大手企業出身のため、企業の現場負担や生産性の重要性を熟知しています。福祉の側に寄りすぎる事なく、企業と本人の双方が無理のない体制構築を支援します。')]),
('h','【サポート内容】'),('ul',['✅ 個人への定期面談・生活面も含めた専任伴走サポート（住まい・就労支援での実務に基づく体調・メンタルケア）','✅ 面接への同席および適性・就労意欲の見極め支援','✅ 業務の切り出し・個別の特性に合わせたマニュアルの作成','✅ 「合理的な配慮の合意書」作成支援（過度な負担を防ぎ、業務範囲を明確化）','✅ 受入現場（上司・同僚）向けフォロー＆研修','✅ 活用可能な助成金のご提案']),
('h','【料金プラン】'),('dl',[('A. 導入セットアップパッケージ（3ヶ月間）','新規で採用・受け入れを行う企業様<br>料金：初期15万円 ＋ 月額5万円/人 × 3ヶ月（税別）<br>これから新しく雇用する方向け。業務切り出し、勤務枠組み設計、マニュアル・配慮合意書の作成、現場研修、入社初期3ヶ月間の高頻度な専任フォローまで丸ごと立ち上げます。'),('B. 個人担当・専任定着支援プラン【一番人気】','すでに雇用中・中途で困っている企業様も直接利用OK<br>料金：対象者1名につき 月額 3万円〜（税別）<br>初期導入パッケージ（A）を経由せず、直接このプランからお申し込みいただけます。「すでに雇用している社員の欠勤やトラブルで困っている」「中途採用した社員に個別担当をつけて定着させたい」という企業様に最適です。専任担当者による定期面談（月1〜2回）、生活動向のアセスメント、社内担当者様との定期連携を行い、離職や現場の疲弊を防ぎます。'),('C. スポット現場研修・面談プラン','現状の課題整理・単発相談<br>料金：1回 5万円（税別）<br>※「既存社員の業務整理や合理的な配慮の合意書だけ単発で作ってほしい」「まず1回現場研修をして様子を見たい」という場合にご利用いただけます。')]),
('p','📍 担当地域：三重県・愛知県の全域と滋賀県南東部（その他地域もご相談ください）')]
OLD['business/training/']=[('h','研修情報'),('dl',[('開催','土日開催'),('形式','オーダーメイドにつきご相談ください'),('料金','お志')]),('h','オルタナティブ・スキル（担当：齊藤または外部講師）'),('ul',['野口整体、合気道、各種マッサージなど療育に役立つボディワーク','マクロビオティック調理法','心理占星術による性格分析','シュタイナー哲学講義']),('p','など希望に応じて実施いたします。'),('note','合気道研修を新設しました（内容・日程は準備中です）。')]
def old_html(blocks,rel='../'):
    o='<section class="blk" id="what"><div class="prose old">'
    for t,v in blocks:
        if t=='h': o+=f'<h3 class="oh">{v}</h3>'
        elif t=='p': o+=f'<p style="margin:0 0 12px">{v}</p>'
        elif t=='note': o+=f'<p style="margin:0 0 18px;padding:12px 16px;border-left:3px solid var(--hi);font-weight:600">{v}</p>'
        elif t=='ul': o+='<ul class="lst" style="margin:6px 0 14px">'+''.join(f'<li>{x}</li>' for x in v)+'</ul>'
        elif t=='img':
            src,alt=v
            if not str(src).endswith(('.jpg','.jpeg','.png','.webp')): src=f'{src}.jpg'
            o+=f'<img class="pin" src="{rel}img/{src}" alt="{esc(alt)}" loading="lazy" width="720" height="540">'
        elif t=='dl': o+='<dl class="info" style="margin:6px 0 16px">'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in v)+'</dl>'
    return o+'</div></section>'

PAGES.append(dict(path='suishodama/',name='水晶玉',en='SUISHODAMA',ink=True,mark='suisho_mark_ink.svg',
 title='水晶玉｜メンタルヘルスコーディネート（環境調整）｜名古屋から30分（三重県四日市市）',
 desc='眠れない、気分の波がある、親元にいると息が詰まる。水晶玉は、心の状態を左右する環境を評価し、設計し、手配するメンタルヘルスコーディネート（環境調整）です。三重県四日市市山城町、名古屋西ICから車で約30分です。',
 cat='メンタルヘルスコーディネート<em>（環境調整）</em>',copy=['環境調整は、','それ自体がケアです。'],
 sub='心の不調・家庭環境・就労環境・人間関係。<br>心の状態を左右する環境を、<wbr>評価し、設計し、手配し、見直します。',acc=ACC,
 tel='070-3291-9626',addr_ld=YAMA,
 what_h='4つの<br>環境調整',what=[('心の不調','眠れない・気分の波','不眠や気分の波に、生活リズムと日々の環境の側から手を打ちます。'),('家庭環境','親元にいると息が詰まる','親との距離を設計し直します。親元を出て暮らす選択肢も含め、住まい・日中・お金の手続きまで手配します。'),('就労環境','仕事が続かない','就労先とペースを設計し、面接同行から会社との折衝まで行います。通い続けるための生活の組み立ても含みます。'),('人間関係','人間関係に疲れた','似た者同士で集う居場所につなぎます。孤立は放置しません。')],
 flow=[["CONTACT","問い合わせ","電話または問合せフォームでご連絡ください。氏名と相談内容の要点だけで十分です。"],["ASSESSMENT","アセスメント","心の不調・家庭環境・就労環境・人間関係の現状を評価し、調整の優先順位を決めます。"],["DESIGN & ARRANGE","設計と手配","変える環境と手段を決めて計画書にし、家庭・職場・居場所との連絡と調整まで行います。"],["MONITORING","モニタリング","定期的に再評価し、合わない環境は再調整します。"]],
 info=[('内容','メンタルヘルスコーディネート（環境調整）<br>アセスメント／設計と手配／モニタリング'),('担当','精神保健福祉士などの有資格者'),('場所',PLACE_Y),('料金','多くの場合、自己負担なし '+ph('表記の可否')),('申し込み','電話または問合せフォーム')],
 faq=[('親と離れて暮らしたいです。','対応します。親元を出る計画を立て、住まい（梁山泊・一人暮らし）と日中の行き先まで手配します。'),('料金は？','多くの場合、自己負担はありません。公的制度を使い、'+TEJUN),('家族からの依頼は？','受け付けます。本人の利用意思は面談で確認します。'),NAGOYA,('他の支援機関を利用中でも？','対応します。現在の利用先を前提に設計します。')],
 rel=[('しちりんの会','shichirin/'),('RYDEEN','rydeen/')],cta_h='申し込み'))

PAGES.append(dict(path='rydeen/',name='RYDEEN',en='RYDEEN',big='R',logo='rydeen_logo.webp',
 title='RYDEEN｜PCで働く｜名古屋から30分（三重県四日市市山城町）',
 desc='仕事が続かない、でもPCは得意。そういう人が実務で働く場所がRYDEENです。SNS運用代行などWeb広報の実務を行います。2026年11月1日、三重県四日市市山城町に開所します。名古屋西ICから車で約30分、三岐線山城駅から徒歩5分です。',
 cat='PCで働く',copy=['PCで、','働きます。'],sub='SNS運用代行、Web広報、AIを使った事務。<br>練習ではなく、実務です。',badge='<p class="badge">2026年11月1日 開所</p>',acc=ACC,addr_ld=YAMA,
 what_h='3つの<br>実務',what=[('SNS運用代行','','企業・店舗のSNSを、投稿の企画から作成・予約まで請け負います。'),('Web広報','','ホームページの更新、写真の整理、告知文の作成を、外部の仕事として納品します。'),('AI事務','','AIを道具として使い、文書作成やデータ整理をこなします。使い方は現場で覚えます。')],
 flow=[["VISIT","見学","作業内容と環境を確認します。PCの得意・不得意もここで見ます。"],["TRIAL","体験","実際の作業を体験し、ペースと担当を決めます。"],["CONTRACT","手続き",TEJUN],["WORK","通所","担当業務を持ち、実務として納品します。"]],
 info=[('対象','PC作業が得意、または得意にしたい方'),('場所',PLACE_Y),('開所','2026年11月1日'),('時間',ph('利用時間')),('費用','公的制度の利用可（手続きはこちらで代行） '+ph('利用料')),('申し込み','見学予約は電話または問合せフォーム')],
 faq=[('PCはどの程度使えればいいですか？','見学・体験で作業内容を確認し、担当を決めます。'),('何か準備は要りますか？','要りません。'+TEJUN),('名古屋から通えますか？','通えます。名古屋西ICから車で約30分、三岐線 山城駅から徒歩5分です。四日市駅から三岐バス「団地下」も利用できます。')],
 rel=[('梁山泊','ryozanpaku/'),('水晶玉','suishodama/')],cta_h='見学を申し込む'))

PAGES.append(dict(path='chamu/',badge='<p class="badge">短時間利用OK</p>',name='茶夢',en='CHAMU',photo='counter',pos='50% 60%',
 title='茶夢（チャム）｜生活介護事業所｜統合失調症・自閉症の方のための日中の居場所｜三重県四日市市あさけが丘',
 desc='茶夢は、統合失調症・自閉症の方のための生活介護事業所です。生産活動を無理強いすることはありません。料理・喫茶・読書・アートで、ゆったりと日中を過ごします。強度行動障害の方もご相談ください。短時間から利用できます。三重県四日市市あさけが丘、名古屋西ICから車で約30分です。',
 cat='統合失調症・自閉症の方のための日中の居場所',copy=['日中を、','安全に過ごす場所です。'],sub='統合失調症・自閉症の方のための日中の居場所です。<br>料理・喫茶・読書・アートで、静かに過ごします。',acc=ACC2,addr_ld=ASAKE,
 what_h='4つの<br>過ごし方',what=[('料理','','台所に立ちます。献立から仕込み、盛り付けまで行います。'),('喫茶','','カウンターで一杯。静かな喫茶スペースで過ごします。'),('読書','','本棚の前で、自分のペースで過ごします。'),('アート','生け花など','花を生け、手を動かします。言葉にしなくていい表現です。')],
 gal=[('kitchen','台所での調理'),('ikebana','生け花'),('library','本棚'),('parfait','喫茶で過ごす参加者')],
 flow=[["VISIT","見学","場所と雰囲気を確認します。予約制です。"],["TRIAL","体験","短時間から体験し、過ごし方を決めます。"],["CONTRACT","手続き",TEJUN],["STAY","利用","短時間から利用できます。ペースは本人が決めます。"]],
 info=[('対象','統合失調症・自閉症の方<br>強度行動障害：応相談'),('場所',PLACE_A),('時間',ph('利用時間')),('申し込み','見学は予約制。電話または問合せフォーム')],
 faq=[('人と話すのが苦手でも大丈夫ですか？','大丈夫です。話さずに過ごすことも前提にしています。'),('短時間だけの利用は？','短時間から利用できます。'),('家族が先に見学できますか？','できます。予約のうえ、ご家族だけの見学にも対応します。'),('スタッフはどんな人ですか？','有資格者が対応します。'),NAGOYA],
 rel=[('金斗雲','kintoun/'),('ご家族の方へ','#family')],cta_h='見学を申し込む'))

# 不定期の常設プログラム。原稿に特定の開催日がなく、詳しい場所も申し込み後のため Event にしない。
PAGES.append(dict(path='shichirin/',name='しちりんの会',en='SHICHIRIN',photo='fish',pos='50% 40%',type='Service',
 title='しちりんの会｜火を起こすところから始める会｜三重県菰野町',
 desc='しちりんの会は、七輪で火を起こし、焼いて食べる自費参加の会です。手続きも診断も要りません。不定期の土曜11:00から、三重県菰野町田光で開催します。参加費は食材費込み3,000円です。',
 cat='自費参加｜手続き不要',copy=['火を起こす','ところから始めます。'],sub='七輪で焼いて、食べます。<br>手続きも、診断も要りません。',acc='三重県菰野町田光／不定期土曜 11:00〜',
 what_h='やること',what=[('火を起こす','','炭に火をつけるところから、全員が自分の手で行います。'),('焼く','','魚や野菜を、七輪の前で焼けるまで待ちます。'),('食べる','','焼いたものをその場で食べます。食材費は参加費に含みます。'),('森','菰野町田光','会場は菰野の森です。街から離れて半日を過ごします。')],
 gal=[('tent_man','テントで笑う'),('fish_meal','みんなで食事'),('stove','火起こし'),('walker','菰野の森')],
 flow=[["APPLY","申し込み","電話または問合せフォームで参加希望をお伝えください。"],["DATE","日程の連絡","開催日と集合場所をご連絡します。開催は不定期の土曜日です。"],["DAY","当日","11:00から、火を起こし、焼いて、食べます。"]],
 info=[('種別','自費参加'),('日時','不定期土曜日 11:00〜'),('場所','三重県菰野町田光'),('参加費','食材費込み 3,000円'),('手続き','不要。診断も不要'),('申し込み','電話または問合せフォーム')],
 faq=[('手続きは必要ですか？','不要です。自費参加で、診断も要りません。'),('眠れないだけでも参加していいですか？','参加できます。理由は問いません。'),('費用は？','食材費込み3,000円です。'),('次の開催日は？','不定期の土曜日です。申し込み時にご案内します。'),('名古屋から参加できますか？','参加できます。会場は三重県菰野町田光です。詳しい場所は申し込み後にご案内します。'),('一人で参加してもいいですか？','参加できます。')],
 rel=[('梁山泊','ryozanpaku/'),('問合せフォーム','contact/')],cta_h='参加を申し込む'))

def leo_extra(rel):
    b=_slot('parents'); h4=b.get('h4') or []
    def one(i,name,line):
        if i<len(h4) and h4[i][0]: name=h4[i][0]
        if i<len(h4) and h4[i][1]: line=h4[i][1][0]
        return _soft(name),_soft(line)
    n1,l1=one(0,'ペアレント<br>トレーニング','関わり方を変えます。'); n2,l2=one(1,'発達検査','WISC-V・新版K式。')
    h=_soft(b.get('title') or '保護者向けプログラム')
    return f'''<section class="blk"><div class="h"><span class="en">FOR PARENTS</span><h2>{h}</h2></div>
<div class="cards" style="grid-template-columns:1fr 1fr"><a class="sc" href="{rel}leo/parent-training/"><div class="th" style="background-image:url({rel}img/pt-classroom.jpg)"></div><div class="bd"><p class="nm" style="font-size:17px">{n1}</p><p class="ln">{l1}</p></div></a>
<a class="sc" href="{rel}leo/assessment/"><div class="bd"><p class="nm" style="font-size:17px">{n2}</p><p class="ln">{l2}</p></div></a></div></section>'''
PAGES.append(dict(path='leo/',name='レオ',en='LEO',photo='panda',pos='50% 60%',addr_ld=ASAKE,tel='070-6967-0011',
 title='レオ｜子どもが落ち着かない保護者へ｜おもちゃ・武道・庭いじり｜三重県四日市市あさけが丘',
 desc='子どもが落ち着かない、かんしゃくが多い。レオは、遊びと体で子どもの情緒を整える場所です。おもちゃ、武道・ヨガ、庭いじり、手作りの和食を用意しています。ペアレントトレーニングと発達検査も行います。三重県四日市市あさけが丘、名古屋西ICから車で約30分です。',
 cat='子どもの情緒',copy=['おもちゃ、武道、','庭いじりで整えます。'],sub='体を動かし、手を動かします。<br>情緒は、遊びの中で整えます。',acc=ACC2,
 what_h='4つの<br>柱',what=[('おもちゃ','','大量のおもちゃから好きなものを選び、少し難しいものにも挑みます。認知・言語・社会性を遊びで伸ばします。'),('武道・ヨガ','','格闘家のもとへ出向き、体を鍛えます。運動と感覚を育てます。'),('庭いじり','','花壇を作り、植え、育てます。菰野のフィールドでは自然観察と七輪の火起こしを行います。'),('和食の昼食','1回300円','手作りの和定食で偏食指導にも取り組みます。食事も情緒を整える時間です。')],
 gal=[],extra=leo_extra,
 flow=[["VISIT","見学","建物の2階、看板のあるドアからお入りください。予約制です。"],["PAPER","手続き",TEJUN],["PLAN","計画","お子さまの様子を確認し、過ごし方の計画を作ります。"],["START","利用開始","1部・2部から選んで通います。地域によって送迎の相談も受けます。"]],
 info=[('対象','落ち着かない、こだわりが強い、集団が苦手なお子さま。診断の有無は問いません'+ph('対象年齢の表記')),('時間','1部 10:30〜14:30／2部 放課後〜17:00'),('昼食','1回300円（手作りの和定食。偏食指導にも取り組みます）'),('場所',PLACE_A+'<br>建物の2階'),('送迎','地域により相談可'),('費用','公的制度の利用可（自治体の手続きが必要。こちらで案内）')],
 faq=[('送迎はありますか？','地域によって相談を受けます。'),('昼食は？','手作りの和定食を1回300円で提供します。偏食指導にも取り組んでいます。'),('保護者向けの支援は？','ペアレントトレーニングと発達検査を行っています。')],
 rel=[('ペアレントトレーニング','leo/parent-training/'),('発達検査','leo/assessment/')],cta_h='見学を申し込む'))

PAGES.append(dict(path='leo/parent-training/',name='ペアレントトレーニング',en='PARENT TRAINING',photo='pt-classroom',pos='50% 50%',short=True,type='Service',staff=dict(img='kato.jpg',name='加藤幸弘'),
 title='ペアレントトレーニング｜育児のモヤモヤをカウンセラーに相談｜三重県四日市市 レオ',
 desc='子育てのこと、学校とのかかわり、家族関係。公認心理師の加藤幸弘が、保護者の方の話を丁寧にお聴きします。レオの利用者とご家族は無料です。三重県四日市市、レオで行います。',
 cat='保護者向けプログラム｜レオ',copy=['育児のモヤモヤを、','解決します。'],sub='カウンセラーが、あなたの話を丁寧にお聴きします。',acc='',
 what_h='相談できる<br>こと',what=[('子育てのこと','','毎日の関わり方や、お子さまの気になる様子についてお話しください。'),('学校とのかかわり','','先生とのやりとりや、登校のことなど、学校との関係についてお聴きします。'),('家族関係','','ご家族の間のことも、あわせてご相談いただけます。'),('進学相談','','特別支援学級や通級、特別支援学校などへの進み方や選び方の迷いについてお聴きします。')],
 flow=[["CONTACT","予約","電話または問合せフォームでご予約ください。"],["SESSION","相談","カウンセラーが、お話を丁寧にお聴きします。"],["HOME","家庭で","話して整理したことを、ご家庭で試します。"]],
 info=[('担当','加藤幸弘（公認心理師、学校心理士、日本アドラー心理学会認定カウンセラー。三重県公立小中学校スクールカウンセラー、元三重県教育委員会勤務）'),('日程','水曜午前（予約制）'),('費用','レオの利用者とそのご家族は無料です。それ以外の方は1回4,000円です。')],
 faq=[('レオを利用していなくても相談できますか？','相談できます。1回4,000円です。'),('どんなことを相談できますか？','子育てのこと、学校とのかかわり、家族関係、特別支援教育の進学相談などをお聴きします。'),('発達検査と組み合わせられますか？','組み合わせられます。')],
 rel=[('発達検査','leo/assessment/'),('レオ','leo/')],cta_h='相談を予約する'))

PAGES.append(dict(path='leo/assessment/',name='発達検査',en='ASSESSMENT',short=True,type='Service',
 title='発達検査（WISC-V・新版K式）｜四日市市｜星心会',
 desc='三重県四日市市あさけが丘のレオで行う発達検査です。WISC-Vは小1〜高2、新版K式は未就学児。各25,000円（税込）で、事前面談・検査・報告書・フィードバック面談を含みます。',
 cat='WISC-V・新版K式｜公認心理師が実施',copy=['特性を数値で掴み、','支援に直結させます。'],sub='検査して終わりにはしません。<br>結果を、日々の学習指導に反映します。',acc='レオ（四日市市あさけが丘）で実施',
 what_h='2つの<br>検査',what=[('WISC-V','小1〜高2','ウィスク・ファイヴ。認知の得意・不得意を指標ごとに数値化します。'),('新版K式','未就学児','新版K式発達検査。未就学のお子さまの発達の状態を確認します。'),('報告書','','結果を報告書にまとめ、視覚・聴覚の特性に応じた指導方法まで書き込みます。'),('フィードバック','','面談で結果を説明し、家庭と支援の現場での使い方を示します。')],
 flow=[["INTERVIEW","事前面談","困りごとと検査の目的を確認します。"],["TEST","検査","公式マニュアルに則り、厳密に実施します。"],["REPORT","報告書","結果と具体的な学習アプローチを文書にします。"],["FEEDBACK","フィードバック面談","結果を説明し、支援に落とし込みます。"]],
 info=[('検査','WISC-V（小1〜高2）／新版K式発達検査（未就学児）'),('料金','各 25,000円（税込）<br>事前面談・検査・報告書・フィードバック面談を含む'),('担当','公認心理師'),('場所','レオ（三重県四日市市あさけが丘2-1-42）'),('申し込み','電話または問合せフォーム')],
 faq=[('市役所や学校に提出できますか？','提出先によっては、民間施設の結果を公的な判定基準（各種申請や入級判定など）として受理しない場合があります。申請目的の場合は、事前に提出先へ有効性を確認してください。'),('料金に含まれるものは？','事前面談、検査実施、結果報告書の作成、フィードバック面談です。'),('検査後の支援は？','結果をもとに学習アプローチを設計します。レオの利用やペアレントトレーニングにも直結します。')],
 rel=[('ペアレントトレーニング','leo/parent-training/'),('レオ','leo/')],cta_h='検査を申し込む'))

PAGES.append(dict(path='kintoun/',name='金斗雲',en='KINTOUN',big='金',
 title='金斗雲｜訪問・アウトリーチ｜家族が家から出ないご家庭へ（三重県四日市市・菰野町）',
 desc='家族が家から出ない、相談に行けない。金斗雲は、こちらから自宅へ出向く訪問とアウトリーチです。家族からの相談でも始められます。訪問は四日市市・菰野町など三重県内です。',
 cat='訪問｜アウトリーチ',copy=['来られないなら、','こちらから行きます。'],sub='家から出られない、窓口に行けない。<br>その状態を前提に、自宅から始めます。',acc='訪問地域：四日市市・菰野町など三重県内',
 what_h='4つの<br>支援',what=[('アウトリーチ','','相談に来られない人のもとへ出向きます。外に連れ出すことを目的にはしません。'),('家事援助','','食事、掃除、洗濯。生活の土台を自宅で立て直します。'),('外出の同行','','買い物、寺、街。外に出る日は一緒に出ます。'),('家族の相談','','本人が動けなくても、家族からの相談で始められます。')],
 gal=[('kitchen_prep','台所の下ごしらえ'),('clothes','古着屋へ'),('snackwalk','街歩き'),('storefront','街の店先')],
 flow=[["CONTACT","相談","本人でも家族でも、電話または問合せフォームでご連絡ください。"],["VISIT","訪問","まず話を聞きます。無理に外へ出そうとはしません。"],["PLAN","計画","必要な支援を決めます。"+TEJUN],["SUPPORT","支援開始","定期的に訪問し、生活と外出の範囲を少しずつ広げます。"]],
 info=[('対象','外に出にくい方、そのご家族'),('訪問地域','四日市市・菰野町など三重県内 '+ph('実施地域の詳細')),('担当','精神保健福祉士などの有資格者'),('費用','公的制度の利用可。所得に応じた負担上限あり。手続きはこちらで代行'),('申し込み','電話または問合せフォーム')],
 faq=[('家族からの相談でも始められますか？','始められます。本人が相談できない状態を前提にしています。'),('無理に外へ連れ出されませんか？','連れ出しを目的にはしません。話を聞くところから始めます。'),('費用は？','公的制度を使えます。所得に応じた負担上限があり、'+TEJUN),('名古屋も訪問できますか？','訪問は四日市市・菰野町など三重県内です。名古屋からの相談は、電話または<a href="../contact/" style="display:inline;color:var(--hi)">問合せフォーム</a>で受け付けます。'),('家庭の環境ごと見直したい場合は？','ご家族からの相談は、電話または<a href="../contact/" style="display:inline;color:var(--hi)">問合せフォーム</a>で受け付けます。')],
 rel=[('茶夢','chamu/'),('ご家族の方へ','#family')],cta_h='相談する'))

PAGES.append(dict(path='ryozanpaku/',photo='homemeal',pos='50% 45%',deco=True,extra=partners,audience=AUD_P,name='梁山泊',en='MENTAL PEER RESIDENCE',big='梁',type='Residence',addr_ld=YAMA,
 title='メンタルピアレジデンス・梁山泊｜働き続ける人の住まい 家賃 月8万円｜名古屋から30分（三重県四日市市山城町）',
 desc='メンタルピアレジデンス・梁山泊は、障害者雇用で働く人の住まいです。似た者同士で暮らし、仕事帰りに整えます。親元を出たい人の住まいにもなります。家賃は月8万円で、朝夕食事付きです。三重県四日市市山城町、名古屋西ICから車で約30分です。',
 cat='メンタルピアレジデンス｜家賃 月8万円',copy=['仕事はできる人が、','崩れないための住まいです。'],sub='似た者同士で暮らし、仕事帰りに整えます。',acc=ACC,
 what_h='梁山泊の<br>役割',what=[('食事と生活','生活の支え','朝夕の食事と、居宅介護による家事のサポート、社会経験豊富な職員からのアドバイスがあります。'),('ピアで暮らす','似た者同士','同じように心の波を抱えて働く人同士で暮らします。'),('仕事帰りに整える','','職場の緊張を家に持ち込みません。帰って整える場所があります。'),('親元を出る','','親元にいると息が詰まる人の、最初の住まいにもなります。')],
 flow=[["CONTACT","問い合わせ","電話または問合せフォームで、今の仕事と住まいの状況を要点だけお伝えください。"],["VISIT","見学・面談","建物と暮らし方を確認し、入居の条件を説明します。"],["MOVE","入居","通勤と生活のリズムを組み立てます。"],["KEEP","定着","崩れの兆しは早めに拾い、環境を調整します。職場・紹介元との連携窓口は本部が一本で受けます。"]],
 info=[('正式名称','メンタルピアレジデンス・梁山泊'),('対象','仕事を続けたい、心の波を抱える社会人／親元を出たい人 '+ph('入居条件')),('場所','三重県四日市市山城町59-4<br>三岐線 山城駅から徒歩5分<br>名古屋西ICから車で約30分<br>三岐バス「団地下」 徒歩30秒<br>マックスバリュ（7〜23時営業） 徒歩1分<br>クスリのアオキ 徒歩3分<br>ローソン 徒歩7分'),('費用','家賃 月8万円（朝夕食事付き）'),('申し込み','電話 059-315-0697 または問合せフォーム')],
 faq=[('親に知られずに相談できますか？','常識の範囲内でご希望に応じます。'),('空室はありますか？部屋は何室ですか？','部屋は5室です。2027年1月時点で、空室は1室です。入居できるのは男性の方です。'),('入居時にかかる費用は？','入居支度金として合計16万円をいただきます。'),('生活の支援はありますか？','宿直の職員がいます。食事の提供、ヘルパーによる家事援助（掃除・洗濯・洗い物など）、相談援助があります。'),('県外や遠方からでも入れますか？','はい。県外からでも、日本全国から入居できます。見学は、電話または問合せフォームで受け付けます。'),('四日市でグループホームを探しています。梁山泊は候補になりますか？','四日市市にありますが、グループホーム（共同生活援助）ではありません。一般の賃貸住居で、居宅介護を利用できます。受給者証は不要です。'),('県外から入るとき、役所の手続きは必要ですか？','グループホーム（共同生活援助）ではないため、入居先の市町村で受給者証を申請する必要はありません。')],
 rel=[('しちりんの会','shichirin/'),('問合せフォーム','contact/')],cta_h='見学を申し込む'))

PAGES.append(dict(path='kokyu/',keep_desc=True,name='オンライン呼吸法教室',en='KOKYU',short=True,type='Service',
 title='オンライン呼吸法教室｜毎週火曜 9:30〜10:00｜星心会',
 desc='毎週火曜 9:30〜10:00、Google Meetで30分。カメラはオフでも参加できます。個人は月額3,000円。法人はご相談ください。医療や治療の代わりではありません。',
 cat='オンライン｜毎週火曜',copy=['毎週火曜 9:30〜10:00'],
 sub='30分のオンライン教室です。',
 what=[('対象','','障害者雇用で働いている方。仕事はできるが、疲れをため込みやすい方。<br>障害福祉雇用に取り組んでいる企業が、社員のために申し込むこともできます。')],
 flow=[],
 info=[('日時','毎週火曜 9:30〜10:00（30分）'),
  ('形式','Google Meet。カメラはオフでも参加できます。'),
  ('料金','個人は月額3,000円。法人はご相談ください。'),
  ('申し込み','問合せフォームか、電話です。本文に、個人か会社の担当者かを書いてください。'),
  ('注意','医療や治療の代わりではありません。')],
 faq=[],rel=[('問合せフォーム','contact/')],cta_h='申し込む'))

BIZ=[('employment','雇用定着サポート','EMPLOYMENT','現場に任せず、専任の担当者をつけます。'),('stress-check','ストレスチェック','STRESS CHECK','実施して終わらせず、組織を変える材料にします。'),('stress-check-training','ストレスチェック実施者養成研修','PRACTITIONER TRAINING','実施者になるための研修を、オンラインで行います。'),('agent-consulting','エージェントコンサル','AGENT CONSULTING','Grok Botを、事業所の職員にします。'),('training','研修','TRAINING','児童指導員研修と合気道研修を行います。')]
PAGES.append(dict(path='business/stress-check/',name='ストレスチェック',en='STRESS CHECK',short=True,type='Service',
 title='職場ストレスチェック｜アドラー心理学×ラインケア支援｜三重県四日市市 星心会',
 desc='ストレスチェックを、組織が変わるきっかけにします。管理職研修・アドラー流個別面談・ラインケア定着支援まで一社完結で行います。三重県四日市市、名古屋から30分です。',
 cat='企業・法人向け',copy=['実施して終わらせず、','組織を変える材料にします。'],sub='アドラー心理学 × ラインケア支援です。',acc='三重・愛知の企業・法人向け',
 what_h='3つの<br>支援',what=[('管理職研修','','自社の診断データを題材に、ケーススタディとグループワークを行います。現場で使える部下への接し方を身につけます。'),('個別面談','アドラー流','高ストレス者と管理職への1on1です。他責から「今、自分にできること」へ意識を向けます。'),('ラインケア定着','','許可を得たうえで、管理職へ具体的な対応策をフィードバックします。負担を一人に集中させません。')],
 flow=[["CONSULT","無料相談","現状と過去の結果を確認します。"],["PLAN","提案","解決プランを提示します。強引な営業はしません。"],["RUN","実施","チェック・研修・面談を一社完結で行います。"],["FOLLOW","定着","ラインケアの体制を現場に残します。"]],
 info=[('対象','企業・法人'),('料金','無料相談あり／本契約 '+ph('料金')),('担当','公認心理師・精神保健福祉士などの有資格者'),('申し込み','電話または問合せフォーム')],
 faq=[('相談は有料ですか？','初回の相談は無料です。'),('産業医との関係は？','産業医の判定に加え、予防と現場での定着を担います。'),('過去の結果も使えますか？','使えます。過去の診断結果をもとに提案します。')],
 rel=[('雇用定着サポート','business/employment/'),('エージェントコンサル','business/agent-consulting/')],cta_h='無料で相談する'))

PAGES.append(dict(path='business/employment/',extra=partners,audience=AUD_P[:4],name='雇用定着サポート',en='EMPLOYMENT',big='E',short=True,type='Service',
 title='雇用定着サポート｜メンタル不調・発達特性のある社員の定着｜三重県四日市市 星心会',
 desc='メンタル不調・発達特性のある社員の雇用定着サポートです。専任担当が本人と企業の間に立ち、面接同席・業務切り出し・合理的配慮の合意書・現場研修まで行います。住まい（メンタルピアレジデンス・梁山泊）も用意できます。月額3万円〜（税別）。',
 cat='企業・支援機関向け｜メンタルヘルス専門',copy=['現場に任せず、','専任をつけます。'],sub='メンタルヘルスの実務家が、社員一人ひとりを担当します。<br>住まい（梁山泊）まで用意できます。',acc='三重・愛知の企業・支援機関向け',
 what_h='定着を支える<br>5つの手段',what=[('専任担当','','定期面談と、生活面まで含めた専任のサポートを行います。体調の崩れを早期に掴みます。'),('採用','','面接に同席し、適性と就労意欲を見極めます。'),('業務設計','','業務の切り出し、特性に合わせたマニュアル、「合理的な配慮の合意書」を作成します。'),('現場研修','','上司・同僚向けのフォローと研修を行い、活用できる助成金を提案します。'),('住まい','梁山泊','メンタルピアレジデンス・梁山泊は、一般の賃貸住居で、居宅介護を利用できます。')],
 flow=[["CONSULT","相談","現状と課題を整理します。"],["SETUP","設計","業務と勤務の枠組みを作ります。"],["PLACE","受け入れ","入社初期は高頻度でフォローします。"],["KEEP","定着","月1〜2回の定期面談と、社内担当者との連携を続けます。"]],
 info=[('A 導入セットアップ','初期15万円＋月額5万円/人×3か月（税別）<br>新しく雇用する企業向け'),('B 専任定着支援','対象者1名につき月額3万円〜（税別）<br>雇用中の社員の欠勤・トラブルに直接対応'),('C スポット','1回5万円（税別）<br>現場研修・面談'),('住まい','メンタルピアレジデンス・梁山泊（四日市市山城町）'),('担当','精神保健福祉士・公認心理師などの有資格者')],
 faq=[('すでに雇用している社員だけでも依頼できますか？','依頼できます。プランBから直接申し込めます。'),('企業側に偏った支援ですか？','本人の側にも企業の側にも寄せません。双方に無理のない体制を作ります。'),('社員の住まいまで対応できますか？','対応します。メンタルピアレジデンス・梁山泊を紹介できます。一般の賃貸住居で、居宅介護を利用できます。'),('支援機関からの紹介は？','受け付けます。窓口は本部（059-315-0697）です。'),('三重県外の企業も対象ですか？',ph('対応エリア'))],
 rel=[('ストレスチェック','business/stress-check/'),('研修','business/training/')],cta_h='相談する'))

def _howto_items(lines):
    its=[_re.sub(r'^[-・]\s*','',x).strip() for x in lines[1:]]
    its=[x for x in its if x]
    if not its: return _HOWTO_DEFAULT
    return '<div><div class="howto" style="border-top:2px solid var(--ink)">'+''.join(f'<div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0">{_soft(x)}</h3></div>' for x in its)+'</div></div>'
_HOWTO_DEFAULT='''<div><div class="howto" style="border-top:2px solid var(--ink)"><div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0 0 6px">毎朝の計画書</h3><p style="font-size:14px;line-height:1.8;margin:0">平日の朝、前回の計画とモニタリング記録から、個別支援計画の下書きをGoogleドキュメントに作ります。職員は読んで直し、確定します。</p></div><div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0 0 6px">会議録とアセスメント</h3><p style="font-size:14px;line-height:1.8;margin:0">居宅介護の利用者ごとに、計画や過去の記録からアセスメントシートと担当者会議録を下書きします。</p></div><div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0 0 6px">保護者への報告から広報へ</h3><p style="font-size:14px;line-height:1.8;margin:0">レオの日々の報告を、名前を出さない投稿文と画像にします。出すかどうかは人が決めます。</p></div><div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0 0 6px">入札情報の巡回</h3><p style="font-size:14px;line-height:1.8;margin:0">自治体の入札案件を平日に巡回し、関係する案件だけを報告します。</p></div><div style="padding:16px 0;border-bottom:1px solid var(--line)"><h3 style="font-size:16px;margin:0 0 6px">このホームページ</h3><p style="font-size:14px;line-height:1.8;margin:0">文言の修正や写真の差し替えをチャットで頼み、反映後の画面を確認して公開します。</p></div></div></div>'''
def agent_howto(rel):
    b=_slot('howto'); lines=_slines(b)
    title=_re.sub(r'^追加の欄[：:]\s*','',b.get('title') or '')
    h=_soft(title).replace('のGrok','の<br>Grok').replace('の Grok','の<br>Grok') if title else '代表 齊藤の<br>Grok Botの使い方'
    p=_soft(lines[0]) if lines else '作業はボットに任せ、人は確認と判断だけをします。'
    return f'''<section class="blk wide"><div class="h"><span class="en">HOW WE USE IT</span><h2>{h}</h2><p>{p}</p></div>
{_howto_items(lines)}</section>'''
def agent_demo(rel):
    b=_slot('demo'); lines=[x for x in _slines(b) if 'img/agent-demo' not in x]
    title=_re.sub(r'^追加の欄[：:]\s*','',b.get('title') or '')
    h=_soft(title) if title else 'AIエージェントの活躍'
    p=_soft(lines[0]) if lines else 'このページの更新も、AIエージェントがチャットの指示で進めています。'
    return f'''<section class="blk wide" id="demo"><div class="h"><span class="en">IN ACTION</span><h2>{h}</h2><p>{p}</p></div>
<div><video controls playsinline preload="metadata" poster="{rel}img/agent-demo-poster.jpg" style="display:block;width:100%;height:auto;border:1px solid var(--line)"><source src="{rel}img/agent-demo.webm" type="video/webm"><source src="{rel}img/agent-demo.mp4" type="video/mp4"></video></div></section>'''
PAGES.append(dict(path='business/agent-consulting/',deco=True,extra=lambda rel: agent_howto(rel)+agent_demo(rel),name='エージェントコンサル',en='AGENT CONSULTING',big='AI',short=True,type='Service',
 title='エージェントコンサル｜Grok Botで事業所の書類と広報をAIエージェントに任せる｜星心会',
 desc='対人支援の事業所のためのAIエージェント導入支援です。Grok Botを使い、計画書・記録・会議録の下書き、SNS投稿、ホームページ更新をAIエージェントに任せます。星心会が自ら毎日運用している方法をそのまま伝えます。',
 cat='事業所・法人向け',copy=['Grok Botを、','事業所の職員にします。'],sub='チャットで頼むと、書類と広報を仕上げて戻します。<br>星心会が毎日使っている方法を、そのまま伝えます。',acc='',
 what_h='Grok Botに<br>任せる業務',what=[('計画書・会議録','','前回の計画とモニタリング記録を渡すと、アセスメントから計画原案、担当者会議録までをGoogleドキュメントに下書きします。職員は確認と修正に集中できます。'),('記録・事務','','メモや音声から記録を文章化します。受領通知などの定型書類も、届いたPDFから作ります。'),('SNS・広報','','日々の報告から投稿文と画像を作り、InstagramやXに出す前の下書きまで用意します。'),('ホームページ','','このサイトもGrok Botで作り、更新しています。文言の修正や写真の差し替えを、チャットの一言で反映します。')],
 flow=[["CONSULT","無料相談","任せたい業務と予算を伺います。"],["SETUP","導入","Grok Botを事業所のGoogleアカウントや様式につなぎ、最初の業務を一緒に動かします。"],["TRAIN","研修","職員が自分で頼めるところまで教えます。"],["HANDOVER","自走","以降は事業所だけで運用できます。"]],
 info=[('対象','対人支援の事業所・法人'),('マニュアル','個別支援計画一式・計画相談書類一式の高速化マニュアル　各18,000円（税込）'),('伴走コンサル','月額30,000円（税込）を3か月（総額90,000円）。4か月目以降は事業所だけで運用できます。'),('申し込み','電話または問合せフォーム')],
 faq=[('Grok Botとは何ですか？','チャットで頼んだ仕事を、ドキュメント作成やメール確認、Web作業まで自分で進めるAIエージェントです。'),('高額なシステムが必要ですか？','不要です。今あるパソコンとGoogleアカウントで始められます。'),('PCに詳しい職員がいません。','チャットで頼めれば使えます。現場が自分で使えるところまで研修します。'),('個人情報の扱いは？','どの情報を渡し、何を職員が確認するか、事業所ごとに決めてから始めます。')],
 rel=[('研修','business/training/'),('ストレスチェック','business/stress-check/')],cta_h='無料で相談する'))

PAGES.append(dict(path='business/stress-check-training/',keep_desc=True,deco=True,gal=[('sct_soudan','相談の様子のイラスト')],name='ストレスチェック実施者養成研修',en='PRACTITIONER TRAINING',big='SC',short=True,type='Course',
 title='ストレスチェック実施者養成研修｜歯科医師・看護師・精神保健福祉士・公認心理師｜星心会',
 desc='歯科医師・看護師・精神保健福祉士・公認心理師向けの実施者養成研修です。Google Meetのリアルタイム開催で、3科目・合計5時間。受講料は税込12,800円（科目1免除の承認後は10,800円）。開催回は申込ページで募集します。',
 cat='労働安全衛生法に基づく実施者養成研修',copy=['ストレスチェックの','実施者になるための研修です。'],sub='',acc='',
 what_h='3つの<br>科目',what=[],flow=[],info=[],faq=[],
 rel=[('ストレスチェック','business/stress-check/'),('研修','business/training/')],cta_h='申し込む・相談する',cta_note='<p style="margin-top:18px"><a class="btn" href="https://training.psr-seishinkai.org/">申込ページへ</a></p>'))

PAGES.append(dict(path='business/training/',name='研修',en='TRAINING',short=True,type='Service',
 title='研修｜児童指導員研修・合気道護身術｜三重県四日市市 星心会',
 desc='児童指導員研修と、福祉・介護従事者やご家族向けの合気道護身術「安全確保講習」を行います。',
 cat='児童指導員研修・合気道護身術',copy=['体を使って、','支援を学びます。'],sub='オーダーメイドで、土日に開催します。',acc='子どもと関わる事業所・法人向け',
 what_h='2つの<br>研修',what=[('児童指導員研修','','野口整体、合気道、各種マッサージなど、子どもと関わる仕事に役立つボディワークです。マクロビオティック調理法なども希望に応じて行います。'),('合気道研修','','内容は準備中です。'),('オーダーメイド','','テーマと人数に合わせて組み立てます。'),('講師','','代表または外部講師が担当します。')],
 gal=[],
 flow=[["CONSULT","相談","テーマ・人数・日程を確認します。"],["DESIGN","設計","内容を組み立てます。"],["RUN","実施","土日に実施します。"]],
 info=[('開催','土日'),('形式','オーダーメイド'),('料金','お志 '+ph('料金表記の確認')),('合気道研修',ph('内容・日程・料金'))],
 faq=[('内容は選べますか？','希望に応じて組み立てます。'),('合気道の経験がなくても参加できますか？',ph('合気道研修の参加条件'))],
 rel=[('雇用定着サポート','business/employment/'),('エージェントコンサル','business/agent-consulting/')],cta_h='相談する'))

def apply_card_overrides(cards):
    """top.md 事業カード → SV/SVCS name, cat, line. URL と thumb はそのまま。無いカードは DOCMETA のまま。"""
    if not cards: return
    rows=[]
    if isinstance(cards,dict):
        for k,v in cards.items():
            if isinstance(v,(list,tuple)): v={'name':v[0] if v else None,'cat':v[1] if len(v)>1 else None,'line':v[2] if len(v)>2 else None}
            if isinstance(v,dict): rows.append((k,v))
    elif isinstance(cards,(list,tuple)):
        for v in cards:
            if isinstance(v,dict): rows.append((v.get('key') or v.get('name'),v))
    for k,v in rows:
        key=k if k in SV else CI.card_key(k or v.get('name') or '')
        if not key or key not in SV: continue
        o=list(SV[key]); nm=(v.get('name') or '').strip()
        if nm and nm!=key: o[1]=nm
        if 'cat' in v and v['cat'] is not None: o[3]=v['cat']
        ln=(v.get('line') or '').strip()
        if ln: o[4]=ln
        SV[key]=tuple(o)
        for i,s in enumerate(SVCS):
            if s[0]==key: SVCS[i]=SV[key]; break
def apply_page_misc(d):
    """末尾「ページのその他の表示」のうち、知っている欄だけ上書き。無い欄はハードコードのまま。"""
    raw=d.get('misc')
    if not raw: return
    s=CI.misc_slots(raw,CI.PAGE_SLOTS)
    if not s: return
    d['_slots']=s
    under=_slines(s.get('under'))
    if under: d['cat']=html.escape(under[0])
    badge=_slines(s.get('badge'))
    if badge: d['badge']='<p class="badge">'+html.escape(badge[0])+'</p>'
    acc=_slines(s.get('acc'))
    if acc: d['acc']=acc[0] if len(acc)==1 else '／'.join(acc)
    wh=_slines(s.get('what'))
    if wh: d['what_h']='<br>'.join(html.escape(x) for x in wh)
    rel=_slines(s.get('rel'))
    if rel and d.get('rel'):
        d['rel']=[(html.escape(_re.sub(r'\s*→\s*$','',_re.sub(r'^[-・]\s*','',rel[i])).strip()) if i<len(rel) and rel[i] else n,u) for i,(n,u) in enumerate(d['rel'])]
    cta=_slines(s.get('cta'))
    if cta: d['cta_h']=cta[0]
    sub=_slines(s.get('sub'))
    if sub: d['sub']='<br>'.join(html.escape(x) for x in sub)
    ap=_slines(s.get('apply'))
    if ap and d.get('cta_note'):
        d['cta_note']=_re.sub(r'(>)([^<]+)(</a>)',lambda m,t=html.escape(ap[0]): m.group(1)+t+m.group(3),d['cta_note'],count=1)
def _slash(s):
    return [p.strip() for p in _re.split(r'\s*[/／]\s*',s) if p.strip()]
def load_chrome(parsed):
    global CHROME
    if not parsed: return
    nav=CI.misc_slots(parsed.get('nav'),CI.NAV_SLOTS)
    ch={}
    top=[]
    for x in _slines(nav.get('top')):
        x=_re.sub(r'^[-*]\s*','',x).strip()
        top.extend(_slash(x) if ('／' in x or '/' in x) else [x])
    if top: ch['top']=top
    groups=[]; info=[]
    for raw in _slines(nav.get('drawer')):
        x=_re.sub(r'^[-*]\s*','',raw).strip()
        if '：' not in x and ':' not in x: continue
        lab,rest=x.split('：',1) if '：' in x else x.split(':',1)
        names=_slash(rest)
        if lab.strip().upper()=='INFO':
            for n in names:
                m=_re.match(r'^(.+?)（(.+)）$',n)
                info.append((m.group(1),m.group(2)) if m else (n,''))
        else: groups.append(names)
    if groups: ch['groups']=groups
    if info: ch['drawer']=[n+('｜'+sm if sm else '') for n,sm in info]
    bits=[]; copy=None; addr=False
    for raw in _slines(nav.get('foot')):
        x=_re.sub(r'^[-*]\s*','',raw).strip()
        if not x: continue
        if x.startswith('©'): copy=x; continue
        if 'プライバシー' in x and ('／' in x or '/' in x): continue
        addr=addr or x.startswith(('〒','TEL','一般社団法人'))
        m=_re.match(r'^TEL\s*([\d\-]+)\s*$',x)
        bits.append(f'TEL <a href="tel:{m.group(1).replace("-","")}">{html.escape(m.group(1))}</a>' if m else html.escape(x))
    if addr and bits: ch['foot_html']='<br>'.join(bits)
    if copy: ch['copy']=copy
    for raw in _slines(nav.get('parts')):
        x=_re.sub(r'^[-*]\s*','',raw).strip()
        if x.startswith('本文'):
            ch['what_hint']=x.split('：',1)[-1].strip()
        elif 'もどる' in x and '次へ' in x:
            m=_re.search(r'ボタン：\s*([^／/]+)[／/]\s*([^）)]+)',x)
            if m: ch['prev'],ch['next']=m.group(1).strip(),m.group(2).strip()
            m2=_re.search(r'案内：\s*([^（(]+)',x)
            if m2: ch['flow_hint']=m2.group(1).strip()
        elif '申し込み' in x and '：' in x:
            # 見た目の順は「電話／問合せフォーム」。line_label はフォームボタンの旧キー。
            parts=_slash(x.split('：',1)[-1])
            for part in parts:
                if '電話' in part and 'フォーム' not in part:
                    ch['tel_label']=part
                else:
                    ch['line_label']=part
    steps=_slines(nav.get('steps'))
    if len(steps)>=2: ch['prev'],ch['next']=steps[0],steps[1]
    if _slines(nav.get('prev')): ch['prev']=_slines(nav.get('prev'))[0]
    if _slines(nav.get('next')): ch['next']=_slines(nav.get('next'))[0]
    ch['misc']=CI.misc_slots(parsed.get('misc'),CI.TOP_SLOTS)
    CHROME=ch
def _scrub_chamu(s):
    """茶夢の本文から「生活介護事業所です。」だけ外す。カテゴリの「生活介護事業所」は残す。"""
    return (s or '').replace('生活介護事業所です。','').replace('生活介護事業所です','')
def _plain(s):
    return _re.sub(r'[\s　]','',_re.sub(r'<[^>]+>','',s or ''))
def chamu_page(d,rel,ld):
    """喫茶メニュー。写真は既存パスのまま、傾けずに縦一列で大きく置く。FAQはJSON-LDのみ。"""
    if '生活介護事業所です' in (d.get('desc') or ''): d['desc']=_scrub_chamu(d['desc'])
    blocks=OLD.get(d['path']) or []
    pool=[]
    if d.get('photo'): pool.append((d['photo'],'テーブルのコーヒー'))
    for g,a in d.get('gal') or []: pool.append((g,a))
    for t,v in blocks:
        if t=='img':
            src,alt=v
            src=_re.sub(r'\.(?:jpg|jpeg|png|webp)$','',str(src),flags=_re.I)
            pool.append((src,alt))
    by={}
    for src,alt in pool: by[src]=alt
    seq=[]; seen=set()
    def add(src):
        if not src or src in seen or src not in by: return
        seen.add(src); seq.append((src,by[src]))
    for src in ('counter','ikebana','kitchen','library','parfait'): add(src)
    for src,_a in pool: add(src)
    pi=0
    def tuck():
        nonlocal pi
        if pi>=len(seq): return ''
        src,alt=seq[pi]; pi+=1
        lazy=' loading="lazy"' if pi>1 else ''
        return f'<figure class="dish"><img src="{rel}img/{src}.jpg" alt="{esc(alt)}"{lazy}></figure>'
    def paras(html_s):
        parts=[x.strip() for x in _re.split(r'<br\s*/?>',_scrub_chamu(html_s or '')) if x.strip()]
        return ''.join(f'<p>{x}</p>' for x in parts)
    def emit_dl(pairs,so_far):
        o=''
        for a,b in pairs:
            if any(k in _plain(a) for k in ('料金','費用','金額','利用料')): continue
            bp=_plain(b)
            if len(bp)>=6 and bp in _plain(so_far): continue
            lab=_plain(a)
            cls=' class="place"' if any(k in lab for k in ('アクセス','場所','所在')) else (' class="when"' if any(k in lab for k in ('時間','営業')) else '')
            o+=f'<p{cls}><span class="k">{a}</span>{_scrub_chamu(b)}</p>'
        return o
    def emit(t,v,so_far):
        if t=='h': return f'<h2>{_scrub_chamu(v)}</h2>'
        if t=='p' or t=='note': return paras(v)
        if t=='ul': return ''.join(paras(x) for x in v)
        if t=='dl': return emit_dl(v,so_far)
        return ''
    pre=[]; facts=[]; post=[]; mode='pre'
    for b in blocks:
        if b[0]=='img': continue
        if b[0]=='dl':
            mode='post'; facts.append(b)
        elif mode=='pre': pre.append(b)
        else: post.append(b)
    extra=('\n<link href="https://fonts.googleapis.com/css2?family=Klee+One:wght@400;600&display=swap" rel="stylesheet">'
           f'\n<link rel="stylesheet" href="{rel}assets/chamu.css?v=20261101c">')
    o=head(rel,d['title'],d['desc'],d['path'],ld,extra=extra,body_class='page-chamu',aud=d.get('body_aud'))+header(rel)
    o+='<main id="main"><article class="menu"><header>'
    cat=_scrub_chamu((d.get('cat') or '').strip())
    if cat: o+=f'<p class="role">{esc(cat)}</p>'
    o+=f'<h1>{esc(d["name"])}</h1>'
    badge=_re.sub(r'<[^>]+>','',d.get('badge') or '').strip()
    badge=_scrub_chamu(badge)
    if badge: o+=f'<p class="stamp">{esc(badge)}</p>'
    for x in d.get('copy') or []:
        x=_scrub_chamu(x).strip()
        if x: o+=f'<p class="lead">{esc(x)}</p>'
    o+='</header>'
    o+=tuck()
    o+=paras(d.get('sub') or '')
    o+=tuck()
    for b in pre: o+=emit(b[0],b[1],o)
    o+=tuck()
    for b in facts: o+=emit(b[0],b[1],o)
    o+=tuck()
    for b in post: o+=emit(b[0],b[1],o)
    while pi<len(seq): o+=tuck()
    if d.get('rel'):
        o+=''.join(f'<p class="more"><a href="{rel}{u}">{esc(n)}</a></p>' for n,u in d['rel'])
    tel=d.get('tel',TEL); form=f'{rel}contact/'
    o+=f'<section class="sign" id="contact"><h2>{esc(d.get("cta_h") or "相談する")}</h2>'
    o+=f'<p><a href="{form}">{esc(CHROME.get("line_label") or "問合せフォーム")}</a></p>'
    # JSON-LDのtelephoneは本文の重複ではない。手紙の末尾に番号を一度だけ出す。
    if _plain(tel) not in _plain(o[o.rfind('<article'):]):
        o+=f'<p><a href="tel:{tel.replace("-","")}">{esc(tel)}</a></p>'
    o+=(d.get('cta_note') or '')+'</section></article></main>'
    o+=footer(rel); write(d['path'],o)
def kintoun_page(d,rel,ld):
    """茶夢と同じ喫茶メニュー。色は薄い紫灰。写真は既存のまま、傾けない。FAQはJSON-LDのみ。"""
    blocks=OLD.get(d['path']) or []
    seq=[]; seen=set()
    def add(src,alt):
        src=_re.sub(r'\.(?:jpg|jpeg|png|webp)$','',str(src),flags=_re.I)
        if not src or src in seen: return
        seen.add(src); seq.append((src,alt or ''))
    for g,a in d.get('gal') or []: add(g,a)
    for t,v in blocks:
        if t=='img':
            src,alt=v; add(src,alt)
    pi=0
    def dish():
        nonlocal pi
        if pi>=len(seq): return ''
        src,alt=seq[pi]; pi+=1
        lazy=' loading="lazy"' if pi>1 else ''
        return f'<figure class="dish"><img src="{rel}img/{src}.jpg" alt="{esc(alt)}"{lazy}></figure>'
    def paras(html_s):
        parts=[x.strip() for x in _re.split(r'<br\s*/?>', html_s or '') if x.strip()]
        return ''.join(f'<p>{x}</p>' for x in parts)
    def emit(t,v):
        if t=='h': return f'<h2>{v}</h2>'
        if t in ('p','note'): return paras(v)
        if t=='ul': return ''.join(paras(x) for x in v)
        if t=='dl':
            return ''.join(f'<p class="fact"><span class="k">{a}</span>{b}</p>' for a,b in v)
        return ''
    groups=[]; cur=[]
    for b in blocks:
        if b[0]=='img': continue
        if b[0]=='h' and cur:
            groups.append(cur); cur=[b]
        else: cur.append(b)
    if cur: groups.append(cur)
    extra=('\n<link href="https://fonts.googleapis.com/css2?family=Klee+One:wght@400;600&display=swap" rel="stylesheet">'
           '\n<link href="https://fonts.googleapis.com/css2?family=Kaisei+Tokumin:wght@800&display=swap" rel="stylesheet">'
           f'\n<link rel="stylesheet" href="{rel}assets/kintoun.css?v=20261101c">')
    o=head(rel,d['title'],d['desc'],d['path'],ld,extra=extra,body_class='page-kintoun',aud=d.get('body_aud'))+header(rel)
    o+='<main id="main"><article class="menu"><header>'
    cat=(d.get('cat') or '').strip()
    if cat: o+=f'<p class="role">{esc(cat)}</p>'
    o+=f'<h1>{esc(d["name"])}</h1>'
    for x in d.get('copy') or []:
        x=(x or '').strip()
        if x: o+=f'<p class="lead">{esc(x)}</p>'
    o+='</header>'
    o+=dish()
    o+=paras(d.get('sub') or '')
    for g in groups:
        for b in g: o+=emit(b[0],b[1])
        o+=dish()
    for k,v in d.get('info') or []:
        if any(x in _plain(k) for x in ('料金表','金額')): continue
        bp=_plain(v)
        if len(bp)>=6 and bp in _plain(o): continue
        o+=f'<p class="fact"><span class="k">{k}</span>{v}</p>'
    while pi<len(seq): o+=dish()
    if d.get('rel'):
        o+=''.join(f'<p class="more"><a href="{rel}{u}">{esc(n)}</a></p>' for n,u in d['rel'])
    tel=d.get('tel',TEL); form=f'{rel}contact/'
    o+=f'<section class="sign" id="contact"><h2>{esc(d.get("cta_h") or "相談する")}</h2>'
    o+=f'<p><a href="{form}">{esc(CHROME.get("line_label") or "問合せフォーム")}</a></p>'
    if _plain(tel) not in _plain(o[o.rfind('<article'):]):
        o+=f'<p><a href="tel:{tel.replace("-","")}">{esc(tel)}</a></p>'
    o+=(d.get('cta_note') or '')+'</section></article></main>'
    o+=footer(rel); write(d['path'],o)
def _top_doc():
    if not CONTENT or DUMP: return None
    f=_o.path.join(CONTENT,'top.md')
    if not _o.path.exists(f): return None
    return CI.parse_top(open(f,errors='ignore').read(),dict(aud=[(a[0],a[1],a[3],a[5]) for a in AUD]))
def leo_book_html(d,rel):
    """見開き絵本。本文の写真は content の並びのまま残す。食事写真の位置だけレオだよりにする。"""
    blocks=OLD.get(d['path']) or []
    bullets=[]; pre=[]; sections=[]; cur=None; buf=[]
    def flush_pre(img=None):
        nonlocal buf
        if buf or img: pre.append({'ps':buf,'img':img})
        buf=[]
    for t,v in blocks:
        if t=='h':
            if cur is None: flush_pre()
            if cur: sections.append(cur)
            cur={'h':v,'ps':[],'imgs':[],'links':[]}
            continue
        if cur is None:
            if t=='ul': flush_pre(); bullets.extend(v); continue
            if t=='img': flush_pre(v); continue
            if t=='dl': buf.extend(f'{a}　{b}' for a,b in v); continue
            if t in ('p','note'): buf.append(v); continue
        else:
            bucket=cur
            if t=='img': bucket['imgs'].append(v)
            elif t=='ul': bucket['links'].extend(v)
            elif t=='dl': bucket['ps'].extend(f'{a}　{b}' for a,b in v)
            elif t in ('p','note'): bucket['ps'].append(v)
    if cur is None: flush_pre()
    if cur: sections.append(cur)
    def plain(s):
        s=_re.sub(r'<[^>]+>','',s or '')
        s=s.translate(str.maketrans('０１２３４５６７８９：／','0123456789:/'))
        return _re.sub(r'\s+','',s.replace('〜','～').replace('－','-').replace('—','-'))
    def frags(h):
        return [p.strip() for p in _re.split(r'<br\s*/?>',h or '') if p and p.strip()]
    def lines_of(chunks):
        out=[]
        for c in chunks: out.extend(frags(c))
        return out
    def is_lunch(s):
        t=plain(s)
        return ('昼食' in t) or ('和定食' in t) or ('300円' in t)
    story=[]; evals=None
    for s in sections:
        if ('評価' in plain(s['h'])) or (s['links'] and not s['ps'] and not s['imgs']): evals=s
        else: story.append(s)
    lunch=[b for b in bullets if is_lunch(b)]
    opening=[b for b in bullets if not is_lunch(b)]
    open_ps,lunch_ps=lines_of(opening),lines_of(lunch)
    pre_ps=[p for seg in pre for p in lines_of(seg['ps'])]
    shown=[plain(p) for p in open_ps+pre_ps+lunch_ps]
    for s in story: shown.extend(plain(p) for p in lines_of([s['h']]+s['ps']))
    blob=''.join(shown)
    hours_said=(('10:30' in blob or '11:00' in blob) and '17:00' in blob)
    pickup_said=('送迎' in blob)
    info_ps=[]
    for k,v in d.get('info') or []:
        if ('時間' in (k or '')) and hours_said: continue
        if (('昼食' in (k or '')) or ('食事' in (k or '')) or is_lunch(v)) and lunch_ps: continue
        if ('送迎' in (k or '')) and pickup_said: continue
        for line in frags(v):
            tl=plain(line)
            if len(tl)>=4 and tl in blob: continue
            if hours_said and ('10:30' in tl or '11:00' in tl) and ('17:00' in tl or '14:30' in tl): continue
            if lunch_ps and is_lunch(line): continue
            if pickup_said and '送迎' in tl and len(tl)<=12: continue
            info_ps.append(line); blob+=tl
    def src_of(src):
        src=str(src)
        return src if src.endswith(('.jpg','.jpeg','.png','.webp')) else src+'.jpg'
    def picture(src,alt,kind=''):
        extra=' dayori' if kind=='dayori' else ''
        lazy='' if kind=='cover' else ' loading="lazy"'
        return f'<div class="pic{extra}"><img src="{rel}img/{src_of(src)}" alt="{esc(alt)}"{lazy}></div>'
    def paras(items):
        return ''.join(f'<p>{p}</p>' for p in items)
    flip_next=True
    def spread(txt,picture_html,soft=False,cover=False):
        nonlocal flip_next
        if cover:
            return f'<section class="spread cover">{picture_html}{txt}</section>'
        flipped=flip_next; flip_next=not flip_next
        cls='spread'+(' flip' if flipped else '')+(' soft' if soft else '')
        inner=(txt+picture_html) if flipped else (picture_html+txt)
        return f'<section class="{cls}">{inner}</section>'
    role='<br>'.join(esc(x) for x in (d.get('copy') or []) if str(x).strip())
    lead=d.get('sub') or ''
    hero=d.get('photo') or 'panda'
    o=f'<main id="book"><article class="book"><section class="spread cover">{picture(hero,"おもちゃの棚と、床に座るパンダのぬいぐるみ","cover")}<div class="txt"><p class="role">{role}</p><h1>{esc(d.get("name") or "レオ")}</h1>{leo_consult_html(rel)}<p class="lead">{lead}</p></div></section>'
    def solo(inner):
        nonlocal flip_next
        flipped=flip_next; flip_next=not flip_next
        return f'<section class="spread solo{" flip" if flipped else ""}"><div class="txt">{inner}</div></section>'
    if open_ps: o+=solo(paras(open_ps))
    for seg in pre:
        body=paras(lines_of(seg['ps']))
        if seg['img']: o+=spread(f'<div class="txt">{body}</div>',picture(seg['img'][0],seg['img'][1]))
        elif body: o+=solo(body)
    for s in story:
        body=f'{f"<h2>{s["h"]}</h2>" if s["h"] else ""}{paras(lines_of(s["ps"]))}'
        imgs=s['imgs']
        if imgs:
            o+=spread(f'<div class="txt">{body}</div>',picture(imgs[0][0],imgs[0][1]))
            for im in imgs[1:]: o+=spread('<div class="txt"></div>',picture(im[0],im[1]))
        else: o+=solo(body)
    o+=spread(f'<div class="txt">{paras(lunch_ps+info_ps)}</div>',picture('leo-dayori.png','レオだより','dayori'),soft=True)
    o+=leo_days_html()
    o+='<section class="end" id="contact">'
    if evals:
        o+=f'<p class="evalh">{evals["h"]}</p>'
        if evals['ps']: o+=paras(lines_of(evals['ps']))
        if evals['links']:
            def ext(html):
                html=_re.sub(r'\sstyle="[^"]*"','',html)
                def add(m):
                    tag=m.group(0)
                    if m.group(1).startswith('http') and 'target=' not in tag:
                        tag=tag[:-1]+' target="_blank" rel="noopener">'
                    return tag
                return _re.sub(r'<a href="([^"]*)"[^>]*>',add,html)
            o+='<p class="evals">'+' '.join(ext(x) for x in evals['links'])+'</p>'
    blurbs={'leo/parent-training/':'関わり方を変えます。','leo/assessment/':'WISC-V・新版K式。'}
    slot=_slot('parents'); h4=slot.get('h4') or []
    for i,(n,u) in enumerate(d.get('rel') or []):
        line=h4[i][1][0] if i<len(h4) and h4[i][1] else blurbs.get(u,'')
        o+=f'<p><a href="{rel}{u}">{esc(n)}</a>{("　"+_soft(line)) if line else ""}</p>'
    tel=d.get('tel') or TEL
    o+=f'<h2>{esc(d.get("cta_h") or "見学を申し込む")}</h2><p><a href="tel:{tel.replace("-","")}">{esc(CHROME.get("tel_label") or "電話")}</a></p><p><a href="{rel}contact/">{esc(CHROME.get("line_label") or "問合せフォーム")}</a></p>'
    return o+'</section></article></main>'

_td=_top_doc()
if _td:
    apply_card_overrides(_td.get('cards'))
    load_chrome(_td)
for d in PAGES: service_page(d)

# ---------- TOP ----------
def card(k,rel=''):
    _,n,u,c,l,t=SV[k]
    if k in ('assess','employment','stress','agent','sct','training','kokyu'):
        th=''
    elif t:
        th=f'<div class="th" style="background-image:url({rel}img/{t}.jpg)"></div>'
    else:
        th=f'<div class="th t"><b>{ {"ryozanpaku":"RYOZAN","kintoun":"KINTOUN"}.get(k,n)}</b></div>'
    if k=='suishodama': th=f'<div class="th t" style="background:#f5f5f3"><img src="{rel}img/suisho_mark_ink.svg" alt="水晶玉 ロゴ" style="width:60%;max-width:130px"></div>'
    if k=='rydeen': th=f'<div class="th t" style="background:#05070d"><img src="{rel}img/rydeen_logo.webp" alt="RYDEEN ロゴ" style="width:72%;max-width:150px;aspect-ratio:1;border-radius:50%"></div>'
    return f'<a class="sc" href="{rel}{u}">{th}<div class="bd"><p class="nm">{n}</p><p class="ct">{c}</p><p class="ln">{l}</p></div></a>'
TOPC=dict(copy=['環境調整という、','メンタルヘルスケアです。'],sub='',entry_h='どなたの相談ですか。',entry_p='診断も、病院に行ったことも、手続きの知識も要りません。書類と手続きはこちらで進めます。',aud=[(a[0],a[1],a[3],a[5]) for a in AUD])
VAC_ENTRY_CSS='''
.vac-entry{display:flex;align-items:center;gap:12px;margin:22px auto 0;padding:12px 16px;max-width:520px;background:#fff;color:#2b3334;border-radius:12px;text-align:left;box-shadow:0 8px 24px rgba(0,0,0,.18)}
.vac-entry:hover{color:#144e54}
.vac-badge{flex:0 0 auto;background:#c2410c;color:#fff;font-weight:800;font-size:14px;letter-spacing:.06em;border-radius:999px;padding:6px 12px;line-height:1.35}
.vac-copy{display:flex;flex-direction:column;line-height:1.45}
.vac-copy b{font-size:16px}
.vac-copy span{font-size:13px;font-weight:600}
'''
def vac_entry_html():
    return '<a class="vac-entry" href="ryozanpaku/"><span class="vac-badge">空室 残りわずか</span><span class="vac-copy"><b>梁山泊</b><span>見学・入居のご相談を受け付けています</span></span></a>'
def patch_top_vacancy():
    """手置きトップに、梁山泊の空室入口だけ足す。"""
    fp=_o.path.join(OUT,'index.html')
    html=open(fp,encoding='utf-8').read()
    orig=html
    if 'id="vac-entry-css"' not in html:
        html=html.replace('</head>','<style id="vac-entry-css">'+VAC_ENTRY_CSS+'</style></head>',1)
    if 'class="vac-entry"' not in html:
        needle='<span class="where">三重県四日市市</span>\n    </div>'
        if needle not in html:
            return
        html=html.replace(needle, needle+'\n    '+vac_entry_html(), 1)
    if html!=orig:
        open(fp,'w',encoding='utf-8').write(html)

def top():
    # 公開トップは手置きHTML（テキストH1付き）。ビルドで上書きするとヒーローが戻る。
    if _o.path.isfile(_o.path.join(OUT,'index.html')) and not _o.environ.get('REBUILD_TOP'):
        patch_top_vacancy()
        return
    global TOPC
    rel=''
    cf=CONTENT and _o.path.join(CONTENT,'top.md')
    if cf and _o.path.exists(cf) and not DUMP:
        TOPC=CI.parse_top(open(cf,errors='ignore').read(),TOPC)
        apply_card_overrides(TOPC.get('cards'))
        load_chrome(TOPC)
    if DUMP: open(_o.path.join(DUMP,'top.md'),'w').write(CI.top_md(TOPC))
    TA={k:(lead,hint) for k,lab,lead,hint in TOPC['aud']}
    M=(CHROME.get('misc') or {})
    def TL(k): return _slines(M.get(k))
    hero_acc=(TL('hero_acc') or ['名古屋西ICから車で約30分／三岐線 山城駅から徒歩5分／四日市駅から三岐バス「団地下」'])[0]
    sns_h='SNS'; col_nm=None; sbtn={'X':'Xで最新の投稿を見る','Instagram':'Instagramで見る','Threads':'Threadsで見る'}; btns=[]
    for raw in TL('sns'):
        x=_re.sub(r'^[-*・]\s*','',raw).strip()
        if not x or (x.startswith('（') and x.endswith('）')): continue
        if x.startswith('見出し：') or x.startswith('見出し:'): sns_h=x.split('：',1)[-1].split(':',1)[-1].strip(); continue
        if '：' in x and x.split('：',1)[0].strip() in sbtn: sbtn[x.split('：',1)[0].strip()]=x.split('：',1)[1].strip(); continue
        if '見る' in x or '投稿を見る' in x: btns.append(x); continue
        if col_nm is None: col_nm=x
        else: btns.append(x)
    for i,b in enumerate(btns[:3]): sbtn[['X','Instagram','Threads'][i]]=b
    acc_h=''; acc_items=['三岐線 山城駅から徒歩5分','四日市駅から三岐バス「団地下」','本部：三重県四日市市山城町59-4']; acc_btn='アクセスを見る'; big=None
    hl=[]; items=[]; seen_big=False
    for raw in TL('access'):
        x=_re.sub(r'^[-*]\s*','',raw).strip()
        if x.startswith('ボタン：') or x.startswith('ボタン:'): acc_btn=x.split('：',1)[-1].split(':',1)[-1].strip(); continue
        if '車で' in x and '分' in x: big=x; seen_big=True; continue
        if not seen_big: hl.append(x)
        else: items.append(x)
    if items: acc_items=items
    if hl: acc_h='<br>'.join(html.escape(x) for x in hl)
    big_html=None
    if big:
        m=_re.match(r'^(.+?)\s*から車で\s*(\d+)\s*分\s*$',big.strip())
        big_html=(html.escape(m.group(1))+'<br>から車で <em>'+m.group(2)+'</em>分') if m else html.escape(big)
    pb=TL('partner_btn'); partner_btn=pb[0] if pb else '企業・支援機関の方へ →'
    ct=TL('contact'); ct_h=ct[0] if ct else '相談する'; ct_p='<br>'.join(html.escape(x) for x in ct[1:]) if len(ct)>1 else 'どの事業か決まっていなくてもかまいません。'
    o=head(rel,'星心会｜環境調整という、メンタルヘルスケアです。名古屋から30分（三重県四日市市）','星心会は、環境調整によるメンタルヘルスケアを行う三重県四日市市の専門組織です。ご本人、ご家族、お子さまの保護者、企業・支援機関の方へ、それぞれの事業を用意しています。診断も手続きの知識も要りません。名古屋西ICから車で約30分です。','')+header(rel)
    o+=f'''<section class="hero"><div class="bg" style="background-image:url(img/hero_top.jpg);background-position:50% 88%"></div>
<div class="hin"><div class="hlogo"><img src="img/mark_white.svg" alt=""><span>星心会</span></div><p class="en">SEISHINKAI · YOKKAICHI</p>
<p class="copy" style="margin-top:18px">{''.join(f'<span>{x}</span>' for x in TOPC['copy'])}</p>{f'<p class="sub" style="font-size:16px">{TOPC["sub"]}</p>' if TOPC.get('sub') else ''}
</div><p class="acc">{html.escape(hero_acc)}</p></section>
<section class="blk" id="entry" style="max-width:1040px;padding-bottom:10px"><div class="h"><span class="en">ENTRY</span><h2>{TOPC['entry_h']}</h2><p>{TOPC['entry_p']}</p></div>
<div class="aud" style="grid-template-columns:repeat(2,minmax(0,1fr))">{''.join(f'<a href="#{k}">{lab}<small>{TA[k][1]} ↓</small></a>' for k,lab,en,lead,ks,hint in AUD)}</div></section>'''
    for k,lab,en,lead,ks,hint in AUD:
        o+=f'<section class="blk" id="{k}" style="max-width:1040px;padding-top:44px"><div class="h"><span class="en">{en}</span><h2>{lab}</h2><p>{TA[k][0]}</p></div><div class="cards">'+''.join(card(x) for x in ks)+'</div>'
        if k=='partners': o+=f'<p style="margin-top:18px"><a class="btn" href="business/">{html.escape(partner_btn)}</a></p>'
        o+='</section>'
    o+='''<section class="blk wide" id="news"><div class="h"><h2>SNS</h2></div><div class="snsw">
<div class="snsb"><p class="en sl">X</p><div class="tt"><p class="nm">世界のメンタルヘルス・ニュース</p><p class="hd">@gcbfhq</p></div><div class="snss"><a class="xc" href="https://x.com/gcbfhq/status/2113412690064327131" target="_blank" rel="noopener"><time>2026年10月23日</time><p>マレーシアの公的相談電話「Talian HEAL 15555」(毎日8時〜24時)を、保健省が段階的に24時間化する方針。待ち時間を減らす折り返し電話も検討中。相談で一番多い悩みは「仕事のストレス」だという。開設から4年。 #メンタルヘルス #マレーシア</p></a><a class="xc" href="https://x.com/gcbfhq/status/2113060017540591787" target="_blank" rel="noopener"><time>2026年10月22日</time><p>カザフスタンでは、国の名簿に登録しないと「心理士」を名乗れなくなりました。9月施行の新法で、「サイコ〜」と紛らわしい肩書きも禁止。自称ヒーラーの締め出しが狙いです。登録の猶予は1年、10月13日には職業基準も発効。 #カザフスタン #メンタルヘルス</p></a><a class="xc" href="https://x.com/gcbfhq/status/2112710209227436094" target="_blank" rel="noopener"><time>2026年10月21日</time><p>1〜6のうち「4」だけ抜けた番号。中国の全国統一こころの相談電話「12356」は、「没四(4がない)」と「没事(大丈夫)」をかけて「大丈夫ダイヤル」と呼ばれる。広東省では330人が24時間交代で、月4.5万件超の電話を受ける。 #メンタルヘルス #中国</p></a></div><a class="go" href="https://x.com/gcbfhq" target="_blank" rel="noopener">Xで最新の投稿を見る</a></div>
<div class="snsb"><p class="en sl">INSTAGRAM</p><div class="tt"><p class="nm">星心会</p><p class="hd">@psr_seishinkai</p></div><div class="igg"><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/02_rainbow.jpg" alt="星心会のInstagram投稿" loading="lazy"></a><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/03_harvest.jpg" alt="星心会のInstagram投稿" loading="lazy"></a><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/10_marigold.jpg" alt="星心会のInstagram投稿" loading="lazy"></a><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/16_firewood_stove.jpg" alt="星心会のInstagram投稿" loading="lazy"></a><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/09_mabo_tofu.jpg" alt="星心会のInstagram投稿" loading="lazy"></a><a href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener"><img src="img/insta/21_plant_window.jpg" alt="星心会のInstagram投稿" loading="lazy"></a></div><a class="go" href="https://www.instagram.com/psr_seishinkai/" target="_blank" rel="noopener">Instagramで見る</a></div>
<div class="snsb thc"><p class="en sl">THREADS</p><div class="tt"><p class="nm">星心会</p><p class="hd">@psr_seishinkai</p></div><div class="thb"><p class="thm">@</p></div><a class="go" href="https://www.threads.com/@psr_seishinkai" target="_blank" rel="noopener">Threadsで見る</a></div>
</div></section>
<style>#news.blk{display:block}#news .h{margin-bottom:28px}.tt .hd{font-size:13px;opacity:.6;margin:2px 0 0}.xc{display:block;padding:14px 0;border-bottom:1px solid rgba(0,0,0,.15);color:inherit;text-decoration:none}.xc time{display:block;font-size:12px;opacity:.6;margin-bottom:6px}.xc p{font-size:14px;line-height:1.75;margin:0}.snsw{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;align-items:stretch}.snsb{height:500px;display:flex;flex-direction:column;gap:12px;border-top:2px solid currentColor;padding-top:12px;min-width:0}.snsb .sl{margin:0}.snss{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;min-height:0}.snss blockquote.twitter-tweet{margin:0 0 14px;padding:12px 0;border-bottom:1px solid rgba(0,0,0,.15);font-size:14px;line-height:1.7}.snss .twitter-tweet-rendered{margin:0 0 12px!important}.igg{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}.igg img{width:100%;aspect-ratio:1;object-fit:cover;display:block}.snsb .nm{font-size:18px;font-weight:700;line-height:1.4;margin:0}.snsb .go{margin-top:auto}.thb{flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px;background:#f3f3f1;padding:24px}.thm{font-size:72px;font-weight:700;line-height:1;margin:0}.tht{font-size:14px;margin:0}@media(max-width:800px){.snsw{grid-template-columns:1fr}.snsb{height:auto}.snss{height:440px;flex:none}.thb{min-height:220px}}</style>
'''
    o+='''<div class="dark"><section class="blk wide"><div class="h"><span class="en">ACCESS</span><h2>名古屋から<br>30分です。</h2></div><div>
<p class="big30">名古屋西IC<br>から車で <em>30</em>分</p>
<img class="stph" src="img/yamashiro_st.jpg" alt="三岐線 山城駅" loading="lazy" width="1600" height="1201" style="width:20%;height:auto;display:block;margin-top:24px"><ul class="lst" style="margin-top:24px;border-top-color:rgba(255,255,255,.4)"><li style="border-color:rgba(255,255,255,.12)">三岐線 山城駅から徒歩5分</li><li style="border-color:rgba(255,255,255,.12)">四日市駅から三岐バス「団地下」</li><li style="border-color:rgba(255,255,255,.12)">本部：三重県四日市市山城町59-4</li></ul>
<a class="go" href="access/" style="margin-top:28px">アクセスを見る</a></div></section></div>
<section class="cta" id="contact"><p class="en" style="color:var(--hi)">CONTACT</p><h2>相談する</h2><p style="font-size:13px;opacity:.7;margin-top:8px">どの事業か決まっていなくてもかまいません。</p>
<div class="row"><a class="o" href="tel:0593150697">電話</a><a class="w" href="contact/">問合せフォーム</a></div><a class="tnum" href="tel:0593150697">059-315-0697</a></section>'''
    o=o.replace('<h2>SNS</h2>',f'<h2>{html.escape(sns_h)}</h2>',1)
    if col_nm: o=o.replace('<p class="nm">世界のメンタルヘルス・ニュース</p>',f'<p class="nm">{html.escape(col_nm)}</p>',1)
    if big_html: o=o.replace('<p class="big30">名古屋西IC<br>から車で <em>30</em>分</p>',f'<p class="big30">{big_html}</p>',1)
    o=o.replace('>Xで最新の投稿を見る</a>',f'>{html.escape(sbtn["X"])}</a>',1)
    o=o.replace('>Instagramで見る</a>',f'>{html.escape(sbtn["Instagram"])}</a>',1)
    o=o.replace('>Threadsで見る</a>',f'>{html.escape(sbtn["Threads"])}</a>',1)
    o=o.replace('<h2>名古屋から<br>30分です。</h2>',f'<h2>{acc_h}</h2>' if acc_h else '',1)
    o=o.replace('<li style="border-color:rgba(255,255,255,.12)">三岐線 山城駅から徒歩5分</li><li style="border-color:rgba(255,255,255,.12)">四日市駅から三岐バス「団地下」</li><li style="border-color:rgba(255,255,255,.12)">本部：三重県四日市市山城町59-4</li>',''.join(f'<li style="border-color:rgba(255,255,255,.12)">{html.escape(x)}</li>' for x in acc_items),1)
    o=o.replace('>アクセスを見る</a>',f'>{html.escape(acc_btn)}</a>',1)
    o=o.replace('<h2>相談する</h2>',f'<h2>{html.escape(ct_h)}</h2>',1)
    o=o.replace('どの事業か決まっていなくてもかまいません。',ct_p,1)
    # トップは承認済みの index.html を正とする。ここから書き戻すと、手置きの配色と構成が消える。
    if os.path.isfile(os.path.join(OUT,'index.html')): return
    o+=footer(rel); write('',o)
top()

# ---------- business index（工事中。本文のカードは出さない） ----------
construction_page('business/','企業・支援機関の方へ')

# ---------- about ----------
def about(rel): return f'''<section class="blk wide"><div class="h"><span class="en">PHILOSOPHY</span><h2>理念</h2></div><div>
<p class="big30" style="font-size:34px">まず、情緒の安定です。</p><p style="margin-top:14px;font-size:15px">メンタルヘルス不調に、まず必要なのは情緒の安定です。星心会は「あらぶる心を鎮める」ための環境を、住まい・日中・仕事・人間関係の全方位から整えます。公的制度は、そのための手段として使います。</p></div></section>
<div class="gal"><img src="{rel}img/forest_work.jpg" alt="森の整備" loading="lazy"><img src="{rel}img/harvest.jpg" alt="収穫" loading="lazy"><img src="{rel}img/ikebana.jpg" alt="生け花" loading="lazy"><img src="{rel}img/karate_studio.jpg" alt="道場" loading="lazy"></div>
<section class="blk wide"><div class="h"><span class="en">NAME</span><h2>名称の由来</h2></div><p style="font-weight:600;font-size:21px;line-height:2.1;letter-spacing:.12em">星に心があるならば<br>それを感じ取れるくらい<br>心こまやかな人たちの<br>集まりでありたいと考えています</p></section>
<section class="blk wide" style="padding-top:0"><div class="h"><span class="en">PROFILE</span><h2>法人概要</h2></div><dl class="info">
<dt>法人名</dt><dd>{ORG}</dd><dt>所在地</dt><dd>{ADDR}</dd><dt>電話</dt><dd>{TEL}</dd><dt>設立</dt><dd>令和3年12月13日</dd><dt>従業員数</dt><dd>15名</dd><dt>代表者</dt><dd>齊藤 連</dd>
<dt>スタッフ</dt><dd>公認心理師・精神保健福祉士などの有資格者</dd></dl></section>
<section class="blk wide" style="padding-top:0"><div class="h"><span class="en">REPRESENTATIVE</span><h2>代表</h2></div><div class="prose"><p><b>齊藤 連</b>（さいとう・れん）<br>公認心理師／精神保健福祉士／第二種衛生管理者／農福連携技術支援者（農林水産省認定）</p>
<p>1984年、三重県津市生まれです。早稲田大学第一文学部東洋哲学専修を卒業後、毎日新聞グループに入社しました。東京での6年間の企業勤務を経て精神保健福祉士に転身し、精神科デイケアに6年間勤務したのち、2022年に独立開業しました。現在、同朋大学大学院でメンタルヘルスのリハビリテーションを研究しています。</p></div></section>'''
simple_page('about/','星心会について｜理念・法人概要・代表｜三重県四日市市','一般社団法人 心理社会的リハビリテーション・星心会の理念「まず、情緒の安定です。」と、法人概要、代表プロフィールを掲載しています。三重県四日市市山城町。','星心会について','ABOUT',about,photo='walker')

# ---------- access ----------
MAP='https://www.google.com/maps/search/?api=1&query='
def access(rel): return f'''<section class="blk wide"><div class="h"><span class="en">FROM NAGOYA</span></div><div><p class="big30">名古屋西IC<br>から車で <em>30</em>分</p><img class="stph" src="{rel}img/yamashiro_st.jpg" alt="三岐線 山城駅" loading="lazy" width="1600" height="1201" style="width:20%;height:auto;display:block;margin-top:24px">
<ul class="lst" style="margin-top:22px"><li><b>車</b>名古屋西ICから約30分です。</li><li><b>電車</b>三岐鉄道三岐線「山城」駅から徒歩5分です。</li><li><b>バス</b>四日市駅から三岐バスで「団地下」下車です。</li></ul><p style="margin-top:14px"><a href="{rel}access/nagoya/" style="display:inline;color:var(--hi)">名古屋方面からの行き方 →</a></p></div></section>
<section class="blk wide" style="padding-top:0"><div class="h"><span class="en">LOCATIONS</span><h2>拠点</h2></div><ul class="lst">
<li><b>本部・梁山泊</b>〒512-8048 三重県四日市市山城町59-4<br><a href="{MAP}三重県四日市市山城町59-4" target="_blank" rel="noopener" style="display:inline;color:var(--hi)">地図を開く</a></li>
<li><b>茶夢・レオ</b>〒512-8055 三重県四日市市あさけが丘2-1-42（山城駅から徒歩12分）<br><a href="{MAP}三重県四日市市あさけが丘2-1-42" target="_blank" rel="noopener" style="display:inline;color:var(--hi)">地図を開く</a></li>
<li><b>しちりんの会</b>三重県菰野町田光（詳しい場所は申し込み後にご案内します）</li></ul></section>
<section class="cta"><p class="en" style="color:var(--hi)">CONTACT</p><h2>相談する</h2><div class="row"><a class="o" href="tel:0593150697">電話</a><a class="w" href="{rel}contact/">問合せフォーム</a></div><a class="tnum" href="tel:0593150697">059-315-0697</a></section>'''
simple_page('access/','アクセス｜名古屋西ICから車で30分・三岐線山城駅から徒歩5分｜星心会（三重県四日市市）','星心会へは、名古屋西ICから車で約30分、三岐線山城駅から徒歩5分です。四日市駅から三岐バス「団地下」も利用できます。所在地は三重県四日市市山城町59-4です。','アクセス','ACCESS',access,photo='rainbow')

# ---------- faq ----------
FAQ=[('費用はかかりますか？','事業によります。公的制度を使う事業は所得に応じた負担上限があり、多くの場合、自己負担なしまたは低額です。しちりんの会は自費参加（食材費込み3,000円）、梁山泊は一般の賃貸住居で、家賃は月8万円で、朝夕食事付きです。'),
('診断がなくても相談できますか？','できます。診断の有無は問いません。'),('家族から相談してもいいですか？','受け付けます。本人が動けない状態でも、家族からの相談で始められます。'),
NAGOYA,('どこに相談すればいいかわかりません。','どの事業か決まっていなくても、059-315-0697、または問合せフォームへご連絡ください。'),('名古屋からどのくらいかかりますか？','名古屋西ICから車で約30分です。三岐線 山城駅から徒歩5分、四日市駅から三岐バス「団地下」も利用できます。'),
('病院に通っていないと使えませんか？','使えます。通院の有無を前提にしていません。生活と環境の側から組み立てます。'),('人間関係に疲れています。どこに相談すればいいですか？','しちりんの会に参加するか、住まいごと変えたい方は梁山泊をご覧ください。')]
FAQ_CATS=[('全体・はじめての方','common',FAQ),
('子ども（レオ・発達検査・ペアレントトレーニング）','kids',[('レオは何歳から利用できますか？','2歳から18歳までです。小学校入学前は児童発達支援、小学生以降は放課後等デイサービスとして利用します。'),('受給者証はどこで申請しますか？','お住まいの市町です。四日市市はこども発達支援課（059-354-8064）、菰野町は子ども家庭課 発達支援係（059-391-1226）です。詳しくは<a href="{r}guide/jukyushasho/" style="display:inline;color:var(--hi)">受給者証ガイド</a>をご覧ください。'),('発達検査の料金は？','WISC-V（小1〜高2）・新版K式（未就学児）とも各25,000円（税込）です。事前面談、検査、結果報告書、フィードバック面談を含みます。'),('ペアレントトレーニングの費用は？','レオの利用者とそのご家族は無料、それ以外の方は1回4,000円です。水曜午前の予約制です。')]),
('日中の居場所（茶夢）','work',[('茶夢の営業時間は？','平日11時〜15時です。短時間からの利用もできます。'),('人と話すのが苦手でも茶夢を利用できますか？','できます。少人数で活動しており、話さずに過ごすことも前提にしています。')]),
('住まい・訪問（梁山泊・金斗雲）','home',[('梁山泊の費用は？','家賃は月8万円で、朝夕食事付きです。'),('金斗雲はどこまで訪問しますか？','四日市市・菰野町を中心とした三重県内です。'),('家族が家から出られません。','金斗雲で、ご家族からの相談を受け付けます。無理に外へ連れ出すことはしません。')]),
('自費の会（しちりんの会）','env',[('しちりんの会の費用は？','食材費込み3,000円です。手続きも診断も要りません。')])]
FAQ_ALL=[(q,a.replace('{r}','')) for _,_,l in FAQ_CATS for q,a in l]
def faqb(rel):
    o='<section class="blk"><ul class="lst" style="margin-bottom:24px">'+''.join(f'<li><a href="#{k}"><span>{t}</span></a></li>' for t,k,_ in FAQ_CATS)+'</ul>'
    for t,k,l in FAQ_CATS:
        o+=f'<h2 id="{k}" style="font-size:20px;margin:40px 0 12px;letter-spacing:.08em">{t}</h2>'+''.join(f'<div class="faq-q"><h3>{q}</h3><p>{a.replace("{r}",rel)}</p></div>' for q,a in l)
    return o+'<p style="margin-top:30px;font-size:14px">事業ごとの質問は各ページにあります。</p><ul class="lst" style="margin-top:10px">'+''.join(f'<li><a href="{rel}{s[2]}#faq"><span>{s[1]}</span></a></li>' for s in SVCS if not under_construction(s[2]) and s[2]!='business/agent-consulting/')+'</ul></section>'
simple_page('faq/','よくある質問｜費用・診断・受給者証・事業別｜星心会','星心会のよくある質問を、全体・子ども・働く・住まい・環境調整の事業別にまとめています。費用、診断の有無、受給者証の申請先、名古屋からのアクセスなど。',"よくある質問",'FAQ',faqb,ld=[faq_ld(FAQ_ALL)])


# ---------- guide / news / access nagoya ----------
GCSS="""<style>.gd{max-width:960px;margin:0 auto;padding:40px 20px 60px}.gd h2{font-size:21px;letter-spacing:.08em;margin:48px 0 16px;text-align:center}.gd .lead{text-align:center;font-size:15px;margin:0 0 8px}.gd .src{font-size:12px;opacity:.7;text-align:center;margin-top:10px}.gd .src a{color:inherit}
.tree{display:flex;flex-direction:column;align-items:center}.q{border:2px solid currentColor;border-radius:999px;padding:10px 24px;font-weight:700}.split{display:grid;grid-template-columns:1fr 1fr;gap:16px;width:100%;margin-top:0}.br{display:flex;flex-direction:column;align-items:center}.br .ln{width:2px;height:26px;background:currentColor;opacity:.5}.tag{font-size:13px;font-weight:700;padding:3px 12px;border-radius:999px;color:#fff}.kid .tag{background:#e0884a}.adl .tag{background:#4a7fb5}.box{border-radius:14px;padding:16px;width:100%;margin-top:10px;text-align:center}.kid .box{background:rgba(224,136,74,.12);border:1.5px solid #e0884a}.adl .box{background:rgba(74,127,181,.12);border:1.5px solid #4a7fb5}.box b{display:block;font-size:16px;margin-bottom:4px}.box small{display:block;font-size:12px;opacity:.8}.box .tel{display:block;font-size:18px;font-weight:700;margin-top:6px;text-decoration:none;color:inherit}.city{font-size:12px;font-weight:700;opacity:.7;margin-top:12px}
.gsteps{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;counter-reset:s}.st{position:relative;border:1.5px solid currentColor;border-radius:12px;padding:14px 10px 12px;text-align:center;font-size:13px;line-height:1.6}.st:before{counter-increment:s;content:counter(s);display:block;width:28px;height:28px;line-height:28px;margin:0 auto 6px;border-radius:50%;background:#333;color:#fff;font-weight:700}.st b{display:block;font-size:14px}.st:not(:last-child):after{content:"▶";position:absolute;right:-11px;top:50%;transform:translateY(-50%);font-size:11px;opacity:.6}.st.hi{background:rgba(0,0,0,.04)}
.cmp{width:100%;border-collapse:collapse;font-size:14px}.cmp th,.cmp td{border:1px solid rgba(0,0,0,.18);padding:10px;text-align:center;vertical-align:middle}.cmp th{background:rgba(0,0,0,.05)}.cmp .k{color:#e0884a;font-weight:700}.cmp .a{color:#4a7fb5;font-weight:700}
.map{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}.map a{display:block;border-radius:12px;padding:14px;text-decoration:none;color:inherit;text-align:center}.map .kid{background:rgba(224,136,74,.12);border:1.5px solid #e0884a}.map .adl{background:rgba(74,127,181,.12);border:1.5px solid #4a7fb5}.map .any{border:1.5px dashed currentColor}.map b{display:block;font-size:17px}.map small{display:block;font-size:12px;opacity:.8;margin-top:2px}.map .u{display:inline-block;font-size:11px;margin-top:6px;padding:1px 8px;border-radius:999px;border:1px solid currentColor}
.help{text-align:center;border:2px solid currentColor;border-radius:16px;padding:20px;margin-top:40px}.help a{color:inherit;font-weight:700;font-size:18px;text-decoration:none;margin:0 10px;white-space:nowrap}
@media(max-width:720px){.gsteps{grid-template-columns:1fr}.st:not(:last-child):after{content:"▼";right:50%;top:auto;bottom:-14px;transform:translateX(50%)}.split{gap:8px}.box{padding:12px 8px}}</style>"""
def guide(rel):
    Y='https://www.city.yokkaichi.lg.jp/www/contents/1576567962929/index.html'; K='https://www2.town.komono.mie.jp/www/contents/1001000000989/index.html'
    return GCSS+f"""<div class="gd">
<p class="lead">福祉サービスを使うには、<b>お住まいの市町</b>が出す「受給者証」が必要です。<br>事業所の場所ではなく、住んでいる市町に申請します。</p>
<h2>① どこに申請する？</h2>
<div class="tree"><div class="q">使う人は何歳？</div><div class="split">
<div class="br kid"><div class="ln"></div><span class="tag">18歳未満（子ども）</span><div class="city">四日市市</div><div class="box"><b>こども発達支援課</b><small>総合会館5階</small><a class="tel" href="tel:0593548064">059-354-8064</a><small>※面談の予約が必要</small></div><div class="city">菰野町</div><div class="box"><b>子ども家庭課 発達支援係</b><small>菰野町役場</small><a class="tel" href="tel:0593911226">059-391-1226</a></div></div>
<div class="br adl"><div class="ln"></div><span class="tag">18歳以上（大人）</span><div class="city">四日市市</div><div class="box"><b>障害福祉課</b><small>市役所</small><a class="tel" href="tel:0593548527">059-354-8527</a></div><div class="city">菰野町</div><div class="box"><b>健康福祉課 社会福祉係</b><small>菰野町役場</small><a class="tel" href="tel:0593911123">059-391-1123</a></div></div>
</div></div>
<p class="src">出典：<a href="{Y}" target="_blank" rel="noopener">四日市市</a>／<a href="{K}" target="_blank" rel="noopener">菰野町</a>／三重県「市町窓口」（2026年11月確認）</p>
<h2>② 受給者証が届くまで</h2>
<div class="gsteps"><div class="st"><b>相談・申請</b>市町の窓口へ</div><div class="st"><b>計画案</b>相談支援事業所が作成</div><div class="st"><b>提出</b>計画案を市町へ</div><div class="st"><b>支給決定</b>受給者証が届く</div><div class="st hi"><b>契約・利用</b>事業所と契約</div></div>
<div class="help" style="margin-top:18px">手続きで迷ったときは、電話または<a href="{rel}contact/">問合せフォーム</a>へご連絡ください。</div>
<p class="src">大人のサービスでは、種類により障害支援区分の認定が入ります。くわしい流れは窓口でご確認ください。</p>
<h2>③ 子どもと大人のちがい</h2>
<table class="cmp"><tr><th></th><th class="k">子ども（18歳未満）</th><th class="a">大人（18歳以上）</th></tr>
<tr><th>制度</th><td>障害児通所支援</td><td>障害福祉サービス</td></tr>
<tr><th>受給者証</th><td>通所受給者証</td><td>障害福祉サービス受給者証</td></tr>
<tr><th>主なサービス</th><td>児童発達支援<br>放課後等デイサービス</td><td>生活介護／就労継続支援B型<br>居宅介護 など</td></tr>
<tr><th>費用</th><td colspan="2">所得に応じた負担上限あり（多くは無料〜低額）</td></tr>
<tr><th>無償化</th><td>3歳になって初めての4月から<br>就学前の3年間は無料</td><td>―</td></tr>
<tr><th>診断</th><td colspan="2">事業所の利用に診断は問いません（星心会）</td></tr></table>
<h2>④ 星心会ではどこを使う？</h2>
<div class="map">
<a class="kid" href="{rel}leo/"><b>レオ</b><small>児童発達支援・放課後等デイサービス</small><span class="u">通所受給者証</span></a>
<a class="adl" href="{rel}chamu/"><b>茶夢</b><small>生活介護・日中の居場所</small><span class="u">障害福祉サービス受給者証</span></a>
<a class="adl" href="{rel}kintoun/"><b>金斗雲</b><small>居宅介護・訪問</small><span class="u">障害福祉サービス受給者証</span></a>
<a class="any" href="{rel}leo/assessment/"><b>発達検査・ペアトレ</b><small>受給者証なし・自費</small><span class="u">受給者証不要</span></a>
<a class="any" href="{rel}ryozanpaku/"><b>梁山泊</b><small>住まい（家賃 月8万円）</small><span class="u">受給者証不要</span></a>
<a class="any" href="{rel}shichirin/"><b>しちりんの会</b><small>自費参加 3,000円</small><span class="u">手続き不要</span></a>
<a class="any" href="{rel}kokyu/"><b>オンライン呼吸法教室</b><small>毎週火曜 9:30〜10:00・月額3,000円</small><span class="u">受給者証不要</span></a>
</div>
<div class="help">手続きがわからないときは、電話または問合せフォームへご連絡ください。<br><a href="tel:0593150697">本部 059-315-0697</a><a href="tel:07069670011">レオ 070-6967-0011</a><a href="{rel}contact/">問合せフォーム</a></div>
</div>"""
simple_page('guide/jukyushasho/','受給者証ガイド｜子ども・大人の申請窓口（四日市市・菰野町）｜星心会','福祉サービスに必要な受給者証を図解。18歳未満は通所受給者証、18歳以上は障害福祉サービス受給者証。四日市市・菰野町の窓口と流れ、星心会のどの事業所で使えるかをまとめました。','受給者証ガイド','GUIDE',guide)
NEWS=[
    ('2027-01-02','福祉事業所向け「AIエージェント導入支援」を新料金・既存PC対応に刷新しました','agent-consulting','入力データが学習に使われない法人向けAIエージェント導入支援へ刷新しました。今のPCでそのまま使えて、梅128,000円・竹245,000円・松498,000円（税別）です。','business/agent-consulting/'),
    ('2026-12-29','ストレスチェック実施者養成研修（オンライン完結）を公開しています','stress-check-training','歯科医師・看護師・精神保健福祉士・公認心理師の方を対象とした、1日1科目・オンライン完結の研修をご案内しています。','business/stress-check-training/'),
    ('2026-11-04','受給者証ガイドを公開しました','guide','児童発達支援・放課後等デイサービスを使うための通所受給者証について、四日市市・菰野町の窓口と流れをまとめたページを公開しました。','guide/jukyushasho/'),
]
def news(rel): return '<section class="blk wide">'+''.join(f'<article class="news-card" id="{k}"><span class="ndate">{d}</span><h2>{t}</h2><p>{b}</p><p style="margin-top:10px"><a href="{rel}{u}" style="display:inline;color:var(--hi);font-weight:600">詳しく見る →</a></p></article>' for d,t,k,b,u in NEWS)+'</section>'
simple_page('news/','お知らせ｜星心会（三重県四日市市）','星心会からのお知らせです。','お知らせ','NEWS',news,ld=[{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"url":BASE+"/news/#"+k} for i,(d,t,k,b,u) in enumerate(NEWS)]}])
def nagoya(rel): return f'''<section class="blk wide prose"><p>星心会の本部（三重県四日市市山城町59-4）は、名古屋から車で約30分です。名古屋にお住まいの方の相談も受け付けています。</p>
<h2 style="font-size:20px;margin:30px 0 10px">車で</h2><p>名古屋西ICから約30分です。</p>
<h2 style="font-size:20px;margin:30px 0 10px">電車・バスで</h2><ul class="lst"><li>三岐鉄道三岐線「山城」駅から徒歩5分（本部・梁山泊）</li><li>同駅から徒歩12分（茶夢・レオ／四日市市あさけが丘2-1-42）</li><li>四日市駅から三岐バスで「団地下」下車</li></ul><p>名古屋から近鉄・JRで四日市方面へ出て、三岐線またはバスに乗り継ぎます。運行時刻は各交通機関でご確認ください。</p>
<h2 style="font-size:20px;margin:30px 0 10px">名古屋在住の方が利用できる事業</h2><ul class="lst"><li><a href="{rel}ryozanpaku/"><span>梁山泊</span></a>　名古屋をはじめ、日本全国から入居できます（家賃 月8万円・朝夕食事付き）。</li><li><a href="{rel}shichirin/"><span>しちりんの会</span></a>　自費参加で、名古屋からも参加できます。</li>
<li><a href="{rel}kokyu/"><span>オンライン呼吸法教室</span></a>　Google Meet。毎週火曜 9:30〜10:00。名古屋からも参加できます。</li></ul>
<p>公的制度を使う事業は、お住まいの市区町村によって使える制度が異なります。初回連絡時に確認し、手続きはこちらで進めます。金斗雲の訪問は三重県内のみです。</p><p><a href="{rel}access/" style="display:inline;color:var(--hi)">アクセス全体を見る</a>　／　相談 059-315-0697</p></section>'''
simple_page('access/nagoya/','名古屋からのアクセス｜名古屋西ICから車で約30分｜星心会（三重県四日市市）','名古屋から星心会（三重県四日市市山城町）へは、名古屋西ICから車で約30分。三岐線山城駅から徒歩5分。名古屋在住の方が利用できる事業も紹介します。','名古屋からのアクセス','FROM NAGOYA',nagoya)

# ---------- contact ----------
# contact/index.html は手編集。ファイルがあるときは書き戻さない。
# 公開の問い合わせ方法は電話と問合せフォームのみ。公式LINEは公開しない。
CONTACT_BLURB='星心会への相談は、電話059-315-0697、または問合せフォームで受け付けます。'
_CONTACT_OPTIONS=['決まっていない','しちりんの会','自立支援寮　梁山泊','生活介護事業所　茶夢','訪問支援　金斗雲','児発・放デイ　レオ','ペアレントトレーニング','発達検査','雇用定着サポート','ストレスチェック','エージェントコンサル','ストレスチェック実施者養成研修','研修','オンライン呼吸法教室']
def contact(rel): return f'''<section class="blk"><div class="h"><span class="en">FORM</span><h2>フォーム</h2></div>
<p style="font-size:14px">このフォームの内容は、東京のデータベースに保存します。受付の処理は国外で行われる可能性があります。通知メールや自動返信はありません。</p>
<p style="font-size:13px;color:var(--soft);margin-top:8px">営業・勧誘目的のご連絡はご遠慮ください。</p>
<style>.hero.contact-hero{{min-height:0}}.hero.contact-hero .hin{{padding:20px 24px 16px}}#contact-intake{{scroll-margin-top:80px}}@media(max-width:899px){{.hero.contact-hero .hin h1,.hero.contact-hero .hin h1.long{{margin:8px 0 !important;font-size:24px !important}}}}.form label{{display:block;font-size:14px;font-weight:600;margin:16px 0 6px}}.form input,.form select,.form textarea{{width:100%;padding:12px 14px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink);font:inherit}}.form textarea{{min-height:140px;resize:vertical}}.form button:disabled{{opacity:.55;cursor:not-allowed;transform:none}}.form .hp{{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}}#contact-error:empty{{display:none}}#contact-error{{color:#9f1239;font-size:14px}}</style>
<form id="contact-intake" class="form" method="post" action="/contact/" onsubmit="return false" novalidate>
<label for="contact-service">相談したい事業</label><select id="contact-service" name="service">{''.join(f'<option>{html.escape(s)}</option>' for s in _CONTACT_OPTIONS)}</select>
<label for="contact-name">お名前</label><input id="contact-name" name="name" type="text" autocomplete="name" maxlength="80" required>
<label for="contact-email">メールアドレス</label><input id="contact-email" name="email" type="email" autocomplete="email" maxlength="254" required>
<label for="contact-body">内容（要点のみ）</label><textarea id="contact-body" name="body" maxlength="2000" required></textarea>
<div class="hp" aria-hidden="true"><input id="leave_blank_hp" name="leave_blank_hp" type="text" tabindex="-1" autocomplete="new-password" aria-hidden="true" data-lpignore="true" data-1p-ignore="true" data-bwignore="true" data-form-type="other" value=""></div>
<button class="btn" type="submit" disabled style="margin-top:18px;width:100%">送信</button>
<p id="contact-status" role="status" style="margin-top:8px">送信は停止しています。受付の準備が終わるまで、このフォームからは送れません。お電話 <a href="tel:0593150697">059-315-0697</a> をご利用ください。</p>
<p id="contact-error" role="alert" style="margin-top:8px"></p>
<p style="font-size:12px;color:var(--soft);margin-top:8px"><a href="{rel}privacy/">プライバシーポリシー</a>が適用されます。</p></form></section>
<section class="blk" data-track="contact"><div class="h"><span class="en">TEL</span><h2>電話</h2></div><a class="big30" href="tel:0593150697" style="text-decoration:none;letter-spacing:.08em">059-315-0697</a><p style="color:var(--soft);font-size:13px;margin-top:6px">星心会（本部・全事業の窓口）</p>
<ul class="lst" style="margin-top:20px"><li><b>レオ</b><a href="tel:07069670011" style="display:inline">070-6967-0011</a></li></ul></section>'''
def _finish_contact_page():
    fp=os.path.join(OUT,'contact','index.html')
    if os.path.isfile(fp):
        print('contact: preserved hand-edited page')
        return
    simple_page('contact/','問合せフォーム｜電話059-315-0697｜星心会（三重県四日市市）',CONTACT_BLURB,'問合せフォーム','CONTACT',contact,hero_min='0',fab_href='#contact-intake',hero_extra_class='contact-hero')
    rel='../'
    o=open(fp,encoding='utf-8').read()
    stopper='''<script>
/* Stop GA4 enhanced form_submit on this form. Register before gtag.js.
   A lead is contact_inquiry_accepted only after the server stores the inquiry. */
document.addEventListener('submit', function (e) {
  var f = e.target;
  if (!f || f.id !== 'contact-intake') return;
  e.preventDefault();
  e.stopPropagation();
  e.stopImmediatePropagation();
  f.dispatchEvent(new CustomEvent('contact-intake-submit'));
}, true);
</script>
'''
    o=o.replace('<!-- Google tag (gtag.js) -->', stopper+'<!-- Google tag (gtag.js) -->', 1)
    o=o.replace(f'<script src="{rel}assets/site.js"></script>', f'<script src="{rel}assets/contact-config.js"></script>\n<script type="module" src="{rel}assets/contact-intake.mjs"></script>\n<script src="{rel}assets/site.js"></script>', 1)
    o=o.replace(f'href="{rel}assets/site.css?v=20261229a"', f'href="{rel}assets/site.css?v=20261229a"', 1)
    open(fp,'w',encoding='utf-8').write(o)
_finish_contact_page()

# ---------- privacy ----------
def priv(rel): return f'''<section class="blk prose"><p>{ORG}（以下「当法人」）は、相談・問い合わせ等で取得した個人情報を、次のとおり取り扱います。</p>
<p><b>問合せフォーム</b><br>ウェブサイトの問合せフォームに書かれた内容は、東京のデータベースに保存します。受付の処理は国外で行われる可能性があります。このフォームから通知メールや自動返信は送りません。</p>
<p><b>1. 利用目的</b><br>相談・問い合わせへの回答、サービスの提供と連絡のために利用します。</p><p><b>2. 第三者提供</b><br>法令に基づく場合を除き、本人の同意なく第三者に提供しません。</p>
<p><b>3. 管理</b><br>漏えい・滅失を防ぐため、適切に管理します。</p><p><b>4. 開示・訂正・削除</b><br>本人からの求めに応じ、法令に従って対応します。</p>
<p><b>5. アクセス解析</b><br>本サイトでは、アクセス解析ツールを使用する場合があります。</p><p><b>6. 窓口</b><br>{ORG}　{ADDR}　TEL {TEL}</p></section>'''
simple_page('privacy/','プライバシーポリシー｜星心会','星心会のプライバシーポリシーです。','プライバシーポリシー','PRIVACY',priv)

# ---------- sitemap page ----------

def write_leo_faq():
    path='leo/faq/'
    title='レオのよくある質問｜放課後等デイサービス・児童発達支援｜四日市市あさけが丘'
    desc='四日市市あさけが丘の児童発達支援・放課後等デイサービス「レオ」のよくある質問です。対象年齢、診断、受給者証、費用、送迎、見学、利用の流れをまとめています。'
    qa=leo_llmo.faq_resolved(relof(path))
    simple_page(path,title,desc,'レオのよくある質問','LEO FAQ',leo_llmo.faq_body,ld=[faq_ld(qa)],sub='児童発達支援・放課後等デイサービス｜四日市市あさけが丘')

INFO=[('企業・支援機関の方へ','business/'),('お知らせ','news/'),('受給者証ガイド','guide/jukyushasho/'),('名古屋からのアクセス','access/nagoya/'),('法人情報','about/'),('アクセス','access/'),('よくある質問','faq/'),('レオのよくある質問','leo/faq/'),('問合せフォーム','contact/'),('プライバシーポリシー','privacy/')]
ALL=[('トップ','')]+[(s[1],s[2]) for s in SVCS]+INFO
write_leo_faq()
def smap(rel):
    o='<section class="blk"><ul class="lst"><li><a href="'+rel+'"><span>トップ</span></a></li></ul>'
    for _,lab,en,_,ks,_h in AUD: o+=f'<h3 style="margin:30px 0 8px;font-size:15px">{lab}</h3><ul class="lst">'+''.join(f'<li><a href="{rel}{SV[k][2]}"><span>{SV[k][1]}</span></a></li>' for k in ks)+'</ul>'
    return o+'<h3 style="margin:30px 0 8px;font-size:15px">INFO</h3><ul class="lst">'+''.join(f'<li><a href="{rel}{u}"><span>{n}</span></a></li>' for n,u in INFO if not under_construction(u))+'</ul></section>'
simple_page('sitemap/','サイトマップ｜星心会','星心会のサイトマップです。対象者別に事業を並べています。','サイトマップ','SITEMAP',smap)
# 休止ページは noindex のまま残し、サイトマップには出さない。robots.txt では塞がない。
PAUSED_PATHS={'suishodama/','rydeen/'}
def indexable(u): return (u or '') not in PAUSED_PATHS and not under_construction(u)
LASTMOD={'ryozanpaku/':'2026-11-22'}
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}/{u}</loc>'+(f'<lastmod>{LASTMOD[u]}</lastmod>' if u in LASTMOD else '')+'</url>\n' for n,u in dict.fromkeys(ALL+[('サイトマップ','sitemap/')]) if indexable(u))+'</urlset>\n')

# ---------- 404 (absolute-free: uses JS to find base) ----------
o=head('/seishinkai-preview/','ページが見つかりません｜星心会','','404.html')
o=o.replace('<link rel="canonical" href="'+BASE+'/404.html">','')
o=o.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex">'+'''<script>/* 404 is served at any depth: rewrite relative links to site root */document.write('<base href="'+(location.pathname.startsWith('/seishinkai-preview/')?'/seishinkai-preview/':'/')+'">')</script>''',1)
o=o.replace('href="/seishinkai-preview/','href="')
write('404.html',o+header('')+'<section class="blk" style="text-align:center;min-height:60svh"><p class="en" style="color:var(--hi)">404</p><h1 style="font-weight:600;font-size:30px;letter-spacing:.14em;margin:10px 0 20px">ページが見つかりません</h1><a class="btn" href="./">トップへ</a> <a class="btn" href="contact/" style="background:var(--hi)">問合せフォーム</a></section>'+footer(''))

# ---------- robots / llms ----------
# 水晶玉と RYDEEN は休止ページの noindex を読ませるため、Disallow しない。
open(OUT+'/robots.txt','w').write('\n'.join([
    'User-agent: *',
    'Allow: /',
    'Disallow: /archive/',
    'Disallow: /design-gallery/',
    'Sitemap: '+BASE+'/sitemap.xml',
    '',
    'User-agent: Twitterbot',
    'Allow: /',
    '',
    'User-agent: GrokBot',
    'Allow: /',
    '',
    'User-agent: xAI-SearchBot',
    'Allow: /',
    '',
])+'\n')
L=f'''# 星心会（{ORG}）
> 環境調整によるメンタルヘルスケアを行う、三重県四日市市の専門組織です。名古屋西ICから車で約30分、三岐線山城駅から徒歩5分、四日市駅から三岐バス「団地下」も利用できます。電話は{TEL}、所在地は{ADDR}です。代表者は齊藤 連です。相談は電話または問合せフォームで受け付けます。水晶玉とRYDEENは休止中のため、下の現行事業には入れていません。

眠れない、気分の波がある、仕事が続かない、親元にいると息が詰まる、といった悩みに環境調整で対応します。目的は情緒の安定です。精神科にも公的支援にも縁がなかった人を主な対象にしています。書類と手続きは星心会が進めます。相談は電話またはフォームで受け付けます。事業は対象者別に掲載しています（同じ事業が複数の対象に載ることがあります）。

'''
for _,lab,en,lead,ks,_h in AUD:
    L+=f'## {lab}向け\n{lead}\n'+''.join(f'- [{SV[k][1]}]({BASE}/{SV[k][2]}): {'。'.join(x for x in (SV[k][3],SV[k][4]) if x)}\n' for k in ks)+'\n'
L+='''補足：
- 茶夢は統合失調症・自閉症の方のための日中の居場所です。
- メンタルピアレジデンス・梁山泊は、障害者雇用で働く人の住まいです。一般の賃貸住居で、居宅介護を利用できます。受給者証は不要です。精神障害のある人は、雇用されても仕事が続かないことが多いです。ハローワーク紹介で一般企業（就労継続支援A型を除く）に就職した人の、就職後1年の職場定着率は49.3%です（障害者職業総合センター「障害者の就業状況等に関する調査研究」調査研究報告書No.137、2017年）。栄養豊かな食事、居宅介護による家事のサポート、社会経験豊富な職員からのアドバイスがあります。親元を出て働きながら暮らせます。日本全国から入居できます。就職活動の足がかりにも使えます。障害者雇用で働いている方、障害者雇用での就職を目指す方にも向いています。入居できるのは男性の方です（部屋は5室、2027年1月時点で空室1）。企業・JEED・ハローワーク・労働局からの紹介・連携は本部（059-315-0697）が窓口です。
- しちりんの会は自費参加です（手続き・診断不要、不定期土曜11:00〜、三重県菰野町田光、食材費込み3,000円）。
- ストレスチェック実施者養成研修は、歯科医師・看護師・精神保健福祉士・公認心理師が対象です。Google Meetのリアルタイム開催で、科目1 2時間・科目2 1.5時間・科目3 1.5時間の計5時間です。受講料は3科目12,800円、科目1免除（衛生管理者）10,800円（いずれも税込）です。申込：https://training.psr-seishinkai.org/
- 発達検査はWISC-V（小1〜高2）・新版K式（未就学児）で、各25,000円（税込）です。
- オンライン呼吸法教室は、毎週火曜 9:30〜10:00（30分）、Google Meetです。カメラはオフでも参加できます。個人は月額3,000円。法人はご相談ください。医療や治療の代わりではありません。申し込みは問合せフォーム（https://psr-seishinkai.org/contact/?service=kokyu ）または電話 059-315-0697 です。

## その他
'''+''.join(f'- [{n}]({BASE}/{u})\n' for n,u in INFO[:5])+'\n## SNS\n'+''.join(f'- {n}: {u}\n' for n,u in SNS)
open(OUT+'/llms.txt','w').write(L)

# ---------- redirect stubs ----------
RED=[('tanden/','kokyu/'),('aboutus/','about/'),('dormitory/','ryozanpaku/'),('retreat/','kintoun/'),('kissa/','chamu/'),('j/privacy/','privacy/'),
('当事者様/','contact/'),('当事者様/無料お役立ちai/','contact/'),('保護者様/','leo/'),('保護者様/子どもの情緒安定-児発-放デイ/','leo/'),('保護者様/ペアレントトレーニング/','leo/parent-training/'),
('保護者様/発達検査/','leo/assessment/'),('保護者様/無料-お子様の学習支援ai/','leo/'),('企業様/','business/'),('企業様/職場ストレスチェック/','business/stress-check/'),('企業様/障害者雇用サポート/','business/employment/'),
('福祉-教育-医療関係者様/','business/'),('福祉-教育-医療関係者様/aiコンサル/','business/agent-consulting/'),('福祉-教育-医療関係者様/児童指導員-研修/','business/training/'),('福祉-教育-医療関係者様/消防コンサル/','business/'),
('services/子どもの情操教育/','leo/')]
REDIRECT_INDEXABLE={'services/子どもの情操教育/'}
for old,new in RED:
    r='../'*old.count('/')+new
    robots='' if old in REDIRECT_INDEXABLE else '<meta name="robots" content="noindex">'
    write(old,f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">{robots}<title>移動しました｜星心会</title><link rel="canonical" href="{BASE}/{new}"><meta http-equiv="refresh" content="0; url={r}"><script>location.replace("{r}"+location.hash)</script></head><body><p>このページは移動しました：<a href="{r}">{BASE}/{new}</a></p></body></html>')
open(OUT+'/.nojekyll','w').write('')
print('placeholders:',sorted(PH))

import sys as _sy
for _x in DUPLOG: print('DUP',*_x,file=_sy.stderr)

# ---------- 追記ブロック（FAQ・1日の流れ等。手置きHTMLにも差し込む） ----------
import enhance as _enh; _enh.run(OUT)

def stamp_ga():
    """手置きページも含め、gtag config に content_group と business を入れる。"""
    root=_o.path.abspath(OUT)
    for dirpath, dirnames, filenames in _o.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('archive','design-gallery')]
        for name in filenames:
            if not name.endswith('.html'): continue
            fp=_o.path.join(dirpath, name)
            rel=_o.path.relpath(fp, root).replace('\\','/')
            page='' if rel=='index.html' else rel[:-len('index.html')] if rel.endswith('/index.html') else rel
            text=open(fp,encoding='utf-8').read()
            group=content_group(page)
            config=f"gtag('config', '{GA_ID}', {{'content_group': '{group}', 'business': '{group}'}});"
            setline=f"gtag('set', {{'business': '{group}'}});"
            nxt=_re.sub(r"gtag\('config', 'G-XVX8LZ4DXC'(?:, \{[^}]*\})?\);", config, text, count=1)
            if "gtag('set', {'business':" not in nxt and "gtag('js', new Date());" in nxt:
                nxt=nxt.replace("gtag('js', new Date());", "gtag('js', new Date());\n"+setline, 1)
            if nxt!=text:
                open(fp,'w',encoding='utf-8').write(nxt)

def normalize_apex_urls():
    """手置きHTMLも含め、www をapexへ揃え、正規の canonical と og:url を付ける。"""
    root=_o.path.abspath(OUT)
    www=('https://www.psr-seishinkai.org','http://www.psr-seishinkai.org')
    changed=0
    for dirpath, dirnames, filenames in _o.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git','archive','_src')]
        for name in filenames:
            if not name.endswith('.html'): continue
            fp=_o.path.join(dirpath, name)
            rel=_o.path.relpath(fp, root).replace('\\','/')
            text=open(fp,encoding='utf-8').read()
            nxt=text
            for w in www:
                nxt=nxt.replace(w, BASE)
            nxt=nxt.replace('//www.psr-seishinkai.org', '//psr-seishinkai.org')
            is_gallery=rel.startswith('design-gallery/')
            is_404=rel=='404.html'
            is_stub=('移動しました' in nxt and 'location.replace' in nxt)
            if is_gallery:
                if 'name="robots"' not in nxt:
                    if '<meta charset="utf-8">' in nxt:
                        nxt=nxt.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex">',1)
                    elif '<head>' in nxt:
                        nxt=nxt.replace('<head>','<head><meta name="robots" content="noindex">',1)
            elif not is_404 and not is_stub:
                if rel=='index.html':
                    path=''
                elif rel.endswith('/index.html'):
                    path=rel[:-len('index.html')]
                else:
                    path=rel
                canon=BASE+'/'+path
                if _re.search(r'<link\s+rel="canonical"', nxt, _re.I):
                    nxt=_re.sub(r'(<link\s+rel="canonical"\s+href=")[^"]*(")', r'\1'+canon+r'\2', nxt, count=1, flags=_re.I)
                else:
                    tag='<link rel="canonical" href="'+canon+'">'
                    if '<meta charset="utf-8">' in nxt:
                        nxt=nxt.replace('<meta charset="utf-8">','<meta charset="utf-8">'+tag,1)
                    elif '<head>' in nxt:
                        nxt=nxt.replace('<head>','<head>'+tag,1)
                if _re.search(r'<meta\s+property="og:url"', nxt, _re.I):
                    nxt=_re.sub(r'(<meta\s+property="og:url"\s+content=")[^"]*(")', r'\1'+canon+r'\2', nxt, count=1, flags=_re.I)
                elif 'rel="canonical"' in nxt:
                    nxt=_re.sub(
                        r'(<link\s+rel="canonical"\s+href="'+_re.escape(canon)+r'"\s*/?>)',
                        r'\1\n<meta property="og:url" content="'+canon+'">',
                        nxt, count=1, flags=_re.I)
            if nxt!=text:
                open(fp,'w',encoding='utf-8').write(nxt)
                changed+=1
    print('normalize_apex_urls: updated', changed, 'files')

stamp_ga()
normalize_apex_urls()

# AIエージェント向け構造化データ・llms.txt（手置きページにも最後に反映する）
import agent_data as _agent_data; _agent_data.run(OUT)
