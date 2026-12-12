GRUP 12 – VBA207 UYGULAMALI VERİ ANALİZİ
Türkiye’de Yenilenebilir Enerji Üretimi ve Şebeke Tüketim Dengesi

DOSYALAR
Grup12_VBA207_Proje.ipynb: Python analiz kodları ve kayıtlı çıktılar.
Grup12_VBA207_Rapor.pdf: Sekiz sayfalık analiz raporu ve bireysel katkı beyanları.
turkiye_yenilenebilir_enerji_birlesik.csv: Birleştirilmiş ham veri.
yenilenebilir_enerji_son_veri_v2.csv: Temizlenmiş veri.
yenilenebilir_enerji_veri_sozlugu_v2.csv: Veri sözlüğü.
requirements.txt: Python bağımlılıkları.

ÇALIŞTIRMA
ZIP arşivini bir klasöre tamamen çıkarınız. Terminalde bu klasöre geçerek
pip install -r requirements.txt
jupyter notebook
komutlarını çalıştırınız. Grup12_VBA207_Proje.ipynb dosyasını açıp çekirdeği yeniden başlatarak tüm hücreleri çalıştırınız (Restart & Run All).
Notebook ham CSV dosyasını aynı klasörden okur; temiz CSV ve veri sözlüğünü yeniden oluşturur.

## Proje Bağlantısı

[GitHub – Yenilenebilir Enerji Veri Analizi Projesi](https://github.com/0seymaozer0-cloud/VBA2-Yenilenebilir-Enerji)
VERİ KAYNAĞI
EnerjiVeri üretim arşivi: https://enerjiveri.com/elektrik/uretim-tarihce/
EnerjiVeri tüketim arşivi: https://enerjiveri.com/elektrik/tuketim-tarihce/
Saatlik veriler EnerjiVeri platformundan derlenmiştir. EPİAŞ ile bütün alanların bağımsız olarak birebir doğrulandığı iddia edilmemektedir.
2026 karşılaştırması Ocak–Ekim eş dönemleri üzerinden yapılmıştır.

Commit gecmisi temiz tutulmasi icin temizlendi, diger branchlere alinan yedekler ve testler uzerinden kontrol edilebilinir.
