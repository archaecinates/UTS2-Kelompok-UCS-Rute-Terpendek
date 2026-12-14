import heapq
from itertools import count

kota = {
    "v1": "Pasaman Barat",
    "v2": "Pasaman",
    "v3": "Bukittinggi",
    "v4": "Agam",
    "v5": "Payakumbuh",
    "v6": "Padang Panjang",
    "v7": "Tanah Datar",
    "v8": "Sijunjung",
    "v9": "Sawahlunto",
    "v10": "Solok Selatan",
    "v11": "Pesisir Selatan",
    "v12": "Solok",
    "v13": "Dharmasraya",
    "v14": "Padang",
    "v15": "Pariaman",
    "v16": "Lima Puluh Kota"
}


sisi = [
    ("v1", "v2", 130),
    ("v2", "v3", 86),
    ("v3", "v4", 47),
    ("v3", "v5", 32),
    ("v3", "v6", 21),
    ("v3", "v7", 44),
    ("v4", "v1", 130),
    ("v4", "v2", 113),
    ("v5", "v7", 39),
    ("v6", "v12", 54),
    ("v7", "v6", 29),
    ("v7", "v8", 69),
    ("v8", "v9", 39),
    ("v8", "v12", 51),
    ("v9", "v12", 45),
    ("v9", "v7", 30),
    ("v11", "v14", 78),
    ("v12", "v7", 46),
    ("v12", "v10", 96),
    ("v12", "v14", 53),
    ("v13", "v8", 112),
    ("v13", "v10", 52),
    ("v14", "v6", 76),
    ("v14", "v15", 55),
    ("v15", "v1", 157),
    ("v15", "v6", 46),
    ("v15", "v4", 76),
    ("v16", "v5", 13)
]


# ==================================================
# 3. MEMBENTUK GRAF
# ==================================================

graf = {}

# Membuat setiap kota menjadi simpul
for kode in kota:
    graf[kode] = []

# Memasukkan hubungan dua arah
for asal, tujuan, jarak in sisi:
    if asal not in graf or tujuan not in graf:
        raise ValueError(
            f"Kode kota tidak ditemukan: {asal} atau {tujuan}"
        )

    if jarak < 0:
        raise ValueError("Jarak tidak boleh negatif.")

    graf[asal].append((tujuan, jarak))
    graf[tujuan].append((asal, jarak))


# ==================================================
# 4. FUNGSI UCS BIASA
# ==================================================

def uniform_cost_search(graf, awal, tujuan):

    # Priority Queue
    priority_queue = [(0, awal)]

    # Menyimpan jarak terbaik setiap kota
    jarak_terbaik = {
        simpul: float("inf") for simpul in graf
    }

    jarak_terbaik[awal] = 0

    # Menyimpan kota sebelumnya
    parent = {}

    # Kota yang sudah diproses
    dikunjungi = set()

    # Riwayat pencarian
    riwayat = []

    while priority_queue:

        total_jarak, sekarang = heapq.heappop(
            priority_queue
        )

        # Mengabaikan data antrean yang sudah kedaluwarsa
        if total_jarak != jarak_terbaik[sekarang]:
            continue

        if sekarang in dikunjungi:
            continue

        dikunjungi.add(sekarang)

        proses = {
            "Kota": kota[sekarang],
            "Total Jarak": total_jarak,
            "Tetangga": []
        }

        # Jika tujuan ditemukan
        if sekarang == tujuan:
            riwayat.append(proses)
            break

        # Memeriksa seluruh tetangga
        for tetangga, bobot in graf[sekarang]:

            jarak_baru = total_jarak + bobot
            diperbarui = False

            if (
                tetangga not in dikunjungi
                and jarak_baru < jarak_terbaik[tetangga]
            ):

                jarak_terbaik[tetangga] = jarak_baru

                parent[tetangga] = sekarang

                heapq.heappush(
                    priority_queue,
                    (jarak_baru, tetangga)
                )

                diperbarui = True

            proses["Tetangga"].append({
                "Kota": kota[tetangga],
                "Jarak": bobot,
                "Total Baru": jarak_baru,
                "Diperbarui": diperbarui
            })

        riwayat.append(proses)

    # Jika tujuan tidak ditemukan
    if tujuan not in dikunjungi:
        return None, float("inf"), riwayat

    # Menyusun kembali rute
    rute = []
    sekarang = tujuan

    while sekarang != awal:
        rute.append(sekarang)
        sekarang = parent[sekarang]

    rute.append(awal)
    rute.reverse()

    return rute, jarak_terbaik[tujuan], riwayat


# ==================================================
# 5. FUNGSI UCS TOP-3
# ==================================================

