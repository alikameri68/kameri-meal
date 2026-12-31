#!/usr/bin/env python3
"""Aranabilir sayfaları tazeler. Tekrar çalıştırmak güvenlidir.

  1. sure/*.html   : Türkçe okunuş, başlık, paylaşım görseli, düğmeler, menü
  2. bilinen/*.html: halkın adıyla bildiği ayetler (Ayetel Kürsi, Amenerrasulü…)
  3. index.html    : hafif karşılama sayfası (tam uygulama: uygulama.html)
  4. hakkinda, gizlilik, sureler, 404, manifest
  5. ayet/*.html   : scripts/ayet_sayfalari.py
Meal, dipnot ve Arapça metne dokunulmaz; hepsi data/ ve sure/ içinden olduğu gibi alınır.
Kullanım: python3 scripts/sayfalar.py
"""
import html, json, os, re, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(KOK); sys.path.insert(0, 'scripts')
AD = 'Yüce Kur’an Meali'; ESKI = 'Kamerî Meali Şerif'; SITE = 'https://yucekuranmeali.com.tr/'
EK = json.load(open('scripts/ek.json', encoding='utf-8')); e = html.escape


def veri(n):
    s = open('data/s%03d.js' % n, encoding='utf-8').read(); return json.loads(s[s.index('(') + 1:s.rindex(')')])


def oku_html(t):
    return re.sub(r'\(([^()]*)\)', r'<span class="vs">(\1)</span>', e(t, quote=False))


def cuz(s, a):
    n = 1
    for i, (x, y) in enumerate(EK['juz']):
        if (s, a) >= (x, y): n = i + 1
    return n


def yaz(yol, t):
    os.makedirs(os.path.dirname(yol) or '.', exist_ok=True)
    if not os.path.exists(yol) or open(yol, encoding='utf-8').read() != t: open(yol, 'w', encoding='utf-8').write(t)


def nav(k):
    return ('<nav class="tnav" id="menu"><a href="%ssureler.html">Sureler</a><a href="%sbilinen-ayetler.html">Bilinen ayetler</a><a href="%snamaz-sureleri.html">Namaz sureleri</a><a href="%suygulama.html">Uygulama</a>'
            '<a href="%shakkinda.html">Hakkında</a></nav><div class="tdug">') % (k, k, k, k, k)


def ortak(h, k):
    """Bütün sayfalarda ortak: site adı, menü, paylaşım görseli türü."""
    h = h.replace(ESKI + ' Android uygulamasının', '@@UYG@@').replace(ESKI, AD).replace('@@UYG@@', ESKI + ' Android uygulamasının')
    h = re.sub(r'<small>Yüce Kur’an meali</small></span></a>', '<small>Arapçası, okunuşu, anlamı</small></span></a>', h)
    if 'class="tdug"' not in h:
        h = re.sub(r'<nav class="tnav">.*?(<button type="button" class="ico" data-theme-toggle.*?</button>)</nav></header>',
                   lambda m: nav(k) + m.group(1) + '<button type="button" class="ico t-menu" data-menu aria-expanded="false" aria-controls="menu" aria-label="Menü">☰</button></div></header>', h, flags=re.S)
    if 'class="tdug"' in h and 'namaz-sureleri.html' not in h: h = re.sub(r'(<a href="([^"]*)bilinen-ayetler\.html">Bilinen ayetler</a>)', r'\1<a href="\2namaz-sureleri.html">Namaz sureleri</a>', h, count=1)
    h = re.sub(r'href="((?:\.\./)?)index\.html(#[^"]*)"', r'href="\1uygulama.html\2"', h)
    if 'twitter:card' not in h:
        h = h.replace('<meta name="theme-color"', '<meta name="twitter:card" content="summary_large_image"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n<meta name="theme-color"', 1)
    if 'gizlilik.html' not in h:
        h = h.replace('Kaynaklar ve haklar</a></p></footer>', 'Kaynaklar ve haklar</a> · <a href="%sgizlilik.html">Gizlilik</a></p></footer>' % k)
    return h


