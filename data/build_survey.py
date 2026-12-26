import sys,json,warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
# Survey of Consumer Finances summary files -> one small JSON. Dollars arrive in 2025 dollars.
# usage: wealth.py folder_with_SCFPyyyy.csv out.json
D,out=sys.argv[1:3];Y=[1989,1992,1995,1998,2001,2004,2007,2010,2013,2016,2019,2022,2025]
def med(v,w):
    i=np.argsort(v.values);v=v.values[i];w=w.values[i];return float(np.interp(.5*w.sum(),np.cumsum(w)-w/2,v))
sig=lambda x,n=3:0 if not x else round(x,-int(np.floor(np.log10(abs(x))))+n-1)
R=[];SPL=dict(wealth=['b50','n40','n9','t1'],race=[1,2,3,4],sex=['couple','men','women'])
for y in Y:
    d=pd.read_csv(f'{D}/SCFP{y}.csv');d.columns=d.columns.str.upper();d=d.copy()
    z=pd.Series(0.0,index=d.index);g=lambda c:d[c].fillna(0) if c in d else z
    d['HOME']=g('HOUSES')+g('ORESRE');d['INVEST']=g('STOCKS')+g('NMMF')+g('BUS')+g('NNRESRE');d['RET']=g('RETQLIQ');d['REST']=g('ASSET')-d.HOME-d.INVEST-d.RET
    d['MORT']=g('MRTHEL')+g('RESDBT');d['LOANS']=g('DEBT')-d.MORT-g('EDN_INST')-g('VEH_INST')-g('CCBAL')
    s=d.sort_values('NETWORTH');p=(s.WGT.cumsum()-s.WGT/2)/s.WGT.sum()
    d['wealth']=pd.cut(p.reindex(d.index),[0,.5,.9,.99,1],labels=SPL['wealth']).astype(str);d['race']=d.RACECL4
    d['sex']=np.where(d.MARRIED.eq(1),'couple',np.where(d.HHSEX.eq(2),'women','men'))
    tot=(d.NETWORTH*d.WGT).sum();row={'year':y,'median':sig(med(d.NETWORTH,d.WGT))}
    for by,ks in SPL.items():
        row[by]=[]
        for k in ks:
            q=d[d[by]==k];w=q.WGT;av=lambda c:float(np.average(q[c],weights=w));pc=lambda c:round(100*av(c),1)
            row[by].append(dict(n=round(w.sum()/1e6,2),typ=sig(med(q.NETWORTH,w)),share=round(100*(q.NETWORTH*w).sum()/tot,1),own=[round(av(c)) for c in('HOME','INVEST','RET','REST')],owe=[round(av(c)) for c in('MORT','EDN_INST','VEH_INST','CCBAL','LOANS')],
              home=pc('HHOUSES'),card=pc('HCCBAL'),payday=pc('HPAYDAY') if y>=2007 and 'HPAYDAY' in q else None,late=pc('LATE60') if 'LATE60' in q else None,pay=round(100*(q.TPAY*12*w).sum()/(q.INCOME*w).sum(),1) if 'TPAY' in q else None,cases=len(q)//5))
    R.append(row)
    chk=d[['HOME','INVEST','RET','REST','MORT','LOANS']].min().to_dict();print(y,row['median'],[(r['typ'],r['share'],r['card'],r['payday'],r['late'],r['pay'],r['cases']) for r in row['wealth']],{k:round(v) for k,v in chk.items() if v<-1})
json.dump(R,open(out,'w'),separators=(',',':'))
for by in('race','sex'):
    print(by)
    for r in(R[0],R[-1]): print(r['year'],[(x['n'],x['typ'],x['share'],x['home'],x['card'],x['payday'],x['late'],x['pay'],x['cases'],x['own'],x['owe']) for x in r[by]])
print([x['own']+x['owe'] for x in R[-1]['wealth']])
