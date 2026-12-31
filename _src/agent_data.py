# AIエージェント向けの構造化データと llms.txt の事業所一覧。
# 公開ページに書かれている事実だけを載せる。不明な項目は省く。
# 各事業所の内容を変えたら、ここも合わせて直す。
import copy, json, os, re

BASE = 'https://psr-seishinkai.org'
ORG_ID = BASE + '/#org'
WEEKDAYS = ['https://schema.org/' + d for d in ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday')]
HQ = {'@type': 'PostalAddress', 'postalCode': '512-8048', 'addressCountry': 'JP',
      'addressRegion': '三重県', 'addressLocality': '四日市市', 'streetAddress': '山城町59-4'}
ASAKE = {'@type': 'PostalAddress', 'postalCode': '512-8055', 'addressCountry': 'JP',
         'addressRegion': '三重県', 'addressLocality': '四日市市', 'streetAddress': 'あさけが丘2-1-42'}

def hours(opens, closes, days=None):
    return {'@type': 'OpeningHoursSpecification', 'dayOfWeek': list(days or WEEKDAYS),
            'opens': opens, 'closes': closes}

# 現在公開している各ページの本文に合わせる（content/*.md より新しい記載を優先）。
OFFICES = [
    {
        'path': 'leo/', 'name': 'レオ', 'type': ['ChildCare', 'LocalBusiness'],
        'serviceType': '児童発達支援・放課後等デイサービス',
        'address': ASAKE, 'addressText': '〒512-8055 三重県四日市市あさけが丘2-1-42 2F',
        'telephone': '070-6967-0011',
        'areaServed': ['四日市市', '菰野町', '川越町', '朝日町', '東員町', '桑名市'],
        'hours': hours('10:00', '18:00'),
        'audience': {'@type': 'PeopleAudience', 'audienceType': '発達が気になる子ども（診断の有無は問わない）',
                     'suggestedMinAge': 2, 'suggestedMaxAge': 18},
        'props': [
            ('対象', '2歳〜18歳。小学校入学前は児童発達支援、小学生以降は放課後等デイサービス。診断の有無は問わない'),
            ('定員', '10名（児童発達支援・放課後等デイサービス）'),
            ('営業日・営業時間', '月曜日〜金曜日 10:00〜18:00（土日・祝日・年末年始は休み）'),
            ('サービス提供時間', '10:30〜17:30。1部 10:30〜14:30、2部 放課後〜17:00。夏休みなどの長期休みは10:30〜14:00の部と、終園後〜17:00の部の二部制'),
            ('送迎', '四日市市、菰野町、川越町、朝日町、東員町、桑名市。状況により保護者に送迎をお願いすることもある'),
            ('空き状況（2027年1月時点）', '火・木・金 空きあり'),
        ],
    },
    {
        'path': 'chamu/', 'name': '茶夢', 'type': 'LocalBusiness',
        'serviceType': '障害福祉サービス・生活介護（共生型）',
        'address': ASAKE, 'addressText': '〒512-8055 三重県四日市市あさけが丘2-1-42',
        'telephone': '059-315-0697',
        'areaServed': ['四日市市', '三重県'],
        'hours': hours('11:00', '15:00'),
        'audience': {'@type': 'Audience', 'audienceType': '統合失調症・自閉症の方（強度行動障害も相談可）'},
        'props': [
            ('対象', '統合失調症・自閉症の方（強度行動障害も相談可）'),
            ('人数', '利用者5人以下の少人数制'),
            ('営業日・営業時間', '平日 11:00〜15:00（土日祝休、短時間利用可）'),
            ('送迎', '応相談'),
            ('空き状況（2027年1月時点）', '火・水・木 空きあり'),
        ],
    },
    {
        'path': 'kintoun/', 'name': '金斗雲', 'type': 'Organization',
        'serviceType': '居宅介護（訪問支援）',
        'telephone': '059-315-0697',
        'areaServed': ['四日市市', '菰野町', '三重県'],
        'audience': {'@type': 'Audience', 'audienceType': '外に出にくい方、そのご家族'},
        'props': [
            ('対象', '外に出にくい方、そのご家族'),
            ('訪問地域', '三重県四日市市・菰野町を中心に三重県内。地域によっては対応できない場合がある'),
        ],
    },
    {
        'path': 'ryozanpaku/', 'name': '梁山泊', 'type': 'Residence',
        'serviceType': '一般の賃貸住居（メンタルピアレジデンス）',
        'address': HQ, 'addressText': '〒512-8048 三重県四日市市山城町59-4',
        'telephone': '059-315-0697',
        'areaServed': ['日本', '四日市市', '三重県'],
        'audience': {'@type': 'Audience', 'audienceType': '障害者雇用（精神）で働く男性、障害者雇用での就職を目指す男性'},
        'props': [
            ('対象', '障害者雇用（精神）で働く男性、障害者雇用での就職を目指す男性。受給者証は不要。全国から入居可'),
            ('部屋数', '5室'),
            ('家賃', '月8万円（朝夕食事付き）'),
            ('入居時の費用', '入居支度金 合計16万円'),
            ('空き状況（2027年1月時点）', '空室1'),
        ],
    },
]

OTHERS = [
    {
        'path': 'shichirin/', 'name': 'しちりんの会',
        'serviceType': '自費参加のバーベキューの会',
        'address': {'@type': 'PostalAddress', 'addressCountry': 'JP', 'addressRegion': '三重県',
                    'addressLocality': '菰野町', 'streetAddress': '田光'},
        'addressText': '三重県菰野町田光（詳しい場所は申し込み後に案内）',
        'telephone': '059-315-0697',
        'props': [
            ('開催日時', '不定期の土曜日 11:00〜'),
            ('参加費用', '食材費込み3,000円。医療・福祉の手続きは不要'),
        ],
    },
    {
        'path': 'kokyu/', 'name': 'オンライン呼吸法教室',
        'serviceType': 'オンライン呼吸法教室',
        'telephone': '059-315-0697',
        'hours': hours('09:30', '10:00', ['https://schema.org/Tuesday']),
        'audience': {'@type': 'Audience', 'audienceType': '障害者雇用で働いている方。障害福祉雇用に取り組む企業は社員のために申し込み可'},
        'props': [
            ('対象', '障害者雇用で働いている方。障害福祉雇用に取り組む企業は社員のために申し込み可'),
            ('開催日時', '毎週火曜 9:30〜10:00（30分）'),
            ('形式', 'Google Meet'),
            ('料金', '個人は月額3,000円。法人は相談'),
        ],
    },
]

def props(o):
    return [{'@type': 'PropertyValue', 'name': n, 'value': v} for n, v in o['props']]

def service_updates(o):
    u = {'serviceType': o['serviceType'], 'additionalProperty': props(o)}
    for k in ('audience', 'areaServed'):
        if k in o:
            u[k] = copy.deepcopy(o[k])
    if 'hours' in o:
        u['hoursAvailable'] = copy.deepcopy(o['hours'])
    return u

def service_node(o):
    n = {'@type': 'Service', '@id': BASE + '/' + o['path'] + '#service',
         'name': o['name'], 'url': BASE + '/' + o['path'],
         'provider': {'@id': ORG_ID}, 'telephone': o['telephone']}
    if 'address' in o:
        n['address'] = copy.deepcopy(o['address'])
    n.update(service_updates(o))
    return n

def place_updates(o):
    u = {}
    if o['type'] == 'Residence':
        u['additionalProperty'] = props(o)
        return u
    u.update({'name': o['name'], 'url': BASE + '/' + o['path'],
              'parentOrganization': {'@id': ORG_ID}, 'telephone': o['telephone']})
    for k in ('address', 'areaServed'):
        if k in o:
            u[k] = copy.deepcopy(o[k])
    if o['type'] == 'Organization':
        u['makesOffer'] = [{'@type': 'Offer', 'itemOffered': service_node(o)}]
    else:
        u['additionalProperty'] = props(o)
    if 'hours' in o:
        u['openingHoursSpecification'] = copy.deepcopy(o['hours'])
    return u

def place_node(o):
    frag = '#office' if o['type'] == 'Organization' else '#place'
    n = {'@type': copy.deepcopy(o['type']), '@id': BASE + '/' + o['path'] + frag,
         'name': o['name'], 'url': BASE + '/' + o['path']}
    n.update(place_updates(o))
    return n

def ld(data):
    s = json.dumps(data, ensure_ascii=False).replace('<', chr(92) + 'u003c')
    return '<script type="application/ld+json">' + s + '</script>'

SCRIPT = re.compile(r'<script\b[^>]*\btype\s*=\s*["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)

def enrich(text, path):
    matches = list(SCRIPT.finditer(text))
    if not matches:
        data = {'@context': 'https://schema.org', '@graph': []}
        target = None
    else:
        target = matches[0]
        data = json.loads(target.group(1))
    before = copy.deepcopy(data)
    graph = data.setdefault('@graph', [])

    # 別の script にある同じ @id も対象にする。
    def find(i):
        for n in graph:
            if isinstance(n, dict) and n.get('@id') == i:
                return n
        return None

    def upsert(n, updates):
        cur = find(n['@id'])
        if cur is None:
            graph.append(n)
        else:
            cur.update(updates)

    if path == '':
        office_nodes = []
        for o in OFFICES:
            if o['type'] == 'Residence':
                continue
            p = place_node(o)
            if o['path'] == 'leo/':
                import leo_llmo
                base = leo_llmo.childcare_node()
                base.update(p)
                p = base
            office_nodes.append(p)
        org = find(ORG_ID)
        if org is None:
            raise RuntimeError('トップページに Organization の構造化データがありません')
        org['subOrganization'] = office_nodes
        for o in OFFICES:
            if o['type'] == 'Residence':
                # 梁山泊は一般の賃貸住居なので、住居とサービスとしてトップにも載せる。
                upsert(place_node(o), place_updates(o))
                upsert(service_node(o), service_updates(o))
    else:
        for o in OFFICES:
            if o['path'] == path:
                upsert(place_node(o), place_updates(o))
                svc = service_node(o)
                updates = service_updates(o)
                if o['type'] == 'Residence':
                    # 既存の対象者（企業・支援機関も含む）の記載は残す。
                    updates.pop('audience', None)
                    updates.pop('serviceType', None)
                upsert(svc, updates)
        for o in OTHERS:
            if o['path'] == path:
                upsert(service_node(o), service_updates(o))

    if target is not None and data == before:
        return text
    tag = ld(data)
    if target is None:
        if '</head>' not in text:
            raise RuntimeError('</head> がありません: ' + path)
        return text.replace('</head>', tag + '\n</head>', 1)
    return text[:target.start()] + tag + text[target.end():]

START = '## 事業所ごとの比較情報'
AI_BOTS = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot',
           'Claude-User', 'anthropic-ai', 'Google-Extended', 'PerplexityBot',
           'Perplexity-User', 'Applebot-Extended']

def llms_section():
    lines = [START, '', 
             '空き状況は記載時点のものです。最新の空き状況は電話または問合せフォーム（' + BASE + '/contact/）へお問い合わせください。', '']
    for o in OFFICES + OTHERS:
        lines += ['### [' + o['name'] + '](' + BASE + '/' + o['path'] + ')', '',
                  '- 種別：' + o['serviceType']]
        for n, v in o['props']:
            lines.append('- ' + n + '：' + v)
        if 'addressText' in o:
            lines.append('- 場所：' + o['addressText'])
        suffix = '' if o['path'] == 'leo/' else '（星心会本部の問い合わせ窓口）'
        lines += ['- 電話：' + o['telephone'] + suffix, '']
    lines += ['### 問い合わせ・アクセス', '',
              '- [問い合わせ](' + BASE + '/contact/)',
              '- [アクセス](' + BASE + '/access/)',
              '- [サイトマップ](' + BASE + '/sitemap.xml)', '']
    return '\n'.join(lines)

def visible_availability(text, path):
    """手置きページに残る表示も、OFFICES の空き状況に合わせる。"""
    info={o['path']:o for o in OFFICES}
    def current(p):
        for n,v in info[p]['props']:
            if n.startswith('空き状況（'):
                return n,v
        raise RuntimeError('空き状況がありません: '+p)

    if path=='leo/':
        n,v=current(path)
        text,count=re.subn(r'<dt>空き状況（[^<]*）</dt>(\s*)<dd>[^<]*</dd>',
                           lambda m:'<dt>'+n+'</dt>'+m.group(1)+'<dd>'+v+'</dd>',text)
    elif path=='chamu/':
        n,v=current(path)
        text,count=re.subn(
            r'(<dd>利用者5人以下の少人数制)(?:（[0-9]{4}年[0-9]{1,2}月時点・[^<]*）|<br><!--availability-->.*?<!--/availability-->)(</dd>)',
            lambda m:m.group(1)+'<br><!--availability-->'+n+'：'+v+'<!--/availability-->'+m.group(2),
            text,flags=re.S)
    elif path=='':
        n,v=current('ryozanpaku/')
        date=n[len('空き状況（'):-1]
        text,count=re.subn(r'(<span class="door-name">自立支援寮 梁山泊 <span class="vac">)[^<]*(</span>)',
                           lambda m:m.group(1)+v+'（'+date+'）'+m.group(2),text)
    else:
        return text
    if count!=1:
        raise RuntimeError('空き状況の表示箇所を確認できません: '+path+' '+str(count))
    return text

def run(out):
    for o in [{'path': ''}] + OFFICES + OTHERS:
        path = o['path']
        fp = os.path.join(out, path, 'index.html')
        if not os.path.isfile(fp):
            raise FileNotFoundError(fp)
        with open(fp, encoding='utf-8') as f:
            text = f.read()
        nxt = visible_availability(enrich(text, path), path)
        if nxt != text:
            with open(fp, 'w', encoding='utf-8') as f:
                f.write(nxt)

    fp = os.path.join(out, 'llms.txt')
    with open(fp, encoding='utf-8') as f:
        text = f.read()
    if START in text:
        text = text[:text.index(START)]
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(text.rstrip() + '\n\n' + llms_section())

    fp = os.path.join(out, 'robots.txt')
    with open(fp, encoding='utf-8') as f:
        text = f.read()
    marker = '# AI agents'
    if marker in text:
        text = text[:text.index(marker)]
    extra = [marker] + ['User-agent: ' + b for b in AI_BOTS] + [
        'Allow: /', 'Disallow: /archive/', 'Disallow: /design-gallery/', '']
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(text.rstrip() + '\n\n' + '\n'.join(extra))