def meta(h, baslik, acik, gorsel, url=None):
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % e(baslik), h, flags=re.S)
    for a in (r'<meta property="og:title" content="',): h = re.sub('(' + a + ')[^"]*', lambda m: m.group(1) + e(baslik), h)
    if acik:
        for a in (r'<meta name="description" content="', r'<meta property="og:description" content="'): h = re.sub('(' + a + ')[^"]*', lambda m: m.group(1) + e(acik), h)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + SITE + gorsel, h)
    if url is not None:
        for a in (r'<link rel="canonical" href="', r'<meta property="og:url" content="'): h = re.sub('(' + a + ')[^"]*', lambda m: m.group(1) + SITE + url, h)
    return h


def sureler():
    for f in sorted(os.listdir('sure')):
        m = re.match(r'(\d{3})-(.+)\.html$', f)
        if not m: continue
        n = int(m.group(1)); h = open('sure/' + f, encoding='utf-8').read(); d = veri(n)
        h = ortak(h, '../')
        ad = re.search(r'<h1>(.*?)</h1>', h).group(1); ada = html.unescape(ad)
        def li(x):
            a = int(x.group(1)); b = x.group(0)
            b = re.sub(r'<p class="oku">.*?</p>', '', b, flags=re.S)
            return b.replace('<p class="yuc">', '<p class="oku">%s</p><p class="yuc">' % oku_html(d['oku'][a - 1]), 1)
        h = re.sub(r'<li class="ay" id="(\d+)">.*?</li>', li, h, flags=re.S)
        eski = html.unescape(re.search(r'<meta name="description" content="([^"]*)', h).group(1))
        acik = re.sub(r'^(.*? suresi) meali ve Arapçası', r'\1 okunuşu, meali ve Arapçası', eski)
        h = meta(h, '%s Okunuşu, Meali ve Arapçası | %s' % (ada, AD), acik, 'og/sure-%03d.jpg' % n)
        h = h.replace('>Uygulamada aç</a>', '>Tüm özelliklerle aç</a>')
        if 'data-oku-toggle' not in h:
            h = h.replace('<button type="button" class="btn ghost" data-elm-toggle', '<button type="button" class="btn ghost" data-oku-toggle aria-pressed="true">Okunuş</button><button type="button" class="btn ghost" data-elm-toggle', 1)
        # bu surede adıyla bilinen ayetler
        bil = ['<a href="../bilinen/%s.html">%s</a>' % (u['slug'], e(u['ad'])) for u in EK['bilinen'] if any(r[0] == n for r in u['r'])]
        h = re.sub(r'<p class="bil">.*?</p>\n?', '', h, flags=re.S)
        if bil: h = h.replace('<ol class="ayahs">', '<p class="bil"><b>Bu surede:</b> %s</p>\n<ol class="ayahs">' % ''.join(bil), 1)
        yaz('sure/' + f, h)


