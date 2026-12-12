
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

from ucs import kota, graf, uniform_cost_search


# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="Sistem Pencarian Rute Mudik",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ Sistem Pencarian Rute Mudik")
st.subheader("Sumatera Barat - Uniform Cost Search")

st.write(
    "Aplikasi ini membantu menemukan rute perjalanan "
    "dengan total jarak minimum menggunakan algoritma UCS."
)

st.divider()


# ==========================================
# 2. INPUT KOTA ASAL DAN TUJUAN
# ==========================================

daftar_kota = list(kota.values())

kolom1, kolom2 = st.columns(2)

with kolom1:
    asal = st.selectbox(
        "Pilih Kota Asal",
        daftar_kota
    )

with kolom2:
    tujuan = st.selectbox(
        "Pilih Kota Tujuan",
        daftar_kota,
        index=4
    )


# ==========================================
# 3. MENJALANKAN UCS
# ==========================================

if "hasil" not in st.session_state:
    st.session_state.hasil = None

if st.button("🔍 Cari Rute Terpendek", use_container_width=True):

    kode_asal = next(
        kode for kode, nama in kota.items()
        if nama == asal
    )

    kode_tujuan = next(
        kode for kode, nama in kota.items()
        if nama == tujuan
    )

    if kode_asal == kode_tujuan:

        st.warning("Kota asal dan tujuan tidak boleh sama.")
        st.session_state.hasil = None

    else:

        rute, total, riwayat = uniform_cost_search(
            graf,
            kode_asal,
            kode_tujuan
        )

        st.session_state.hasil = {
            "rute": rute,
            "total": total,
            "riwayat": riwayat,
            "asal": asal,
            "tujuan": tujuan
        }


# ==========================================
# 4. MENAMPILKAN HASIL PENCARIAN
# ==========================================

hasil = st.session_state.hasil

if hasil is not None:

    st.divider()
    st.header("Hasil Pencarian")

    if hasil["rute"] is None:

        st.error("Rute menuju kota tujuan tidak ditemukan.")

    else:

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total Jarak Terpendek",
                f'{hasil["total"]} km'
            )

        with col2:
            st.metric(
                "Jumlah Kota yang Dilewati",
                len(hasil["rute"])
            )

        nama_rute = [
            kota[simpul] for simpul in hasil["rute"]
        ]

        st.success("Rute berhasil ditemukan!")

        st.subheader("Urutan Perjalanan")

        st.write(" → ".join(nama_rute))


# ==========================================
# 5. VISUALISASI GRAF
# ==========================================

st.divider()
st.header("Visualisasi Graf Kabupaten/Kota")

G = nx.Graph()

# Menambahkan seluruh simpul
for kode, nama in kota.items():
    G.add_node(kode, label=nama)

# Menambahkan seluruh hubungan dan bobot
for asal_kode in graf:
    for tujuan_kode, jarak in graf[asal_kode]:

        G.add_edge(
            asal_kode,
            tujuan_kode,
            weight=jarak
        )

# Mengatur posisi simpul
posisi = nx.spring_layout(
    G,
    seed=42,
    k=1.5
)

# Menyiapkan jalur yang ditemukan
jalur = []

if hasil is not None and hasil["rute"] is not None:

    rute = hasil["rute"]

    jalur = [
        (rute[i], rute[i + 1])
        for i in range(len(rute) - 1)
    ]

# Membuat gambar graf
fig, ax = plt.subplots(figsize=(15, 10))

# Menggambar semua sisi
nx.draw_networkx_edges(
    G,
    posisi,
    ax=ax,
    edge_color="gray",
    width=1.5
)

# Menyoroti jalur hasil UCS
if jalur:

    nx.draw_networkx_edges(
        G,
        posisi,
        edgelist=jalur,
        edge_color="red",
        width=3.5,
        ax=ax
    )

# Menggambar simpul
nx.draw_networkx_nodes(
    G,
    posisi,
    node_color="skyblue",
    node_size=1100,
    ax=ax
)

# Menyoroti kota dalam rute
if hasil is not None and hasil["rute"] is not None:

    nx.draw_networkx_nodes(
        G,
        posisi,
        nodelist=hasil["rute"],
        node_color="orange",
        node_size=1200,
        ax=ax
    )

# Menampilkan nama kota
label_kota = {
    kode: nama
    for kode, nama in kota.items()
}

nx.draw_networkx_labels(
    G,
    posisi,
    labels=label_kota,
    font_size=7,
    font_weight="bold",
    ax=ax
)

# Menampilkan bobot jarak
label_bobot = nx.get_edge_attributes(
    G,
    "weight"
)

nx.draw_networkx_edge_labels(
    G,
    posisi,
    edge_labels=label_bobot,
    font_size=7,
    ax=ax
)

ax.set_title(
    "Graf Berbobot Kabupaten/Kota Sumatera Barat",
    fontsize=14
)

ax.axis("off")

st.pyplot(fig, use_container_width=True)

plt.close(fig)


# ==========================================
# 6. RIWAYAT PROSES UCS
# ==========================================

if hasil is not None and hasil["rute"] is not None:

    st.divider()
    st.header("Riwayat Proses Pencarian UCS")

    data_riwayat = []

    for nomor, proses in enumerate(
        hasil["riwayat"], start=1
    ):

        tetangga = []

        for item in proses["tetangga"]:

            status = (
                "Diperbarui"
                if item["diperbarui"]
                else "Tidak diperbarui"
            )

            tetangga.append(
                f'{kota[item["nama"]]} '
                f'({item["jarak"]} km - {status})'
            )

        data_riwayat.append({
            "Langkah": nomor,
            "Kota Diproses": kota[proses["kota"]],
            "Total Jarak": proses["jarak"],
            "Pemeriksaan Tetangga": ", ".join(tetangga)
        })

    st.dataframe(
        data_riwayat,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 7. INFORMASI APLIKASI
# ==========================================

st.divider()

st.caption(
    "Project Implementasi Sistem Cerdas | "
    "Kelompok 3 | Algoritma Uniform Cost Search"
)
