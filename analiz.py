# -*- coding: utf-8 -*-
# %% [markdown]
# # Türkiye'nin 81 ilinde trafik kazası tahminlemesi
# Hikmet Emre Gültekin — Büyük Veri Analistliği
#
# Kaynak: TÜİK MEDAS, 2016–2025, 81 il × 10 yıl × 2 yerleşim türü.
# Hedef: ölümlü **veya** yaralanmalı trafik kazası sayısı. Maddi hasarlı kazalar dahil değildir.
# "Yerleşim yeri dışı" kırsal/şehir dışı için yakın bir göstergedir, idari kırsal ayrımı değildir.
# 2026 ve 2027 değerleri 2025 sonu itibarıyla üretilen tahminlerdir, gözlenmiş veri değildir.
# %% [markdown]
# ## 1. Kütüphaneler ve veri kontrolü
# %% 
import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor
import joblib

# Proje klasöründe çalıştırın (Jupyter'da da aynı klasörden açın).
ROOT = Path.cwd()
DATA = ROOT / 'veri' / 'TUIK_81_Il_Trafik_Kazalari_2016_2025.csv'
OUT = ROOT / 'sonuclar'
GRAF = OUT / 'grafikler'
GRAF.mkdir(parents=True, exist_ok=True)
SEED = 42
KAZA = 'olumlu_yaralanmali_kaza_sayisi'
KEYS = ['plaka', 'il', 'yerlesim_yeri']

df = pd.read_csv(DATA, encoding='utf-8-sig')
df = df.sort_values(KEYS + ['yil']).reset_index(drop=True)
assert len(df) == 1620
assert df.yil.nunique() == 10 and df.plaka.nunique() == 81
assert not df.isna().any().any()
assert not df.duplicated(KEYS + ['yil']).any()
assert (df.groupby(KEYS).size() == 10).all()
assert (df[[KAZA,'olu_sayisi','yarali_sayisi']] >= 0).all().all()
print('Veri:', df.shape)
print('Yıllar:', df.yil.min(), '–', df.yil.max())
print('İl sayısı:', df.plaka.nunique(), '| Eksik değer:', df.isna().sum().sum())
print(df.head(4).to_string(index=False))
# %% [markdown]
# ## 2. Keşifsel veri analizi (EDA)
# Geçmiş kaza sayıları; 2025 en yüksek il sayılarına ve yerleşim türlerine bakıyoruz.
# Ham kaza sayısının yüksek olması nüfusa/taşıt-km'ye göre bireysel riskin yüksek olduğu anlamına gelmez.
# %%
plt.rcParams.update({'figure.figsize':(10, 5.4), 'font.size':11, 'axes.spines.top':False,
                     'axes.spines.right':False, 'axes.titleweight':'bold', 'figure.dpi':120})
MAVI = '#236a91'; TURUNCU='#da823b'; YESIL='#267b70'; KOYU='#142f45'

def finish(name):
    plt.tight_layout()
    plt.savefig(GRAF / (name + '.png'), dpi=170, bbox_inches='tight')
    plt.show()
    plt.close()

yillik = df.groupby('yil')[[KAZA,'olu_sayisi','yarali_sayisi']].sum()
yillik.to_csv(OUT/'01_turkiye_yillik.csv', encoding='utf-8-sig')
print(yillik.to_string())

fig, ax=plt.subplots()
ax.plot(yillik.index, yillik[KAZA], marker='o', color=MAVI, lw=2.8)
ax.set(title='Türkiye — ölümlü veya yaralanmalı trafik kazaları', xlabel='Yıl',ylabel='Kaza sayısı')
ax.set_xticks(yillik.index);ax.grid(axis='y',alpha=.22)
finish('01_turkiye_kaza_trendi')

alan = df.groupby(['yil','yerlesim_yeri'])[KAZA].sum().unstack()
fig, ax=plt.subplots()
for col,c in zip(alan.columns,[MAVI,TURUNCU]):
    ax.plot(alan.index,alan[col],marker='o',label=col,color=c,lw=2.6)
ax.set(title='Yerleşim içi ve dışı: 2016–2025',ylabel='Kaza sayısı',xlabel='Yıl')
ax.legend(frameon=False);ax.grid(axis='y',alpha=.18);ax.set_xticks(alan.index)
finish('02_yerlesim_kaza_trendi')

