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

# ---------- money in: receipts by source, plus borrowing (outlays minus receipts) ----------
rec,outl=sys.argv[4:6]   # BUDGET-2027-DB-3.xlsx (receipts), BUDGET-2027-DB-2.xlsx (outlays)
r=pd.read_excel(rec); o=pd.read_excel(outl)
for c in Y:
    r[c]=pd.to_numeric(r[c],errors='coerce').fillna(0)/1e3; o[c]=pd.to_numeric(o[c],errors='coerce').fillna(0)/1e3
code=r['Source Category Code'].astype(int); an=r['Account Name'].astype(str); sub=r['Source Subcategory Name'].astype(str)
SRC=[('income-tax','Income taxes on people',931,[]),
 ('payroll-tax','Payroll taxes',933,[('FOASI','Social Security: retirement and survivors'),('FDI','Social Security: disability'),('FHI','Medicare hospital insurance'),('State Accounts','State unemployment taxes'),('FUTA','Federal unemployment tax'),('Unemployment','Unemployment taxes (before they were split out)'),('Rail','Railroad retirement taxes'),('retirement|Retirement','Federal employees paying into their pensions'),('.','Other payroll contributions')]),
 ('corporate-tax','Income taxes on companies',932,[]),
 ('tariffs','Tariffs and customs',936,[('America First','America First tariffs (as named in the budget)'),('Harbor|Maritime','Harbor and shipping fees'),('.','Other tariffs and customs duties')]),
 ('excise-tax','Excise taxes',934,[('Highway Trust Fund, Deposits|Transportation Fuels','Fuel and truck taxes, less fuel credits'),('Airport','Air travel taxes'),('Alcohol','Alcohol'),('Tobacco','Tobacco'),('Stock Repurchase','Company stock buybacks'),('Pharmaceutical','Brand-name drug makers fee'),('Health Insurance Providers','Health insurers fee'),('Windfall','Windfall profit tax on oil'),('Telephone','Telephone tax'),('.','Other excise taxes')]),
 ('estate-tax','Estate and gift taxes',935,[]),
 ('other-revenue','Fees, fines and other revenue',937,[('Federal Reserve','Federal Reserve earnings'),('Risk Adjustment','Health insurer risk payments'),('Universal Service','Phone and internet access fund'),('Fines|Forfeit|Penalt','Fines and forfeitures'),('.','Other fees and receipts')])]
R0=r[Y].sum(); O0=o[Y].sum(); src=[]; shown=0
for k,n,c,rules in SRC:
    s=r[code.eq(c)]; lab=s['Account Name'].astype(str).map(lambda a:next((l for p,l in rules if re.search(p,a)),n))
    q=s.groupby(lab)[Y].sum().round(); q=q.where(q>=1,0); shown=shown+q.sum()
    src.append(dict(id=k,name=n,groups=[[n,n,[[l,pack(q.loc[l])] for l in q.index if pack(q.loc[l])]]]))
gap=O0-R0
src.append(dict(id='borrowing',name='Borrowing',groups=[['Borrowing','Borrowing',[['Borrowing',pack(gap.clip(lower=0).round())]]]]))
h=pd.read_excel(sys.argv[6],header=None)   # Historical Table 1.1 (BUDGET-2027-TAB-2-1.xlsx): independent check
h=h[h[0].astype(str).str.match(r'^\d{4}$')].copy(); h.index=h[0].astype(str); yy=[y for y in Y if y in h.index]
print('vs table 1.1, largest gap $M: receipts',(R0[yy]-h.loc[yy,1].astype(float)).abs().max(),'outlays',(O0[yy]-h.loc[yy,2].astype(float)).abs().max(),'years',yy[0],yy[-1])
print('circles minus receipts, largest $M',(shown-R0).abs().max(),(shown-R0).abs().idxmax(),'surplus years',[y for y in Y if gap[y]<0])
j=json.load(open(out)); j['money_in']=dict(receipts=[round(x) for x in R0],outlays=[round(x) for x in O0],topics=src)
json.dump(j,open(out,'w'),ensure_ascii=False,separators=(',',':'))
for t in src: print(t['name'],[(a[0],a[1][-1] if a[1][0]+len(a[1])-2==51 else 0) for a in t['groups'][0][2]])

# ---------- who pays: CBO, The Distribution of Household Income 2023; wealth: Federal Reserve Distributional Financial Accounts ----------
import glob
F=sys.argv[7]; cb=lambda k:(lambda q:q[q.household_type.eq('all_households')] if 'household_type' in q else q)(pd.read_csv(glob.glob(f'{F}/*_table_{k}_*')[0]))
demo,mins,avg,tax,rate,inc,shr=[cb(k) for k in('01','02','03','07','09','10','12')]
cy=list(range(1979,2024)); at=lambda q,g,c:q[q.income_group.eq(g)].set_index('year')[c].loc[cy]
GR=[('lowest-20','Lowest 20%','lowest_quintile'),('second-20','Second 20%','second_quintile'),('middle-20','Middle 20%','middle_quintile'),('fourth-20','Fourth 20%','fourth_quintile'),
 ('next-10','Next 10%','percentiles_81_90'),('next-5','Next 5%','percentiles_91_95'),('next-4','Next 4%','percentiles_96_99'),('top-1-percent','Top 1%','top_1_percent')]
