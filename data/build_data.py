# Builds budget.json from OMB Public Budget Database FY2027, budget authority file (BUDGET-2027-DB-1.xlsx)
import pandas as pd, json, re, sys
src,tab,out=sys.argv[1:4]   # tab: Historical Table 10.1 (BUDGET-2027-TAB-11-1.xlsx)
d=pd.read_excel(src)
Y=[str(y) for y in range(1976,2028)]
for c in Y: d[c]=pd.to_numeric(d[c],errors='coerce').fillna(0)/1e3   # $ millions
T=[('social-security','Social Security',[650]),('medicare','Medicare',[570]),('health','Medicaid and health',[550]),('defense','Defense',[50]),
('interest','Interest on the debt',[900]),('income','Income support',[600]),('veterans','Veterans',[700]),('education','Education and jobs',[500]),
('transportation','Transportation',[400]),('justice','Justice and borders',[750]),('international','International',[150]),('government','Running the government',[800]),
('farms','Farms',[350]),('environment','Land, water and environment',[300]),('disaster','Communities and disasters',[450]),('business','Housing finance and business',[370]),
('science','Science and space',[250]),('energy','Energy',[270])]
fn=lambda s:next((f for f in [50,150,250,270,300,350,370,400,450,500,550,570,600,650,700,750,800,900,920,950][::-1] if s>=f),None)
d['f']=d['Subfunction Code'].map(fn); f2t={f:t[0] for t in T for f in t[2]}; d['t']=d.f.map(f2t)
A=d['Account Name'].astype(str)
# 1. money the government pays to itself: remove both sides
internal=(A.str.contains(r'^Payments to Health Care Trust Funds|^Payments to Social Security Trust Funds|Shadow Account|^Payment to Military Retirement Fund|^Payment to Department of Defense Medicare-Eligible|Payment to Civil Service Retirement and Disability Fund|^General Fund Payment to the Civil Service Retirement|Earnings on Investments, DoD Medicare|^Payments? to the (?:Unemployment|Highway|Airport and Airway) Trust Fund|^Advances to the Unemployment Trust Fund|General Fund Payments for Payroll Tax Holiday|^Payments? from the General Fund(?:, Highway| for Extended Unemp| for Prepayment Premium, Black)|^General Fund Payment, Airport|(?:Repayable|repayable) advances from general fund|Non-repayable Advances for Unemployment|Repayable Advances for Unemployment|Repayment of loans or advances to unemployment')
 | (d.f.eq(570)&A.str.contains('Federal Contributions|Taxation on OASDI|Interest Payments by|Payments? .*General Fund'))
 | (d.f.eq(650)&A.str.contains('Federal Payments to|Taxation|Tax Credits'))
 | (d.f.eq(50)&A.str.contains('^Federal Contributions, (?:DoD Medicare|Military Ret)'))
 | (d.f.eq(900)&d['Subfunction Code'].isin([902,903])))
