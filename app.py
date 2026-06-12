import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

st.title("Sistem Penilaian Skor Risiko Kredit UMKM")
st.subheader("Metode Fuzzy Tsukamoto")

st.markdown(
    "Sistem ini menghitung Indeks Risiko Kredit (0-100) berdasarkan tiga variabel input yaitu RPA (Rasio Pendapatan terhadap Angsuran), Tren Pasar (Skor 0-100), dan DAR(Debt to Asset Ratio)"
)

# INPUT DATA
st.markdown("Input Data Calon Debitur UMKM")

# Menambahkan kolom untuk ID Debitur dan Nama Usaha
col_id, col_nama = st.columns(2)
with col_id:
    id_debitur = st.text_input("ID Debitur")
with col_nama:
    nama_usaha = st.text_input("Nama Usaha")

# Menginput nilai RPA, Tren Pasar, dan DAR
col1, col2, col3 = st.columns(3)
with col1:
    rpa = st.number_input("Rasio Pendapatan terhadap Angsuran (RPA)",
                           min_value=0.0, max_value=10.0)
with col2:
    tren = st.number_input("Skor Tren Pasar / Industri (0-100)",
                            min_value=0.0, max_value=100.0)
with col3:
    dar = st.number_input("Debt to Asset Ratio - DAR (%)",
                           min_value=0.0, max_value=100.0)


# FUZZIFIKASI INPUT
def fuzzifikasi_rpa(x):
    """RPA: Rendah (turun), Sedang (segitiga), Tinggi (naik)"""
    # Rendah
    if x <= 1.5:
        mu_rendah = 1.0
    elif 1.5 < x < 2.0:
        mu_rendah = (2.0 - x) / (2.0 - 1.5)
    else:
        mu_rendah = 0.0

    # Sedang (segitiga 1.5 - 2.5/3.0 - 4.0, plateau 2.5-3.0)
    if 1.5 <= x <= 2.5:
        mu_sedang = (x - 1.5) / (2.5 - 1.5)
    elif 2.5 < x <= 3.0:
        mu_sedang = 1.0
    elif 3.0 < x <= 4.0:
        mu_sedang = (4.0 - x) / (4.0 - 3.0)
    else:
        mu_sedang = 0.0

    # Tinggi
    if x <= 3.5:
        mu_tinggi = 0.0
    elif 3.5 < x < 4.5:
        mu_tinggi = (x - 3.5) / (4.5 - 3.5)
    else:
        mu_tinggi = 1.0

    return mu_rendah, mu_sedang, mu_tinggi


def fuzzifikasi_tren(x):
    """Tren Pasar: Lesu (turun), Stabil (segitiga), Berkembang (naik)"""
    # Lesu
    if x <= 30:
        mu_lesu = 1.0
    elif 30 < x < 40:
        mu_lesu = (40 - x) / (40 - 30)
    else:
        mu_lesu = 0.0

    # Stabil (segitiga 30 - 45/60 - 75, plateau 45-60)
    if 30 <= x <= 45:
        mu_stabil = (x - 30) / (45 - 30)
    elif 45 < x <= 60:
        mu_stabil = 1.0
    elif 60 < x <= 75:
        mu_stabil = (75 - x) / (75 - 60)
    else:
        mu_stabil = 0.0

    # Berkembang
    if x <= 60:
        mu_berkembang = 0.0
    elif 60 < x < 75:
        mu_berkembang = (x - 60) / (75 - 60)
    else:
        mu_berkembang = 1.0

    return mu_lesu, mu_stabil, mu_berkembang


def fuzzifikasi_dar(x):
    """DAR: Aman (turun), Moderat (segitiga), Berbahaya (naik)"""
    # Aman
    if x <= 30:
        mu_aman = 1.0
    elif 30 < x < 40:
        mu_aman = (40 - x) / (40 - 30)
    else:
        mu_aman = 0.0

    # Moderat (segitiga 30 - 45/55 - 70, plateau 45-55)
    if 30 <= x <= 45:
        mu_moderat = (x - 30) / (45 - 30)
    elif 45 < x <= 55:
        mu_moderat = 1.0
    elif 55 < x <= 70:
        mu_moderat = (70 - x) / (70 - 55)
    else:
        mu_moderat = 0.0

    # Berbahaya
    if x <= 60:
        mu_berbahaya = 0.0
    elif 60 < x < 70:
        mu_berbahaya = (x - 60) / (70 - 60)
    else:
        mu_berbahaya = 1.0

    return mu_aman, mu_moderat, mu_berbahaya


