# product-teardown

Claude Code için bir skill. Bir uygulamanın kodunu okur ve ürünü **kullanıcı gözünden** değerlendirir: neyi eksik, insanlar geri gelir mi, öder mi, neden batabilir, sırada ne yapılmalı.

## Ne üretir

- Başlık başlık 1-10 puan ve her puanın gerekçesi
- Rakip karşılaştırması ve uygulamanın sahiplenebileceği fark
- Rakiplerin App Store ve Google Play yorumlarından kullanıcıların neyi beğenmediği
- İlk kullanım, oturum süresi, geri dönüş ve ödeme isteği değerlendirmesi
- Fiyat önerisi
- İyileştirmelerin teknik maliyeti: 1.000, 10.000 ve 100.000 kullanıcıda aylık gider (Firebase, yapay zekâ ve diğer servisler)
- Yayını engelleyen güvenlik ve mağaza sorunları
- Etki ve emeğe göre sıralanmış yol haritası

Yalnızca okur; projende hiçbir şeyi değiştirmez.

## Kurulum

```bash
git clone https://github.com/ugursaatci/product-teardown.git ~/.claude/skills/product-teardown
```

Güncellemek için aynı klasörde `git pull`.

## Kullanım

Analiz edilecek projede Claude Code'u aç:

```
/product-teardown
/product-teardown yalnızca fiyatlandırma ve maliyet
```

"Projemi kullanıcı gözünden analiz et" gibi bir cümle de yeterli.

## Betikler

İkisi de tek başına çalışır. Python 3 dışında bir şey ve API anahtarı gerekmez.

```bash
# Rakip yorumları
python3 scripts/store_reviews.py find "memrise"
python3 scripts/store_reviews.py ios 635966718 --countries tr,us --pages 3 --max-stars 3
python3 scripts/store_reviews.py play com.duolingo --countries TR --lang tr

# Maliyet tablosu (girdi biçimi için --help)
python3 scripts/cost_model.py model.json
```

## Sınırları

- Google Play'in herkese açık bir yorum beslemesi yok. Betik yalnızca mağaza sayfasında görünen birkaç yorumu alır; Google sayfayı değiştirirse hiç almayabilir.
- App Store beslemesi ülke başına en fazla son 500 yorumu verir.
- Süre, geri dönüş ve maliyet sayıları gerçek kullanıcı verisi yoksa tahmindir. Rapor bunları işaretler.
- Maliyet betiğinde fiyat yazmaz; güncel fiyatlar her analizde yeniden aranır.