rest=d[~internal].copy(); I=d[internal].groupby('f')[Y].sum()
# before the budget office split them out, interest owed to the government's own funds sat inside the gross interest line
fix=I.loc[900].clip(upper=0); k=rest.index[rest['Account Name'].eq('Interest on Treasury Debt Securities (gross)')]; rest.loc[k[0],Y]+=fix; I.loc[900]-=fix
# 2. foreign customers' deposits net against the arms-sales fund they pay into
rest.loc[A.str.contains('Deposits, Advances, Foreign Military Sales Trust Fund'),['Account Name','Bureau Name']]=['Foreign Military Sales Trust Fund','Military Sales Program']
und=rest[rest.t.isna()]; rest=rest[rest.t.notna()]
REN={'Military personnel plug':'Military personnel (no detail before 1984)','Operation and maintenance plug':'Operation and maintenance (no detail before 1984)','Procurement - New Account':'Procurement (no detail before 1984)','Research, development, test, and evaluation plug':'Research and development (no detail before 1984)','Military construction plug':'Military construction (no detail before 1984)','Compensation and Pensions':'Compensation and pensions (combined through 2002)','Grants to States for Medicaid':'Medicaid','Federal Old-age and Survivors Insurance Trust Fund':'Retirement and survivor benefits','Federal Disability Insurance Trust Fund':'Disability benefits',
'Federal Supplementary Medical Insurance Trust Fund':'Part B: doctors and outpatient care','Federal Hospital Insurance Trust Fund':'Part A: hospital care','Medicare Prescription Drug Account, Federal Supplementary Insurance Trust Fund':'Part D: prescription drugs',
'Interest on Treasury Debt Securities (gross)':'Interest paid to outside lenders','Refundable Premium Tax Credit':'Health insurance premium tax credits','Supplemental Nutrition Assistance Program':'SNAP (food stamps)',
"Children's Health Insurance Fund":"Children's Health Insurance (CHIP)",'Payment Where Earned Income Credit Exceeds Liability for Tax':'Earned income tax credit refunds','Payment Where Child Tax Credit Exceeds Liability for Tax':'Child tax credit refunds',
'Tenant Based Rental Assistance':'Tenant-based rent vouchers','Project-based Rental Assistance':'Project-based rent assistance','Civil Service Retirement and Disability Fund':'Federal employee pensions','Military Retirement Fund':'Military pensions',
'Compensation':'Disability compensation','Readjustment Benefits':'GI Bill and readjustment benefits','Student Financial Assistance':'Pell Grants and student aid','Federal-aid Highways':'Highways',
'Government Payment for Annuitants, Employees Health Benefits':'Health insurance for federal retirees','Education for the Disadvantaged':'Title I: low-income schools','Federal Crop Insurance Corporation Fund':'Crop insurance',
'Special Supplemental Nutrition Program for Women, Infants, and Children (WIC)':'WIC'}
AG=lambda s:re.sub(r'^Department of (the )?','',s).replace('Defense--Military Programs','Defense').replace('Other Defense--Civil Programs','Defense (civil)').replace('Corps of Engineers--Civil Works','Army Corps of Engineers').strip()
def grp(r):
    a,b=r['Agency Name'],r['Bureau Name']
    if a.startswith('Department of') : return AG(a) if b in(a,'Department of the Treasury') or a.endswith(b) or b=='Other' else b
    return AG(a)
rest['n']=rest['Account Name'].map(lambda s:REN.get(s,s)); rest['g']=rest.apply(grp,axis=1); rest['ag']=rest['Agency Name'].map(AG); disc=rest['BEA Category'].eq('Discretionary')
D=rest[Y].where(disc,0).add_prefix('d'); rest=pd.concat([rest,D],axis=1)
g=rest.groupby(['t','ag','g','n'],sort=False)[Y+list(D)].sum().reset_index()
V=g[Y].round(); DD=g[list(D)].round(); DD.columns=Y
keep=V.where(V>=1,0); back=-g[Y].where(V<1,0); dk=DD.clip(lower=0).where(DD<=keep,keep)
def pack(r):  # [first year index, values...] without the zero ends
    v=[int(x) for x in r]; i=next((i for i,x in enumerate(v) if x),None)
    if i is None: return 0
    while not v[-1]: v.pop()
    return [i]+v[i:]
topics=[]
for k,n,_ in T:
    s=g[g.t==k]; ch=[]
    for (ag,gn),q in s.groupby(['ag','g'],sort=False):
        ac=[]
        for i in q.index:
            v=pack(keep.loc[i])
            if not v: continue
            w=pack(dk.loc[i]); ac.append([g.n[i],v]+([1] if w==v else [w] if w else []))
        if ac: ch.append([gn,ag,ac])
    topics.append(dict(id=k,name=n,back=[round(x) for x in back.loc[s.index].sum()],groups=ch))
net=d[Y].sum(); drawn=keep.sum(); bk=back.sum(); U=-und[Y].sum(); res=I.sum()
t=pd.read_excel(tab,header=None); t['y']=t[0].astype(str).str.extract(r'^(\d{4})')[0]; t=t[t.y.isin(Y)&~t[0].astype(str).str.contains('TQ')].drop_duplicates('y').set_index('y')
gd=t[2].astype(float).loc[Y]; print('deflator',gd.iloc[[0,20,41,50,51]].to_dict())
chk=pd.DataFrame(dict(net=net,drawn=drawn,back=bk,undist=U,resid=res,err=drawn-bk-U+res-net)); print((chk/1e3).round(1).to_string())
print('accounts',sum(len(c[2]) for t in topics for c in t['groups']))
print((I/1e3).round(1).T.to_string())
json.dump(dict(first=1976,deflator=[round(x/gd.iloc[-1],5) for x in gd],net=[round(x) for x in net],other=[round(x) for x in U-res],topics=topics),open(out,'w'),ensure_ascii=False,separators=(',',':'))