# FUNGSI INFERENSI - HITUNG NILAI Z
#   Rendah/Aman   (MONOTON TURUN, domain 0-40)   -> z = 40 * (1 - alpha)
#   Waspada/Medium(MONOTON NAIK,  domain 30-75)  -> z = alpha*45 + 30
#   Tinggi/Bahaya (MONOTON NAIK,  domain 60-100) -> z = alpha*40 + 60

def hitung_z_rendah(alpha):
    return 40 * (1 - alpha)


def hitung_z_waspada(alpha):
    return alpha * 45 + 30


def hitung_z_tinggi(alpha):
    return alpha * 40 + 60


# RULE BASE (27 ATURAN)
# Format: (RPA, Tren, DAR, Output)

RULE_BASE = [
    ("R1",  "Rendah", "Lesu",       "Berbahaya", "Tinggi"),
    ("R2",  "Rendah", "Lesu",       "Moderat",   "Tinggi"),
    ("R3",  "Rendah", "Lesu",       "Aman",      "Waspada"),
    ("R4",  "Rendah", "Stabil",     "Berbahaya", "Tinggi"),
    ("R5",  "Rendah", "Stabil",     "Moderat",   "Waspada"),
    ("R6",  "Rendah", "Stabil",     "Aman",      "Waspada"),
    ("R7",  "Rendah", "Berkembang", "Berbahaya", "Tinggi"),
    ("R8",  "Rendah", "Berkembang", "Moderat",   "Waspada"),
    ("R9",  "Rendah", "Berkembang", "Aman",      "Waspada"),
    ("R10", "Sedang", "Lesu",       "Berbahaya", "Tinggi"),
    ("R11", "Sedang", "Lesu",       "Moderat",   "Waspada"),
    ("R12", "Sedang", "Lesu",       "Aman",      "Waspada"),
    ("R13", "Sedang", "Stabil",     "Berbahaya", "Waspada"),
    ("R14", "Sedang", "Stabil",     "Moderat",   "Rendah"),
    ("R15", "Sedang", "Stabil",     "Aman",      "Rendah"),
    ("R16", "Sedang", "Berkembang", "Berbahaya", "Waspada"),
    ("R17", "Sedang", "Berkembang", "Moderat",   "Rendah"),
    ("R18", "Sedang", "Berkembang", "Aman",      "Rendah"),
    ("R19", "Tinggi", "Lesu",       "Berbahaya", "Waspada"),
    ("R20", "Tinggi", "Lesu",       "Moderat",   "Waspada"),
    ("R21", "Tinggi", "Lesu",       "Aman",      "Rendah"),
    ("R22", "Tinggi", "Stabil",     "Berbahaya", "Waspada"),
    ("R23", "Tinggi", "Stabil",     "Moderat",   "Rendah"),
    ("R24", "Tinggi", "Stabil",     "Aman",      "Rendah"),
    ("R25", "Tinggi", "Berkembang", "Berbahaya", "Waspada"),
    ("R26", "Tinggi", "Berkembang", "Moderat",   "Rendah"),
    ("R27", "Tinggi", "Berkembang", "Aman",      "Rendah"),
]


def hitung_z_by_output(label_output, alpha):
    if label_output == "Rendah":
        return hitung_z_rendah(alpha)
    elif label_output == "Waspada":
        return hitung_z_waspada(alpha)
    else:  # Tinggi
        return hitung_z_tinggi(alpha)


def kategori_keputusan(z_star):
    """Klasifikasi berdasarkan derajat keanggotaan Z* pada himpunan output."""
    mu_rendah = max(0.0, min(1.0, (40 - z_star) / 40)) if z_star <= 40 else 0.0
    mu_waspada = max(0.0, min(1.0, (z_star - 30) / 45)) if 30 <= z_star <= 75 else 0.0
    mu_tinggi = max(0.0, min(1.0, (z_star - 60) / 40)) if z_star >= 60 else 0.0

    mu_dict = {
        "Rendah / Aman": mu_rendah,
        "Waspada / Medium": mu_waspada,
        "Tinggi / Bahaya": mu_tinggi,
    }

    kategori = max(mu_dict, key=mu_dict.get)

    return kategori


