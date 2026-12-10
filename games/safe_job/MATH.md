# Safe Job: desain math

Status: **putaran 5, tiga kru**, disimulasikan dan dibobot 2026-12-10 (lihat "Terukur"). Belum
diunggah ke Studio. Pengguna memilih arah kru (potret satu pose, aksi oleh benda dan angka), nama
Safe Job, menyerahkan jenis papan ke lead, meminta angka pasar (std dev sekitar 34, max win di
atas median 42.000×) dicapai dengan cara optimizer SDK, dan pada 2026-12-10 memutuskan tiga kru
(Driver, Safecracker, Muscle; Hacker dibuang). Angka lain adalah pilihan lead.

Aturan lengkap ada di `readme.txt`. Target yang dibaca mesin ada di `math_targets.json`.

Riwayat: putaran 1 (2026-11-25, sebagai The Vault Job) 5×4, 20 line, std 27,4, max 20.000×.
Putaran 2 (2026-12-02) Getaway, tangga landai, simbol rendah berpasangan, max 25.000×, std 28,7.
Putaran 3 pindah ke 5×5 dan tingkat scatter dengan bobot alami murni: std 39,4, max 40.000×.
Putaran 4 memakai pagar dan sasaran optimizer: max 50.000×, std 34,3. Pada hari yang sama
pengguna meminta optimizer SDK disetel sampai tanpa lubang; tabel yang ada sekarang adalah
keluaran optimizer Rust dengan pita menang sempit (lihat "Pembobotan").
Putaran 5 (2026-12-10) membuang Hacker; lihat bagian berikut.

## Yang berubah dari putaran 4 (2026-12-10)

Keputusan pengguna 2026-12-10: tiga kru. Yang diubah di math:

1. **Hacker (WH) dibuang** dari reel base, reel The Job, semua mode, aturan dan event
   (`crewHack` tidak ada lagi). Simbol kru sekarang WD, WC, WM.
2. **Stop Hacker di reel diberikan ke kru lain**, supaya game tetap di sasaran yang sama tanpa
   mengubah paytable, tangga, Getaway atau harga mode. Tanpa pengganti, nilai base game turun
   dari 0,427 ke 0,336, hit rate ke 27,5%, menang di bawah taruhan naik ke 69% dari hit (target
   ≤ 68%), dan rata-rata The Job turun dari 103× ke 93×.
   - **Reel base:** Safecracker mendapat stop kedua di reel 2–5 (dulu 1 tiap peran; sekarang
     Driver 1, Safecracker 2, Muscle 1). Panjang strip tetap 108. Terukur tanpa paksaan: nilai
     base 0,436, hit 29,4%, di bawah taruhan 64,2% dari hit. Pilihan lain yang diukur: Driver
     kedua (0,425, hampir sama) dan Muscle kedua (0,568, terlalu kaya). Safecracker dipilih
     karena ia tokoh utama dan pembawa angka.
   - **Reel The Job:** Muscle mendapat stop ketiga di reel 2–5 (Driver 2, Safecracker 2,
     Muscle 3; strip 314 stop, dulu 315). Terukur tanpa paksaan (600.000 sesi per tingkat):
     rata-rata 103,1× / 208,1× / 731,0× (putaran 4: 102,9 / 206,0 / 744,6). Pilihan lain yang
     diukur: Driver ketiga (rata-rata 163×, median turun ke 0,20× harga) dan Safecracker ketiga
     (132×, 27% sesi di bawah sepersepuluh harga); keduanya mengubah dinamika tangga, jadi
     ditolak.
3. **Tangga Safecracker dan Getaway tidak berubah.** Jumlah Safecracker dan Driver baru per
   sesi, kenaikan tangga per sesi dan sebaran angka tertinggi sama dengan putaran 4 dalam batas
   galat sampel (lihat "Di mana varians tinggal").