def bilinen():
    adlar = {}
    for f in os.listdir('sure'):
        m = re.match(r'(\d{3})-(.+)\.html$', f)
        if m: adlar[int(m.group(1))] = f
    kart = []
    for i, u in enumerate(EK['bilinen']):
        s0 = u['r'][0][0]; h = open('sure/' + adlar[s0], encoding='utf-8').read()
        bas, alt = h[:h.find('<main>')], h[h.find('</main>'):]
        parca, yer, ilk = [], [], ''
        cok = len(u['r']) > 1
        for s, a, z in u['r']:
            hs = open('sure/' + adlar[s], encoding='utf-8').read(); ad = html.unescape(re.search(r'<h1>(.*?)</h1>', hs).group(1)); kisa = re.sub(r'\s*Suresi$', '', ad)
            y = '%s %d%s' % (kisa, a, '–%d' % z if z > a else ''); yer.append(y)
            L = []
            for x in range(a, z + 1):
                b = re.search(r'<li class="ay" id="%d">.*?</li>' % x, hs, re.S).group(0)
                if not ilk: ilk = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<p class="yuc">(.*?)</p>', b, re.S).group(1)))
                b = b.replace('id="%d"' % x, 'id="%d-%d" data-ad="%s"' % (s, x, e(ad)), 1)
                b = re.sub(r'data-(play|copy|share)="%d"' % x, r'data-\1="%d:%d"' % (s, x), b)
                L.append(b)
            t = '<h2 class="by"><a href="../sure/%s#%d">%s</a></h2>\n' % (adlar[s], a, e(y)) if cok else ''
            parca.append(t + '<ol class="ayahs">\n%s\n</ol>' % '\n'.join(L))
        kisaad = re.sub(r'\s*\(.*\)$', '', u['ad'])
        baslik = '%s Okunuşu, Anlamı ve Arapçası (%s)' % (kisaad, yer[0]) if not cok else '%s: Arapçası, Okunuşu ve Anlamı' % kisaad
        k = ilk if len(ilk) < 130 else ilk[:130].rsplit(' ', 1)[0] + '…'
        acik = '%s okunuşu, Türkçe anlamı ve Arapçası: %s. %s' % (kisaad, ', '.join(yer), k)
        url = 'bilinen/%s.html' % u['slug']
        x = meta(bas, baslik + ' | ' + AD, acik, 'og/%s.jpg' % u['slug'], url)
        ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': baslik, 'inLanguage': 'tr', 'isPartOf': {'@type': 'WebSite', 'name': AD, 'url': SITE},
              'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Bilinen ayetler', 'item': SITE + 'bilinen-ayetler.html'}, {'@type': 'ListItem', 'position': 2, 'name': u['ad'], 'item': SITE + url}]}}
        x = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', x, flags=re.S)
        x = re.sub(r'<body class="[^"]*" data-sure="\d+" data-ayahs="\d+">', '<body class="pg-sure pg-ayet pg-bil" data-sure="%d" data-ayahs="0">' % s0, x)
        s, a, z = u['r'][0]
        on, so = EK['bilinen'][i - 1], EK['bilinen'][(i + 1) % len(EK['bilinen'])]
        g = ('<main>\n<section class="sh"><span class="k k1"></span><span class="k k2"></span><span class="k k3"></span><span class="k k4"></span>\n'
             '<p class="sh-no"><a href="../bilinen-ayetler.html">Bilinen ayetler</a></p><h1>%s</h1><p class="sh-meta">%s · %d. cüz</p>\n'
             '<div class="sh-acts"><button type="button" class="btn gold" data-play-all>▶ Dinle</button><button type="button" class="btn ghost" data-oku-toggle aria-pressed="true">Okunuş</button>'
             '<button type="button" class="btn ghost" data-elm-toggle aria-pressed="false">Elmalılı meali</button><a class="btn ghost" href="../sure/%s#%d">Surede oku</a></div></section>\n%s\n'
             '<nav class="pn"><a href="%s.html"><small>Önceki</small>‹ %s</a><a href="../bilinen-ayetler.html" class="all">Hepsi</a><a href="%s.html" class="nx"><small>Sonraki</small>%s ›</a></nav>\n') % (
            e(u['ad']), e(', '.join(yer)), cuz(s, a), adlar[s], a, '\n'.join(parca), on['slug'], e(re.sub(r'\s*\(.*\)$', '', on['ad'])), so['slug'], e(re.sub(r'\s*\(.*\)$', '', so['ad'])))
        yaz(url, x + g + alt)
        kart.append((u, yer))
    h = open('sureler.html', encoding='utf-8').read()
    x = meta(h[:h.find('<main>')], 'Bilinen Ayetler: Ayetel Kürsi, Amenerrasulü, Nazar Ayeti… | ' + AD, 'Halkın adıyla bildiği ayetler tek yerde: Ayetel Kürsi, Amenerrasulü, nazar ayeti, Yunus duası, Hasbünallah ve ötekiler. Arapçası, okunuşu ve Türkçe anlamı.', 'og/site.jpg', 'bilinen-ayetler.html')
    g = '<main>\n<section class="list"><h1 class="lh">Bilinen ayetler</h1><p class="lead2">Adıyla bildiğin, ama yerini hatırlayamadığın ayetler. Her birinin Arapçası, okunuşu, anlamı ve sesi içinde.</p>\n<div class="grid g2">%s</div></section>\n' % ''.join(
        '<a class="sc" href="bilinen/%s.html"><span class="st"><b>%s</b><small>%s</small></span></a>' % (u['slug'], e(u['ad']), e(', '.join(y))) for u, y in kart)
    yaz('bilinen-ayetler.html', x.replace('class="pg-home"', 'class="pg-about"') + g + h[h.find('</main>'):])