def uniform_cost_search_top3(graf, awal, tujuan, k=3):

    # Validasi input
    if awal not in graf or tujuan not in graf:
        return []

    if k <= 0:
        return []

    # Counter digunakan sebagai pembeda jika jarak sama
    nomor = count()

    # Priority Queue:
    # (total jarak, nomor urut, jalur)
    priority_queue = [
        (0, next(nomor), [awal])
    ]

    # Menyimpan hasil jalur
    hasil = []

    while priority_queue and len(hasil) < k:

        # Mengambil jalur dengan jarak terkecil
        total_jarak, _, rute = heapq.heappop(
            priority_queue
        )

        sekarang = rute[-1]

        # Jika sudah mencapai tujuan
        if sekarang == tujuan:

            hasil.append({
                "rute": rute,
                "total_jarak": total_jarak
            })

            # Tidak perlu mengembangkan jalur tujuan
            continue

        # Memeriksa semua kota tetangga
        for tetangga, bobot in graf[sekarang]:

            # Menghindari kota yang sudah ada di jalur
            if tetangga not in rute:

                # Menghitung jarak kumulatif
                jarak_baru = total_jarak + bobot

                # Membuat jalur baru
                rute_baru = rute + [tetangga]

                # Memasukkan jalur ke Priority Queue
                heapq.heappush(
                    priority_queue,
                    (
                        jarak_baru,
                        next(nomor),
                        rute_baru
                    )
                )

    return hasil


# ==================================================
# 6. FUNGSI MENGUBAH KODE MENJADI NAMA KOTA
# ==================================================

def nama_rute(rute):
    return [
        kota[kode] for kode in rute
    ]


# ==================================================
# 7. PROGRAM UTAMA
# ==================================================

if __name__ == "__main__":

    print("=" * 50)
    print(" SISTEM PENCARIAN RUTE SUMATERA BARAT")
    print("=" * 50)

    # Membuat pencarian nama kota
    kode_kota = {
        nama.lower(): kode
        for kode, nama in kota.items()
    }

    print("\nDaftar Kota:")

    for kode, nama in kota.items():
        print(f"{kode} - {nama}")

    print("\nMasukkan kota asal:")
    input_awal = input("> ").strip().lower()

    print("\nMasukkan kota tujuan:")
    input_tujuan = input("> ").strip().lower()

    # Validasi kota
    if (
        input_awal not in kode_kota
        or input_tujuan not in kode_kota
    ):
        print("\nKota tidak ditemukan!")

    else:

        awal = kode_kota[input_awal]
        tujuan = kode_kota[input_tujuan]

        if awal == tujuan:
            print("\nKota asal dan tujuan tidak boleh sama.")

        else:

            # --------------------------------------
            # UCS BIASA
            # --------------------------------------

            print("\n" + "=" * 50)
            print("HASIL UCS BIASA")
            print("=" * 50)

            rute, total, riwayat = uniform_cost_search(
                graf, awal, tujuan
            )

            if rute is None:
                print("Tidak ditemukan jalur.")

            else:
                print(
                    "Rute:",
                    " -> ".join(nama_rute(rute))
                )

                print(f"Total jarak: {total} km")

            # --------------------------------------
            # UCS TOP-3
            # --------------------------------------

            print("\n" + "=" * 50)
            print("HASIL UCS TOP-3")
            print("=" * 50)

            hasil_top3 = uniform_cost_search_top3(
                graf, awal, tujuan, k=3
            )

            if not hasil_top3:
                print("Tidak ditemukan jalur alternatif.")

            else:

                for nomor_rute, hasil in enumerate(
                    hasil_top3, start=1
                ):

                    rute_alternatif = nama_rute(
                        hasil["rute"]
                    )

                    print(f"\nPeringkat {nomor_rute}")

                    print(
                        "Rute:",
                        " -> ".join(rute_alternatif)
                    )

                    print(
                        f"Total jarak: "
                        f"{hasil['total_jarak']} km"
                    )

            
            # --------------------------------------
            # RIWAYAT PENCARIAN
            # --------------------------------------

            print("\n========== RIWAYAT PENCARIAN ==========")

            for i, proses in enumerate(riwayat, start=1):

                print(f"\nLangkah {i}")
                print("Kota diproses:", proses["Kota"])
                print("Total jarak:", proses["Total Jarak"], "km")

                for tetangga in proses["Tetangga"]:

                    status = (
                        "Jarak diperbarui"
                        if tetangga["Diperbarui"]
                        else "Tidak diperbarui"
                    )

                    print(
                        "  ->", tetangga["Kota"],
                        "| Jarak:", tetangga["Jarak"], "km",
                        "| Total baru:", tetangga["Total Baru"], "km",
                        "|", status
                    )
