import numpy as np
import pandas as pd
from pathlib import Path

# Veri hazırlama aşamasının güncel çıktısı; kaynak dosyayı değiştirmiyoruz.
df = pd.read_csv(Path(__file__).resolve().parent / 'yenilenebilir_enerji_son_veri_v2.csv', parse_dates=['tarih'])
kaynaklar = ['gunes_mw', 'ruzgar_mw', 'barajli_hes_mw', 'akarsu_mw', 'jeotermal_mw', 'biyokutle_mw']
fark = 'uretim_tuketim_farki_saatlik_mwh'
pay = 'yenilenebilir_pay_yuzde'
oran = 'yenilenebilir_tuketim_orani_yuzde'
gerekli = kaynaklar + [fark, pay, oran, 'tarih', 'saat', 'yil', 'toplam_uretim_mw', 'tuketim_mwh', 'yenilenebilir_hesaplanan_mw']
assert not df[gerekli].isna().any().any(), 'Eksik veri var.'
assert not df.duplicated(['tarih', 'saat']).any(), 'Tekrarlanan saat var.'
assert (df['tuketim_mwh'] > 0).all() and (df['toplam_uretim_mw'] > 0).all()
assert np.allclose(df[kaynaklar].sum(axis=1), df['yenilenebilir_hesaplanan_mw'], atol=.01, rtol=0)
assert np.allclose(df[pay], 100*df['yenilenebilir_hesaplanan_mw']/df['toplam_uretim_mw'], atol=.01, rtol=0)
assert np.allclose(df[oran], 100*df['yenilenebilir_hesaplanan_mw']/df['tuketim_mwh'], atol=.01, rtol=0)
assert np.allclose(df[fark], df['toplam_uretim_mw']-df['tuketim_mwh'], atol=.01, rtol=0)
assert (df['yil'] == df['tarih'].dt.year).all()

# İki yeni NumPy göstergesi: işaret ve tüketime göre farkın büyüklüğü.
df['ay'] = df['tarih'].dt.month
fark_dizisi = df[fark].to_numpy()
tuketim = df['tuketim_mwh'].to_numpy()
df['denge_durumu'] = np.select([fark_dizisi > 0, fark_dizisi < 0], ['Üretim fazla', 'Üretim az'], default='Eşit')
df['uretim_tuketim_farki_yuzde'] = np.divide(fark_dizisi, tuketim) * 100

# Fonksiyonlar: kaynak payları ve yıl/durum filtresi.
def kaynak_paylarini_hesapla(veri):
    toplamlar = veri[kaynaklar].sum()
    return pd.DataFrame({'ortalama_mw': veri[kaynaklar].mean(), 'pay_yuzde': toplamlar / toplamlar.sum() * 100}).round(2)

def yila_gore_filtrele(veri, baslangic, durum=None):
    sonuc = veri[veri['yil'] >= baslangic]
    if durum is not None:
        sonuc = sonuc[sonuc['denge_durumu'] == durum]
    return sonuc

print('Kayıt ve sütun sayısı:', df.shape)
print('Denge dağılımı:\n', df['denge_durumu'].value_counts())
print(df[[pay, oran, 'uretim_tuketim_farki_yuzde']].describe().round(2))
# Soru 1: Yenilenebilir üretim payı en az %50 ve üretim tüketimden fazla olan saatler.
yuksek_pay = df[(df[pay] >= 50) & (df[fark] > 0)]
print('\nSoru 1:', len(yuksek_pay), 'saat;', round(100*len(yuksek_pay)/len(df), 2), '%')
print('Bu sonuç gözlenen üretim-tüketim farkıdır; fiziksel şebeke fazlası kanıtı değildir.')
print('Tüketimi karşılama oranı en az %50 ve pozitif fark:', len(df[(df[oran]>=50)&(df[fark]>0)]))
# Soru 2: Ortalama tüketimin en yüksek olduğu saatler.
saatlik_analiz = df.groupby('saat').agg(ortalama_tuketim=('tuketim_mwh','mean'), ortalama_gunes=('gunes_mw','mean'), ortalama_ruzgar=('ruzgar_mw','mean'), ortalama_fark=(fark,'mean'), kayit_sayisi=('saat','size')).round(2)
print('\nSoru 2:\n', saatlik_analiz.nlargest(5,'ortalama_tuketim'))
# Soru 3: Yıl ve ay birlikte gruplandığında göstergeler nasıl değişiyor?
aylik_analiz = df.groupby(['yil','ay']).agg(ortalama_uretim=('toplam_uretim_mw','mean'), ortalama_tuketim=('tuketim_mwh','mean'), ortalama_fark=(fark,'mean'), ortalama_yenilenebilir_pay=(pay,'mean'), kayit_sayisi=('saat','size')).round(2)
pivot_ay = df.pivot_table(index='yil',columns='ay',values=pay,aggfunc='mean').round(2)
print('\nSoru 3:\n', aylik_analiz.tail(12))
print(pivot_ay)
yillik_analiz = df.groupby('yil').agg(ortalama_yenilenebilir_pay=(pay,'mean'), ortalama_uretim=('toplam_uretim_mw','mean'), ortalama_tuketim=('tuketim_mwh','mean'), ortalama_fark=(fark,'mean'), kayit_sayisi=('saat','size')).round(2)
print('\nYıllık gözlenen saat ortalamaları (2015 ve 2026 kısmi dönem; diğer yıllarda da eksik saatler var):\n', yillik_analiz)
print('\nKaynak payları:\n', kaynak_paylarini_hesapla(df))
print('\n2022 ve sonrası üretimin tüketimden fazla olduğu saatler:', len(yila_gore_filtrele(df,2022,'Üretim fazla')))
print('\nAnaliz tamamlandı. Kaynak CSV değiştirilmedi; yeni CSV oluşturulmadı.')