4. **Tangga mode tidak berubah:** base 1×, ante 2×, bonus 100×, inside 200×, heist 650×.
5. **Max win beli bonus 1 dari 75.000** (dulu 1 dari 60.000). Tanpa Hacker, sesi 3 scatter
   mencapai max win lebih jarang (tanpa paksaan sekitar 1 dari 54.500; dulu 1 dari 41.000), dan
   di 1 dari 60.000 max win menjadi lebih sering daripada seluruh rentang 25.000–50.000× di
   bawahnya (ditandai audit). Di 1 dari 75.000 tidak ada yang ditandai. Mode lain tetap.
6. **Dial Safecracker** hanya tampilan frontend. Event yang ada sudah memberi nilai tangga tiap
   Safecracker di setiap langkah (`crewStart`, `crewBoard` tiap papan The Job, `crewGetaway`,
   `crewUpgrade`; lihat `readme.txt`). Tidak ada field event yang ditambah.

Frontend harus mengikuti: buang WH dan `crewHack`, sinkronkan config.

## Ide dalam angka

Video slot lines 5×5, 15 line. Yang khas adalah **Crew Wilds**: tiga wild, satu peran
masing-masing, dan setiap aksi mereka adalah gerak benda atau angka (batasan animasi studio).

- **Safecracker** membawa angka. Di base ia mendarat dengan ×2, ×3 atau ×5. Di The Job ia
  lengket, mulai ×1, dan naik satu anak tangga tiap kali ikut menang:
  1 → 2 → 3 → 4 → 5 → 6 → 8 → 10 → 15 → 20 → 30 → 50 → 100 → 150 → 250 → 500 → 1.000.
- **Driver** ×2. Di The Job ia lengket dan meluncur satu reel ke kiri tiap spin. Ketika ia keluar
  papan (**Getaway**), semua Safecracker naik dua anak tangga.
- **Muscle** menutup reelnya dengan wild.

Multiplier kru di satu line **dijumlahkan**, lalu dikalikan ke menang line itu.

The Job (10 free spin) punya tiga tingkat menurut jumlah scatter: 3 = The Job (satu Safecracker
×1 di reel 2), 4 = Inside Job (tambah satu ×2), 5 = The Heist (tambah dua ×5). Mode beli adalah
tingkat yang sama.

Kelas volatilitas: tinggi. Pembanding pasar (Engine Insights, 60 rilis baru teratas, 30 hari
sampai 2 Des 2026, dibawa pengguna): median std dev 34, dua puluh rilis baru terpopuler 37,7;
median max win 42.000×, 33 dari 60 di atas 25.000×; multiplier bernomor yang sudah muncul di base
ada di 13 dari 13 game yang mekaniknya ditemukan; papan 5×4 dipakai 1 dari 27, yang dominan 5×5
dengan 15–19 line; tingkatan bonus dari 3/4/5 scatter hampir selalu ada.

## Aturan yang menggerakkan math

- Papan 5×5, 15 line tetap, kiri ke kanan, 3/4/5 sejenis.
- 8 simbol bayar, 3 kru (reel 2–5 saja), scatter (semua reel).
- Paytable per line: H1 1,5 / 6 / 25 sampai L4 0,1 / 0,3 / 1,2 (semua kelipatan 0,1). Line kru
  saja dibayar seperti H1.
- Reel base: 108 stop, 2 scatter per reel; per reel 2–5: 1 Driver, 2 Safecracker, 1 Muscle. Simbol rendah berdiri
  berpasangan di strip, simbol tinggi sendiri: menang rendah datang di beberapa line sekaligus.
- Reel The Job: 314 stop, 1 scatter per reel; per reel 2–5: 2 Driver, 2 Safecracker, 3 Muscle.
- Safecracker awal menempati tiga baris tengah reel 2 (baris yang dilewati 3–4 line; baris tepi
  hanya 2).
- Tiap scatter di The Job menambah 1 spin.
- Batas menang 50.000× di semua mode.

## Pembobotan

