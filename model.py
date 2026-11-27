import numpy as np, pandas as pd

URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"

def muat(path="indonesia.csv"):
    """Baca ekstrak Indonesia; jika tidak ada, ambil dari sumber (Our World in Data)."""
    try:
        d = pd.read_csv(path)
    except FileNotFoundError:
        d = pd.read_csv(URL)
        d = d[(d.country=="Indonesia")&(d.year>=2000)][["year","population","gdp","primary_energy_consumption","co2"]]
        d.to_csv(path, index=False)
    d = d.set_index("year")
    d["y"] = d.gdp/d.population                         # PDB per kapita
    d["e"] = d.primary_energy_consumption*1e9/d.gdp     # kWh per $ PDB
    d["c"] = d.co2/d.primary_energy_consumption         # Mt CO2 per TWh
    d["r"] = np.log(d.population).diff()                # laju pertumbuhan penduduk
    return d

def lereng(s):
    """Kemiringan regresi linear ln(s) terhadap tahun."""
    return np.polyfit(s.index.values, np.log(s.values), 1)[0]

def kalibrasi(d, a=2000, b=2022):
    h = d.loc[a:b]
    r = h.r.dropna()
    peluruhan = -lereng(r)
    fit = np.polyfit(r.index.values, np.log(r.values), 1)
    # laju sesaat pada tahun awal (data r adalah rata-rata antar dua tahun)
    r_pada = lambda t: float(np.exp(np.polyval(fit, t+0.5)))
    return dict(delta=peluruhan, r_pada=r_pada, gy=lereng(h.y), ge=lereng(h.e), gc=lereng(h.c))

def simulasi(d, p, awal, akhir, dt=1/64, mulai=2027, d_gy=0.0, d_ge=0.0, d_gc=0.0):
    """Stok: P, r, y, e, c, K. d_* = perubahan laju (per tahun) sejak tahun 'mulai'."""
    o = d.loc[awal]
    P, y, e, c, r, K = o.population, o.y, o.e, o.c, p["r_pada"](awal), 0.0
    out = []; n = int(round(1/dt))
    for th in range(awal, akhir+1):
        E = P*y*e/1e9; C = E*c
        out.append(dict(tahun=th, population=P, gdp=P*y, primary_energy_consumption=E, co2=C, kumulatif=K))
        on = th >= mulai
        for _ in range(n):
            C_t = P*y*e/1e9*c
            dP, dr = r*P, -p["delta"]*r
            dy = (p["gy"]+d_gy*on)*y
            de = (p["ge"]+d_ge*on)*e
            dc = (p["gc"]+d_gc*on)*c
            P+=dP*dt; r+=dr*dt; y+=dy*dt; e+=de*dt; c+=dc*dt; K+=C_t*dt
    return pd.DataFrame(out).set_index("tahun")

def mape(a, f): return float(100*np.mean(np.abs((a.values-f.values)/a.values)))

VAR = {"population":"Penduduk","gdp":"PDB","primary_energy_consumption":"Energi primer","co2":"Emisi CO2"}

# Besaran skenario adalah asumsi rancangan kebijakan, bukan hasil data
SKENARIO = {
 "S0 Dasar": {},
 "S1 Efisiensi energi": dict(d_ge=-0.01),
 "S2 Dekarbonisasi": dict(d_gc=-0.02),
 "S3 PDB/kapita melambat": dict(d_gy=-0.01),
 "S4 Gabungan S1+S2": dict(d_ge=-0.01, d_gc=-0.02),
}