NAMAZ = [('Her rekâtta', [(1, 1, 7, 'Fâtiha Suresi')]), ('Fâtiha’dan sonra okunan kısa sureler', [(105, 1, 5, 'Fîl Suresi'), (106, 1, 4, 'Kureyş Suresi'), (107, 1, 7, 'Mâûn Suresi'), (108, 1, 3, 'Kevser Suresi'), (109, 1, 6, 'Kâfirûn Suresi'), (110, 1, 3, 'Nasr Suresi'), (111, 1, 5, 'Tebbet Suresi'), (112, 1, 4, 'İhlâs Suresi'), (113, 1, 5, 'Felak Suresi'), (114, 1, 6, 'Nâs Suresi'), (103, 1, 3, 'Asr Suresi')]),
         ('Son oturuşta okunan dualar', [(2, 201, 201, 'Rabbenâ âtinâ'), (14, 41, 41, 'Rabbenağfirlî')]), ('Namazdan sonra', [(2, 255, 255, 'Âyetü’l-Kürsî')])]


def namaz():
    adlar = {int(f[:3]): f for f in os.listdir('sure') if re.match(r'\d{3}-', f)}
    h = open('sure/' + adlar[1], encoding='utf-8').read(); bas, alt = h[:h.find('<main>')].replace('"../', '"'), h[h.find('</main>'):].replace('"../', '"')
    x = meta(bas, 'Namaz Sureleri ve Duaları: Okunuşu, Anlamı ve Arapçası | ' + AD, 'Namazda okunan Fâtiha, kısa sureler, Rabbenâ duaları ve Ayetel Kürsi: Arapçası, Türkçe okunuşu, anlamı ve sesi tek sayfada.', 'og/site.jpg', 'namaz-sureleri.html')
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Namaz Sureleri ve Duaları', 'inLanguage': 'tr', 'isPartOf': {'@type': 'WebSite', 'name': AD, 'url': SITE}}
    x = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', x, flags=re.S)
    x = re.sub(r'<body class="[^"]*" data-sure="\d+" data-ayahs="\d+">', '<body class="pg-sure pg-ayet pg-bil pg-kok" data-sure="1" data-ayahs="0">', x)
    P = []
    for g, L in NAMAZ:
        P.append('<h2 class="nz-g">%s</h2>' % e(g))
        for s, a, z, t in L:
            hs = open('sure/' + adlar[s], encoding='utf-8').read(); ad = html.unescape(re.search(r'<h1>(.*?)</h1>', hs).group(1)); K = []
            for i in range(a, z + 1):
                b = re.search(r'<li class="ay" id="%d">.*?</li>' % i, hs, re.S).group(0).replace('id="%d"' % i, 'id="%d-%d" data-ad="%s"' % (s, i, e(ad)), 1).replace('"../', '"')
                K.append(re.sub(r'data-(play|copy|share)="%d"' % i, r'data-\1="%d:%d"' % (s, i), b))
            P.append('<h3 class="by" id="s%d"><a href="sure/%s#%d">%s</a></h3>\n<ol class="ayahs">\n%s\n</ol>' % (s, adlar[s], a, e(t), '\n'.join(K)))
    git = ''.join('<a href="#s%d">%s</a>' % (s, e(re.sub(' Suresi$', '', t))) for g, L in NAMAZ for s, a, z, t in L)
    g = ('<main>\n<section class="sh"><span class="k k1"></span><span class="k k2"></span><span class="k k3"></span><span class="k k4"></span>\n<p class="sh-no">Ne dediğini bilerek oku</p><h1>Namaz sureleri ve duaları</h1><p class="sh-meta">Arapçası, okunuşu, anlamı ve sesi</p>\n'
         '<div class="sh-acts"><button type="button" class="btn gold" data-play-all>▶ Hepsini dinle</button><button type="button" class="btn ghost" data-oku-toggle aria-pressed="true">Okunuş</button></div></section>\n<p class="bil">%s</p>\n%s\n'
         '<p class="lead2" style="margin-top:22px">Bu sayfada yalnız Kur’an ayetleri var. Sübhâneke, Ettehiyyâtü, Salli-Bârik ve Kunut duaları ayet olmadığı için listede yok.</p>\n') % (git, '\n'.join(P))
    yaz('namaz-sureleri.html', x + g + alt)


