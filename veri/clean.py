import csv, pandas as pd
from decimal import Decimal
from pathlib import Path
p=Path('TUIK_Medas_Orijinal.csv')
with p.open(encoding='utf-8-sig') as f: rows=list(csv.reader(f,delimiter='|'))
headers=rows[1][3:-1]; assert len(headers)==81
provinces={int(h.rsplit('-',1)[1]): h.rsplit('-',1)[0] for h in headers};assert set(provinces)==set(range(1,82))
records=[];measure=area=None
for row in rows[4:]:
 if row[0]:measure=row[0]
 if row[1]:area=row[1]
 if not row[2].isdigit():continue
 for h,v in zip(headers,row[3:-1]):
  name,code=h.rsplit('-',1);code=int(code);assert v.strip(),(measure,area,row[2],h);d=Decimal(v);assert d==d.to_integral_value() and d>=0
  records.append((int(row[2]),code,name,measure,area,int(d)))
raw=pd.DataFrame(records,columns=['yil','plaka','il','olcum','yerlesim','deger'])
assert raw.shape[0]==5670 and not raw.duplicated(['yil','plaka','olcum','yerlesim']).any()
assert set(raw.yil)==set(range(2016,2026))
wide_check=raw.pivot(index=['yil','plaka','il'],columns=['olcum','yerlesim'],values='deger')
key='Ölümlü Yaralanmalı Trafik Kaza Sayısı'
assert (wide_check[key,'Yerleşim Yeri']+wide_check[key,'Yerleşim Yeri Dışı']==wide_check[key,'Ölçüm bazında']).all()
long=raw[raw.yerlesim!='Ölçüm bazında'].pivot(index=['yil','plaka','il','yerlesim'],columns='olcum',values='deger').reset_index().rename(columns={key:'olumlu_yaralanmali_kaza_sayisi','Ölü Sayısı':'olu_sayisi','Yaralı Sayısı':'yarali_sayisi','yerlesim':'yerlesim_yeri'})
long=long[['yil','plaka','il','yerlesim_yeri','olumlu_yaralanmali_kaza_sayisi','olu_sayisi','yarali_sayisi']].sort_values(['yil','plaka','yerlesim_yeri'])
assert len(long)==1620 and long.groupby(['yil','plaka']).size().eq(2).all() and not long.isna().any().any()
print('Years:',long.groupby('yil').size().to_dict());print(long.groupby('yil')[['olumlu_yaralanmali_kaza_sayisi','olu_sayisi','yarali_sayisi']].sum().to_string());print(long[(long.yil==2025)&(long.il=='Manisa')].to_string(index=False));print(long[long.yil==2025].groupby('yerlesim_yeri')[['olumlu_yaralanmali_kaza_sayisi','olu_sayisi','yarali_sayisi']].sum().to_string())
# Compare published TÜİK 2025 aggregate values, country all provinces.
tot=long[long.yil==2025][['olumlu_yaralanmali_kaza_sayisi','olu_sayisi','yarali_sayisi']].sum().tolist();assert tot==[288321,6035,403937],tot
assert long[(long.yil==2025)&(long.yerlesim_yeri=='Yerleşim Yeri')].olumlu_yaralanmali_kaza_sayisi.sum()==249273
long.to_csv('TUIK_81_Il_Trafik_Kazalari_2016_2025.csv',index=False,encoding='utf-8-sig',lineterminator='\n')
# Wide layout has 810 rows, includes source total accident count and summed deaths/injuries cross-location.
wide=wide_check.reset_index(); result=pd.DataFrame({'yil':wide['yil'],'plaka':wide['plaka'],'il':wide['il']})
for target,measure in [('kaza',key),('olu','Ölü Sayısı'),('yarali','Yaralı Sayısı')]:
 result[target+'_yerlesim_ici']=wide[measure,'Yerleşim Yeri'];result[target+'_yerlesim_disi']=wide[measure,'Yerleşim Yeri Dışı']; result[target+'_toplam']=wide[measure,'Ölçüm bazında'] if target=='kaza' else result[target+'_yerlesim_ici']+result[target+'_yerlesim_disi']
assert len(result)==810
result.to_csv('TUIK_81_Il_Trafik_Kazalari_2016_2025_Genis.csv',index=False,encoding='utf-8-sig',lineterminator='\n')
print('Validation: 81 province x 10 years x 2 settlement types; complete, 2025 official sums match; source totals equal sum of categories.')