Tabel bobot dibuat oleh optimizer Rust SDK (`run.py`, bawaan `--weights optimizer`).

Sasaran desainnya ada di `game_optimization.py` (`TARGETS`): **wincap** (buku yang mencapai max
win) dan **bigwin** (5.000× sampai di bawah max win) diberi peluang yang ditetapkan, The Job
diberi frekuensi yang mengembalikan RTP, base game memakai hit rate reel. Sasaran bigwin sama
dengan putaran 4 (base 1 dari 250.000; beli 1 dari 1.665 / 567 / 79). Reel memberi bigwin 2,0
sampai 2,3 kali lebih sering daripada sasaran (tanpa paksaan, 600.000 sesi per tingkat: 1 dari
713 / 266 / 38,8). Itulah yang menahan std dev di sekitar 35 dengan max win 50.000×.

Cara optimizer membentuk satu pagar (dibaca dari `optimization_program/src/main.rs`): ia memberi
bobot kepada tiap *nilai payout*, bukan tiap buku, berupa jumlah beberapa kurva lonceng di atas
sumbu payout. Seberapa sering reel memberi suatu payout tidak ikut dihitung. Pagar yang lebar
(misalnya seluruh base game, 0,1× sampai ribuan kali) keluar sebagai tumpukan di bawah setengah
rata-ratanya ditambah sebaran tipis dan rata di atasnya. Itu sebab percobaan pertama dengan empat
pagar lebar berlubang: menang 1–2× di base 1 dari 4.821 spin (reel: 1 dari 23), menang ≥ taruhan
1,4% (reel: 11%), rentang 200–5.000× hampir kosong.

Penyetelannya: pagar dibuat sempit. Tiap mode dipotong menjadi pita menang (`BAND_EDGES`; 49
pagar di base dan ante, 31–33 di mode beli), dan tiap pita menjadi pagar sendiri dengan peluang
dan porsi RTP sebagai sasaran. Sasaran tiap pita adalah peluang dan porsi RTP pita itu menurut
`TARGETS` dengan frekuensi reel di bawahnya (`game_weights.py`). Optimizer lalu hanya membentuk
bagian dalam satu pita. Pita yang bukunya terlalu sedikit digabung dengan pita di atasnya.
Optimizer tidak bisa memilih buku dari rentang payout (hanya satu nilai payout atau kunci force
record), jadi `write_band_records()` menambahkan catatan `{"winband": <nama>}` per pita ke file
force tiap mode. `av_win` dibaca dalam satuan harga mode di satu tempat dan taruhan dasar di
tempat lain, jadi pagar diberi rtp + hit rate.

Yang perlu diketahui tentang hasilnya:

- Per rentang menang, peluangnya mengikuti desain (putaran 4 mengukur selisih terbesar 2,5% di
  base dan ante; cara dan pita yang sama dipakai di putaran 5, selisihnya tidak diukur ulang).
  Audit tidak menandai apa pun di base, ante dan bonus. Di inside tidak ada buku di bawah 0,5×
  dan di heist tidak ada di bawah 2×: sesi dengan Safecracker awal ×2 atau ×5 memang tidak
  berakhir serendah itu, jadi itu bukan lubang bobot.
- Di dalam satu pita, peluang tiap payout adalah bentuk optimizer, bukan frekuensi reel. Contoh
  di base putaran 4 (2026-12-02): menang tepat 10× 1 dari 8.258 (reel 1 dari 3.123), tepat 0,7×
  1 dari 107 (reel 1 dari 202), tepat 5× 1 dari 1.887 (reel 1 dari 1.024).
- Hasilnya sedikit berbeda tiap kali dijalankan (optimizer memakai angka acak); sasaran per pita
  tetap.

`run.py --weights fences` tetap ada: sasaran yang sama, tetapi setiap buku memakai frekuensi reel
(tanpa optimizer). Dipakai sebagai pembanding; di putaran 4 kedua tabel berbeda kurang dari 0,1 pada std dev (tidak dijalankan ulang di putaran 5).

