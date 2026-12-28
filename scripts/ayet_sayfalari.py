#!/usr/bin/env python3
"""Her ayet için ayrı, aranabilir bir sayfa üretir: ayet/<sure-adi>-<no>.html

Kaynak sure/NNN-ad.html sayfalarıdır: her <li class="ay"> (Arapça, Yüce meali, Elmalılı,
dipnotlar) olduğu gibi alınır, kendi başlığı, açıklaması ve gezinmesiyle tek sayfa yapılır.
Ayrıca:
  - sure sayfalarındaki ayet numaraları ayet sayfasına bağlanır,
  - sitemap.xml'e bütün ayet sayfaları eklenir.
Tekrar çalıştırmak güvenlidir (aynı çıktıyı verir).

Kullanım:  python3 scripts/ayet_sayfalari.py   (depo kökünden)
"""
import html, json, os, re, sys

SITE = 'https://yucekuranmeali.com.tr/'
AD = 'Yüce Kur’an Meali'
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(KOK)
EK = json.load(open('scripts/ek.json', encoding='utf-8'))


def cuz(s, a):
    n = 1
    for i, (x, y) in enumerate(EK['juz']):
        if (s, a) >= (x, y): n = i + 1
    return n

LI = re.compile(r'<li class="ay" id="(\d+)">.*?</li>\n?', re.S)


def metin(h):
    return html.unescape(re.sub(r'<[^>]+>', '', h)).strip()


def kisalt(t, n=155):
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n: return t
    k = t[:n].rsplit(' ', 1)[0].rstrip(',;:')
    return k + '…'


def sureleri_oku():
    out = []
    for f in sorted(os.listdir('sure')):
        m = re.match(r'(\d{3})-(.+)\.html$', f)
        if not m: continue
        s = open(os.path.join('sure', f), encoding='utf-8').read()
        ad = metin(re.search(r'<h1>(.*?)</h1>', s).group(1))          # "Bakara Suresi"
        meta = metin(re.search(r'<p class="sh-meta">(.*?)</p>', s).group(1))
        lis = [(int(m2.group(1)), m2.group(0).rstrip('\n')) for m2 in LI.finditer(s)]
        out.append({'no': int(m.group(1)), 'dosya': f, 'slug': m.group(2), 'ad': ad,
                    'kisa': re.sub(r'\s*Suresi$', '', ad), 'meta': meta, 'html': s, 'ayetler': lis, 'tefsir': tefsir_oku(int(m.group(1)))})
    if len(out) != 114: sys.exit('114 sure sayfası bekleniyordu, %d bulundu' % len(out))
    return out


TEFSIR_ADI = "Hak Dini Kur'an Dili"
TEFSIR_YAZAR = 'Elmalılı Muhammed Hamdi Yazır (1878–1942)'


def tefsir_oku(no):
    """tefsir/NNN.txt → {ayet: (a, z, [paragraflar])}. Biçim için tefsir/BENIOKU.md"""
    yol = os.path.join('tefsir', '%03d.txt' % no)
    if not os.path.exists(yol): return {}
    out, cur, buf = {}, None, []
    def bitir():
        if cur:
            par = [re.sub(r'\s+', ' ', p).strip() for p in '\n'.join(buf).split('\n\n')]
            par = [p for p in par if p]
            for n in range(cur[0], cur[1] + 1): out[n] = (cur[0], cur[1], par)
    for satir in open(yol, encoding='utf-8'):
        m = re.match(r'^@\s*(\d+)(?:\s*-\s*(\d+))?\s*$', satir)
        if m:
            bitir(); a = int(m.group(1)); cur = (a, int(m.group(2) or a)); buf = []
        elif cur is not None and not satir.startswith('#'):
            buf.append(satir.rstrip('\n'))
    bitir()
    return out


def tefsir_html(s, n):
    t = s.get('tefsir', {}).get(n)
    if not t: return ''
    a, z, par = t
    e = html.escape
    kap = '' if a == z else '<p class="tf-kap">%d–%d. ayetlerin tefsiri</p>' % (a, z)
    return ('<section class="tefsir" id="tefsir"><h2>Tefsir · <i>%s</i></h2>%s%s'
            '<p class="tf-src">%s, <i>%s</i>. Özgün (1935–1938) baskının metni.</p></section>\n') % (
        e(TEFSIR_ADI), kap, ''.join('<p>%s</p>' % e(p) for p in par), e(TEFSIR_YAZAR), e(TEFSIR_ADI))


def ayet_url(s, n):
    return 'ayet/%s-%d.html' % (s['slug'], n)