il2025 = df[df.yil==2025].groupby(['plaka','il'],as_index=False)[KAZA].sum()
fig,ax=plt.subplots()
top=il2025.nlargest(12,KAZA).sort_values(KAZA)
ax.barh(top.il,top[KAZA],color=MAVI);ax.set(title='2025 — en fazla kaza kaydedilen 12 il',xlabel='Ölümlü veya yaralanmalı kaza sayısı')
for j,v in enumerate(top[KAZA]):ax.text(v,j,f' {v:,}'.replace(',','.'),va='center',fontsize=9)
ax.set_xlim(0,top[KAZA].max()*1.17)
finish('03_2025_en_fazla_kaza')
# %% [markdown]
# ## 3. Tahmin için değişken üretme
# Her ilin iki yerleşim türü ayrı zaman serisidir. Referans yıl ve önceki iki yıldan
# kaza, ölü ve yaralı sayıları, geçmiş artış ve oranlar hesaplanır.
# Geleceğin ölü ve yaralı sayıları kullanılmaz. Plaka kodu yalnızca kimliktir, girdi değildir.
# Önceki kaza sayısına göre log-değişim öğreniriz; böylece ağaç modelleri mutlak kaza
# sayısının eğitimde gördüğü üst sınırına takılmadan artışı modelleyebilir.
# %%
g=df.groupby(KEYS,sort=False)
f=df.copy()
for c in [KAZA,'olu_sayisi','yarali_sayisi']:
    for lag in [1,2]:
        f[f'{c}_lag{lag}']=g[c].shift(lag)
f['yerlesim_disi']=(f.yerlesim_yeri=='Yerleşim Yeri Dışı').astype(int)
f['log_kaza']=np.log1p(f[KAZA])
f['log_kaza_lag1']=np.log1p(f[f'{KAZA}_lag1'])
f['log_kaza_lag2']=np.log1p(f[f'{KAZA}_lag2'])
f['degisim_son1']=f.log_kaza-f.log_kaza_lag1
f['degisim_onceki1']=f.log_kaza_lag1-f.log_kaza_lag2
f['degisim_2yil']=f.log_kaza-f.log_kaza_lag2
# Geçmiş ölüm/yaralanma şiddeti göstergeleri.
for c in ['olu_sayisi','yarali_sayisi']:
    f[c+'_oran']=f[c]/(f[KAZA]+1)
    f[c+'_onceki_oran']=f[c+'_lag1']/(f[KAZA+'_lag1']+1)
    f[c+'_son_degisim']=np.log1p(f[c])-np.log1p(f[c+'_lag1'])
# Türkiye ve aynı yerleşim türü geçmiş eğilimi, sadece referans yıl ve önceki yıllar.
ulke = df.groupby(['yil','yerlesim_yeri'])[KAZA].sum().reset_index().sort_values(['yerlesim_yeri','yil'])
ulke['ulke_1yil_degisim']=ulke.groupby('yerlesim_yeri')[KAZA].transform(lambda s:np.log1p(s).diff())
ulke['ulke_2yil_degisim']=ulke.groupby('yerlesim_yeri')[KAZA].transform(lambda s:np.log1p(s).diff(2))
f=f.merge(ulke[['yil','yerlesim_yeri','ulke_1yil_degisim','ulke_2yil_degisim']],on=['yil','yerlesim_yeri'],how='left',validate='many_to_one')
FEATURES=['yerlesim_disi','log_kaza','log_kaza_lag1','log_kaza_lag2',
          'degisim_son1','degisim_onceki1','degisim_2yil','olu_sayisi_oran','olu_sayisi_onceki_oran','olu_sayisi_son_degisim',
          'yarali_sayisi_oran','yarali_sayisi_onceki_oran','yarali_sayisi_son_degisim','ulke_1yil_degisim','ulke_2yil_degisim']
f=f.dropna(subset=FEATURES).rename(columns={'yil':'referans_yil'}).reset_index(drop=True)
assert f.referans_yil.min()==2018 and f.referans_yil.max()==2025
assert np.isfinite(f[FEATURES].to_numpy()).all()
def horizon_data(h):
    q=f.copy()
    q['hedef_yil']=q.referans_yil+h
    truth=df[KEYS+['yil',KAZA]].rename(columns={'yil':'hedef_yil',KAZA:'gercek_kaza'})
    q=q.merge(truth,on=KEYS+['hedef_yil'],how='left',validate='one_to_one')
    q['log_hedef_degisim']=np.log1p(q.gercek_kaza)-q.log_kaza
    return q
