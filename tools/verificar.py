"""Uso: python3 -I tools/verificar.py <carpeta_reportes> <index.html>
Recalcula alertas y Pareto con pandas (independiente del JS) y compara con lo que dejó build.js."""
import sys, json, re, numpy as np, pandas as pd
D=sys.argv[1].rstrip('/')+'/'; H=open(sys.argv[2],encoding='utf-8').read()
LAB=set(json.loads(re.search(r'var LAB_CODES = new Set\((\[.*?\])\)',H).group(1)))
EX={'IMPLANTES','SIN CODIFICAR','HONORARIOS MEDICOS PROF.'}
art=pd.read_excel(D+'Articulos.xlsx'); art['sku']=art.Codigo.astype(str).str.strip().str.replace(r'\.0$','',regex=True)
dem=pd.read_html(D+'Demanda_por_cantidad_o_valor.xls',header=0)[0]
oc=pd.read_excel(D+'Detalle_ordenes_de_compra.xlsx'); det=pd.read_html(D+'Detalle.xls',header=0)[0]
mes=['Ene.','Feb.','Mar.','Abr.','May.','Jun.','Jul.','Ago.','Sep.','Oct.','Nov.','Dic.']
dem['sku']=dem['Cod. Art.'].astype(str).str.strip().str.replace(r'\.0$','',regex=True)
M=dem[mes].apply(pd.to_numeric,errors='coerce').fillna(0); pos=M.where(M>0); cnt=pos.notna().sum(axis=1)
dem['prom']=((pos.sum(axis=1)/cnt.replace(0,np.nan))*20/30*10).round()/10
prom=dem.dropna(subset=['prom']).groupby('sku').prom.last().to_dict()
oc['sku']=oc['Cod.Artículo'].astype(str).str.strip().str.replace(r'\.0$','',regex=True)
ocm=oc[oc.Pendiente>0].groupby('sku').Pendiente.sum().to_dict()
det['sku']=det['Código'].astype(str).str.strip().str.replace(r'\.0$','',regex=True)
per=det[det.Bodega.isin(['MEDICO QUIRURGICO','PABELLON','UPC','URGENCIA'])&(det.Cantidad>0)].groupby('sku').Cantidad.sum().to_dict()
ref={}
for _,r in art.iterrows():
    s=r.sku
    if r.Agrupacion in EX or s in LAB or r.Bodega_Interna=='VENTA PÚBLICO': continue
    p=prom.get(s,0)
    if p<=0: continue
    planf=pd.to_numeric(r.Planf_Compra,errors='coerce')==1
    if not planf and p<1: continue
    st=r.actual+per.get(s,0)
    if st>p*0.75: continue
    ref[s]=dict(stock=st,prom=p,oc=ocm.get(s,0),planf=bool(planf))
new=json.load(open(D+'resultado.json')); a={d['sku']:d for d in new['alerts']}
bad=[s for s in ref if s in a and (abs(ref[s]['stock']-a[s]['stock'])>1e-6 or abs(ref[s]['prom']-a[s]['prom'])>1e-6 or abs(ref[s]['oc']-a[s]['ocPend'])>1e-6 or ref[s]['planf']!=a[s]['planf'])]
okA=(set(ref)==set(a)) and not bad
a2=art[~art.Agrupacion.isin(EX)&~art.sku.isin(LAB)&(art.Bodega_Interna!='VENTA PÚBLICO')].copy()
a2['v']=a2.actual*a2[['PCGA','IFRS']].fillna(0).max(axis=1); a2=a2[a2.v>0].sort_values('v',ascending=False)
tot=a2.v.sum(); a2['prev']=a2.v.cumsum()-a2.v; rp=a2[a2.prev<tot*0.8]; pj={d['sku']:d for d in new['par']}
okP=(set(rp.sku)==set(pj)) and all(abs(r.v-pj[r.sku]['valorExist'])<=0.5 for r in rp.itertuples())
print(f"Alertas: pandas {len(ref)} vs JS {len(a)} -> {'OK' if okA else 'DIFERENCIAS'}")
print(f"Pareto:  pandas {len(rp)} vs JS {len(pj)} -> {'OK' if okP else 'DIFERENCIAS'}")
sys.exit(0 if (okA and okP) else 1)
