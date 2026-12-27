"""Income tax and take-home pay by province and territory in Canada, 2027.

Method: CRA T4127 payroll deductions formulas (124th edition, January 1, 2027)
and Revenu Quebec's 2027 amounts. One employee, one salary, basic credits only.
The separate 2% payroll tax in Nunavut and the Northwest Territories is not
included in this script. The CSV file shows it in its own column.

Explained at https://tusharkataria.com/income-tax-by-province-canada-2027/
General information only, not tax advice.
"""
FED=([0,60044,120088,186157,265203],[.14,.205,.26,.29,.33])
P={'AB':([0,62424,157344,188813,251750,377625],[.08,.10,.12,.13,.14,.15],23225),
'BC':([0,50363,100728,115648,140430,190405,265545],[.056,.077,.105,.1229,.147,.168,.205],13216),
'MB':([0,47000,100000],[.108,.1275,.174],15780),
'NB':([0,53693,107388,198902],[.094,.14,.16,.195],14019),
'NL':([0,46152,92303,164792,230710,294734,589469,1178938],[.087,.145,.158,.178,.198,.208,.213,.218],15495),
'NS':([0,32080,64160,100827,162624],[.0879,.1495,.1667,.175,.21],12350),
'NT':([0,54381,108765,176827],[.059,.086,.122,.1405],18672),
'NU':([0,57252,114503,186156],[.04,.07,.09,.115],20170),
'ON':([0,55023,110049,150000,220000],[.0505,.0915,.1116,.1216,.1316],13261),
'PE':([0,33928,65820,106890,142520,200000],[.095,.1347,.166,.1762,.19,.20],15000),
'SK':([0,55950,159856],[.105,.125,.145],21411),
'YT':([0,60044,120088,186157,500000],[.064,.09,.109,.128,.15],None),
'QC':([0,56055,112105,136410],[.14,.19,.24,.2575],19549)}
NM=dict(AB='Alberta',BC='British Columbia',MB='Manitoba',NB='New Brunswick',NL='Newfoundland and Labrador',NS='Nova Scotia',NT='Northwest Territories',NU='Nunavut',ON='Ontario',PE='Prince Edward Island',SK='Saskatchewan',YT='Yukon',QC='Quebec')
def br(x,t):
    a,r=t[0],t[1];return sum((min(x,a[i+1] if i+1<len(a) else 1e18)-a[i])*r[i] for i in range(len(a)) if x>a[i])
def bpaf(n): return 16879 if n<=186157 else 15214 if n>=265203 else 16879-(n-186157)*1665/79046
def calc(s,p):
    q=p=='QC';pe=max(0,min(s,76700)-3500)
    cpp=pe*(.063 if q else .0575);base=pe*(.053 if q else .0475);c2=max(0,min(s,87400)-76700)*.04
    ei=min(s,70800)*(.0129 if q else .0164);qp=min(s,106000)*.0043 if q else 0
    add=cpp-base+c2;A=s-add
    fed=max(0,br(A,FED)-.14*(bpaf(A)+base+ei+qp+min(1540,s)))
    if q:
        fed*=1-.165;Aq=A-min(1495,.06*s);prov=max(0,br(Aq,P['QC'])-.14*19549)
    else:
        a,v,b=P[p];
        if p=='YT': b=bpaf(A)
        if p=='MB': b=15780 if A<=200000 else max(0,15780-(A-200000)*15780/200000)
        K1=v[0]*b;K2=v[0]*(base+ei);T4=br(A,P[p])-K1-K2
        if p=='AB': T4-=max(0,(K1+K2-4993.92)*.25)
        if p=='YT': T4-=.064*min(1540,s)
        T4=max(0,T4);V1=V2=S=0
        if p=='ON':
            V1=.2*max(0,T4-5940)+.36*max(0,T4-7603)
            for lo,hi,b0,cap,r in [(20000,36000,0,300,.06),(36000,48000,300,450,.06),(48000,72000,450,600,.25),(72000,200000,600,750,.25),(200000,1e18,750,900,.25)]:
                if lo<A<=hi: V2=min(cap,b0+r*(A-lo))
            S=max(0,min(T4+V1,2*306-(T4+V1)))
        if p=='BC': S=min(T4,690 if A<=25570 else 690-(A-25570)*.0356) if A<=44952 else 0
        prov=max(0,T4+V1+V2-S)
    return dict(fed=fed,prov=prov,tax=fed+prov,pay=cpp+c2+ei+qp,net=s-fed-prov-cpp-c2-ei-qp)
if __name__ == '__main__':
    salary = 80000
    for code in sorted(P, key=lambda p: calc(salary, p)['tax']):
        r = calc(salary, code)
        print(f"{NM[code]:28} tax ${r['tax']:>9,.0f}   after tax, CPP and EI ${r['net']:>9,.0f}")