print('Girdi sayısı:',len(FEATURES), '| Referans yılları:', f.referans_yil.min(),f.referans_yil.max())
# %% [markdown]
# ## 4. Modeller ve zaman sıralı eğitim/test
# Random Forest, Gradient Boosting ve XGBoost, aynı değişkenlerle eğitilir.
# Basit karşılaştırmalar: son gözlenen yılın değerini taşı ve iki yıllık eğilimi uzat.
# 2023 ve 2024 model seçiminde; 2025 yalnızca bağımsız son test için kullanılır.
# 2027 iki yıl ilerisi olduğundan asıl değerlendirme 2-yıl-ileri hata ölçümüdür.
# Hedef yılı T olan tahminin eğitiminde sadece T-h veya daha eski sonuçlar bulunur.
# %%
ML_MODELS=['Random Forest','Gradient Boosting','XGBoost']
MODELS=['Son gözlem','Geçmiş 2 yıl trendi']+ML_MODELS

def new_model(name):
    if name=='Random Forest':
        return RandomForestRegressor(n_estimators=250, max_depth=7, min_samples_leaf=8,
                                     max_features=.8, random_state=SEED, n_jobs=2)
    if name=='Gradient Boosting':
        return GradientBoostingRegressor(n_estimators=140,learning_rate=.035,max_depth=2,
                                         min_samples_leaf=10,subsample=.85,random_state=SEED)
    if name=='XGBoost':
        return XGBRegressor(n_estimators=160,learning_rate=.035,max_depth=3,min_child_weight=12,
                            subsample=.85,colsample_bytree=.85,reg_lambda=8,
                            objective='reg:squarederror',tree_method='hist',random_state=SEED,n_jobs=2)
    raise ValueError(name)

def train_predict(name,train,test,h,return_model=False):
    base=test[KAZA].to_numpy(float)
    if name=='Son gözlem':
        pred=base;model=None
    elif name=='Geçmiş 2 yıl trendi':
        pred=np.expm1(np.log1p(base)+h*test.degisim_2yil.to_numpy()/2);model=None
    else:
        model=new_model(name)
        model.fit(train[FEATURES], train.log_hedef_degisim)
        pred=np.expm1(np.log1p(base)+model.predict(test[FEATURES]))
    pred=np.maximum(0,pred)
    return (pred,model) if return_model else pred

def eval_fold(h,year):
    q=horizon_data(h); cutoff=year-h
    train=q[q.hedef_yil.le(cutoff)&q.gercek_kaza.notna()]
    test=q[q.hedef_yil.eq(year)]
    assert train.hedef_yil.max()<=cutoff and test.referans_yil.eq(cutoff).all()
    assert len(test)==162 and test.gercek_kaza.notna().all()
    assert not train.empty
    results=[]
    for name in MODELS:
        a=test[KEYS+['referans_yil','hedef_yil','gercek_kaza']].copy()
        a['ufuk']=h;a['model']=name;a['tahmin_kaza']=train_predict(name,train,test,h)
        a['egitim_satir_sayisi']=len(train)
        results.append(a)
    return pd.concat(results,ignore_index=True)

backtest=pd.concat([eval_fold(h,y) for h in [1,2] for y in [2023,2024,2025]],ignore_index=True)
# İl toplamı: iki yerleşim alanının tahmini toplamı ile gerçek toplam karşılaştırılır.
bt_il=(backtest.groupby(['ufuk','model','referans_yil','hedef_yil','plaka','il'],as_index=False)
       [['gercek_kaza','tahmin_kaza']].sum())
def metrics(a):
    y=a.gercek_kaza.to_numpy();p=a.tahmin_kaza.to_numpy()
    return {'MAE':mean_absolute_error(y,p),'RMSE':mean_squared_error(y,p)**.5,
            'WAPE_yuzde':100*np.abs(y-p).sum()/y.sum(),'R2':r2_score(y,p)}