def tekler():
    h = ortak(open('sureler.html', encoding='utf-8').read(), '')
    h = meta(h, 'Sureler: 114 Surenin Okunuşu, Meali ve Arapçası | ' + AD, None, 'og/site.jpg')
    h = re.sub(r'<div class="hero-acts"><a class="btn gold" href="[^"]*">[^<]*</a>', '<div class="hero-acts"><a class="btn gold" href="uygulama.html">Tüm özelliklerle aç</a>', h)
    yaz('sureler.html', h)
    h = ortak(open('404.html', encoding='utf-8').read(), SITE); yaz('404.html', h)
    h = ortak(open('hakkinda.html', encoding='utf-8').read(), ''); h = meta(h, 'Hakkında ve kaynaklar | ' + AD, None, 'og/site.jpg')
    h = h.replace('<p>Bu sitede yapay zekâ ile üretilmiş meal ya da açıklama yoktur.</p>',
        '<h2>Yapay zekâ nerede kullanıldı?</h2>\n<p>Arapça metinde, meallerde, dipnotlarda ve sure tanıtımlarında yapay zekâ kullanılmamıştır; hepsi yukarıdaki kaynaklardan olduğu gibi alınmıştır.</p>\n'
        '<p>Uygulamadaki Türkçe <b>sesli meal</b> yapay zekâ sesidir; okuduğu metin kitaptaki mealdir (Âl-i İmrân insan sesidir). Uygulamadaki tecvid ve Arapça dersleri, konu başlıkları, kavram incelemeleri ve tartışmalı meseleler <b>yapay zekâ yardımıyla</b> hazırlanmıştır. Bir hocadan öğrenmenin yerini tutmaz.</p>')
    h = re.sub(r'<p><b>Tilavet:</b>.*?</p>', '<p><b>Tilavet:</b> Sesler ayet ayet <a href="https://everyayah.com" rel="noopener">everyayah.com</a> arşivinden çalınır ve internet bağlantısı ister. Bu sayfalarda ilk kâri Mişârî Râşid el-Afâsî’dir; Ezber düğmesinden değiştirilir. Okunan kelimenin zamanları: Quran Word Timings (github.com/muslimappuz/quran-word-timings) ve quran-align (Colin Fair), CC BY 4.0. Mushaf satır düzeni: github.com/zonetecde/mushaf-layout. Uygulamada seçilebilen kâriler: ' + e(', '.join(EK['kari'])) + '.</p>', h, flags=re.S)
    yaz('hakkinda.html', h)
    b, a = h[:h.find('<main')], h[h.find('</main>'):]
    b = meta(b, 'Gizlilik | ' + AD, 'Site ve uygulama hangi bilgiyi nerede tutar? Üyelik yok, reklam yok; notların ve yer imlerin yalnız kendi cihazında durur.', 'og/site.jpg', 'gizlilik.html')
    yaz('gizlilik.html', b + '''<main class="prose">
<h1>Gizlilik</h1><p>Üyelik yok, reklam yok. Senden ad, e-posta ya da telefon istenmez.</p>
<h2>Cihazında duranlar</h2><p>Notların, yer imlerin, okuma kaydın, kaldığın yer, ayarların, indirdiğin sesler ve kendi eklediğin kayıtlar yalnız kendi telefonunda ya da tarayıcında saklanır. Bize gönderilmez. Uygulamayı ya da tarayıcı verilerini silersen onlar da silinir; bu yüzden uygulamadaki <b>Yedek</b> bölümünden ara sıra yedek al.</p>
<h2>İnternete çıkan istekler</h2>
<p><b>Tilavet sesi</b> <a href="https://everyayah.com" rel="noopener">everyayah.com</a> sunucusundan, <b>sesli meal</b> bu siteden indirilir. Her internet isteğinde olduğu gibi bu sunucular bağlantı adresini (IP) görür.</p>
<p><b>Site</b> GitHub Pages üzerinde yayınlanır. <b>Ziyaret sayımı</b> için çerez kullanmayan <a href="https://www.goatcounter.com" rel="noopener">GoatCounter</a> kullanılır; kim olduğun değil, hangi sayfanın kaç kez açıldığı sayılır.</p>
<h2>Mikrofon</h2><p>Sesle arama ve ezberde kendi sesini kaydetme yalnız sen düğmeye basınca çalışır. Ezber kaydın cihazında kalır. Sesle aramada konuşmayı telefonunun kendi ses tanıma hizmeti yazıya çevirir; o hizmetin kuralları telefonunun üreticisine aittir.</p>
<h2>Çocuklar</h2><p>Çocuklardan bilgi toplanmaz; herkes için aynı kurallar geçerlidir.</p>
<p><small>Son güncelleme: 28 Aralık 2026</small></p>''' + a)
    m = json.load(open('manifest.webmanifest', encoding='utf-8')); m.update(name=AD, short_name='Kur’an Meali', start_url='./uygulama.html', id='./index.html')
    yaz('manifest.webmanifest', json.dumps(m, ensure_ascii=False))


