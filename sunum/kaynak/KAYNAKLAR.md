# Sunumu yeniden oluşturma

Bitmiş PPTX ve PDF bir üst klasördedir. Analiz için bu adımlar gerekli değildir.

1. Bu klasörü çalışma dizini yapın.
2. `python -m pip install python-pptx Pillow` (ana proje kütüphaneleri de yüklü olmalı.)
3. Aşağıdaki GeoJSON verisini `tr-iller.json` olarak kaydedin. İlgili kaynak deposu MIT lisansı belirtir; yeniden dağıtımında orijinal lisans ve atıflar korunmalıdır.
4. `python sunum_olustur.py`
5. Amblemleri kullanmak istiyorsanız, kurumsal kimlik koşullarını inceleyerek aşağıdaki görselleri `logos/` altında belirtilen adlarla kaydedin.
6. `python filigran_ekle.py` (yalnızca yeni oluşturulmuş sunum üzerinde bir kez).

## Dış kaynaklar

- Harita: [tr-iller.json](https://raw.githubusercontent.com/gorkemguler/kaza-analiz-paneli/main/client/public/tr-iller.json), [kaynak depo](https://github.com/gorkemguler/kaza-analiz-paneli), [lisans](https://github.com/gorkemguler/kaza-analiz-paneli/blob/main/LICENSE).
- Polis amblemi: [EGM resmi sitesi](https://www.egm.gov.tr/), [polis.png](https://www.egm.gov.tr/kurumlar/egm.gov.tr/Tasar%C4%B1m/YeniLogo/EGM.png).
- Jandarma amblemi: [kurumsal kimlik](https://www.jandarma.gov.tr/kurumsal-kimlik), [jandarma.png](https://www.jandarma.gov.tr/kurumlar/jandarma.gov.tr/Jandarma/kurumsal-kimlik/JANDARMA-GENEL-KOMUTANLIGI.png).
- İçişleri Bakanlığı amblemi: [kurumsal kimlik](https://www.nvi.gov.tr/kurumsal-kimlik-klavuzu), [icisleri.png](https://www.icisleri.gov.tr/kurumlar/icisleri.gov.tr/icisleri/Kurumsal/i%C3%A7i%C5%9Fleri%20bakanl%C4%B1%C4%9F%C4%B1%20logo_01.png).

Amblemler ilgili kurumlara aittir; bir onay, bağlantı veya resmî görev anlamına gelmez. Bu bağımsız öğrenci projesidir.
