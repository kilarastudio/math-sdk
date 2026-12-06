# Safe Job: desain math

Status: putaran 4, disimulasikan dan dibobot 2026-12-02 (lihat "Terukur"). Belum diunggah ke
Studio; di-commit 2026-12-06. Pengguna memilih arah kru (potret satu pose, aksi oleh benda dan angka),
nama Safe Job, menyerahkan jenis papan ke lead, dan meminta angka pasar (std dev sekitar 34, max
win di atas median 42.000×) dicapai dengan cara optimizer SDK. Angka lain adalah pilihan lead.

Aturan lengkap ada di `readme.txt`. Target yang dibaca mesin ada di `math_targets.json`.

Riwayat: putaran 1 (2026-11-25, sebagai The Vault Job) 5×4, 20 line, std 27,4, max 20.000×.
Putaran 2 (2026-12-02) Getaway, tangga landai, simbol rendah berpasangan, max 25.000×, std 28,7.
Putaran 3 pindah ke 5×5 dan tingkat scatter dengan bobot alami murni: std 39,4, max 40.000×.
Putaran 4 memakai pagar dan sasaran optimizer: max 50.000×, std 34,3. Pada hari yang sama
pengguna meminta optimizer SDK disetel sampai tanpa lubang; tabel yang ada sekarang adalah
keluaran optimizer Rust dengan pita menang sempit (lihat "Pembobotan").

## Ide dalam angka

Video slot lines 5×5, 15 line. Yang khas adalah **Crew Wilds**: empat wild, satu peran
masing-masing, dan setiap aksi mereka adalah gerak benda atau angka (batasan animasi studio).

- **Safecracker** membawa angka. Di base ia mendarat dengan ×2, ×3 atau ×5. Di The Job ia
  lengket, mulai ×1, dan naik satu anak tangga tiap kali ikut menang:
  1 → 2 → 3 → 4 → 5 → 6 → 8 → 10 → 15 → 20 → 30 → 50 → 100 → 150 → 250 → 500 → 1.000.
- **Driver** ×2. Di The Job ia lengket dan meluncur satu reel ke kiri tiap spin. Ketika ia keluar
  papan (**Getaway**), semua Safecracker naik dua anak tangga.
- **Muscle** menutup reelnya dengan wild.
- **Hacker** menyalin multiplier tertinggi di papan (minimal ×2).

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
- 8 simbol bayar, 4 kru (reel 2–5 saja), scatter (semua reel).
- Paytable per line: H1 1,5 / 6 / 25 sampai L4 0,1 / 0,3 / 1,2 (semua kelipatan 0,1). Line kru
  saja dibayar seperti H1.
- Reel base: 108 stop, 2 scatter per reel, 1 kru tiap jenis per reel 2–5. Simbol rendah berdiri
  berpasangan di strip, simbol tinggi sendiri: menang rendah datang di beberapa line sekaligus.
- Reel The Job: 315 stop, 1 scatter dan 2 kru tiap jenis per reel 2–5.
- Safecracker awal menempati tiga baris tengah reel 2 (baris yang dilewati 3–4 line; baris tepi
  hanya 2).
- Tiap scatter di The Job menambah 1 spin.
- Batas menang 50.000× di semua mode.

## Pembobotan

Tabel bobot dibuat oleh optimizer Rust SDK (`run.py`, bawaan `--weights optimizer`).

Sasaran desainnya ada di `game_optimization.py` (`TARGETS`): **wincap** (buku yang mencapai max
win) dan **bigwin** (5.000× sampai di bawah max win) diberi peluang yang ditetapkan, The Job
diberi frekuensi yang mengembalikan RTP, base game memakai hit rate reel. Reel memberi bigwin 2,1
kali lebih sering daripada sasaran (base: 1 dari 111.000 tanpa paksaan, sasaran 1 dari 250.000);
penipisan yang sama dipakai di semua mode. Itulah yang menurunkan std dev dari 39 ke 34 sambil
menaikkan max win.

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

- Per rentang menang, peluangnya sama dengan desain: selisih terbesar 2,5% di base dan ante.
  Di mode beli selisih besar hanya ada di rentang terbawah yang hampir tidak pernah muncul
  (beli inside, menang di bawah 0,5×: 1 dari 16.000, desain 1 dari 63.000). Tidak ada pita
  kosong, tidak ada yang ditandai audit.
- Di dalam satu pita, peluang tiap payout adalah bentuk optimizer, bukan frekuensi reel. Contoh
  di base (terukur 2026-12-02): menang tepat 10× 1 dari 8.258 (reel 1 dari 3.123), tepat 0,7×
  1 dari 107 (reel 1 dari 202), tepat 5× 1 dari 1.887 (reel 1 dari 1.024).
