"""TÜİK 2016–2025 verisini yedi coğrafi bölgeye gruplar."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
regions = {
    "Marmara": [22,39,59,34,41,54,77,16,11,10,17],
    "Ege": [35,45,9,48,20,64,43,3],
    "Akdeniz": [7,32,15,33,1,80,46,31],
    "İç Anadolu": [6,26,42,70,71,40,50,68,51,38,66,58,18],
    "Karadeniz": [14,81,67,74,78,37,57,55,5,19,60,52,28,29,61,53,8,69],
    "Doğu Anadolu": [24,25,36,75,76,4,62,12,49,13,65,30,23,44],
    "Güneydoğu Anadolu": [27,79,2,63,21,47,72,56,73],
}
region_map = {p: r for r, ps in regions.items() for p in ps}
assert set(region_map) == set(range(1, 82))
df = pd.read_csv(ROOT / "veri/TUIK_81_Il_Trafik_Kazalari_2016_2025.csv")
df["bolge"] = df["plaka"].map(region_map)
assert df.bolge.notna().all()
kaza = "olumlu_yaralanmali_kaza_sayisi"
ici, disi = "Yerleşim Yeri", "Yerleşim Yeri Dışı"
df_il = df.pivot_table(index=["bolge", "il"], columns="yerlesim_yeri", values=kaza, aggfunc="sum")
df_il["toplam"] = df_il[ici] + df_il[disi]
df_il["dis_oran"] = 100 * df_il[disi] / df_il["toplam"]
df_il = df_il.sort_values("toplam", ascending=False).reset_index()
df_bolge = df_il.groupby("bolge")[[ici, disi, "toplam"]].sum().sort_values("toplam", ascending=False)
df_bolge["pay"] = 100 * df_bolge["toplam"] / df_bolge["toplam"].sum()
df_bolge["dis_oran"] = 100 * df_bolge[disi] / df_bolge["toplam"]
out = ROOT / "sonuclar"
out.mkdir(exist_ok=True)
df_bolge.to_csv(out / "2016_2025_Bolge_Kaza_Ozeti.csv", encoding="utf-8-sig")
df_il.to_csv(out / "2016_2025_Il_Yerlesim_Kaza_Ozeti.csv", index=False, encoding="utf-8-sig")
rank = df_il.sort_values(["bolge", "toplam"], ascending=[True, False]).copy()
rank.insert(1, "bolge_sirasi", rank.groupby("bolge").cumcount() + 1)
rank.to_csv(out / "2016_2025_Bolge_Ici_Il_Siralamalari.csv", index=False, encoding="utf-8-sig")
print(df_bolge)