KIND=['individual_inc_tax','payroll_taxes','corporate_inc_tax','excise_taxes']; hh=at(demo,'all_quintiles','num_households')
# CBO reports every year in 2023 dollars; one GDP price step brings that to 2027 dollars. Values in $ millions
up=gd.loc['2027']/gd.loc['2023']; total={c:at(tax,'all_quintiles',c)*hh*up for c in ['federal_taxes']+KIND}
two=mins[mins.household_size.eq(2)].set_index('year').loc[cy]
who=[dict(id=i,name=n,tax=[round(x) for x in total['federal_taxes']*at(shr,g,'federal_taxes')/100],inc=at(inc,g,'inc_before_transfers_taxes').tolist(),share=at(shr,g,'federal_taxes').tolist(),
  rate=at(rate,g,'federal_taxes').tolist(),kinds=[[round(x) for x in total[c]*at(shr,g,c)/100] for c in KIND],floor=[round(x*up,-3) for x in two[g]],
  income=[round(x) for x in at(avg,'all_quintiles','inc_before_transfers_taxes')*hh*up*at(inc,g,'inc_before_transfers_taxes')/100],left=[round(x) for x in at(avg,'all_quintiles','inc_after_transfers_taxes')*hh*up*at(inc,g,'inc_after_transfers_taxes')/100],leftShare=at(inc,g,'inc_after_transfers_taxes').tolist(),
  # millions of people and households; share who are children and 65 or older; average household dollars, in 2027 dollars
  people=at(demo,g,'num_people').tolist(),homes=at(demo,g,'num_households').tolist(),kids=[round(100*x) for x in at(demo,g,'num_children')/at(demo,g,'num_people')],adults=(at(demo,g,'num_adults')+at(demo,g,'num_elderly')).round(1).tolist(),old=[round(100*x) for x in at(demo,g,'num_elderly')/at(demo,g,'num_people')],
  avg=[[round(x*up,-2) for x in at(avg,g,c)] for c in('inc_before_transfers_taxes','means_tested_transfers','federal_taxes','inc_after_transfers_taxes')]) for i,n,g in GR]
w=pd.read_csv(f'{F}/dfa-networth-shares.csv'); w['y']=w.Date.str[:4].astype(int); w=w.pivot(index='Date',columns='Category',values='Net worth')
W={}
for q in w.index: W[q[:4]]=[q[5:],round(w.loc[q,'Bottom50'],1),round(w.loc[q,'Next40'],1),round(w.loc[q,'Next9'],1),round(w.loc[q,'RemainingTop1'],1),round(w.loc[q,'TopPt1'],1)]
j['who']=dict(first=1979,groups=who,wealth=W)
# ---------- what wealth is made of: Fed yearly accounts by wealth and race, plus the three-yearly survey (built by build_survey.py) ----------
def accounts(f,groups):
    d=pd.read_csv(f'{F}/{f}'); d['y']=d.Date.str[:4].astype(int); d=d[d.Date.eq(d.groupby('y').Date.transform('max'))]; o=[]
    for cats in groups:
        q=d[d.Category.isin(cats)].groupby('y').sum(numeric_only=True); all_=d.groupby('y').sum(numeric_only=True); n=q['Household count']; k=1e6/n/gd.reindex([str(y) for y in q.index]).set_axis(q.index)*gd.loc['2027']
        inv=q['Corporate equities and mutual fund shares']+q['Miscellaneous other equity']; ret=q['DC pension entitlements']+q['DB pension entitlements']; rest=q['Assets']-q['Real estate']-inv-ret
        o.append(dict(n=(n/1e6).round(2).tolist(),hh=(100*n/all_['Household count']).round(1).tolist(),share=(100*q['Net worth']/all_['Net worth']).round(1).tolist(),own=[(x*k).round(-2).astype(int).tolist() for x in(q['Real estate'],inv,ret,rest)],owe=(q['Liabilities']*k).round(-2).astype(int).tolist(),con=(100*q['Consumer credit']/all_['Consumer credit']).round(1).tolist()))
    return o
sv=json.load(open(f'{F}/scf-groups.json')); up25=gd.loc['2027']/gd.loc['2025']
for r in sv:
    r['median']=round(r['median']*up25)
    N=sum(x['n'] for x in r['wealth'])
    for b in('wealth','race','sex'):
        for x in r[b]: x['typ']=round(x['typ']*up25,-2); x['own']=[round(v*up25,-2) for v in x['own']]; x['owe']=[round(v*up25,-2) for v in x['owe']]; x['hh']=round(100*x['n']/N,1)
j['own']=dict(first=1989,wealth=accounts('dfa-networth-levels-detail.csv',[['Bottom50'],['Next40'],['Next9'],['RemainingTop1','TopPt1']]),race=accounts('dfa-race-levels-detail.csv',[['White'],['Black'],['Hispanic'],['Other']]),survey=sv)
json.dump(j,open(out,'w'),ensure_ascii=False,separators=(',',':'))
for a in(0,-1): print(cy[a],'taxes $B',round(total['federal_taxes'].iloc[a]/1e3),'share sum',round(sum(g['share'][a] for g in who),1),'income sum',round(sum(g['inc'][a] for g in who),1),[(g['name'],g['share'][a],g['inc'][a],g['rate'][a]) for g in who])
print('CBO total vs receipts 2023, 2027$B',round(total['federal_taxes'].iloc[-1]/1e3),round(R0['2023']/1e3*gd.loc['2027']/gd.loc['2023'])); print({k:W[k] for k in('1989','2023','2026')}, w.loc['2026:Q2'].to_dict())

for k in('wealth','race'):
    for g in j['own'][k]: print(k,len(g['n']),g['hh'][-1],g['share'][0],g['share'][-1],[x[-1] for x in g['own']],g['owe'][-1],g['con'][-1])
print([(x['typ'],x['share'],x['own'],x['owe']) for x in sv[-1]['sex']],up25)
