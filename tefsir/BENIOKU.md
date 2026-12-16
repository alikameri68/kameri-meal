# Tefsir: Hak Dini Kur'an Dili

Bu klasöre Elmalılı Muhammed Hamdi Yazır'ın *Hak Dini Kur'an Dili* tefsirinin metni sure sure eklenir.
Her dosya eklendiğinde `python3 scripts/ayet_sayfalari.py` çalıştırılır; tefsir ilgili ayet sayfalarına
("Tefsir" bölümü) girer. Dosyası olmayan surelerde ayet sayfası eskisi gibi kalır.

## Telif: hangi metin kullanılabilir?

- Elmalılı 1942'de vefat etti. Türkiye'de koruma süresi ölümden sonraki 70 yıl olduğundan
  **1935–1938 özgün baskının metni** artık serbesttir. Bu baskı zaten Latin harfleriyledir.
- **Sadeleştirilmiş, yeniden yazılmış ya da açıklama eklenmiş modern baskılar kullanılmaz.**
  Bu baskıların hakları, sadeleştirmeyi yapanlara ve yayınevlerine aittir.
- Özgün metni sayısallaştırırken yapılan yazım düzeltmeleri sorun değildir. Kelimeleri
  değiştirmek ya da cümleleri sadeleştirmek ise yeni bir eser sayılabilir; bundan kaçının.

## Dosya biçimi

Dosya adı sure numarasıdır: `001.txt`, `002.txt` … `114.txt` (UTF-8).

```
# Bakara (2) — kaynak: 1935 baskısı, c. 1, s. 180–...     ← # ile başlayan satırlar not, gösterilmez
@ 1
Tefsir metni. Paragraflar arasında bir boş satır bırakılır.

İkinci paragraf.
@ 2-5
Birden çok ayeti birlikte açıklayan kısım: bu metin 2, 3, 4 ve 5. ayet sayfalarının hepsinde görünür.
```

- `@ 7` bir ayetin, `@ 2-5` bir ayet grubunun tefsirini başlatır; bir sonraki `@` satırına kadar sürer.
- Elmalılı'nın kendi meali (ayet metninin altındaki çeviri) zaten sitede var; buraya yalnız tefsir kısmı konur.
