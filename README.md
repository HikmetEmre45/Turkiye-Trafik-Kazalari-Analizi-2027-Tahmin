# Türkiye Trafik Kazaları Analizi ve 2027 Tahminlemesi

**Hikmet Emre Gültekin** · Manisa Celal Bayar Üniversitesi · Büyük Veri Analistliği

2016–2025 yıllarına ait gerçek TÜİK verileriyle Türkiye'nin 81 ilinde ölümlü veya yaralanmalı trafik kazalarını inceleyen, yedi coğrafi bölgeyi karşılaştıran ve 2026–2027 için makine öğrenmesi tahminleri üreten bağımsız öğrenci projesi.

## 🌐 İnteraktif Türkiye Trafik Kazaları Atlası

**[Canlı uygulamayı aç — 81 ilde interaktif analiz](https://turkiye-trafik-kazalari-hikmet-emre.rustypineapple32.chatgpt.site)**

Haritada illeri seçin; yıl, bölge, yerleşim türü, kaza, ölü ve yaralı verilerini filtreleyin. 2027 senaryolarını karşılaştırın, 23 slaytı inceleyin ve CSV verilerini indirin.

[Web uygulaması kaynak kodları ve varlıkları (ZIP)](Trafik_Kazalari_Atlas_Web.zip). Arşivi çıkarıp `index.html` dosyasını tarayıcıda açabilirsiniz.

![2016–2025 trafik kazaları haritası](sunum/grafikler/map_history.png)

## Veri seti

| Özellik | Kapsam |
|---|---|
| Kaynak | TÜİK MEDAS, Karayolu Trafik Kaza İstatistikleri |
| Dönem | 2016–2025 (10 yıl) |
| Kapsam | 81 il, yerleşim yeri / yerleşim yeri dışı |
| Gözlem | 1.620 il-yıl-yerleşim satırı; eksik değer yok |
| Hedef | Ölümlü veya yaralanmalı trafik kazası sayısı |
| Diğer değişkenler | Ölü sayısı, yaralı sayısı |
| Tahmin | 2026 ve 2027; gözlenmiş veri değil |

Veri kaynağı doğrudan [TÜİK MEDAS](https://biruni.tuik.gov.tr/medas/?kn=156&locale=tr) üzerinden 22 Aralık 2026 tarihinde alınmıştır. O7302 kaza, O7303 ölü ve O7304 yaralı sayısı; il düzeyi (İBBS3), yıl ve yerleşim türü. Ölü sayısı kazadan sonraki 30 gün içinde hayatını kaybedenleri de kapsar. Maddi hasarlı kazalar bu çalışmanın kapsamında değildir. Ham XLS/CSV ve temizlenmiş veri dosyaları `veri/` dizinindedir.

## Temel bulgular

- 2016–2025 toplamı: **2.054.970 kaza**, 61.266 ölü, 3.123.986 yaralı.
- Kazaların yaklaşık %80'i yerleşim yerinde, %20'si yerleşim yeri dışında gerçekleşmiştir.
- Yerleşim yeri dışında 100 kaza başına ölüm sayısı 7,30; yerleşim yerinde 1,90'dır.
- 2025'te 288.321 kaza kaydedilmiştir.

| 10 yıllık sıra | Coğrafi bölge | Kaza sayısı |
|---:|---|---:|
| 1 | Marmara | 503.283 |
| 2 | İç Anadolu | 367.211 |
| 3 | Ege | 349.278 |
| 4 | Akdeniz | 346.728 |
| 5 | Karadeniz | 218.271 |
| 6 | Güneydoğu Anadolu | 161.935 |
| 7 | Doğu Anadolu | 108.264 |

![Yıllara göre kaza sayıları](sunum/grafikler/trend.png)

![Bölgesel dağılım](sunum/grafikler/regions.png)

## Makine öğrenmesi

Random Forest, Gradient Boosting ve XGBoost modelleri; son gözlem ve iki yıllık geçmiş eğilim referans yöntemleriyle karşılaştırılmıştır. Geçmiş kaza, ölü ve yaralı sayıları, gecikmeli değerler, değişim oranları ve yerleşim türü kullanılmıştır. Gelecek yılların gerçek sonuçları eğitim girdilerine dahil edilmemiştir.

1 ve 2 yıllık tahmin ufukları; 2023–2024 zaman sıralı doğrulama ve 2025 bağımsız test ayrımı. 2027 tahmini 2025 sonu verilerinden iki yıl ileriye üretilmiştir.

### İki yıl ileri tahmin: il toplamı WAPE (%)

| Yöntem | 2023–24 doğrulama | 2025 bağımsız test |
|---|---:|---:|
| Geçmiş 2 yıl trendi | **12,46** | 13,60 |
| Son gözlem | 23,27 | 18,91 |
| XGBoost | 33,83 | 21,67 |
| Gradient Boosting | 34,18 | **8,74** |
| Random Forest | 36,36 | 8,81 |

Gradient Boosting, 2025 bağımsız testinde en düşük WAPE değerini (8,74%) ve 0,9767 R² değerini vermiştir. Ancak doğrulama döneminde en iyi yöntem basit trend, en iyi ML modeli XGBoost'tur. Bu nedenle Gradient Boosting sonuçları **alternatif tahmin senaryosu** olarak sunulmuştur; test üzerinden yeniden model seçimi yapılmamıştır. Geçmiş hata değerleri gelecek performans garantisi değildir.

![Model karşılaştırması](sunum/grafikler/model.png)

### 2027 senaryoları

| Yöntem | Türkiye geneli tahmin |
|---|---:|
| Gradient Boosting | 371.802 |
| Random Forest | 376.915 |
| XGBoost | 339.220 |
| Geçmiş 2 yıl trendi | 362.200 |
| Son gözlem | 288.321 |

Manisa için 2025 gözlenen sayı 6.528; Gradient Boosting 2027 tahmini 8.365 (7.388 yerleşim içi, 977 yerleşim dışı).

![2027 Gradient Boosting senaryosu](sunum/grafikler/map_forecast.png)

## Proje dosyaları

- [Jupyter Notebook](Trafik_Kazalari_Makine_Ogrenmesi.ipynb): çalıştırılmış analiz ve çıktı grafikleri.
- [Python analiz kodu](analiz.py) ve [bölgesel gruplama](bolge_analizi.py).
- [Veri klasörü](veri/): ham ve temizlenmiş TÜİK verileri, temizleme kodu.
- [Model karşılaştırması](sonuclar/02_model_karsilastirma_il.csv), [81 il için 2027 tahminleri](sonuclar/2027_81_il_kaza_tahminleri.csv), [yerleşim türüne göre bütün tahminler](sonuclar/05_tum_modeller_tahminler.csv).
- [Yedi bölgenin özeti](sonuclar/2016_2025_Bolge_Kaza_Ozeti.csv), [bölge içi sıralamalar](sonuclar/2016_2025_Bolge_Ici_Il_Siralamalari.csv).
- [23 slaytlık PowerPoint](sunum/Hikmet_Emre_Gultekin_Trafik_Kazalari_Analiz_Sunumu.pptx) · [PDF sürümü](sunum/Hikmet_Emre_Gultekin_Trafik_Kazalari_Analiz_Sunumu.pdf).

## Nasıl çalıştırılır?

Python 3.11 veya 3.12 önerilir. Projenin ana klasöründe terminal açın.

```powershell
python -m pip install -r requirements.txt
python analiz.py
python bolge_analizi.py
```

Ham veriden temiz CSV'leri yeniden üretmek için:

```powershell
cd veri
python clean.py
cd ..
```

Notebook'u kullanmak için Jupyter kurabilir ve ana klasörden açabilirsiniz (`python -m pip install jupyter`). Eğitimli model dosyaları `sonuclar/` altında hazırdır; güvenmediğiniz kaynaklardan joblib dosyalarını yüklemeyin.

## Sınırlamalar ve trafik güvenliği

Coğrafi bölge gruplaması il merkezlerinin bölge konumuna göredir; İBBS bölgeleri değildir. Yerleşim yeri dışı idari kırsal alanla veya Jandarma sorumluluk alanıyla birebir eşdeğer değildir. Tahminler ham kaza sayısıdır; nüfus veya araç-km başına risk oranı değildir. Yıllık il toplamından belirli kavşak, radar ya da denetim noktası belirlenemez. Böyle kararlar için yerel kaza konumu, kaza türü, zaman, hız, aydınlatma ve trafik hacmi gibi veriler gerekir. Sunum, bu ek kanıtlar sağlandığında değerlendirilebilecek önlemleri ortaya koymaktadır.

## Kaynaklar ve atıf

- [TÜİK MEDAS](https://biruni.tuik.gov.tr/medas/?kn=156&locale=tr) ve [2025 Karayolu Trafik Kaza İstatistikleri](https://veriportali.tuik.gov.tr/tr/press/58133).
- [TÜİK yasal uyarı ve veri yeniden kullanım koşulları](https://www.tuik.gov.tr/Kurumsal/Yasal_Uyari). Resmî istatistikler kaynak gösterilerek yeniden kullanılmıştır.
- [WHO Speed Management Manual](https://www.who.int/publications/m/item/speed-management--a-road-safety-manual-for-decision-makers-and-practitioners.-2nd-edition), [WHO Road Safety Global Plan](https://cdn.who.int/media/docs/default-source/documents/health-topics/road-traffic-injuries/global-plan-for-road-safety.pdf).
- [KGM Kara Nokta Elkitabı](https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Trafik/UzmanRaporlari/Karanoktaelkitabi.pdf).
- Harita geometrisi: [Görkem Güler / kaza-analiz-paneli](https://github.com/gorkemguler/kaza-analiz-paneli) (kaynak dosya ve [MIT lisansı](https://github.com/gorkemguler/kaza-analiz-paneli/blob/main/LICENSE)).
- [Amblem ve sunum kaynakları](sunum/kaynak/KAYNAKLAR.md).

**Bağımsız öğrenci çalışmasıdır; resmî kurum raporu, onayı veya görevlendirmesi değildir.** Kurumsal amblemler ilgili kurumlara aittir. Analiz ve geliştirme süreçlerinde yapay zekâ araçlarından verimlilik amaçlı yararlanılmıştır.