def karsilama():
    t = open('scripts/karsilama.html', encoding='utf-8').read()
    h = open('hakkinda.html', encoding='utf-8').read()
    ust = h[h.find('<header class="top">'):h.find('<main')]; alt = h[h.find('<footer'):h.find('</body>')]
    G = []
    for s, a in EK['daily']:
        d = veri(s)
        if len(d['yuc'][a - 1]) > 190 or len(d['ar'][a - 1]) > 260 or not d['yuc'][a - 1]: continue
        G.append([d['ar'][a - 1], d['yuc'][a - 1], '%s %d' % (EK['adlar'][s - 1], a), 'ayet/%s-%d.html' % (EK['slug'][s - 1], a)])
    print('günün ayeti havuzu', len(G))
    ara = [[EK['adlar'][i], 'sure/%03d-%s.html' % (i + 1, EK['slug'][i]), ' ; '.join([EK['slug'][i].replace('-', ' ')] + EK['lakap'].get(str(i + 1), []))] for i in range(114)] + [[u['ad'], 'bilinen/%s.html' % u['slug'], u['ara'].replace('|', ' ; ')] for u in EK['bilinen']]
    J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    t = t.replace('@@UST@@', ust).replace('@@ALT@@', alt).replace('@@GUN@@', J(G)).replace('@@ARA@@', J(ara)).replace('@@AR0@@', e(G[0][0])).replace('@@TR0@@', e(G[0][1])).replace('@@REF0@@', e(G[0][2])).replace('@@HREF0@@', G[0][3])
    yaz('index.html', t)


def harita():
    x = open('sitemap.xml', encoding='utf-8').read()
    for u in ['bilinen-ayetler.html', 'namaz-sureleri.html', 'gizlilik.html', 'uygulama.html'] + ['bilinen/%s.html' % u['slug'] for u in EK['bilinen']]:
        if SITE + u + '<' not in x: x = x.replace('</urlset>', '<url><loc>%s%s</loc></url>\n</urlset>' % (SITE, u))
    x = x.replace('<loc>%sindex.html</loc>' % SITE, '<loc>%s</loc>' % SITE); yaz('sitemap.xml', x)


if __name__ == '__main__':
    tekler(); sureler(); bilinen(); namaz(); karsilama()
    import ayet_sayfalari; ayet_sayfalari.main(); harita(); print('tamam')