def sayfa(s, n, li, onceki, sonraki):
    bas = s['html'][:s['html'].find('<body')]
    ust = s['html'][s['html'].find('<body'):s['html'].find('<main>')]
    alt = s['html'][s['html'].find('</main>'):]
    yuc = metin(re.search(r'<p class="yuc">(.*?)</p>', li, re.S).group(1))
    baslik = '%s %d. Ayet Okunuşu, Meali ve Arapçası | %s' % (s['ad'], n, AD)
    aciklama = '%s %d. ayet: %s' % (s['kisa'], n, kisalt(yuc, 140))
    url = SITE + ayet_url(s, n)
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': '%s %d. Ayet Meali' % (s['ad'], n), 'inLanguage': 'tr',
          'isPartOf': {'@type': 'WebSite', 'name': AD, 'url': SITE},
          'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Sureler', 'item': SITE},
              {'@type': 'ListItem', 'position': 2, 'name': s['ad'], 'item': SITE + 'sure/' + s['dosya']},
              {'@type': 'ListItem', 'position': 3, 'name': '%d. ayet' % n, 'item': url}]}}
    e = html.escape
    bas = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(baslik), bas, flags=re.S)
    bas = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(aciklama), bas)
    bas = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(aciklama), bas)
    bas = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(baslik), bas)
    bas = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, bas)
    bas = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, bas)
    bas = re.sub(r'<script type="application/ld\+json">.*?</script>',
                 lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', bas, flags=re.S)
    ust = re.sub(r'<body class="pg-sure"', '<body class="pg-sure pg-ayet"', ust)
    ust = re.sub(r'data-ayahs="\d+"', 'data-ayahs="%d"' % len(s['ayetler']), ust)
    # ayet sayfasında numara kendi sayfasını gösterir
    li = re.sub(r'(<a class="no" href=")[^"]*', lambda m: m.group(1) + '#%d' % n, li, count=1)
    li = li.replace('<details class="notes">', '<details class="notes" open>', 1)   # tek ayette açıklama açık gelsin
    on = '<a href="../%s"><small>Önceki ayet</small>‹ %s %d</a>' % (ayet_url(*onceki), onceki[0]['kisa'], onceki[1]) if onceki else '<span></span>'
    so = '<a href="../%s" class="nx"><small>Sonraki ayet</small>%s %d ›</a>' % (ayet_url(*sonraki), sonraki[0]['kisa'], sonraki[1]) if sonraki else '<span></span>'
    # cüz ve sayfa ayetin kendisine aittir (surenin başındaki cüz değil)
    meta = re.sub(r'\d+\. cüz', '%d. cüz' % cuz(s['no'], n), s['meta']); meta = re.sub(r' · iniş sırası.*$', '', meta) + ' · mushaf s. %d' % EK['page'][str(s['no'])][n - 1]
    bil = ''.join('<p class="bil"><b>Bu ayet:</b> <a href="../bilinen/%s.html">%s</a></p>' % (u['slug'], e(u['ad'])) for u in EK['bilinen'] if any(r[0] == s['no'] and r[1] <= n <= r[2] for r in u['r']))
    govde = ('<main>\n<section class="sh"><span class="k k1"></span><span class="k k2"></span><span class="k k3"></span><span class="k k4"></span>\n'
             '<p class="sh-no"><a href="../sure/%s">%s</a> · %d. ayet</p><h1>%s %d. Ayet</h1><p class="sh-meta">%s</p>\n'
             '%s<div class="sh-acts"><a class="btn gold" href="../uygulama.html#%d:%d">Tüm özelliklerle aç</a>'
             '<a class="btn ghost" href="../sure/%s#%d">Surede oku</a>'
             '<button type="button" class="btn ghost" data-oku-toggle aria-pressed="true">Okunuş</button><button type="button" class="btn ghost" data-elm-toggle aria-pressed="false">Elmalılı meali</button></div></section>\n'
             '<ol class="ayahs">\n%s\n</ol>\n%s'
             '<nav class="pn">%s<a href="../sure/%s" class="all">%s</a>%s</nav>\n') % (
        s['dosya'], e(s['ad']), n, e(s['ad']), n, e(meta), bil, s['no'], n, s['dosya'], n, li, tefsir_html(s, n), on, s['dosya'], e(s['kisa']), so)
    return bas + ust + govde + alt


def sure_baglantilari(s):
    """Sure sayfasında ayet numarası ayet sayfasına gider (id'ler yerinde kalır)."""
    def f(m):
        n = int(m.group(1))
        return m.group(0).replace('href="#%d"' % n, 'href="../%s"' % ayet_url(s, n), 1)
    yeni = re.sub(r'<li class="ay" id="(\d+)"><div class="ay-h"><a class="no" href="[^"]*"', f, s['html'])
    if yeni != s['html']:
        open(os.path.join('sure', s['dosya']), 'w', encoding='utf-8').write(yeni)
        s['html'] = yeni


def sitemap(sureler):
    yol = 'sitemap.xml'; x = open(yol, encoding='utf-8').read()
    x = re.sub(r'\s*<url><loc>%sayet/[^<]*</loc>.*?</url>' % re.escape(SITE), '', x, flags=re.S)
    ek = ''.join('\n<url><loc>%s%s</loc></url>' % (SITE, ayet_url(s, n)) for s in sureler for n, _ in s['ayetler'])
    x = x.replace('</urlset>', ek + '\n</urlset>')
    open(yol, 'w', encoding='utf-8').write(x)


def main():
    sureler = sureleri_oku()
    for s in sureler: sure_baglantilari(s)
    hepsi = [(s, n, li) for s in sureler for n, li in s['ayetler']]
    os.makedirs('ayet', exist_ok=True)
    for f in os.listdir('ayet'):
        if f.endswith('.html'): os.remove(os.path.join('ayet', f))
    for i, (s, n, li) in enumerate(hepsi):
        onceki = (hepsi[i - 1][0], hepsi[i - 1][1]) if i else None
        sonraki = (hepsi[i + 1][0], hepsi[i + 1][1]) if i + 1 < len(hepsi) else None
        open(ayet_url(s, n), 'w', encoding='utf-8').write(sayfa(s, n, li, onceki, sonraki))
    sitemap(sureler)
    print('%d ayet sayfası yazıldı' % len(hepsi))


if __name__ == '__main__':
    main()
