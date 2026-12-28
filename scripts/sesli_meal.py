#!/usr/bin/env python3
"""Yüce Kur'an mealinin eksik ses parçalarını Gemini TTS ile üretir ve siteye ekler.

Her çalıştırmada:
  1. uygulama.html'deki MEAL_PARTS listesine bakar, hangi ayetlerin sesi yok bulur
     (Yâsîn 36 ayrıca hazır olduğu için atlanır),
  2. eksik aralıkları ~15 dakikalık parçalara böler (var olan parça sınırlarına dokunmaz),
  3. sırayla seslendirir: ses/v2/NNN-PP.m4a + ayet başlangıç saniyeleri,
  4. biten her parçayı MEAL_PARTS'a yazar.
Günlük ücretsiz hak bitince durur; biten parçalar kalır, kalanlar ertesi gün devam eder.
Yarım kalan parçanın istekleri parca/ klasöründe saklanır (iş akışı bunu önbelleğe alır).

Kullanım:  GEMINI_API_KEY=... python3 scripts/sesli_meal.py --ses Charon [--en-cok 6] [--plan]
           MOCK=1 python3 scripts/sesli_meal.py --plan      (API'siz deneme)
"""
import argparse, base64, io, json, math, os, re, subprocess, sys, time, urllib.error, urllib.request, wave

API = 'https://generativelanguage.googleapis.com/v1beta/interactions'
RATE = 24000
MAX_CHARS = 3000          # bir istekte en fazla bu kadar harf (≈ 3–4 dakika ses)
PARCA_HARF = 13000        # bir ses parçası ≈ 15 dakika
TELAFFUZ = [(r'\s*/\s*', ', '), (r'\s+', ' ')]
ATLA = {36}               # Yâsîn: data/ses/036.webm
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def hazirla(t):
    t = t.strip()
    for a, b in TELAFFUZ: t = re.sub(a, b, t)
    t = t.strip()
    return t if re.search(r'[.!?…]$', t) else t + '.'


def pcm_to_wav(pcm):
    b = io.BytesIO(); w = wave.open(b, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm); w.close()
    return b.getvalue()


def wav_pcm(veri):
    w = wave.open(io.BytesIO(veri)); p = w.readframes(w.getnframes()); w.close(); return p


def sahte(parcalar):
    """MOCK=1: ayet başına harf sayısıyla orantılı ses + 0,9 sn sessizlik"""
    pcm = bytearray()
    for t in parcalar:
        n = int(RATE * max(0.8, len(t) / 14.0))
        pcm += b''.join(int(6000 * math.sin(i / 7.0)).to_bytes(2, 'little', signed=True) for i in range(n))
        pcm += b'\x00\x00' * int(RATE * 0.9)
    return bytes(pcm)


class GunlukHakBitti(Exception):
    pass


def tts(metin, ses, uslup, model, anahtar):
    body = {'model': model,
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': metin,
                       'annotations': [{'type': 'speech_metadata', 'style': uslup}]}]}],
            'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': ses}]}}
    istek = urllib.request.Request(API, data=json.dumps(body).encode('utf-8'),
                                   headers={'x-goog-api-key': anahtar, 'Content-Type': 'application/json'})
    for deneme in range(6):
        try:
            with urllib.request.urlopen(istek, timeout=600) as r:
                cevap = json.load(r)
            break
        except urllib.error.HTTPError as e:
            mesaj = e.read()[:600].decode('utf-8', 'replace')
            if e.code == 429 and re.search(r'per day|daily|PerDay', mesaj):
                raise GunlukHakBitti(mesaj)
            if e.code in (429, 500, 502, 503, 504) and deneme < 5:
                bekle = 65 if e.code == 429 else 20 * (deneme + 1)
                print('  API meşgul (%d), %d sn bekleniyor…' % (e.code, bekle), flush=True)
                time.sleep(bekle); continue
            sys.exit('API hatası %d: %s' % (e.code, mesaj))
        except (urllib.error.URLError, TimeoutError) as e:
            if deneme < 5: time.sleep(30); continue
            sys.exit('Bağlantı hatası: %s' % e)
    sesler = [c for s in cevap.get('steps', []) if s.get('type') == 'model_output'
              for c in s.get('content', []) if c.get('type') == 'audio']
    if not sesler: sys.exit('Cevapta ses yok: ' + json.dumps(cevap)[:400])
    veri = base64.b64decode(sesler[-1]['data'])
    return wav_pcm(veri) if veri[:4] == b'RIFF' else veri