def metric_table(data):
    out=[]
    for (h,model),a in data.groupby(['ufuk','model']):
        for split,b in [('Dogrulama_2023_2024',a[a.hedef_yil.isin([2023,2024])]),
                        ('Test_2025',a[a.hedef_yil.eq(2025)])]:
            out.append({'ufuk':h,'model':model,'donem':split,'n':len(b),**metrics(b)})
    return pd.DataFrame(out)
scores=metric_table(bt_il)
scores_area=metric_table(backtest)
scores.round(4).to_csv(OUT/'02_model_karsilastirma_il.csv',index=False,encoding='utf-8-sig')
scores_area.round(4).to_csv(OUT/'03_model_karsilastirma_yerlesim.csv',index=False,encoding='utf-8-sig')
backtest.round(3).to_csv(OUT/'04_tum_gecmis_tahminler.csv',index=False,encoding='utf-8-sig')
# Seçim yalnızca 2023–24 doğrulama performansından yapılır (2025 testine bakılmaz).
val=scores[scores.donem=='Dogrulama_2023_2024']
best_ml={h:val[(val.ufuk==h)&val.model.isin(ML_MODELS)].sort_values('WAPE_yuzde').iloc[0].model for h in [1,2]}
best_all={h:val[val.ufuk==h].sort_values('WAPE_yuzde').iloc[0].model for h in [1,2]}
print('Seçilen ML modelleri:',best_ml)
print('Basit modeller de dahil en iyi:',best_all)
print(scores[scores.ufuk.eq(2)].sort_values(['donem','WAPE_yuzde']).round(3).to_string(index=False))
# %% [markdown]
# ## 5. Model başarısını görselleştirme
# WAPE: toplam mutlak hata / toplam gerçek sayı. Düşük olması iyidir.
# R² yüksek olsa bile güvenilirlik için zaman sıralı hatalar önemlidir.
# %%
s=scores[scores.ufuk==2].pivot(index='model',columns='donem',values='WAPE_yuzde').reindex(MODELS)
fig,ax=plt.subplots()
ix=np.arange(len(s));ax.barh(ix-.18,s['Dogrulama_2023_2024'],.34,color=MAVI,label='2023–24 doğrulama')
ax.barh(ix+.18,s['Test_2025'],.34,color=TURUNCU,label='2025 bağımsız test')
ax.set_yticks(ix,s.index);ax.invert_yaxis();ax.set(xlabel='WAPE (%) — düşük daha iyi',title='İki yıl ileri tahmin: model karşılaştırması')
ax.legend(frameon=False);ax.grid(axis='x',alpha=.15)
finish('04_model_karsilastirma')

b=bt_il[(bt_il.ufuk==2)&(bt_il.model==best_ml[2])&(bt_il.hedef_yil==2025)].copy()
fig,ax=plt.subplots()
ax.scatter(b.gercek_kaza,b.tahmin_kaza,alpha=.7,color=YESIL,edgecolor='white',s=42)
mx=max(b.gercek_kaza.max(),b.tahmin_kaza.max());ax.plot([0,mx],[0,mx],ls='--',color='#999999')
ax.set(xlabel='Gerçek 2025 kaza sayısı',ylabel='2023 verileriyle tahmin',title=f'2025 bağımsız test — {best_ml[2]}; 81 il')
ax.grid(alpha=.18)
finish('05_gercek_tahmin_2025')
# %% [markdown]
# ## 6. 2026 ve 2027 tahminlerini üretme
# Yıllık veri sonu 2025. 2027'yi doğrudan iki yıl ileri modelle tahmin ederiz;
# 2026'nın gerçekleşmiş verisi, ölü ve yaralı sayısı gibi girdiler kullanılmaz.
# Model seçimi doğrulama kümesinde yapılır. Tüm modellere ait tahminler CSV'ye kaydedilir.
# %%
future_models=[];selected_models={}; importance=[]
for h in [1,2]:
    q=horizon_data(h)
    train=q[q.hedef_yil.le(2025)&q.gercek_kaza.notna()]
    test=q[q.referans_yil.eq(2025)]
    assert len(test)==162 and test.gercek_kaza.isna().all()
    for name in MODELS:
        pred,model=train_predict(name,train,test,h,True)
        o=test[KEYS+['referans_yil','hedef_yil',KAZA]].copy().rename(columns={KAZA:'2025_gercek_kaza'})
        o['model']=name;o['tahmin_kaza']=pred;o['secilen_ml']=name==best_ml[h];o['en_iyi_dogrulama']=name==best_all[h]
        future_models.append(o)
        if model is not None and name==best_ml[h]:
            joblib.dump(model,OUT/f'final_model_{2025+h}.joblib')
            selected_models[h]=model
            importance.extend({'hedef_yil':2025+h,'model':name,'degisken':k,'onem':v}
                              for k,v in zip(FEATURES,model.feature_importances_))