Buku wincap dibuat dengan memaksa ronde sampai max win (campuran tingkat 1 : 1 : 2 di base,
tingkat mode sendiri di mode beli); buku bigwin dari sampel khusus ≥ 5.000×.

## Target dan terukur

Diukur dari lookup table terbitan, 2026-12-10. Sampel: 359.975 ronde (base, ante) dan 119.994 per
mode beli. 37 dari 37 target di `math_targets.json` terpenuhi; target tidak diubah dari putaran 4.

| Angka | Target | Alasan / sumber | Terukur (putaran 5) | Putaran 4 |
| --- | --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine | 96,698% di kelima mode | 96,698% |
| Hit rate base | 27–33% | Angka reel tanpa paksaan: 29,4% | 29,9% | 30,0% |
| The Job muncul | 1 dari 175–215 | Yang dibutuhkan RTP; reel memberi 1 dari 146 | 1 dari 193,2 | 1 dari 189,2 |
| Rata-rata menang The Job | 92–112× | Campuran tiga tingkat | 102,7× | 102,0× |
| RTP base / The Job | 40–47% / 52–60% porsi | Game volatil: fitur membawa lebih dari separuh | 43,5% / 53,2% (porsi 55,0%) | 42,8% / 53,9% |
| Std dev base | 32–37 | Pasar: median 34, terpopuler 37,7 | 35,1 | 34,3 |
| Max win dan peluangnya | 50.000×, 1 dari 5–10 juta | Pasar: median 42.000×; pedoman Engine 1 dari 10 juta | 50.000×, 1 dari 9.999.003 | 1 dari 9.999.000 |
| Menang di bawah taruhan (dari semua hit) | ≤ 68% | Tidak ada batas resmi | 63,1% | 63,4% |
| Beli bonus: balik modal / median / di bawah 10% harga | ≥ 16% / ≥ 0,24× / ≤ 22% | Sesi tanpa paksaan | 17,7% / 0,27× / 19,2% | 17,6% / 0,27× / 19,7% |
| Beli inside: sama | ≥ 17% / ≥ 0,27× / ≤ 17% | sama | 19,0% / 0,30× / 14,9% | 19,2% / 0,31× / 14,9% |
| Beli heist: sama | ≥ 19% / ≥ 0,26× / ≤ 19% | sama | 21,7% / 0,30× / 17,0% | 21,6% / 0,30× / 16,8% |

Label volatilitas Studio (Extreme) baru terlihat setelah diunggah; std dev 35,1 lawan 34,3 di
putaran 4, jadi kelasnya diperkirakan sama, belum dipastikan.

Frekuensi The Job (1 dari 193) lebih jarang daripada angka reel (1 dari 146): lima baris
memperlihatkan lebih banyak scatter. Untuk merapatkannya scatter base dijarangkan (strip lebih
panjang), belum dikerjakan.

## Anggaran

Semua dalam kelipatan taruhan dasar.

- Spin base tanpa The Job: menang 1 dari 3,4 spin, rata-rata 1,49× → 0,434.
- Pemicu alami (10 juta spin): 95,0% tiga scatter, 4,8% empat, 0,11% lima.
- Base: max win 50.000 ÷ 10.000.000 = 0,005; bigwin 9.731 ÷ 250.000 = 0,039; The Job lainnya
  1 dari 193, rata-rata sekitar 94× → 0,489. Jumlah 0,434 + 0,005 + 0,039 + 0,489 = 0,967.
- Bonus 100×: 50.000 ÷ 75.000 + 9.426 ÷ 1.665 + 90,4 = 96,7.
- Inside 200×: 50.000 ÷ 25.000 + 9.687 ÷ 567 + 174,3 = 193,4.
- Heist 650×: 50.000 ÷ 5.000 + 9.858 ÷ 79 + 493,7 = 628,5.
- Ante 2×: The Job 1 dari 68,4 (2,8× lebih sering), bigwin 1 dari 89.000, max win 1 dari 3,5 juta.

