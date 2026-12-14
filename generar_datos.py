
import csv, random, math
from pathlib import Path
from datetime import date, timedelta

random.seed(20261213)
OUT = Path.home() / "Documents/INVESTMENT_REPORTING/01_DATA"
OUT.mkdir(parents=True, exist_ok=True)

def save(name, rows):
    if not rows:
        return
    with open(OUT/name, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows), "registros")

def r(a,b):
    return random.uniform(a,b)

fund_names = [
("F001","Global Equity Fund","Global Equity","EUR","High","BM01"),
("F002","European Equity Fund","European Equity","EUR","High","BM02"),
("F003","US Growth Fund","US Equity","USD","High","BM03"),
("F004","Emerging Markets Fund","Emerging Markets","USD","High","BM04"),
("F005","Global Bond Fund","Global Fixed Income","EUR","Medium","BM05"),
("F006","Euro Corporate Bond","Corporate Bonds","EUR","Medium","BM06"),
("F007","Government Bond Fund","Government Bonds","EUR","Low","BM07"),
("F008","Multi Asset Growth","Multi Asset","EUR","High","BM08"),
("F009","Balanced Allocation","Multi Asset","EUR","Medium","BM09"),
("F010","Conservative Allocation","Multi Asset","EUR","Low","BM10")]

funds = [dict(Fund_ID=i,Fund_Name=n,Category=c,Currency=cur,
              Risk_Profile=risk,Benchmark_ID=bm,
              Inception_Date="2020-01-01",
              Management_Fee=round(r(.004,.018),5),
              Manager="Synthetic Asset Management",Status="Active")
         for i,n,c,cur,risk,bm in fund_names]
save("Dim_Funds.csv",funds)

portfolio_names = [
("P001","Growth Portfolio","Aggressive","Growth"),
("P002","Balanced Portfolio","Moderate","Balanced"),
("P003","Defensive Portfolio","Conservative","Defensive"),
("P004","Income Portfolio","Moderate","Income"),
("P005","Global Diversified Portfolio","Moderate","Global")]

portfolios = [dict(Portfolio_ID=i,Portfolio_Name=n,Risk_Profile=risk,
                   Strategy=s,Base_Currency="EUR",
                   Inception_Date="2022-01-01",Status="Active")
              for i,n,risk,s in portfolio_names]
save("Dim_Portfolios.csv",portfolios)

assets = []
for f in funds:
    assets.append(dict(Asset_ID=f["Fund_ID"],Asset_Name=f["Fund_Name"],
                       Asset_Type="Fund",Currency=f["Currency"],
                       Country="Global",Region="Global",
                       Sector="Diversified",ISIN="SYN"+f["Fund_ID"]))

etfs = [
("E001","MSCI World ETF","USD","Global"),
("E002","S&P 500 ETF","USD","USA"),
("E003","Euro Stoxx 50 ETF","EUR","Europe"),
("E004","Emerging Markets ETF","USD","Global"),
("E005","Nasdaq 100 ETF","USD","USA"),
("E006","Global Aggregate Bond ETF","EUR","Global"),
("E007","Euro Corporate ETF","EUR","Europe"),
("E008","US Treasury ETF","USD","USA"),
("E009","European Small Cap ETF","EUR","Europe"),
("E010","Global High Yield ETF","USD","Global")]

for i,n,c,co in etfs:
    assets.append(dict(Asset_ID=i,Asset_Name=n,Asset_Type="ETF",
                       Currency=c,Country=co,Region=co,
                       Sector="Equity" if i in ["E001","E002","E003","E004","E005","E009"] else "Fixed Income",
                       ISIN="SYN"+i))

for i in range(1,21):
    aid=f"B{i:03}"
    co=["Germany","France","Spain","Italy","USA"][i%5]
    cur="USD" if co=="USA" else "EUR"
    assets.append(dict(Asset_ID=aid,Asset_Name=f"Synthetic Bond {i:02}",
                       Asset_Type="Bond",Currency=cur,Country=co,
                       Region="North America" if cur=="USD" else "Europe",
                       Sector="Government" if i<=10 else "Corporate",
                       ISIN="SYN"+aid))

assets.append(dict(Asset_ID="C001",Asset_Name="Cash and Equivalents",
                   Asset_Type="Cash",Currency="EUR",Country="Global",
                   Region="Global",Sector="Cash",ISIN="SYN-CASH"))
