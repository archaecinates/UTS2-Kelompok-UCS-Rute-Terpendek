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

# 3.ADJACENCY LIST
graf = {}

#semua kota sebagai simpul
for kode in kota:
    graf[kode] = []

for asal, tujuan, jarak in sisi:
    graf[asal].append((tujuan, jarak))
    graf[tujuan].append((asal, jarak))

# 4. ALGORITMA UNIFORM COST SEARCH
import heapq
def uniform_cost_search(graf, awal, tujuan):

    priority_queue = [(0, awal)]
    jarak_terbaik = {
        simpul: float("inf") for simpul in graf
    }

    jarak_terbaik[awal] = 0
    parent = {}
    dikunjungi = set()
    riwayat = []

    while priority_queue:
        total_jarak, sekarang = heapq.heappop(priority_queue)

        if sekarang in dikunjungi:
            continue
        dikunjungi.add(sekarang)
        proses = {
            "kota": sekarang,
            "jarak": total_jarak,
            "tetangga": []
        }

        if sekarang == tujuan:
            riwayat.append(proses)
            break

        for tetangga, bobot in graf[sekarang]:
            jarak_baru = total_jarak + bobot
            diperbarui = False

            if (tetangga not in dikunjungi and jarak_baru < jarak_terbaik[tetangga]):
                jarak_terbaik[tetangga] = jarak_baru
                parent[tetangga] = sekarang

                heapq.heappush(
                    priority_queue,
                    (jarak_baru, tetangga)
                )

                diperbarui = True
            proses["tetangga"].append({
                "nama": tetangga,
                "jarak": jarak_baru,
                "diperbarui": diperbarui
            })

        riwayat.append(proses)

    if tujuan not in dikunjungi:
        return None, float("inf"), riwayat
    
    rute = []
    sekarang = tujuan

    while sekarang != awal:
        rute.append(sekarang)
        sekarang = parent[sekarang]
    rute.append(awal)
    rute.reverse()

    return rute, jarak_terbaik[tujuan], riwayat

# 5. INPUT DAN OUTPUT PROGRAM
if __name__ == "__main__":
    daftar_kota = {
        nama.lower(): kode
        for kode, nama in kota.items()
    }

    print("SISTEM PENCARIAN RUTE MUDIK SUMATERA")
    print("ALGORITMA UNIFORM COST SEARCH")
    print("======================================")
    print("\nDaftar Kabupaten/Kota:")

    for kode, nama in kota.items():
        print(f"{kode} - {nama}")
    asal = input("\nMasukkan kota asal: ").strip().lower()
    tujuan = input("Masukkan kota tujuan: ").strip().lower()

    if asal not in daftar_kota or tujuan not in daftar_kota:
        print("\nKota tidak ditemukan!")
        print("Silakan masukkan nama kota sesuai daftar.")
    else:
        kode_asal = daftar_kota[asal]
        kode_tujuan = daftar_kota[tujuan]
        rute, total_jarak, riwayat = uniform_cost_search(
            graf, kode_asal, kode_tujuan)
        print("\n========== HASIL PENCARIAN ==========")

        if rute is None:
            print("Tidak ditemukan jalur menuju tujuan.")
        else:
            print("\nRute terpendek:")

            for i, simpul in enumerate(rute):
                print(kota[simpul], end="")

                if i < len(rute) - 1:
                    print(" -> ", end="")

            print("\n\nTotal jarak:", total_jarak, "km")
            print("Status: Rute berhasil ditemukan")

        print("\n========== RIWAYAT PENCARIAN ==========")

        for i, proses in enumerate(riwayat, start=1):
            print(f"\nLangkah {i}")
            print("Kota diproses:", kota[proses["kota"]])
            print("Total jarak:", proses["jarak"], "km")

            for tetangga in proses["tetangga"]:
                status = (
                    "Jarak diperbarui"
                    if tetangga["diperbarui"]
                    else "Tidak diperbarui"
                )

                print("  ->", kota[tetangga["nama"]], "| Total:", tetangga["jarak"], "km", "|", status)

    # 6. PENGUJIAN TIGA SKENARIO
    skenario = [
        ("v14", "v5"),   # Padang -> Payakumbuh
        ("v14", "v13"),  # Padang -> Dharmasraya
        ("v16", "v14")   # Lima Puluh Kota -> Padang
    ]

    print("\n======================================")
    print("       PENGUJIAN ALGORITMA UCS")
    print("======================================")

    for nomor, (awal, tujuan) in enumerate(skenario, start=1):
        rute, total, riwayat = uniform_cost_search(graf, awal, tujuan)

        print(f"\nPengujian {nomor}")
        print("Asal   :", kota[awal])
        print("Tujuan :", kota[tujuan])

        if rute is None:
            print("Rute tidak ditemukan")
        else:
            nama_rute = [kota[simpul] for simpul in rute]

            print("Rute   :", " -> ".join(nama_rute))
            print("Jarak  :", total, "km")