future=pd.concat(future_models,ignore_index=True)
future['tahmin_kaza']=future.tahmin_kaza.round().astype(int)
future.to_csv(OUT/'05_tum_modeller_tahminler.csv',index=False,encoding='utf-8-sig')
sel=future[future.secilen_ml].copy()
sel.to_csv(OUT/'06_secilen_ml_yerlesim_tahminleri.csv',index=False,encoding='utf-8-sig')
agg=sel.groupby(['hedef_yil','plaka','il','model'],as_index=False)[['2025_gercek_kaza','tahmin_kaza']].sum()
agg['degisim_2025_yuzde']=((agg.tahmin_kaza/agg['2025_gercek_kaza']-1)*100).round(2)
agg['sira_kaza_sayisi']=agg.groupby('hedef_yil').tahmin_kaza.rank(method='min',ascending=False).astype(int)
agg=agg.sort_values(['hedef_yil','sira_kaza_sayisi','plaka'])
agg.to_csv(OUT/'07_81_il_2026_2027_tahminleri.csv',index=False,encoding='utf-8-sig')
imp=pd.DataFrame(importance);imp.to_csv(OUT/'08_degisken_onemleri.csv',index=False,encoding='utf-8-sig')
# Basit model en iyi çıktıysa bunu yanıltıcı biçimde saklamıyoruz.
print('2027 için seçilen ML:',best_ml[2], '| tüm seçenekler içinde:',best_all[2])
print('2026/27 için il toplamı tahminleri:')
print(agg.groupby('hedef_yil')[['2025_gercek_kaza','tahmin_kaza']].sum().to_string())
print('2027 öngörülen en yüksek kaza sayısına sahip 10 il:')
print(agg[agg.hedef_yil.eq(2027)].head(10).to_string(index=False))
print('Manisa:',agg[agg.il.eq('Manisa')].to_string(index=False))
# %% [markdown]
# ## 7. 2027 tahmin grafikleri ve yorum
# Aşağıdaki grafikler beklenen KAZA SAYISINI gösterir; bireysel risk, kesin konum veya kesin kaza tahmini değildir.
# %%
t=agg[agg.hedef_yil==2027].nlargest(15,'tahmin_kaza').sort_values('tahmin_kaza')
fig,ax=plt.subplots(figsize=(10,7))
ax.barh(t.il,t.tahmin_kaza,color=YESIL)
for j,v in enumerate(t.tahmin_kaza):ax.text(v,j,f' {v:,}'.replace(',','.'),va='center',fontsize=9)
ax.set_xlim(0,t.tahmin_kaza.max()*1.17);ax.set(xlabel='Tahmini kaza sayısı',title=f'2027 — öngörülen en yüksek 15 il | {best_ml[2]}')
finish('06_2027_en_fazla_tahmin')

mt=df[df.il.eq('Manisa')].groupby('yil')[KAZA].sum()
mp=agg[agg.il.eq('Manisa')].set_index('hedef_yil').tahmin_kaza
fig,ax=plt.subplots()
ax.plot(mt.index,mt.values,'o-',label='Gerçek TÜİK verisi',color=MAVI,lw=2.5)
ax.plot([2025,*mp.index],[mt.iloc[-1],*mp.values],'o--',label='ML tahmini',color=TURUNCU,lw=2.5)
ax.axvline(2025.5,color='#999999',ls=':');ax.set(title='Manisa — gerçek gözlem ve 2026–2027 öngörüsü',ylabel='Kaza sayısı',xlabel='Yıl')
ax.set_xticks(range(2016,2028));ax.legend(frameon=False);ax.grid(axis='y',alpha=.2)
finish('07_manisa_tahmini')