- Hasilnya sedikit berbeda tiap kali dijalankan (optimizer memakai angka acak); sasaran per pita
  tetap.

`run.py --weights fences` tetap ada: sasaran yang sama, tetapi setiap buku memakai frekuensi reel
(tanpa optimizer). Dipakai sebagai pembanding; kedua tabel berbeda kurang dari 0,1 pada std dev.

Buku wincap dibuat dengan memaksa ronde sampai max win (campuran tingkat 1 : 1 : 2 di base,
tingkat mode sendiri di mode beli); buku bigwin dari sampel khusus ≥ 5.000×.

## Target dan terukur

Diukur dari lookup table terbitan, 2026-12-02. Sampel: 360.000 ronde (base, ante) dan 120.000 per
mode beli. 37 dari 37 target di `math_targets.json` terpenuhi.

| Angka | Target | Alasan / sumber | Terukur |
| --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine | 96,698% di kelima mode |
| Hit rate base | 27–33% | Angka reel tanpa paksaan: 29,4% | 30,0% |
| The Job muncul | 1 dari 175–215 | Yang dibutuhkan RTP; reel memberi 1 dari 145 | 1 dari 189,2 |
| Rata-rata menang The Job | 92–112× | Campuran tiga tingkat | 102,0× |
| RTP base / The Job | 40–47% / 52–60% porsi | Game volatil: fitur membawa lebih dari separuh | 42,8% / 53,9% (porsi 55,8%) |
| Std dev base | 32–37 | Pasar: median 34, terpopuler 37,7 | 34,3 |
| Max win dan peluangnya | 50.000×, 1 dari 5–10 juta | Pasar: median 42.000×; pedoman Engine 1 dari 10 juta | 50.000×, 1 dari 9.999.000 |
| Menang di bawah taruhan (dari semua hit) | ≤ 68% | Tidak ada batas resmi | 63,4% |
| Beli bonus: balik modal / median / di bawah 10% harga | ≥ 16% / ≥ 0,24× / ≤ 22% | Sesi tanpa paksaan | 17,6% / 0,27× / 19,7% |
| Beli inside: sama | ≥ 17% / ≥ 0,27× / ≤ 17% | sama | 19,2% / 0,31× / 14,9% |
| Beli heist: sama | ≥ 19% / ≥ 0,26× / ≤ 19% | sama | 21,6% / 0,30× / 16,8% |

Frekuensi The Job (1 dari 189) lebih jarang daripada angka reel (1 dari 145): lima baris
memperlihatkan lebih banyak scatter. Untuk merapatkannya scatter base dijarangkan (strip lebih
panjang), belum dikerjakan.

## Anggaran

Semua dalam kelipatan taruhan dasar.

- Spin base tanpa The Job: menang 1 dari 3,40 spin, rata-rata 1,45× → 0,428.
- Pemicu alami: 94,9% tiga scatter, 4,9% empat, 0,12% lima.
- Base: max win 50.000 ÷ 10.000.000 = 0,005; bigwin 9.418 ÷ 250.000 = 0,038; The Job lainnya
  94,2× ÷ 189,3 = 0,497. Jumlah 0,428 + 0,005 + 0,038 + 0,497 = 0,967 (pembulatan).
- Bonus 100×: 50.000 ÷ 60.000 + 9.744 ÷ 1.665 + 90,1 = 96,7 (rata-rata alami pagar freegame
  89,2×, θ +0,004).
- Inside 200×: 50.000 ÷ 25.000 + 9.512 ÷ 567 + 174,9 = 193,4 (alami 169,5×, θ +0,017).
- Heist 650×: 50.000 ÷ 5.000 + 9.873 ÷ 79 + 500,0 × 0,987 = 628,5 (alami 490,1×, θ +0,013).
- Ante 2×: The Job 1 dari 67,7 (2,8× lebih sering), bigwin 1 dari 89.000, max win 1 dari 3,5 juta.

## Mode

| Mode | Harga | Yang berubah bagi pemain | RTP | Balik modal | Median | Di bawah 10% harga | Max win |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | 1× | Permainan normal | 96,698% | 11,0% | 0 | — | 1 dari 9.999.000 |
| ante | 2× | The Job sekitar 2,8× lebih sering (1 dari 68) | 96,698% | 6,7% | 0 | — | 1 dari 3.500.000 |
| bonus | 100× | Langsung The Job (3 scatter) | 96,698% | 17,6% | 0,27× harga | 19,7% | 1 dari 60.000 |
| inside | 200× | Langsung Inside Job (4 scatter) | 96,698% | 19,2% | 0,31× harga | 14,9% | 1 dari 25.000 |
| heist | 650× | Langsung The Heist (5 scatter) | 96,698% | 21,6% | 0,30× harga | 16,8% | 1 dari 5.000 |