def sessizlikler(pcm, esik_db=-34.0, en_az=0.28):
    """[(baş, son), …] — ses seviyesi eşiğin altında kalan aralıklar (sn)"""
    import array, math
    a = array.array('h'); a.frombytes(pcm[:len(pcm) // 2 * 2])
    pen = int(RATE * 0.02); esik = 32768 * 10 ** (esik_db / 20.0)
    sus, out, bas = [], [], None
    for i in range(0, len(a), pen):
        p = a[i:i + pen]
        rms = math.sqrt(sum(x * x for x in p) / max(1, len(p)))
        sus.append(rms < esik)
    for k, s in enumerate(sus + [False]):
        if s and bas is None: bas = k
        if not s and bas is not None:
            if (k - bas) * 0.02 >= en_az: out.append((bas * 0.02, k * 0.02))
            bas = None
    return out


def hizala(metinler, pcm, K=4.0, B=1.0):
    """Her ayetin başlangıç saniyesi. Duraklar aday sınırdır; her ayetin konuşma süresi
    harf sayısıyla orantılı olacak, uzun duraklar tercih edilecek şekilde en iyi dizilim seçilir (DP)."""
    import math
    T = len(pcm) / 2.0 / RATE; n = len(metinler)
    if n == 1: return [0.0], T
    sus = [s for s in sessizlikler(pcm, -34.0, 0.2) if 0.3 < s[1] < T - 0.3]
    sp, acc, last = [], 0.0, 0.0
    for s in sus: acc += s[0] - last; sp.append(acc); last = s[1]
    S = acc + (T - last); rate = sum(len(t) for t in metinler) / max(1.0, S)
    M = len(sus); pos = [0.0] + sp + [S]; dur = [0] + [s[1] - s[0] for s in sus] + [0]
    INF = 1e18
    dp = [[INF] * (M + 2) for _ in range(n + 1)]; gr = [[-1] * (M + 2) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(1, n + 1):
        bek = len(metinler[i - 1]) / rate
        for j in (range(1, M + 1) if i < n else [M + 1]):
            en, ej = INF, -1
            for k in range(max(0, j - 60), j):
                if dp[i - 1][k] >= INF: continue
                d = pos[j] - pos[k]
                if d <= 0.2: continue
                c = dp[i - 1][k] + K * abs(math.log(d / bek))
                if c < en: en, ej = c, k
            if ej >= 0: dp[i][j] = en - (B * min(1.5, dur[j]) if j <= M else 0); gr[i][j] = ej
    if dp[n][M + 1] >= INF:   # durak yetersiz: harf oranıyla dağıt
        uz = [len(t) for t in metinler]; L = float(sum(uz))
        return [0.0] + [round(T * sum(uz[:i]) / L, 2) for i in range(1, n)], T
    j = M + 1; sec = []
    for i in range(n, 0, -1): sec.append(j); j = gr[i][j]
    sec.reverse()
    return [0.0] + [round(max(sus[k - 1][0], sus[k - 1][1] - 0.18), 2) for k in sec[:-1]], T



# ---------------------------------------------------------------- site verisi
def sure_verisi(sid):
    t = open(os.path.join(KOK, 'data', 's%03d.js' % sid), encoding='utf-8').read()
    return json.loads(re.match(r'window\.__kameriData\((.*)\);?\s*$', t, re.S).group(1))


MP_RE = re.compile(r'(const MEAL_PARTS = )(\{.*?\})(;\n)')


def parcalar_oku():
    s = open(os.path.join(KOK, 'uygulama.html'), encoding='utf-8').read()
    return json.loads(MP_RE.search(s).group(2))


def parcalar_yaz(mp):
    yol = os.path.join(KOK, 'uygulama.html'); s = open(yol, encoding='utf-8').read()
    sirali = {k: sorted(mp[k], key=lambda p: p['a']) for k in sorted(mp, key=int)}
    j = json.dumps(sirali, ensure_ascii=False, separators=(',', ':'))
    s, n = MP_RE.subn(lambda m: m.group(1) + j + m.group(3), s, count=1)
    if n != 1: sys.exit('uygulama.html içinde MEAL_PARTS bulunamadı')
    open(yol, 'w', encoding='utf-8').write(s)
    try:   # iş akışı yalnız ses/v2 ve index.html ekler; uygulama dosyasını burada ekleriz
        import subprocess; subprocess.run(['git', 'add', 'uygulama.html'], cwd=KOK, check=False)
    except Exception: pass
    katalog_yaz(sirali)


def katalog_yaz(mp):
    """ses/v2/katalog.json — Android uygulaması yeni sesleri buradan öğrenir (APK gerekmez)"""
    with open(os.path.join(KOK, 'ses', 'v2', 'katalog.json'), 'w', encoding='utf-8') as f:
        json.dump({'v': 1, 'parts': mp}, f, ensure_ascii=False, separators=(',', ':'))


def esit_bol(araliklar_harf, k):
    """ayetleri (no, harf) sırasıyla k parçaya, harf toplamları yakın olacak şekilde böler"""
    toplam = sum(h for _, h in araliklar_harf); hedef = toplam / k
    out, cur, acc = [], [], 0.0
    for i, (no, h) in enumerate(araliklar_harf):
        kalan_parca = k - len(out)
        kalan_ayet = len(araliklar_harf) - i
        if cur and acc + h / 2 > hedef and kalan_parca > 1 and kalan_ayet >= kalan_parca - 1:
            out.append(cur); cur, acc = [], 0.0
        cur.append(no); acc += h
    if cur: out.append(cur)
    return [(c[0], c[-1]) for c in out]


def plan():
    """[(sid, parça_no, a, z)] — üretilmesi gereken parçalar, nüzul (iniş) sırasıyla"""
    mp = parcalar_oku(); out = []
    for sid in range(1, 115):
        if sid in ATLA: continue
        yuc = sure_verisi(sid)['yuc']; n = len(yuc)
        harf = lambda a, z: [(i, len(yuc[i - 1])) for i in range(a, z + 1)]
        var = sorted(mp.get(str(sid), []), key=lambda p: p['a'])
        if not var:
            toplam = sum(len(x) for x in yuc); k = max(1, math.ceil(toplam / PARCA_HARF))
            for pi, (a, z) in enumerate(esit_bol(harf(1, n), k), 1): out.append((sid, pi, a, z))
            continue
        idx = [int(re.search(r'-(\d+)\.', p['f']).group(1)) for p in var]
        boy = sum(p['z'] - p['a'] + 1 for p in var) / len(var)
        sinir = [(0, 0)] + [(i, p['z']) for i, p in zip(idx, var)]
        sonraki = [(i, p['a']) for i, p in zip(idx, var)] + [(None, n + 1)]
        for (i0, z0), (i1, a1) in zip(sinir, sonraki):
            if a1 - z0 <= 1: continue
            a, z = z0 + 1, a1 - 1
            k = (i1 - i0 - 1) if i1 is not None else max(1, round((z - a + 1) / boy))
            if k < 1: k = 1
            for j, (pa, pz) in enumerate(esit_bol(harf(a, z), k)): out.append((sid, i0 + 1 + j, pa, pz))
    nuzul = nuzul_sirasi()
    return sorted(out, key=lambda t: (nuzul.get(t[0], 999), t[1]))


def nuzul_sirasi():
    """{sure_no: nüzul (iniş) sırası} — uygulama.html'deki SURAH_META'dan"""
    s = open(os.path.join(KOK, 'uygulama.html'), encoding='utf-8').read()
    return {int(a): int(b) for a, b in re.findall(r'\{"id":(\d+),"name":"[^"]*","ayahs":\d+,"nuzulOrder":(\d+)', s)}


def gruplar(metinler):
    out, cur, n = [], [], 0
    for i, t in enumerate(metinler):
        if cur and n + len(t) > MAX_CHARS:
            out.append(cur); cur, n = [], 0
        cur.append(i); n += len(t)
    if cur: out.append(cur)
    return out


def parca_seslendir(sid, pi, metinler, ses, uslup, model, anahtar, gecici):
    pcm_hepsi, t_hepsi, zaman = b'', [], 0.0
    for g, grup in enumerate(gruplar(metinler)):
        yol = os.path.join(gecici, '%s-%03d-%02d-%02d.pcm' % (ses, sid, pi, g))
        parca = [metinler[i] for i in grup]
        if os.path.exists(yol):
            pcm = open(yol, 'rb').read()
        else:
            metin = '\n\n'.join(parca)
            print('  istek: %d ayet, %d harf' % (len(parca), len(metin)), flush=True)
            pcm = sahte(parca) if os.environ.get('MOCK') == '1' else tts(metin, ses, uslup, model, anahtar)
            open(yol, 'wb').write(pcm)
        bas, sure = hizala(parca, pcm)
        t_hepsi += [round(zaman + b, 2) for b in bas]
        pcm_hepsi += pcm + b'\x00\x00' * int(RATE * 0.5); zaman += sure + 0.5
    return pcm_hepsi, t_hepsi, round(zaman - 0.5, 2)


def kaydet(pcm, cikis, bitrate):
    tmp = cikis + '.wav'; open(tmp, 'wb').write(pcm_to_wav(pcm))
    # ton eşitleme (loudnorm), sibilans azaltma (deesser), konuşma için AAC
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp,
                    '-af', 'highpass=f=70,deesser=i=0.4,loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ac', '1', '-ar', '24000', '-c:a', 'aac', '-b:a', bitrate, '-movflags', '+faststart', cikis], check=True)
    os.remove(tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ses', default='Charon', help='Gemini ses adı (önceki parçalarda kullanılanla aynı olmalı)')
    ap.add_argument('--model', default='gemini-3.8-flash-tts')
    ap.add_argument('--uslup', default='Calm, reverent, unhurried Turkish narration with clear, natural pronunciation, like an audiobook of a sacred text. Pause for about one second at every paragraph break.')
    ap.add_argument('--en-cok', type=int, default=0, help='bu çalıştırmada en çok kaç parça (0 = hak bitene kadar)')
    ap.add_argument('--sureler', default='', help='yalnız bu sureler, ör. 14-20,67')
    ap.add_argument('--bitrate', default='48k')
    ap.add_argument('--plan', action='store_true', help='yalnız eksik parçaları listele')
    ap.add_argument('--deneme', default='', help='virgüllü ses adları: Fâtiha bu seslerle ses/deneme/ altına üretilir')
    a = ap.parse_args()
    liste = plan()
    if a.sureler:
        sec = set()
        for p in a.sureler.replace(' ', '').split(','):
            if '-' in p: x, y = p.split('-'); sec.update(range(int(x), int(y) + 1))
            elif p: sec.add(int(p))
        liste = [p for p in liste if p[0] in sec]
    harf = sum(sum(len(t) for t in sure_verisi(s)['yuc'][x - 1:z]) for s, _, x, z in liste)
    print('Eksik: %d parça, ~%d harf, ~%d istek, ~%.1f saat ses' % (len(liste), harf, math.ceil(harf / MAX_CHARS) + len(liste), harf / 14.6 / 3600), flush=True)
    if a.plan:
        for s, pi, x, z in liste: print('  %03d-%02d  %d–%d' % (s, pi, x, z))
        return
    anahtar = os.environ.get('GEMINI_API_KEY', '')
    if not anahtar and os.environ.get('MOCK') != '1':
        sys.exit('GEMINI_API_KEY yok: Settings → Secrets and variables → Actions → GEMINI_API_KEY ekle')
    gecici = os.path.join(KOK, 'parca'); os.makedirs(gecici, exist_ok=True)
    if a.deneme:
        d = os.path.join(KOK, 'ses', 'deneme'); os.makedirs(d, exist_ok=True)
        metinler = [hazirla(t) for t in sure_verisi(1)['yuc']]
        sesler = [x.strip() for x in a.deneme.split(',') if x.strip()]
        try:
            for ses in sesler:
                print('Deneme sesi:', ses, flush=True)
                pcm, _, _ = parca_seslendir(1, 0, metinler, ses, a.uslup, a.model, anahtar, gecici)
                kaydet(pcm, os.path.join(d, ses + '.m4a'), a.bitrate)
        except GunlukHakBitti as e:
            print('GÜNLÜK HAK BİTTİ:', str(e)[:200])
        hazir = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.m4a'))
        satir = ''.join('<div style="margin:18px 0"><b style="font-size:20px">%s</b><br><audio controls preload="none" src="%s.m4a" style="width:100%%"></audio></div>' % (x, x) for x in hazir)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
            '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex"><title>Ses denemesi</title><body style="font-family:sans-serif;padding:16px;max-width:600px;margin:auto">'
            '<h1 style="font-size:22px">Fâtiha · ses denemesi</h1><p>Eski parçalara en çok benzeyen sesin adını seç.</p>'
            '<div style="margin:18px 0"><b style="font-size:20px">Eski ses (Bakara 1–39)</b><br><audio controls preload="none" src="../v2/002-01.m4a" style="width:100%%"></audio></div>'
            + satir + '</body>')
        return
    os.makedirs(os.path.join(KOK, 'ses', 'v2'), exist_ok=True)
    biten = 0
    try:
        for sid, pi, x, z in liste:
            if a.en_cok and biten >= a.en_cok: break
            metinler = [hazirla(t) for t in sure_verisi(sid)['yuc'][x - 1:z]]
            f = '%03d-%02d.m4a' % (sid, pi)
            print('Parça %s (%d–%d), ses %s' % (f, x, z, a.ses), flush=True)
            pcm, t, end = parca_seslendir(sid, pi, metinler, a.ses, a.uslup, a.model, anahtar, gecici)
            kaydet(pcm, os.path.join(KOK, 'ses', 'v2', f), a.bitrate)
            mp = parcalar_oku()
            mp.setdefault(str(sid), [])
            mp[str(sid)] = [p for p in mp[str(sid)] if p['f'] != f] + [{'f': f, 'a': x, 'z': z, 't': t, 'end': end}]
            parcalar_yaz(mp)
            for k in os.listdir(gecici):
                if k.startswith('%s-%03d-%02d-' % (a.ses, sid, pi)): os.remove(os.path.join(gecici, k))
            biten += 1
            print('  bitti: %d ayet, %.0f sn' % (len(t), end), flush=True)
    except GunlukHakBitti as e:
        print('\nGÜNLÜK HAK BİTTİ. %d parça eklendi; kalanlar yarın devam eder.\n%s' % (biten, str(e)[:300]), flush=True)
    print('Bu çalıştırmada eklenen parça: %d' % biten)


if __name__ == '__main__':
    main()