## Mode

| Mode | Harga | Yang berubah bagi pemain | RTP | Balik modal | Median | Di bawah 10% harga | Max win |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | 1× | Permainan normal | 96,698% | 11,0% | 0 | — | 1 dari 9.999.003 |
| ante | 2× | The Job sekitar 2,8× lebih sering (1 dari 68) | 96,698% | 6,8% | 0 | — | 1 dari 3.500.000 |
| bonus | 100× | Langsung The Job (3 scatter) | 96,698% | 17,7% | 0,27× harga | 19,2% | 1 dari 75.000 |
| inside | 200× | Langsung Inside Job (4 scatter) | 96,698% | 19,0% | 0,30× harga | 14,9% | 1 dari 25.000 |
| heist | 650× | Langsung The Heist (5 scatter) | 96,698% | 21,7% | 0,30× harga | 17,0% | 1 dari 5.000 |

Buku mode ante sama dengan buku mode base; yang berbeda hanya bobotnya.

## Di mana varians tinggal

Di tangga Safecracker, dengan dua pendorong: menang yang melewati selnya (rata-rata 8,9 kali per
sesi The Job) dan Getaway (0,87 Driver keluar per sesi, masing-masing dua anak tangga untuk semua
Safecracker). Tangga landai sampai ×10 lalu melompat (50 → 100 → 150 → 250 → 500 → 1.000), jadi
sesi biasa tetap memberi angka yang naik, dan ekor datang dari sesi yang melewati ×50. Muscle
yang menutup reel di sebelah Safecracker tinggi membuat lebih banyak line melewati selnya.

Per sesi The Job 3 scatter (tanpa paksaan, 600.000 sesi, 2026-12-10): Safecracker baru 1,26,
Driver baru 1,25. Safecracker tertinggi di akhir sesi: sampai ×6 24,0%, ×8–×15 36,6%, ×20–×50
26,7%, ×100–×250 10,3%, ×500 1,2%, ×1.000 1,3% (putaran 4: 24,6 / 36,5 / 26,4 / 10,1 / 1,2 /
1,3%).

Ekor distribusi mode base:

| Rentang menang | Peluang | Porsi RTP |
| --- | --- | --- |
| 500–1.000× | 1 dari 10.428 | 6,8% |
| 1.000–2.000× | 1 dari 22.470 | 6,3% |
| 2.000–5.000× | 1 dari 39.074 | 8,2% |
| 5.000–10.000× | 1 dari 351.210 | 2,0% |
| 10.000–25.000× | 1 dari 1.017.989 | 1,4% |
| 25.000–50.000× (termasuk max) | 1 dari 3.698.540 | 1,1% |
| tepat 50.000× | 1 dari 9.999.003 | 0,5% |

Rentang separuh-max sampai max (tanpa max win itu sendiri) lebih sering daripada max win di
semua mode: base 1 dari 5,9 juta, ante 2,1 juta, bonus 42.134, inside 14.397, heist 2.115. Ada
satu tekukan: di batas 5.000× kepadatan turun sekitar 2 kali lebih tajam daripada bentuk alami,
karena di situlah pagar bigwin mulai.

## Batasan Engine

Diukur dengan `math_audit.py`, 2026-12-10 (batas dibaca dari halaman Studio 5 Des 2026).

- Tes kritis: semua lolos (7 dari 7).
- Kelas risiko: **0 dari 6 gagal**. Std dev tertinggi 35,1 dari 60; CVaR tertinggi 444 dari 700
  (ante) dan 32.493 dari 50.000 (heist); ETL > 40× tertinggi 0,612 (ante) dari 0,9; ETL >
  10.000× tertinggi 0,115 (heist) dari 0,8; di heist peluang ≥ 5.000× 1,29% dari 5%, ≥ 10.000×
  0,41% dari 1%, ≥ 25.000× 0,07% dari 0,5%, ≥ 50.000× 0,02% dari 0,1%.