save("Dim_Assets.csv",assets)

benchmark_names=["MSCI World","STOXX Europe 600","S&P 500",
"MSCI Emerging Markets","Global Aggregate","Euro Corporate Bond",
"Euro Government Bond","Multi Asset Growth Index",
"Balanced Composite","Conservative Composite"]

benchmarks=[dict(Benchmark_ID=f"BM{i:02}",Benchmark_Name=n,
                 Currency="EUR",Benchmark_Type="Synthetic Index")
            for i,n in enumerate(benchmark_names,1)]
save("Dim_Benchmarks.csv",benchmarks)

start=date(2022,1,1)
end=date(2025,12,31)
dates=[]
d=start
while d<=end:
    if d.weekday()<5:
        dates.append(d)
    d+=timedelta(days=1)

calendar=[]
d=start
while d<=end:
    calendar.append(dict(Date=d.isoformat(),Year=d.year,Month=d.month,
                         Month_Name=d.strftime("%B"),
                         Quarter=f"Q{(d.month-1)//3+1}",
                         Year_Month=d.strftime("%Y-%m"),
                         Day=d.day,Weekday=d.weekday()+1,
                         Is_Business_Day=d.weekday()<5))
    d+=timedelta(days=1)
save("Dim_Date.csv",calendar)

config={}
for f in funds:
    config[f["Fund_ID"]]=(r(80,120),r(.045,.10),r(.13,.23),r(8e7,5e8))
for a in assets:
    aid=a["Asset_ID"]
    if a["Asset_Type"]=="ETF":
        config[aid]=(r(50,250),r(.04,.10),r(.12,.22),r(1e8,6e8))
    elif a["Asset_Type"]=="Bond":
        config[aid]=(r(90,110),r(.015,.055),r(.025,.09),r(5e7,3e8))

previous={k:v[0] for k,v in config.items()}
prices=[]
monthly={}
for dt in dates:
    for aid,(initial,mu,sigma,aum) in config.items():
        shock=-.00015 if dt.year==2022 else (.00008 if dt.year==2023 else 0)
        ret=max(-.15,min(.15,(mu+shock)/252+sigma/math.sqrt(252)*random.gauss(0,1)))
        current=max(.01,previous[aid]*(1+ret))
        isfund=aid.startswith("F")
        prices.append(dict(Date=dt.isoformat(),Asset_ID=aid,
                           Price=round(current,2),
                           NAV=round(current,2) if isfund else "",
                           AUM=round(aum,2) if isfund else "",
                           Daily_Return=round(ret,6)))
        monthly[(aid,dt.strftime("%Y-%m"))]=current
        previous[aid]=current
    prices.append(dict(Date=dt.isoformat(),Asset_ID="C001",
                       Price=1,NAV="",AUM="",Daily_Return=0))
    monthly[("C001",dt.strftime("%Y-%m"))]=1
save("Fact_Prices.csv",prices)

month_dates=[]
for i,dt in enumerate(dates):
    if i==len(dates)-1 or dates[i+1].month!=dt.month:
        month_dates.append(dt)

pools={
"P001":["F001","F003","E002","E005","B011","B012","E001","C001"],
"P002":["F008","F009","E001","E006","B001","B011","E003","C001"],
"P003":["F010","F007","E008","E006","B001","B002","B003","C001"],
"P004":["F006","F005","E007","E010","B011","B012","B013","C001"],
"P005":["F001","F005","F004","E001","E004","E006","B011","C001"]}
weights={
"P001":[.20,.15,.15,.15,.10,.10,.10,.05],
"P002":[.15,.15,.15,.15,.15,.10,.05,.10],
"P003":[.10,.10,.10,.15,.20,.15,.10,.10],
"P004":[.10,.10,.10,.20,.15,.15,.10,.10],
"P005":[.15,.15,.15,.15,.10,.10,.10,.10]}

holdings=[]
for p in portfolios:
    pid=p["Portfolio_ID"]
    value=r(1e7,8e7)
    for dt in month_dates:
        for aid,w in zip(pools[pid],weights[pid]):
            price=monthly.get((aid,dt.strftime("%Y-%m")),100)
            mv=value*w
            holdings.append(dict(Date=dt.isoformat(),Portfolio_ID=pid,
                                 Asset_ID=aid,Weight=w,
                                 Market_Value=round(mv,2),
                                 Quantity=round(mv/max(price,.01),4),
                                 Currency="EUR"))