# TOMBOL HITUNG
if st.button("Hitung Skor Risiko Kredit", type="primary"):

    mu_r_rendah, mu_r_sedang, mu_r_tinggi = fuzzifikasi_rpa(rpa)
    mu_t_lesu, mu_t_stabil, mu_t_berkembang = fuzzifikasi_tren(tren)
    mu_d_aman, mu_d_moderat, mu_d_berbahaya = fuzzifikasi_dar(dar)

    mu_rpa = {"Rendah": mu_r_rendah, "Sedang": mu_r_sedang, "Tinggi": mu_r_tinggi}
    mu_tren = {"Lesu": mu_t_lesu, "Stabil": mu_t_stabil, "Berkembang": mu_t_berkembang}
    mu_dar = {"Aman": mu_d_aman, "Moderat": mu_d_moderat, "Berbahaya": mu_d_berbahaya}

    # Inferensi, evaluasi semua 27 aturan
    rules_data = []
    total_az = 0.0
    total_a = 0.0

    for rule_id, set_rpa, set_tren, set_dar, output_label in RULE_BASE:
        a_rpa = mu_rpa[set_rpa]
        a_tren = mu_tren[set_tren]
        a_dar = mu_dar[set_dar]
        alpha = min(a_rpa, a_tren, a_dar)

        if alpha > 0:
            z = hitung_z_by_output(output_label, alpha)
            total_az += alpha * z
            total_a += alpha
            rules_data.append([rule_id, set_rpa, set_tren, set_dar, output_label,
                                f"{alpha:.3f}", f"{z:.2f}"])

    # Defuzzifikasi (rata-rata terbobot)
    if total_a > 0:
        z_star = total_az / total_a

        # kategori_keputusan sekarang hanya mengembalikan kategori (zona dihapus)
        kategori = kategori_keputusan(z_star)

        st.success(f"Nilai Indeks Risiko Kredit (Z*) = **{z_star:.2f}**  ->  Kategori: **{kategori}**")

        colA = st.columns(1)
        with colA[0]:
            st.metric("Indeks Risiko Kredit (Z*)", f"{z_star:.2f}")

        with st.expander("Lihat Detail Perhitungan", expanded=True):

            st.write("**1. Derajat Keanggotaan (Fuzzifikasi)**")
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown("**RPA**")
                st.write(f"- Rendah: {mu_r_rendah:.3f}")
                st.write(f"- Sedang: {mu_r_sedang:.3f}")
                st.write(f"- Tinggi: {mu_r_tinggi:.3f}")
            with c2:
                st.markdown("**Tren Pasar**")
                st.write(f"- Lesu: {mu_t_lesu:.3f}")
                st.write(f"- Stabil: {mu_t_stabil:.3f}")
                st.write(f"- Berkembang: {mu_t_berkembang:.3f}")
            with c3:
                st.markdown("**DAR**")
                st.write(f"- Aman: {mu_d_aman:.3f}")
                st.write(f"- Moderat: {mu_d_moderat:.3f}")
                st.write(f"- Berbahaya: {mu_d_berbahaya:.3f}")

            st.write("**2. Aturan yang Aktif (alpha > 0)**")
            if rules_data:
                df_rules = pd.DataFrame(
                    rules_data,
                    columns=["Rule", "RPA", "Tren Pasar", "DAR", "Output", "Alpha (a)", "Nilai z"]
                )
                st.dataframe(df_rules, use_container_width=True, hide_index=True)
            else:
                st.write("Tidak ada aturan aktif.")

            st.write("**3. Defuzzifikasi (Metode Rata-rata Terbobot)**")
            st.latex(r"Z^{*} = \frac{\sum \alpha_i \cdot z_i}{\sum \alpha_i}")
            st.write(f"Total (alpha x z) = {total_az:.3f}")
            st.write(f"Total alpha = {total_a:.3f}")
            st.write(f"Z* = {total_az:.3f} / {total_a:.3f} = **{z_star:.2f}**")

    else:
        st.error("Tidak ada aturan yang aktif (semua alpha = 0). Periksa kembali nilai input.")