import os
import numpy as np
import pandas as pd

kandidatputi = [
    r"C:/Users/Furkan/OneDrive - Bureau on ICT for Education, Ministry of Education/Desktop/yenilenebilir_enerji_son_veri.csv",
    "yenilenebilir_enerji_son_veri.csv",
    "02_Temiz_Veri/yenilenebilir_enerji_son_veri.csv",
    "../02_Temiz_Veri/yenilenebilir_enerji_son_veri.csv",
]
yol = next((y for y in kandidatputi if os.path.exists(y)), kandidatputi[0])
df = pd.read_csv(yol)

df["tarih"] = pd.to_datetime(df["tarih"])
df["ay"] = df["tarih"].dt.month

print("Satir ve sutun sayi:", df.shape)
print(df[["tarih", "saat", "toplam_uretim_mw", "tuketim_mwh", "uretim_tuketim_farki_saatlik_mwh"]].head())

ilkil = df.groupby("yil")[["tuketim_mwh", "toplam_uretim_mw", "uretim_tuketim_farki_saatlik_mwh"]].mean().round(2)
print("\nIlkin baxish - illik ortalamalar (son 6 il):")
print(ilkil.tail(6))

ilkinfaiz = (df["yenilenebilir_hesaplanan_mw"] / df["tuketim_mwh"]) * 100
fazlasaat = df[(ilkinfaiz >= 50) & (df["uretim_tuketim_farki_saatlik_mwh"] > 0)][
    ["tarih", "saat", "yil", "ay", "yenilenebilir_hesaplanan_mw", "tuketim_mwh", "uretim_tuketim_farki_saatlik_mwh"]
]
print("\n50%+ karsilama ve enerji fazlasi olan saat sayi:", len(fazlasaat))
print(fazlasaat.head())

ferq = df["uretim_tuketim_farki_saatlik_mwh"].to_numpy()
df["balans"] = np.select(
    [ferq > 0, ferq < 0],
    ["Fazla", "Acik"],
    default="Dengeli"
)
df["faiz"] = np.where(
    df["tuketim_mwh"] > 0,
    (df["yenilenebilir_hesaplanan_mw"] / df["tuketim_mwh"]) * 100,
    np.nan
)
toplam = df["toplam_uretim_mw"].to_numpy()
yenilenebilir = df["yenilenebilir_hesaplanan_mw"].to_numpy()
df["uretimpay"] = np.where(
    toplam > 0,
    (yenilenebilir / toplam) * 100,
    np.nan
)
print("\nBalans saylari:")
print(df["balans"].value_counts())
print("\nFaiz statistikasi:")
print(df["faiz"].describe().round(2))
print("\nYenilenebilir uretim payi (%) statistikasi:")
print(df["uretimpay"].describe().round(2))

yuksekfazla = df[(df["uretimpay"] >= 50) & (df["uretim_tuketim_farki_saatlik_mwh"] > 0)]
print("\nSual 1 - Uretim payi >=50% ve fazla olan saat sayi:", len(yuksekfazla))
print("Serh 1: Bu saatlerde yenilenebilir kaynaklar toplam uretimin yarisindan fazlasini verirken sistemde artiq enerji yaranir.")

saatced = df.groupby("saat")[["gunes_mw", "ruzgar_mw", "tuketim_mwh", "uretim_tuketim_farki_saatlik_mwh"]].mean().round(2)
print("\nSual 2 - En cox istehlak olan 5 saat:")
print(saatced.sort_values("tuketim_mwh", ascending=False).head())
print("Serh 2: Istehlak pik saatlarinda gunes ve ruzgar istehsalinin seviyyesi elektrik balansinda elave tenzimleme ehtiyacini gosterir.")

pivotced = df.pivot_table(
    values="uretimpay",
    index="yil",
    columns="ay",
    aggfunc="mean"
).round(1)
print("\nSual 3 - Il x Ay yenilenebilir uretim payi (%) (son 5 il):")
print(pivotced.tail(5))
print("Serh 3: Il ve ay uzre paylar movsumi ferqlere ve illik guc artimina gore deyisir.")

def paytap(cedvel):
    sutunlar = ["gunes_mw", "ruzgar_mw", "barajli_hes_mw", "akarsu_mw", "jeotermal_mw", "biyokutle_mw"]
    ort = cedvel[sutunlar].mean()
    pay = np.where(ort.sum() > 0, (ort / ort.sum()) * 100, 0)
    return pd.DataFrame({"ortmw": ort.round(2), "payfaiz": np.round(pay, 2)}, index=sutunlar)

def ilsuz(cedvel, basil, veziyyet=None):
    netice = cedvel[cedvel["yil"] >= basil]
    if veziyyet is not None:
        netice = netice[netice["balans"] == veziyyet]
    return netice

menbeced = paytap(df)
print("\nYenilenebilir menbelerin orta istehsali ve payi:")
print(menbeced)

yenifazla = ilsuz(df, 2022, "Fazla")
print("\n2022-den sonra 'Fazla' olan saat sayi:", len(yenifazla))
print(yenifazla[["tarih", "saat", "yil", "tuketim_mwh", "faiz", "uretimpay"]].head())

ilkil.to_csv("furkan_illik.csv", encoding="utf-8-sig")
saatced.to_csv("furkan_saatlik.csv", encoding="utf-8-sig")
pivotced.to_csv("furkan_pivot_ay.csv", encoding="utf-8-sig")
menbeced.to_csv("furkan_menbeler.csv", encoding="utf-8-sig")
print("\nCSV fayllari hazirdir.")