save("Fact_Portfolio_Holdings.csv",holdings)

bond_data=[]
bond_specs={}
for i in range(1,21):
    aid=f"B{i:03}"
    coupon=r(.015,.055)
    maturity=random.choice([2,3,5,7,10,15,20])
    rating=random.choice(["AAA","AA","A","BBB","BB"])
    duration=maturity*r(.65,.90)
    bond_specs[aid]=(coupon,maturity,rating,duration)
    for dt in month_dates:
        coupon,maturity,rating,duration=bond_specs[aid]
        price=monthly[(aid,dt.strftime("%Y-%m"))]
        bond_data.append(dict(Date=dt.isoformat(),Asset_ID=aid,
                              Coupon_Rate=round(coupon,6),
                              Yield_To_Maturity=round(max(.001,coupon+r(-.012,.018)),6),
                              Duration=round(duration,2),
                              Maturity_Years=maturity,
                              Credit_Rating=rating,Market_Price=round(price,2),
                              Accrued_Interest=round(r(0,2),2),
                              Issuer_Type="Government" if i<=10 else "Corporate"))
save("Fact_Bond_Data.csv",bond_data)

derivative_specs=[
("D001","Future","Equity Index","P001"),
("D002","Option","S&P 500","P001"),
("D003","Future","Bond Index","P002"),
("D004","Swap","Interest Rate","P002"),
("D005","Future","Government Bond","P003"),
("D006","Swap","Interest Rate","P003"),
("D007","Future","Corporate Bond","P004"),
("D008","Option","Equity Index","P004"),
("D009","Future","Global Equity","P005"),
("D010","Swap","Interest Rate","P005"),
("D011","Option","Currency EUR/USD","P005"),
("D012","Future","Emerging Markets","P001")]

derivatives=[]
for did,typ,underlying,pid in derivative_specs:
    base=r(250000,3000000)
    for dt in month_dates:
        notional=base*r(.90,1.10)
        derivatives.append(dict(Date=dt.isoformat(),Derivative_ID=did,
                                Portfolio_ID=pid,Type=typ,
                                Underlying=underlying,
                                Notional=round(notional,2),
                                Market_Value=round(notional*r(-.035,.045),2),
                                Exposure=round(notional*r(.85,1.15),2),
                                Hedge_Flag=random.choice(["Yes","No"]),
                                Currency="EUR"))
save("Fact_Derivatives.csv",derivatives)

benchmark_data=[]
levels={f"BM{i:02}":r(900,1100) for i in range(1,11)}
for dt in dates:
    for bm in levels:
        ret=rnd if False else None
        daily=r(.035,.085)/252+r(.10,.20)/math.sqrt(252)*random.gauss(0,1)
        levels[bm]*=1+daily
        benchmark_data.append(dict(Date=dt.isoformat(),Benchmark_ID=bm,
                                   Index_Level=round(levels[bm],2),
                                   Daily_Return=round(daily,6)))
save("Fact_Benchmarks.csv",benchmark_data)

returns=[]
for aid in config:
    prev=None
    for dt in month_dates:
        price=monthly[(aid,dt.strftime("%Y-%m"))]
        if prev is not None:
            returns.append(dict(Date=dt.isoformat(),Asset_ID=aid,
                                Period="Monthly",Return=round(price/prev-1,6)))
        prev=price
save("Fact_Returns.csv",returns)

dictionary=[]
descriptions={
"Dim_Funds":"Datos maestros de fondos",
"Dim_Portfolios":"Datos maestros de carteras",
"Dim_Assets":"Catalogo de activos",
"Dim_Date":"Calendario",
"Dim_Benchmarks":"Indices de referencia",
"Fact_Prices":"Precios historicos diarios",
"Fact_Portfolio_Holdings":"Composicion mensual de carteras",
"Fact_Bond_Data":"Datos de bonos",
"Fact_Derivatives":"Exposicion a derivados",
"Fact_Benchmarks":"Historico de benchmarks",
"Fact_Returns":"Rentabilidades mensuales"}
for table,desc in descriptions.items():
    dictionary.append(dict(Table_Name=table,Description=desc))
save("Data_Dictionary.csv",dictionary)

print("\nGENERACION COMPLETADA")
print("Carpeta:",OUT)
print("Fondos:",len(funds))
print("Carteras:",len(portfolios))
print("Activos:",len(assets))
print("Archivos CSV: 12")