- Taruhan dasar terbesar yang diizinkan $769 (biaya heist 650×).
- Tes format SDK: hash buku dan payout cocok di kelima mode.
- Aturan diputar ulang terpisah dari kode game (`verify_books.py`): 719.957 buku base, bonus,
  inside dan heist, semuanya mengikuti `readme.txt` (buku ante adalah salinan buku base).

## Keputusan dan pertanyaan terbuka

Keputusan pengguna (2026-12-02): kru sebagai potret satu pose dengan aksi oleh benda dan angka;
nama Safe Job; jenis papan diserahkan ke lead. Keputusan pengguna (2026-12-10): tiga kru (Driver,
Safecracker, Muscle), dial Safecracker di samping papan, figur Safecracker besar; pilihan ketua
kru ke versi 2.

Pilihan lead (2026-12-02), belum disetujui satu per satu:

1. **Papan 5×5, 15 line** (dinding kotak deposit; bentuk dominan di pasar).
2. **Getaway**: Driver yang keluar papan menaikkan semua Safecracker dua anak tangga. Memberi
   Driver hasil dan menggantikan Getaway ide awal (pengali total di akhir).
3. **Tangga landai lalu melompat**, puncak ×1.000.
4. **Max win 50.000×** di 1 dari 10 juta, dengan ekor ≥ 5.000× ditipiskan 2,1 kali.
5. **Tingkat dari scatter**, semua 10 spin; mode beli = tingkat. Dulu 3/4/5 scatter hanya
   menambah spin.
6. **Safecracker base ×2/×3/×5** (bobot 80 : 15 : 5).
7. **Simbol rendah berpasangan** di reel base: hit rate 29,9% (dulu 40%), menang di bawah
   taruhan 63% dari hit (dulu 71%).
8. **Kru di The Job lebih padat**: 1,25 Safecracker dan Driver baru per sesi (dulu 0,77).
9. Harga: 100 / 200 / 650×.
10. **Bobot dari optimizer Rust SDK dengan pita menang sempit** (permintaan pengguna 2026-12-02;
    lihat "Pembobotan").
11. **Pengganti stop Hacker** (lead, 2026-12-10): Safecracker kedua di reel base, Muscle ketiga
    di reel The Job. Belum disetujui.
12. **Max win beli bonus 1 dari 75.000** (lead, 2026-12-10; dulu 1 dari 60.000). Belum disetujui.

Risiko yang diterima atau masih terbuka:

1. **Beli bonus masih kasar**: median 0,27× harga, 19,2% sesi di bawah sepersepuluh harga.
2. **Distribusi tidak lagi persis bentuk reel**: ekor ≥ 5.000× 2,0–2,3 kali lebih jarang
   daripada alami, dengan tekukan di 5.000×; di dalam tiap pita, peluang per payout adalah
   bentuk optimizer. Max win di mode beli dibanding sesi tanpa paksaan (600.000 sesi per
   tingkat, jadi kasar): bonus 1 dari 75.000 lawan sekitar 1 dari 54.500 (lebih jarang), inside
   1 dari 25.000 lawan 1 dari 35.300 (1,4 kali lebih sering), heist 1 dari 5.000 lawan 1 dari
   10.200 (2 kali lebih sering; tanpa Hacker heist mencapai max win lebih jarang daripada di
   putaran 4, sasarannya tidak diubah).
3. **Frekuensi The Job diselesaikan jauh dari angka reel** (1 dari 193 lawan 1 dari 146).
4. **Menang di bawah taruhan 63% dari hit**; frontend tidak merayakannya.
5. **Muscle lebih sering di The Job** (3 stop per reel): pintu baja 5 sel muncul lebih sering,
   perlu dilihat di frontend.
6. Kata "safe" di judul: tanyakan ke Support Engine sebelum submit.