p=imp[imp.hedef_yil==2027].nlargest(10,'onem').sort_values('onem')
fig,ax=plt.subplots(figsize=(10,6))
ax.barh(p.degisken,p.onem,color=MAVI)
ax.set(title=f'2027 modeli — değişken önemleri ({best_ml[2]})',xlabel='Model içi göreli önem (nedensellik değildir)')
finish('08_degisken_onemleri')
# %% [markdown]
# ## 8. Sonuç ve sınırlar
# - Bu çalışma kesin kaza konumu ya da gelecekteki kazaların garantisi değildir.
# - 10 yıllık veri, 162 ayrı il-yerleşim serisi içerse de her serinin geçmişi kısadır.
# - Ulaşım hacmi, nüfus, araç sayısı, yol koşulları ve politika değişiklikleri ek girdiler olabilir.
# - 2025 test başarısı geçmişte ölçülmüştür; 2027 hatasını garanti etmez.
# - Özellikle geçmiş yıl ölüm ve yaralı sayıları nedensellik anlamına gelmez.
# - Kaza sayısı yerine araç-km veya nüfusa göre maruziyet oranları analiz edilirse göreli risk araştırılabilir.
# - Kaynak: https://biruni.tuik.gov.tr/medas/?kn=156&locale=tr
# %%
print('Analiz tamamlandı. CSV ve grafikler sonuclar klasöründe.')
# %% [markdown]
# ## 9. Tüm modellerin il bazında tahmin karşılaştırması
# Doğrulamada en iyi olan basit eğilim yöntemini temel referans olarak tutuyoruz.
# Makine öğrenmesi sonuçları ayrı bir senaryodur; modelin karmaşık olması daha iyi olduğunu kanıtlamaz.
# %%
all_il = (future.groupby(['hedef_yil','plaka','il','model'],as_index=False)
          [['2025_gercek_kaza','tahmin_kaza']].sum())
piv = all_il.pivot(index=['hedef_yil','plaka','il','2025_gercek_kaza'],columns='model',values='tahmin_kaza').reset_index()
piv.columns.name=None
piv['dogrulamada_en_iyi_model']=piv.hedef_yil.map({2025+h:n for h,n in best_all.items()})
piv['secilen_ml_model']=piv.hedef_yil.map({2025+h:n for h,n in best_ml.items()})
piv['referans_tahmini']=[row[row['dogrulamada_en_iyi_model']] for _,row in piv.iterrows()]
piv['ml_tahmini']=[row[row['secilen_ml_model']] for _,row in piv.iterrows()]
piv['referans_sirasi']=piv.groupby('hedef_yil').referans_tahmini.rank(method='min',ascending=False).astype(int)
piv=piv.sort_values(['hedef_yil','referans_sirasi','plaka'])
piv.to_csv(OUT/'09_81_il_tum_model_karsilastirma.csv',index=False,encoding='utf-8-sig')
p27=piv[piv.hedef_yil.eq(2027)].copy()
assert len(p27)==81
p27.to_csv(OUT/'2027_81_il_kaza_tahminleri.csv',index=False,encoding='utf-8-sig')
print(p27.head(10)[['il','2025_gercek_kaza','referans_tahmini','ml_tahmini']].to_string(index=False))
print('Türkiye 2027 model toplamları:',p27[['referans_tahmini','ml_tahmini']].sum().to_dict())
print('Manisa 2027:',p27[p27.il.eq('Manisa')][['il','2025_gercek_kaza','referans_tahmini','ml_tahmini']].to_string(index=False))
tp=p27.nlargest(12,'referans_tahmini').sort_values('referans_tahmini')
fig,ax=plt.subplots(figsize=(10,6.8))
ix=np.arange(len(tp))
ax.barh(ix-.18,tp.referans_tahmini,.34,label='Doğrulamada en iyi yöntem',color=MAVI)
ax.barh(ix+.18,tp.ml_tahmini,.34,label='Seçilen ML modeli',color=TURUNCU)
ax.set_yticks(ix,tp.il);ax.set(title='2027 karşılaştırmalı tahmin — en yüksek 12 il',xlabel='Tahmini kaza sayısı')
ax.legend(frameon=False);ax.grid(axis='x',alpha=.2)
finish('09_2027_referans_ve_ml_karsilastirma')
