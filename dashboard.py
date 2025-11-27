import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# LOAD LINK GOOGLE SHEET DARI SECRETS
# ============================================================
sheet_url = st.secrets["sheet_url"]
csv_url = sheet_url.replace("/edit#gid=", "/export?format=csv&gid=")

# ============================================================
# BOBOT SKILL
# ============================================================
bobot_skill = {
    "Dasar Jaringan": 5,
    "Subnetting": 8,
    "Mikrotik": 8,
    "Cisco": 7,
    "Firewall": 6,
    "Linux": 4,
    "Pentest": 8,
    "Web Security": 8,
    "Wireshark": 6,
    "Nmap": 6,
    "BurpSuite": 6,
    "Cloud": 4,
    "Pemula": 1,
    "Layer1 Experience": 4,
}

# ============================================================
# FUNGSI HITUNG SKOR
# ============================================================
def hitung_skor(skill_str):
    if pd.isna(skill_str):
        return 0
    skills = [s.strip() for s in skill_str.split(",")]
    return sum(bobot_skill.get(s, 2) for s in skills)

# ============================================================
# LOAD DATA (DARI GOOGLE SHEET CSV)
# ============================================================
st.title("📊 Dashboard Seleksi Internal HIMATIKA UNSIA")

@st.cache_data(ttl=60)
def load_data(url):
    return pd.read_csv(url, engine="python", on_bad_lines="skip")

df = load_data(csv_url)
st.success("Data berhasil dimuat dari Google Sheet!")

# ============================================================
# AUTO-DETEKSI KOLOM
# ============================================================
skill_column = "Skill / Kemampuan yang Dimiliki"
bidang_column = "Pilihan Bidang"

# Hitung skor di data utama (ini paling aman)
df["Skor"] = df[skill_column].apply(hitung_skor)

# Lalu slice data
dashboard_df = df[[
    "Nama Lengkap",
    "NIM",
    "Program Studi",
    "Semester",
    bidang_column,
    skill_column,
    "Skor"
]].copy()

# ============================================================
# PISAHKAN BIDANG
# ============================================================
df_networking = dashboard_df[dashboard_df[bidang_column].str.contains("Networking", case=False, na=False)]
df_cybersec = dashboard_df[dashboard_df[bidang_column].str.contains("Cyber", case=False, na=False)]

df_networking = df_networking.sort_values(by="Skor", ascending=False)
df_cybersec = df_cybersec.sort_values(by="Skor", ascending=False)

# FINALIS
final_networking = df_networking.head(2)
final_cybersec = df_cybersec.head(3)
cadangan_networking = df_networking.iloc[2:]

# ============================================================
# METRICS
# ============================================================
st.header("📌 Ringkasan Seleksi")

col1, col2, col3 = st.columns(3)
col1.metric("Total Pendaftar", len(df))
col2.metric("Networking", len(df_networking))
col3.metric("Cyber Security", len(df_cybersec))

st.write("---")

# ============================================================
# PIE CHART MINAT
# ============================================================
st.subheader("📊 Minat Bidang")
bidang_counts = dashboard_df[bidang_column].value_counts()

fig1, ax1 = plt.subplots()
ax1.pie(bidang_counts, labels=bidang_counts.index, autopct="%1.1f%%")
ax1.axis("equal")
st.pyplot(fig1)

# ============================================================
# GRAFIK SKILL
# ============================================================
st.subheader("📊 Persebaran Skill")

skill_list = []
for s in df[skill_column].dropna():
    for skill in s.split(","):
        skill_list.append(skill.strip())

skill_series = pd.Series(skill_list).value_counts()

fig2, ax2 = plt.subplots()
ax2.bar(skill_series.index, skill_series.values)
plt.xticks(rotation=45, ha="right")
st.pyplot(fig2)

st.write("---")

# ============================================================
# FINALIS
# ============================================================
st.header("🏆 Finalis Networking (2 Orang)")
st.dataframe(final_networking)

st.header("🏆 Finalis Cyber Security (3 Orang)")
st.dataframe(final_cybersec)

# ============================================================
# CADANGAN
# ============================================================
st.header("📌 Cadangan Networking")
st.dataframe(cadangan_networking)

# ============================================================
# DOWNLOAD FINALIS
# ============================================================
st.subheader("⬇ Download Data Finalis")

final_all = pd.concat([final_networking, final_cybersec])
csv_data = final_all.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Finalis (CSV)",
    data=csv_data,
    file_name="finalis_himatika_unsia.csv",
    mime="text/csv"
)