Buku mode ante sama dengan buku mode base; yang berbeda hanya bobotnya.

## Di mana varians tinggal

Di tangga Safecracker, dengan dua pendorong: menang yang melewati selnya (rata-rata 8,8 kali per
sesi The Job) dan Getaway (0,87 Driver keluar per sesi, masing-masing dua anak tangga untuk semua
Safecracker). Tangga landai sampai ×10 lalu melompat (50 → 100 → 150 → 250 → 500 → 1.000), jadi
sesi biasa tetap memberi angka yang naik, dan ekor datang dari sesi yang melewati ×50. Hacker yang
menyalin Safecracker tinggi di spin yang sama menggandakan line itu.

Per sesi The Job (tanpa paksaan): kru baru 1,25 tiap peran. Safecracker tertinggi di akhir sesi:
sampai ×6 24,6%, ×8–×15 36,5%, ×20–×50 26,4%, ×100–×250 10,1%, ×500 1,2%, ×1.000 1,3%.

Ekor distribusi mode base:

| Rentang menang | Peluang | Porsi RTP |
| --- | --- | --- |
| 500–1.000× | 1 dari 9.573 | 7,4% |
| 1.000–2.000× | 1 dari 21.310 | 6,7% |
| 2.000–5.000× | 1 dari 42.907 | 7,6% |
| 5.000–10.000× | 1 dari 348.198 | 2,0% |
| 10.000–25.000× | 1 dari 995.116 | 1,5% |
| 25.000–50.000× (termasuk max) | 1 dari 4.480.904 | 0,9% |
| tepat 50.000× | 1 dari 9.999.000 | 0,5% |

Tidak ada pita kosong, dan rentang separuh-max sampai max lebih sering daripada max win di
semua mode. Ada satu tekukan: di batas 5.000× kepadatan turun 2,1 kali lebih tajam daripada
bentuk alami, karena di situlah pagar bigwin mulai.

## Batasan Engine

Diukur dengan `math_audit.py` (batas dibaca dari halaman Studio 12 Nov 2026; lebih dari dua
minggu, baca ulang sebelum submit).

- Tes kritis: semua lolos.
- Kelas risiko: **0 dari 6 gagal**. Std dev tertinggi 34,3 dari 60; ETL > 40× tertinggi 0,615
  (ante) dari 0,9; di heist peluang ≥ 5.000× 1,29% dari 5%, ≥ 10.000× 0,42% dari 1%, ≥ 25.000×
  0,07% dari 0,5%, ≥ 50.000× 0,02% dari 0,1%.
- Taruhan dasar terbesar yang diizinkan $769 (biaya heist 650×).
- Tes format SDK: hash buku dan payout cocok di kelima mode.
- Aturan diputar ulang terpisah dari kode game (`verify_books.py`): 720.000 buku base, bonus,
  inside dan heist, semuanya mengikuti `readme.txt`.

## Keputusan dan pertanyaan terbuka

Keputusan pengguna (2026-12-02): kru sebagai potret satu pose dengan aksi oleh benda dan angka;
nama Safe Job; jenis papan diserahkan ke lead.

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
8. **Kru di The Job lebih padat**: 1,25 kru baru tiap peran per sesi (dulu 0,77).
9. Harga: 100 / 200 / 650×.
10. **Bobot dari optimizer Rust SDK dengan pita menang sempit** (permintaan pengguna 2026-12-02;
    lihat "Pembobotan").

Risiko yang diterima atau masih terbuka:

1. **Beli bonus masih kasar**: median 0,27× harga, 19,7% sesi di bawah sepersepuluh harga.
2. **Distribusi tidak lagi persis bentuk reel**: max win dua kali lebih sering dan ekor ≥ 5.000×
   2,1 kali lebih jarang daripada alami, dengan tekukan di 5.000×; di dalam tiap pita, peluang
   per payout adalah bentuk optimizer.
3. **Frekuensi The Job diselesaikan jauh dari angka reel** (1 dari 189 lawan 1 dari 145).
4. **Menang di bawah taruhan 63% dari hit**; frontend tidak merayakannya.
5. **Empat peran harus terbaca dalam satu detik di ponsel**; pintu baja Muscle kini 5 sel.
6. Kata "safe" di judul: tanyakan ke Support Engine sebelum submit.
