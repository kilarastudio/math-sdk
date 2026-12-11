# Going Once: desain math

Status: dikerjakan ulang 2026-12-10 ke lingkup yang diputuskan pengguna hari itu (meteran
tawaran menggantikan Last Bid). Disimulasikan 2026-12-10, 300.000 ronde per mode spin dan 100.000
per mode beli. Pilihan di dalam lingkup itu (anak tangga meteran, frekuensi Gavel, reel)
disetujui pengguna pada 2026-12-11; daftarnya di bagian akhir. Ada di branch
`going-once-math-bid-meter` (pull request ke `main`). Belum diunggah ke Studio.

Aturan lengkap ada di `readme.txt`. Target yang dibaca mesin ada di `math_targets.json`.

## Ide dalam angka

Video slot lines 5×3, 20 line, dengan bonus hold & win bertema rumah lelang. Lelang berjalan
sendiri dari awal sampai palu diketuk: **tidak ada pilihan pemain**. Pedoman Engine melarang
continuation dan early cashout, dan RGS tidak punya jalan untuk pilihan yang mengubah hasil
(roadmap, revisi 24 Nov 2026).

- **Lot** membawa nilai 1–50× taruhan. 6 Lot atau lebih di papan base membuka lelang.
- Lelang: Lot lengket, 3 respin, apa pun yang mendarat mengisi ulang respin ("going once, going
  twice, sold").
- **Meteran tawaran** terlihat sepanjang lelang, mulai dari ×1.
- **Gavel** menaikkan meteran satu anak tangga: ×1, ×2, ×3, ×5, ×8, ×12, ×25, ×50, ×125, ×300,
  ×1.000. Gavel tidak mengubah Lot.
- **Buyer** menjadi Lot senilai semua Lot lain di reelnya.
- Saat palu diketuk, lelang membayar total Lot × meteran. **Tidak ada undian di akhir.**
- **Full House**: 15 Lot menggandakan bayaran itu.
- Teaser base: Gavel di reel 3 menggandakan menang line spin itu (tidak berubah).

Menang besar datang dari meteran yang naik tinggi di atas papan yang penuh Lot. Puncak meteran
(×1.000, sepuluh Gavel) praktis sama dengan max win: total Lot hampir selalu di atas 25×.

Kelas volatilitas: tinggi. Pembanding hold & win di Engine (laporan ide 16 Nov 2026): Odins Vault
(nomor 2, 500.000×), Bank Basher 2 Vegas (20.000×), Deal with the Devil (66.666×).

## Yang berubah dari versi 25 Nov 2026

| Hal | 25 Nov | Sekarang | Alasan |
| --- | --- | --- | --- |
| Pengali di akhir | Last Bid, undian ×1–×100 saat palu | Dibuang. Meteran tawaran yang terlihat | Keputusan 10 Des |
| Gavel di lelang | Menggandakan semua Lot | Menaikkan meteran satu anak tangga, Lot tidak berubah | Lihat "Pilihan meteran" |
| Peluang Gavel per sel kosong per respin | 1,2% | 2,0% | Meteran bergerak di 60% lelang, bukan 43% |
| Bobot nilai Lot | 1× 41,5% … 50× 0,3% (rata-rata 2,90×) | 1× 33,0% … 50× 0,5% (rata-rata 3,44×) | Menjaga harga bonus 110× |
| Mode private | 9 Lot dan dua ketukan Gavel | 9 Lot dan meteran di ×5 (tiga kenaikan) | Menjaga harga 340× |
| Reel base | seed 5 | seed 132, jumlah stop per simbol sama | Lihat "Reel" di bawah |
| Event buku | `lastBid`, `gavelStrike` | `bidRaise`; field meteran di `auctionStart`, `auctionRespin`, `auctionEnd` | Lihat "Event buku" |

Tidak berubah: papan 5×3, 20 line, paytable, pemicu 6 Lot, 3 respin, Buyer, Full House ×2,
Gavel base, max win 25.000×, RTP 96,70%, tangga mode dan harganya (1 / 1,5 / 110 / 190 / 340).
Tidak dibuat (belum diputuskan): tingkat lelang menurut jumlah Lot, papan lebih besar, pilihan
pemain.

## Aturan yang menggerakkan math

- Papan 5×3, 20 line, 3/4/5 sejenis dari kiri. Wild di reel 2–4, Gavel base di reel 3.
- Paytable per line: H1 3 / 12 / 45 sampai L4 0,3 / 0,8 / 3 (kelipatan 0,1).
- Reel base 101 stop; Lot 12 atau 13 per reel (reel 2 dan 4 punya 13), boleh bertumpuk sampai tiga.
- Respin: setiap sel kosong menarik Lot 6,0%, Gavel 2,0%, Buyer 0,8%, kosong 91,2%.
- Nilai Lot (bobot): 1× 33,0%, 2× 26,9%, 3× 17,8%, 5× 13,0%, 10× 7,2%, 25× 1,7%, 50× 0,5%.
- Meteran: ×1, ×2, ×3, ×5, ×8, ×12, ×25, ×50, ×125, ×300, ×1.000. Tidak pernah turun; di ×1.000
  Gavel berikutnya tidak mengubahnya.
- Batas menang 25.000× di semua mode.

## Target dan terukur

Diukur dari lookup table terbitan, 2026-12-10. Sampel: 300.000 ronde (base, ante) dan 100.000 per
mode beli, ditambah sampel ekor. Semua target di `math_targets.json` terpenuhi; tidak ada rentang
target yang diubah (hanya catatan yang mengutip angka tanpa paksaan ditulis ulang).

| Angka | Target | Alasan / sumber | Terukur | 25 Nov |
| --- | --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine | 96,698% di kelima mode | 96,698% |
| Hit rate base | 24–30% | Angka reel tanpa paksaan: 26,0% | 26,0% | 27,3% |
| Lelang muncul | 1 dari 170–205 | Angka reel: 1 dari 173,4 (7 juta spin) | 1 dari 174,8 | 1 dari 186,6 |
| Rata-rata menang lelang | 100–122× | Lelang tanpa paksaan | 104,1× | 111,7× |
| RTP base / lelang | 33–40% / 58–66% porsi | Hold & win: fitur membawa sebagian besar | 37,2% / 59,6% (porsi 61,6%) | 36,8% / 59,9% |
| Std dev base | 20–58 | Volatil tinggi, di bawah batas Engine 60 | 26,4 | 32,5 |
| Max win dan peluangnya | 25.000×, 1 dari 1–10 juta | Pedoman Engine | 25.000×, 1 dari 2.430.328 | 1 dari 4.182.795 |
| Menang di bawah taruhan (dari semua hit) | ≤ 60%, dilaporkan | Tidak ada batas resmi | 51,1% | 55,3% |
| ETL > 40×, base | < 0,9 | Batas risiko Engine | 0,546 | 0,545 |
| Beli bonus: balik modal / median / di bawah 10% harga | ≥ 17% / ≥ 0,35× / ≤ 5% | Lelang tanpa paksaan | 24,6% / 0,53× / 1,0% | 19,2% / 0,40× / 2,0% |
| Beli gavel: sama | ≥ 17% / ≥ 0,35× / ≤ 3% | sama | 22,8% / 0,49× / 0,5% | 18,8% / 0,39× / 1,4% |
| Beli private: sama | ≥ 18% / ≥ 0,42× / ≤ 1% | sama | 25,4% / 0,63× / 0,0% | 19,7% / 0,46× / 0,0% |

Frekuensi lelang adalah satu-satunya angka yang diselesaikan agar RTP tepat: 1 dari 174,8, 0,8%
lebih jarang daripada angka reel.

Std dev base turun dari 32,5 ke 26,4. Meteran yang terlihat membayar lebih merata daripada undian
×1–×100: median beli naik dari 0,40× ke 0,53× harga, dan max win justru lebih sering.

## Anggaran

- Spin base tanpa lelang: menang 1 dari 3,93, rata-rata 1,445× → 0,368.
- Lelang: 104,1× ÷ 174,8 → 0,596. Jumlah di lookup table: 0,3715 + 0,5955 = 0,967.
- Pemicu alami: 6 Lot 84,6%, 7 Lot 13,8%, 8 Lot 1,5%, 9+ 0,12% (7 juta spin, 40.367 pemicu).
- Bonus (tepat 6 Lot, meteran ×1): 107,05× ÷ 0,967 = 110,7× → harga 110× (−0,6% pada rata-rata).
- Gavel (6 Lot, meteran ×2): 184,6× ÷ 0,967 = 190,9× → harga 190× (−0,5%).
- Private (9 Lot, meteran ×5): 333,6× ÷ 0,967 = 345,0× → harga 340× (−1,4%).
- Ante 1,5×: lelang 1 dari 96,3 (1,8× lebih sering).

Papan 6 Lot bernilai sedikit lebih tinggi daripada pemicu alami (107,0× lawan 104,1×): papan
dengan lebih banyak Lot punya lebih sedikit sel kosong, jadi lebih sedikit Gavel. Itu sebabnya
private (9 Lot) butuh meteran awal ×5 dan bukan ×3: 9 Lot dengan ×3 bernilai sekitar 203×,
lebih rendah daripada 6 Lot dengan ×3.

## Mode

| Mode | Harga | Yang berubah bagi pemain | RTP | Balik modal | Median | Di bawah 10% harga | Max win |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | 1× | Permainan normal | 96,698% | 12,7% | 0 | — | 1 dari 2.430.328 |
| ante | 1,5× | Lelang sekitar 1,8× lebih sering | 96,698% | 9,3% | 0 | — | 1 dari 1.339.410 |
| bonus | 110× | Langsung lelang dengan 6 Lot | 96,698% | 24,6% | 0,53× harga | 1,0% | 1 dari 13.059 |
| gavel | 190× | 6 Lot dan meteran mulai di ×2 | 96,698% | 22,8% | 0,49× harga | 0,5% | 1 dari 3.584 |
| private | 340× | 9 Lot dan meteran mulai di ×5 | 96,698% | 25,4% | 0,63× harga | 0,0% | 1 dari 4.264 |

Std dev per mode: base 26,4, ante 23,7, bonus 3,3, gavel 3,3, private 1,9 (dalam kelipatan harga).

## Meteran tawaran

Lelang tanpa paksaan (700.000 lelang per mode, kode SDK): rata-rata 9,2 respin, 1,13 Gavel,
0,45 Buyer, total Lot 34,9×, Full House 1 dari 68.

Meteran saat palu diketuk, lelang dari base:

| Meteran | ×1 | ×2 | ×3 | ×5 | ×8 | ×12 | ×25 | ×50 | ×125 | ×300 | ×1.000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Porsi lelang | 40,2% | 29,1% | 17,0% | 8,2% | 3,5% | 1,3% | 0,49% | 0,15% | 0,057% | 0,013% | 0,0056% |

Jadi lelang yang biasa berakhir di ×1 sampai ×3 (86%); ×5 ke atas 1 dari 7 lelang; ×25 ke atas
1 dari 140; ×1.000 1 dari 17.900 lelang. Mode gavel menggeser tabel itu satu anak tangga
(×1.000 1 dari 3.570), private mulai di ×5 (59% berakhir di ×5, 26% di ×8, ×1.000 1 dari 5.400).

Lelang max win (buku terbitan yang mencapai 25.000×):

| Mode | Buku max win | Meteran saat palu | Total Lot |
| --- | --- | --- | --- |
| base | 78 | ×1.000: 65, ×300: 13 | 26–116× |
| bonus | 56 | ×1.000: 44, ×300: 12 | 25–144× |
| gavel | 188 | ×1.000: 161, ×300: 25, ×125: 2 | 25–148× |
| private | 235 | ×1.000: 187, ×300: 47, ×125: 1 | 25–183× |

Max win hampir selalu berarti meteran sampai puncak. Di ×300 butuh total Lot 84× ke atas (atau
42× dengan Full House).

### Pilihan meteran dan yang ditolak

Dibandingkan dengan simulator lelang terpisah (1–5 juta lelang per susunan, nilai Lot diskalakan
sampai lelang 6 Lot rata-rata 110×), lalu susunan terpilih diukur ulang dengan kode SDK.

| Susunan | Hasil | Putusan |
| --- | --- | --- |
| Gavel menggandakan Lot **dan** menaikkan meteran (×1, 2, 3, 5, 10, 25, 50, 100), Gavel 1,2% | Satu Gavel bernilai ×4 ke atas. Nilai Lot harus dipotong ke 0,49 dari sekarang; median lelang 0,19× harga, 29,5% lelang di bawah 10% harga, std dev base 61 (di atas batas Engine 60) | Ditolak |
| Sama, tangga lebih landai (×1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50) | Median 0,29× harga, 11,7% di bawah 10% harga; mode gavel dan private menjadi 2,4× dan 4,5× bonus | Ditolak |
| Meteran saja, Gavel tetap 1,2%, tangga sampai ×250–×500 | Meteran diam di 57% lelang. Max win di base 1 dari 38–190 juta, di luar syarat 1 dari 10 juta. Baru tercapai bila ×250 jatuh di Gavel ke-6, dan saat itu mode gavel dan private naik ke sekitar 270× dan 400× | Ditolak |
| Meteran saja, Gavel 2,5% atau 3,5% | Meteran bergerak di 67–77% lelang, tetapi nilai Lot harus turun ke 0,6–0,85 dari sekarang dan lebih dari 5% lelang membayar di bawah 10% harga | Ditolak |
| Meteran saja, Gavel 2,0%, berlipat dua tiap Gavel (×1, 2, 4, 8, … ×512) | Max win 1 dari 7,7 juta (terlalu dekat batas), 7,3% lelang di bawah 10% harga, mode gavel 2,0× bonus | Ditolak |
| Meteran saja, Gavel 2,0%, puncak lebih landai (… ×100, ×200, ×500, ×1.000; 12 anak tangga) | Max win 1 dari 5,4 juta, std dev 23,5. Ekor lebih tipis dan lebih dekat ke batas | Cadangan |
| **Meteran saja, Gavel 2,0%, ×1, 2, 3, 5, 8, 12, 25, 50, 125, 300, 1.000** | Max win 1 dari 2,4 juta, std dev 26,4, median beli 0,53×, ketiga harga beli tetap | **Dipakai** |

Kenapa Gavel tidak lagi menggandakan Lot: (1) dengan meteran, penggandaan membuat satu simbol
melakukan dua perkalian sekaligus dan lelang tanpa Gavel menjadi nyaris tak bernilai; (2) satu
Gavel satu arti lebih mudah dibaca: Gavel menaikkan meteran, Lot dan Buyer mengisi papan;
(3) meteran berlaku juga untuk Lot yang mendarat setelahnya, jadi nilainya tidak bergantung pada
urutan.

Anak tangga bawah (×2, ×3, ×5) menentukan harga mode gavel dan private; anak tangga atas
(×125, ×300, ×1.000) menentukan ekor.

### Reel

Dengan meteran, lelang dari base rata-rata 104× pada harga bonus 110×, jadi RTP 96,70% butuh
lelang 1 dari sekitar 174 spin. Reel 25 Nov (seed 5) memberi 1 dari 189; bobot akan membuat lelang
8% lebih sering daripada yang ditunjukkan reel. Seed reel diganti ke 132 dengan jumlah stop per
simbol yang sama: pemicu 1 dari 173,4, menang base 1 dari 3,93 rata-rata 1,445× (nilai 0,368,
tidak berubah), dan menang di bawah taruhan turun dari 55,3% ke 51,1% dari semua hit.

## Di mana varians tinggal

Di meteran. Tanpa meteran (selalu ×1) lelang rata-rata hanya sekitar 35× dan tidak pernah
melewati beberapa ratus ×. Pemain melihat sumber ekor itu sepanjang lelang: setiap Gavel
menaikkan angka yang nanti mengalikan total.

Ekor mode base, tanpa celah:

| Rentang menang | Peluang | Porsi RTP |
| --- | --- | --- |
| 500–1.000× | 1 dari 13.237 | 5,2% |
| 1.000–2.000× | 1 dari 45.236 | 3,1% |
| 2.000–5.000× | 1 dari 136.673 | 2,3% |
| 5.000–10.000× | 1 dari 617.478 | 1,1% |
| 10.000–25.000× | 1 dari 911.373 | 2,0% |
| di antaranya tepat 25.000× | 1 dari 2.430.328 | 1,1% |

Tidak ada ronde yang dipaksa ke max win; buku ekor dari sampel `freegame_tail` (≥ 1.500× di base
dan bonus, ≥ 3.000× di gavel, ≥ 5.000× di private) dengan bobot = diterima ÷ dicoba.

## Event buku

Setiap buku membawa nilai meteran di setiap langkah:

- `auctionStart`: `meterStep` 0, `meter` 1.
- `bidRaise` (satu per Gavel, juga untuk kenaikan awal mode beli dengan `cell` null):
  `meterStep` dan `meter` setelah naik.
- `auctionRespin`: `meter` saat simbol mendarat, sebelum Gavel respin itu menaikkannya.
- `auctionEnd`: `lotsTotal`, `meterStep`, `meter`, `fullHouse`, `total` = lotsTotal × meter
  (× 2 pada Full House).

Dibuang: `lastBid` (tidak ada lagi pengali di akhir) dan `gavelStrike` (diganti `bidRaise`; field
`lots` hilang karena Lot tidak berubah). Frontend grey box masih memakai event lama dan harus
disesuaikan.

## Batasan Engine

Diukur dengan `math_audit.py` (batas dibaca 5 Des 2026).

- Tes kritis: semua lolos (mode termurah 1×, std dev base 26,4, RTP 96,698% di semua mode, max win
  25.000×, harga tertinggi 340×, 5 mode).
- Kelas risiko: **0 dari 6 gagal**. ETL > 40× tertinggi 0,601 (ante) dari 0,9; peluang ≥ 10.000×
  tertinggi 0,08% (private) dari 1%; ≥ 25.000× 0,03% (gavel) dari 0,5%; std dev tertinggi 26,4
  dari 60.
- Batas setelah penalti: eksposur $50 juta, biaya taruhan $500.000; taruhan dasar terbesar $1.470,
  jadi template $1.000 terpakai penuh.
- Tes format SDK: hash buku dan payout cocok di kelima mode.
- Aturan diputar ulang terpisah dari kode game (`verify_books.py`): 599.977 buku base, bonus,
  gavel dan private, semuanya mengikuti `readme.txt` (menang line dihitung ulang, Gavel base,
  Lot awal, reset respin, Buyer, Lot tidak berubah, meteran naik tepat satu anak tangga per
  Gavel, total = Lot × meteran, tidak ada event lain, total sama dengan lookup table).
- Uji verifier: tiga aturan salah ditanam bergantian di kode game (Gavel ikut menggandakan Lot;
  pengali ×2 tersembunyi saat palu; meteran melompati satu anak tangga) dan ketiganya tertangkap.

## Keputusan dan pertanyaan terbuka

Keputusan pengguna (10 Des 2026): meteran tawaran yang terlihat menggantikan Last Bid, papan
tetap 5×3; papan lebih besar ke versi 2.

Pilihan lead di dalam lingkup itu, disetujui pengguna pada 11 Des 2026:

1. **Gavel hanya menaikkan meteran**, tidak lagi menggandakan Lot.
2. **Anak tangga meteran** ×1, 2, 3, 5, 8, 12, 25, 50, 125, 300, 1.000, dan puncak ×1.000 yang
   praktis berarti max win. Cadangan dengan puncak lebih landai ada di tabel.
3. **Gavel 2,0% per sel kosong** (dari 1,2%), agar meteran bergerak di 60% lelang.
4. **Mode private: 9 Lot dan meteran ×5** (dari dua ketukan Gavel), agar harga 340× tetap.
5. **Seed reel 132** dengan jumlah stop yang sama; hit rate base 26,0% (dari 27,3%).
6. **Bobot nilai Lot** bergeser ke atas (rata-rata 3,44× dari 2,90×).
7. **Std dev base 26,4** (dari 32,5): masih di dalam target 20–58, tetapi lebih rendah dari
   versi Last Bid. Diterima; label volatilitas dicek setelah math diunggah ke Studio. Bila
   labelnya perlu lebih tinggi, puncak tangga bisa dibuat lebih curam.

Pilihan lama yang tetap berlaku (25 Nov): tanpa The Offer; Full House menggandakan total dan
tidak dinamai Grand/Jackpot; 20 line; Gavel di respin meninggalkan sel kosong, Buyer menjadi Lot;
bobot alami, bukan optimizer Rust; reel dari jumlah stop pasti dan seed tetap.

Risiko yang diterima atau masih terbuka:

1. **Max win lebih mungkin daripada rentang 12.500–25.000× di bawahnya** di base dan gavel
   (1 dari 2,43 juta lawan 1 dari 2,75 juta di base). Itu akibat ×1.000 yang melampaui batas
   25.000×, bukan penempatan bobot, tetapi reviewer bisa membacanya sebagai cap yang ditaruh.
   Tangga cadangan mengurangi ini.
2. **Papan dengan lebih banyak Lot awal bernilai sedikit lebih rendah** (lebih sedikit sel kosong
   untuk Gavel). Sudah begitu di versi 25 Nov. Ini yang perlu dijawab bila tingkat lelang menurut
   jumlah Lot nanti dibuat.
3. **Angka ekor bersandar pada sedikit buku**: 78 buku max win di base. Peluang max win bisa
   bergeser belasan persen di sampel lain.
4. **Menang di bawah taruhan 51,1% dari semua hit di base.**
5. **Tangga mode berhenti di 340×**, di bawah patokan pasar 1.000–5.000×.
6. Frontend grey box belum disesuaikan dengan event baru. Belum diunggah ke Studio, jadi label
   volatilitas di Studio belum dicek.
