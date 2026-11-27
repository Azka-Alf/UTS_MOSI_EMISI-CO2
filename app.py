import streamlit as st, pandas as pd
from model import *

st.set_page_config(page_title="Simulasi Emisi CO2 Indonesia", layout="wide")
st.title("Simulasi Sistem Dinamik Emisi CO2 Energi Indonesia")
d = muat(); p = kalibrasi(d)
s = st.sidebar; s.header("Skenario")
akhir = s.slider("Tahun akhir", 2030, 2060, 2050)
mulai = s.slider("Kebijakan mulai tahun", 2027, 2029, 2027)
u = dict(mulai=mulai,
    d_ge=-s.slider("Tambahan penurunan intensitas energi (% per tahun)",0.0,3.0,0.0,0.1)/100,
    d_gc=-s.slider("Tambahan penurunan intensitas karbon (% per tahun)",0.0,4.0,0.0,0.1)/100,
    d_gy=s.slider("Perubahan pertumbuhan PDB per kapita (poin %)",-3.0,2.0,0.0,0.1)/100)
base = simulasi(d,p,2022,akhir); r = simulasi(d,p,2022,akhir,**u)
k = st.columns(3)
k[0].metric(f"Emisi {akhir} (Mt)", f"{r.co2[akhir]:,.0f}", f"{r.co2[akhir]-base.co2[akhir]:+,.0f}", delta_color="inverse")
k[1].metric("Kumulatif sejak 2022 (Mt)", f"{r.kumulatif[akhir]:,.0f}", f"{r.kumulatif[akhir]-base.kumulatif[akhir]:+,.0f}", delta_color="inverse")
k[2].metric("Tahun emisi tertinggi", int(r.co2.idxmax()))
for kol,judul in [("co2","Emisi CO2 (Mt/tahun)"),("primary_energy_consumption","Energi primer (TWh)"),("gdp","PDB (internasional-$ 2011)")]:
    st.subheader(judul)
    t = pd.DataFrame({"Dasar":base[kol],"Skenario Anda":r[kol]}); t.index=t.index.astype(str)
    st.line_chart(t)
st.subheader("Validasi: kecocokan 2000-2022")
h = simulasi(d,p,2000,2022)
st.dataframe(pd.DataFrame([{"Variabel":n,"MAPE (%)":round(mape(d.loc[2000:2022,v],h[v]),2)} for v,n in VAR.items()]), hide_index=True)
st.caption("Sumber data: Our World in Data, CO2 and Greenhouse Gas Emissions (CC BY). Emisi tidak termasuk perubahan tata guna lahan.")
st.download_button("Unduh hasil (CSV)", r.to_csv(), "hasil.csv")
