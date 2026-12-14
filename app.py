
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

from ucs import (
    kota,
    graf,
    uniform_cost_search,
    uniform_cost_search_top3
)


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
# 3. MENJALANKAN UCS DAN TOP-3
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

        # Menjalankan algoritma UCS
        rute, total, riwayat = uniform_cost_search(
            graf,
            kode_asal,
            kode_tujuan
        )

        # Mencari tiga rute terpendek
        hasil_top3 = uniform_cost_search_top3(
            graf,
            kode_asal,
            kode_tujuan,
            k=3
        )

        # Menyimpan seluruh hasil pencarian
        st.session_state.hasil = {
            "rute": rute,
            "total": total,
            "riwayat": riwayat,
            "hasil_top3": hasil_top3,
            "asal": asal,
            "tujuan": tujuan
        }


# ==========================================
# 4. MENAMPILKAN HASIL PENCARIAN UCS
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
# 4.1 MENAMPILKAN HASIL UCS TOP-3
# ==========================================

if hasil is not None and hasil["rute"] is not None:

    st.divider()
    st.header("🏆 Tiga Rute Terpendek (TOP-3)")

    st.write(
        "Berikut tiga alternatif jalur dengan "
        "total jarak terkecil berdasarkan algoritma UCS."
    )

    # Mengambil hasil TOP-3 dari session state
    hasil_top3 = hasil["hasil_top3"]

    if not hasil_top3:

        st.warning("Tidak ditemukan jalur alternatif.")

    else:

        for nomor, data in enumerate(hasil_top3, start=1):

            nama_rute_top3 = [
                kota[simpul] for simpul in data["rute"]
            ]

            with st.container(border=True):

                st.subheader(f"Peringkat {nomor}")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Total Jarak",
                        f'{data["total_jarak"]} km'
                    )

                with col2:
                    st.metric(
                        "Jumlah Kota",
                        len(data["rute"])
                    )

                st.write("**Urutan Perjalanan:**")

                st.write(" → ".join(nama_rute_top3))

                if nomor == 1:
                    st.success(
                        "Alternatif dengan jarak paling pendek."
                    )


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

# Menggambar seluruh sisi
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

# Menggambar seluruh simpul
nx.draw_networkx_nodes(
    G,
    posisi,
    node_color="skyblue",
    node_size=1100,
    ax=ax
)

# Menyoroti kota yang dilewati rute UCS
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
        hasil["riwayat"],
        start=1
    ):

        tetangga = []

        for item in proses["Tetangga"]:

            status = (
                "Diperbarui"
                if item["Diperbarui"]
                else "Tidak diperbarui"
            )

            tetangga.append(
                f'{item["Kota"]} '
                f'({item["Jarak"]} km - {status})'
            )

        data_riwayat.append({
            "Langkah": nomor,
            "Kota Diproses": proses["Kota"],
            "Total Jarak": proses["Total Jarak"],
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
