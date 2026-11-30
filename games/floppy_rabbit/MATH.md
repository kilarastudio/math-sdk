# Floppy Rabbit: desain math (Flop Wild)

Status: **dibangun dan diukur di SDK, 2026-11-30.** Desain (2026-11-28) dari model cepat
`design_model.py`; pengguna menyetujui desain dan lima pilihan lead pada 2026-11-30. Kode SDK di
folder ini sekarang Flop Wild. Kolom "SDK 30 Nov" di tabel target diukur dari paket terbit:
300.000 buku per mode putar (base, pillow_hunt, flop_spin), 200.000 per mode beli, ditambah 20.000.000 spin base
tanpa paksaan (`run.py --natural`). Bobot alami (`game_weights.py`), bukan optimizer Rust.
Semua 1.500.000 buku (enam mode) lolos `verify_books.py` (pemutar ulang aturan yang independen dari kode
game). Belum di-commit, belum di-upload.

Lembar ini menggantikan desain Hop & Flop (cluster 7×7, disetujui 2026-11-24). Lembar, kode dan
buku lama ada di commit `5c63c18`.

## Ide dalam angka

Papan ways 5×4 (1.024 ways), tanpa cascade. Kelinci fuzzy lop adalah satu-satunya wild, dan
bentuknya adalah mekaniknya:

- **Flop.** Kelinci mendarat di satu sel, lalu rebah ke kiri atau ke kanan. Sel yang tertimpa
  badannya jadi wild: 2 sel (Flop) atau 3 sel (Big Flop, kaki belakang terjulur).
- **Flop Time** (free spins): kelinci yang rebah tetap tidur sampai sesi selesai, dan kelinci baru
  ikut tidur di sel yang kosong.
- **Fluffle.** Setiap kelinci yang ikut tidur melipatgandakan multiplier: 1 kelinci ×1,
  2 kelinci ×2, 3 kelinci ×4, 4 kelinci ×8. Ways yang lewat kelinci yang tidur dibayar × Fluffle.
- **Tidak pernah tidur sendirian.** Kalau sampai free spin ke-5 kelinci awal masih sendirian,
  satu kelinci pasti datang di spin itu.

Menang besar datang dari Flop Time. Setiap kelinci baru menambah dua hal sekaligus: 2–3 sel wild
dan satu lipatan Fluffle. Nilai spin tumbuh kira-kira 2^kelinci × luas wild. Di base game,
kelinci yang rebah adalah mesin utamanya: separuh RTP base datang dari spin yang ada kelincinya.

Kelas volatilitas: tinggi, profil pemain massal (std dev base sekitar 33). Pembanding di Engine
Players:

| Game | Mekanik | RTP | Max win | Std dev | Dibaca |
| --- | --- | --- | --- | --- | --- |
| Lazy Vampire (Paperclip) | 6×5, 19 line; wild menutup satu reel, lengket di free spins, multiplier sampai ×1.000 | 96,70% | 50.000× | 36,5 | 28 Nov 2026: $36,5 jt turnover 30 hari, 86,8 rb pemain (no. 6) |
| Charon (Daedalus) | 6 reel 3-5-5-5-5-3, 5.625 ways, tumble, wild aditif | 96,70% | 50.000× | 27,5 | 28 Nov 2026: $2,6 jt, 17,6 rb pemain |
| Waylanders Forge (Valkyrie) | 4.096 ways | 98,00% | 80.085× | 91,8 | 12 Nov 2026 (profil petaruh besar, bukan target ini) |
| Floppy Rabbit | 5×4, 1.024 ways; wild rebah menyamping 2–3 sel, lengket di Flop Time, Fluffle berlipat dua | 96,70% | 25.000× | ~33 (model) | — |

Pembanding terdekat adalah Lazy Vampire: wild lengket bermultiplier di free spins. Bedanya ada di
tiga tempat. Wild Floppy Rabbit melebar menyamping dan hanya 2–3 sel. Multipliernya milik satu
kawanan, bukan tiap wild. Multiplier itu naik karena jumlah kelinci, bukan karena nilai acak.
Dari 643 profil game Engine (data 15 Nov), tidak ada yang menyebut wild yang melebar ke samping.

## Aturan yang menggerakkan math

- Papan 5 reel × 4 baris, 1.024 ways. Menang dari kiri ke kanan mulai reel 1, 3+ reel
  berurutan. Bayaran = nilai per way × jumlah ways.
- Delapan simbol bayar (H1–H4, L1–L4), wild kelinci (W), scatter bantal (S). Tanpa simbol lain.
- Paytable per way (draf, disetel di tahap 3):

  | Simbol | 3 | 4 | 5 |
  | --- | --- | --- | --- |
  | H1 | 0,2 | 0,5 | 1,0 |
  | H2 | 0,2 | 0,4 | 0,8 |
  | H3 | 0,1 | 0,3 | 0,6 |
  | H4 | 0,1 | 0,2 | 0,5 |
  | L1 | 0,1 | 0,2 | 0,4 |
  | L2–L4 | 0,1 | 0,2 | 0,3 |

  Semua nilai kelipatan 0,1, sedangkan jumlah ways dan Fluffle bilangan bulat. Jadi setiap bayaran
  otomatis kelipatan 0,1× seperti yang diminta format Engine.
- **Kelinci** hanya muncul di reel 2–5. Ia rebah ke kiri atau kanan sejauh 1 sel (Flop) atau
  2 sel (Big Flop, sekitar 20%). Ia tidak pernah rebah ke reel 1, ke atas bantal, atau ke atas
  kelinci lain. Kalau tidak ada ruang, ia tetap satu sel. Semua sel di bawah badannya wild. Arah
  dan panjangnya ditentukan buku, bukan pemain.
- **Base:** wild kelinci membayar ×1 dan hilang setelah spin.
- **Flop Time:** 3 / 4 / 5 bantal → 10 free spin dengan 1 / 2 / 3 kelinci yang sudah tidur sejak
  awal. Kelinci yang tidur tidak bergerak sampai sesi selesai. Kelinci baru mendarat di sel yang
  tidak tertutup lalu ikut tidur.
- **Fluffle** = 2^(kelinci tidur − 1), sampai ×256. Ways yang memakai paling sedikit satu sel
  kelinci dibayar × Fluffle, ways lain ×1. Rumusnya per simbol:
  bayaran × (ways tanpa wild + Fluffle × ways dengan wild).
- **Tidak pernah tidur sendirian:** kalau Flop Time hanya punya satu kelinci, dan sampai free
  spin ke-5 belum ada kelinci baru, satu kelinci pasti mendarat di spin itu. Aturan ini hanya
  berlaku untuk sesi satu kelinci.
- Retrigger: 3+ bantal di Flop Time menambah 5 spin.
- Batas menang 25.000× di semua mode. Mencapainya mengakhiri ronde.

## Target

| Angka | Target | Alasan / sumber | Model 28 Nov | SDK 30 Nov |
| --- | --- | --- | --- | --- |
| RTP (semua mode) | 96,70% | Batas atas Engine; mayoritas game teratas | 96,7% | 96,698% semua mode |
| Hit rate base | 29–35% | Patokan cluster/scatter 28–43%; ways tanpa cascade di bawahnya | 31,5% | 32,7% |
| Kelinci di base | 1 dari 6–9 spin | Teaser maskot di base game | 1 dari 7,3 | 1 dari 6,8 |
| Porsi RTP base dari spin berkelinci | 45–55% | Maskot adalah mesin base game | 52% | 53,1% |
| Flop Time muncul | 1 dari 320–380 | Patokan 1 dari 200–450 | perlu 1 dari 351 | 1 dari 338,5 (alami 1 dari 346,5, 20 jt spin) |
| Rata-rata menang Flop Time (campuran alami) | 130–150× | Mengikuti harga beli ~140× | 139,8× | 137,6× |
| RTP base / Flop Time | 55–61% / 36–42% | Patokan 59/38 sampai 75/25 | 56,9% / 39,8% | 56,05% / 40,65% (porsi fitur 42,0%) |
| Std dev base | 22–40 (semula 28–40, diubah 30 Nov) | Lazy Vampire 36,5, Charon 27,5, median Engine ~35 | ~33 | 25,05 |
| Max win dan peluangnya | 25.000×, 1 dari 2–9 juta | Pedoman Engine: lebih sering dari 1 dari 10 juta | 1 dari ~2,8 juta | 1 dari 8,40 juta (58 buku 25.000×) |
| Menang di bawah taruhan (dari semua hit) | ≤ 60%, dilaporkan | Tidak ada batas resmi; ways membuat banyak menang kecil | 57,8% | 57,6% |
| ETL > 40×, base | < 0,9 | Batas risiko Engine | — | 0,414 |
| Beli flop_time: balik modal / median / di bawah 10% harga | ≥ 18% / ≥ 0,5× / ≤ 8% | Sesi beli yang tidak terasa kosong | 19,1% / 0,58× / 4,5% | 19,3% / 0,59× / 3,5% |
| Beli fluffle: sama | ≥ 24% / ≥ 0,65× / ≤ 3% | sama | 26,7% / 0,73× / 1,1% | 25,4% / 0,71× / 0,9% |
| Harga pillow_hunt / flop_time / fluffle | 3× / 130–150× / 950–1.000× | Harga = nilai ÷ RTP | 3× / 138× / 973× | 3× / 139× / 1.000× |
| Flop Time di pillow_hunt | 1 dari 52–68 | 3 × RTP | 1 dari 60 | 1 dari 58,7 (std 20,0) |
| flop_spin: harga / hit / Flop Time | 2,3× / 60–72% / 1 dari 320–380 | Nilai alami 1,815 + 0,411 → 2,30× | — | 2,3× / 67,0% / 1 dari 340 (std 11,0; max win 1 dari 10,1 juta, 48 buku) |
| snuggle: harga / balik modal / median / di bawah 10% | 225–245× / ≥ 15% / ≥ 0,5× / ≤ 5% | Nilai alami 229,9× → 237,7×; dimiringkan tipis (θ = −0,008) ke 235× | — | 235× / 15,8% / 0,54× / 3,1% |

Penghitung dari buku (`analyze_books.py`, berbobot, `library/book_stats.json`):

- Big Flop: 18,8% dari semua rebah di base; di Flop Time lebih jarang (16% di flop_time, 11% di
  fluffle), karena kelinci yang tidur menutup ruang.
- Kelinci di akhir sesi flop_time: 2 kelinci 94,2%, 3 kelinci 4,2%, 4 kelinci 1,3%, 5+ 0,3%.
  Sesi 4+ kelinci (1,6% sesi) membawa 27% RTP flop_time.
- "Tidak pernah sendirian" terpakai di 95% sesi flop_time: kelinci kedua hampir selalu datang dari
  aturan ini, di spin ke-5. Kelinci alami di Flop Time memang dibuat jarang tapi datang
  bergerombol (tumpukan 3 di reel), karena dari gerombolan itulah ekor 25.000× datang.
- 99,5% menang Flop Time lewat ways yang memakai sel kelinci.
- Retrigger: 2,4% sesi base, 2,6% sesi flop_time. Spin per sesi rata-rata 10,1.
- Sel tertutup kelinci di akhir sesi: 4,5 (flop_time), 6,6 (fluffle).

## Anggaran

Semua dalam kelipatan taruhan dasar.

- Spin base tanpa Flop Time: 0,569, terdiri dari 0,275 dari spin tanpa kelinci dan 0,294 dari
  spin dengan kelinci (1 dari 7,3 spin, rata-rata 2,2×).
- Flop Time: campuran alami 95,7% tiga bantal (135,2×), 4,2% empat bantal (216,9×), 0,15% lima
  bantal (940,2×) → 139,8×. Agar RTP tepat 96,7%: 139,8 ÷ 351 = 0,398.
- Jumlah: 0,569 + 0,398 = 0,967. Reel model memberi Flop Time 1 dari 302, jadi bantal di reel
  dibuat sekitar 14% lebih jarang di tahap 3, supaya bobot tidak perlu memaksa.
- Max win ada di dalam porsi Flop Time: 25.000 ÷ 2,8 juta = 0,009.
- **Bonus** (3 bantal): rata-rata 133,7× ÷ 0,967 = **138×**.
- **Fluffle** (5 bantal): rata-rata 941× ÷ 0,967 = **973×**. Usul: dibulatkan ke 1.000× dengan
  menguatkan fitur sedikit (misalnya Big Flop lebih sering di mode itu), bukan dengan bobot.
- **Ante 3×:** 3 × 0,967 = 2,901 = 0,569 + k × 0,398 → k = 5,9. Flop Time sekitar 1 dari 60.

## Mode

Harga terukur di SDK: flop_time 139× (nilai alami 134,4× ÷ 0,967 = 139,0×, tanpa kemiringan bobot),
fluffle 1.000× (nilai alami 989,2× ÷ 0,967 = 1.023×; bobot dimiringkan tipis, θ = −0,032, ke
rata-rata 967×, supaya taruhan dasar maksimum tetap $500). Ante 3×.

Draf di bawah dari lembar 28 Nov:

| Mode | Harga | Yang berubah bagi pemain | Harga dari | RTP | Balik modal (model) |
| --- | --- | --- | --- | --- | --- |
| base | 1× | Permainan normal | — | 96,70% | — |
| ante | 3× | Flop Time sekitar 6× lebih sering (1 dari 60) | 3 × RTP | 96,70% | — |
| bonus | ~140× | Langsung Flop Time, 3 bantal: satu kelinci, dan ia tidak akan tidur sendirian | 133,7 ÷ 0,967 | 96,70% | 19,1% |
| fluffle | ~1.000× | Flop Time, 5 bantal: tiga kelinci sudah tidur, Fluffle ×4 sejak spin pertama | 941 ÷ 0,967 (+3% dari fitur) | 96,70% | 26,7% |

Empat mode. Mode empat bantal (dua kelinci, ×2) bernilai 217×, terlalu dekat dengan bonus untuk
jadi anak tangga yang berarti, jadi tidak dijual. Ia tetap terjadi secara alami di base.

**Batas taruhan.** Engine membatasi harga mode × taruhan dasar ≤ $500.000 (tanpa kelas risiko
yang gagal). Fluffle 1.000× berarti taruhan dasar maksimum $500, bukan $1.000 seperti Hop & Flop.
Lazy Vampire (Special X 1.000×) dan Charon (Last Crossing 1.000×) memilih hal yang sama.

## Mode tambahan (usulan 30 Nov; pengguna memilih Flop Spin dan Snuggle)

Pengguna meminta lebih banyak mode, aktif dan beli. Pola di game pembanding (catatan di
`reports/review/reference-games`): Mad Scientist 2 (ways, wild reel 2–5, wild lengket di beli)
punya bonus hunt 3×, premium hunt 10×, fitur-setiap-spin 15× dan beli 100/250/500×; Clean
Getaway, Santa's Hangover dan Rabbit Heist memakai pola yang sama ("X every spin" 10–50×, tangga
beli 100–300×). Game teratas Engine punya 5–8 mode.

Nilai alami di bawah diukur di SDK dengan reel terkunci (`scratchpad` probe, 1 juta spin per mode
putar, 100.000 sesi per Flop Time). Harga = nilai ÷ 0,967.

| Mode (id) | Jenis | Aturan yang berubah | Nilai alami | Harga | Catatan |
| --- | --- | --- | --- | --- | --- |
| base | — | — | — | 1× | ada |
| ante (kini pillow_hunt) | aktif | Flop Time ~6× lebih sering (1 dari 59) | — | 3× | ada |
| flop_spin | aktif | Setiap spin minimal 1 kelinci mendarat (base, ×1) | 1,820 + Flop Time 0,396 | **2,3×** | hit 67%, 27% menang di bawah taruhan |
| big_flop_spin | aktif | Setiap spin minimal 2 kelinci | 6,243 + 0,404 | **6,9×** | hit 85%, hampir semua menang di atas taruhan |
| fluffle_hunt | aktif | Flop Time 1 dari ~28 dan selalu mulai dengan satu kelinci tambahan (3 bantal → 2) | 0,556 + 255,7 ÷ 28 | **10×** | premium hunt |
| bonus (kini flop_time) | beli | 3 bantal, 1 kelinci | 134,4 | 139× | ada |
| snuggle | beli | 4 bantal, 2 kelinci, ×2 sejak awal | 227,2 | **235×** | balik modal 15,8%, median 0,54× |
| fluffle | beli | 5 bantal, 3 kelinci, ×4 | 989 | 1.000× | ada |

Opsi lain yang diukur dan tidak diusulkan: 3 kelinci setiap spin (17,6×, hit 93%, sangat
kalem untuk harganya); Flop Time 12 spin dengan 1 kelinci (191×, terlalu dekat dengan bonus);
mulai dengan 4 kelinci (4.122×, menurunkan taruhan maksimum ke $121); beli misteri 3/4/5 bantal
(~207×, menumpuk dengan snuggle).

Konsekuensi: delapan mode. Harga tertinggi tetap 1.000×, jadi taruhan maksimum tetap $500.
Mode aktif dan fluffle_hunt butuh buku sendiri (aturannya berbeda), jadi simulasi bertambah
sekitar 15 menit. Frontend butuh tiga kartu mode aktif dan satu kartu beli baru; mode di atas 2×
butuh konfirmasi (pedoman Engine).

## Di mana varians tinggal

Di Fluffle. Jumlah kelinci di akhir sesi tiga bantal: 2 kelinci 95,3%, 3 kelinci 3,3%,
4 kelinci 1,1%, 5+ kelinci 0,4%. Sesi biasa berjalan dengan ×2 setelah kelinci kedua datang.
Ekornya datang dari sesi yang kelincinya datang awal dan bergerombol: di Flop Time kelinci sering
mendarat berdua di satu reel, lalu rebah ke baris yang berbeda. Hasilnya, satu spin bisa menambah
dua lipatan.

Bentuk sesi bonus (model, 300.000 sesi): median 0,58× harga, 90% sesi di bawah 1,33× harga,
1 dari 550 sesi ≥ 5.000×, 1 dari 10.000 sesi 25.000×.

Penghitung yang diukur dari buku SDK: kelinci per sesi dan Fluffle di akhir sesi, porsi RTP Flop
Time lewat ways ber-Fluffle, sel yang tertutup per spin, porsi Big Flop, spin base dengan kelinci
dan rata-rata menangnya, serta seberapa sering aturan "tidak pernah sendirian" terpakai.

## Batasan Engine

Batas dibaca dari halaman Studio 12 Nov 2026 (`math_audit.py`).

- **Tes kritis:** diharapkan lolos semua. RTP 96,7%, std dev jauh di bawah 60, max win 25.000×
  (batas 100.000×), harga tertinggi ~1.000× (batas 5.000×), 4 mode (batas 20).
- **Kelas risiko:** diharapkan 0 gagal. Yang paling dekat semuanya ada di mode fluffle (model):

  | Batas | Model | Limit |
  | --- | --- | --- |
  | Peluang ≥ 10.000× | 0,51% | 1% |
  | Peluang ≥ 25.000× | 0,13% | 0,5% |
  | Peluang ≥ 5.000× | 1,1% | 5% |

  ETL > 40× di mode bonus (model): 0,13 (batas 0,9); ETL > 10.000×: 0,08 (batas 0,8). Di mode
  fluffle, 40× harga sama dengan 40.000×, di atas batas menang, jadi ETL > 40× nol.
- Template taruhan: maksimum $500 (lihat Mode).

## Keputusan dan pertanyaan terbuka

Keputusan pengguna:

- 2026-11-28: konsep dipikir ulang. Tanpa karakter di samping papan; kelinci fuzzy lop tetap
  maskot, di atas papan. Anggaran art untuk simbol dan background; art kartun dengan animasi
  skeleton yang ringan.
- 2026-11-28: dari tiga usulan (Flop Wild, Carrot Munch, tetap Hop & Flop), pengguna memilih
  Flop Wild.

- 2026-11-30: pengguna menyetujui desain ini dan lima pilihan lead di bawah ("lanjut kerjakan
  MATH nya"), lalu tahap 2–5 dibangun.
- 2026-11-30: std dev base 24,9 diterima; target std diubah ke 22–40 (alasan di bagian
  "Terbuka setelah pengukuran SDK").
- 2026-11-30: dari empat mode usulan, pengguna memilih **flop_spin** (2,3×, minimal satu kelinci
  setiap spin) dan **snuggle** (235×, 4 bantal, dua kelinci). Big Flop Spin dan Fluffle Hunt
  tidak dibangun.
- 2026-11-30: mode diganti nama: ante → **pillow_hunt** (Pillow Hunt), bonus → **flop_time**
  (Flop Time). Enam mode: base, pillow_hunt, flop_spin, flop_time, snuggle, fluffle.

Pilihan lead (disetujui 2026-11-30):

1. **Papan 5×4 (1.024 ways), bukan 5×5 (3.125 ways) yang diusulkan.** Dengan nilai terkecil
   0,1 per way, 5×5 dan 8 simbol memberi RTP base 81% dari spin tanpa kelinci saja, jauh di atas
   anggaran. 5×5 baru masuk anggaran dengan 10 simbol bayar, padahal tiap simbol tambahan berarti
   art tambahan. 5×4 masuk dengan 8 simbol, dan 1.024 ways adalah format ways yang paling dikenal
   pemain.
2. **Fluffle berlipat dua (×2 per kelinci), bukan +1 seperti usulan awal.** Dengan +1, tidak
   satu pun dari 8.000 sesi model mencapai 10.000×, jadi 25.000× tidak terjangkau. Dengan ×2,
   25.000× muncul sekitar 1 dari 2,8 juta spin base.
3. **Tidak pernah tidur sendirian.** Tanpa aturan ini 63% sesi bonus tidak pernah dapat kelinci
   kedua, dan median sesi bonus hanya sekitar 0,1× harga (model dengan setelan sebelumnya).
4. **Empat mode** (base, ante 3×, bonus ~140×, fluffle ~1.000×), tanpa mode dua kelinci.
   Konsekuensinya taruhan dasar maksimum $500. Alternatifnya, tanpa mode fluffle, template
   $1.000 tetap utuh, tetapi game hanya punya satu mode beli.
5. Paytable dan bentuk reel di atas adalah draf. Tahap 3 menyetelnya dengan reel SDK dari
   potongan tetap (pelajaran Hop & Flop: reel acak menggeser hit rate beberapa persen per acakan).

Terbuka setelah pengukuran SDK (30 Nov):

- **Std dev base 24,9, di bawah target 28–40 (diterima pengguna 2026-11-30).** Tetap di wilayah pemain massal (Charon 27,5),
  tapi lebih kalem dari Lazy Vampire (36,5). Menaikkannya butuh ekor Flop Time yang lebih
  berat: tiga varian strip yang diuji menaikkan rata-rata sesi bonus ke 150–180× dan menurunkan
  balik modal beli bonus ke 12–15% (target ≥ 18%). Usul lead: terima 24,9 dan ubah target std
  menjadi 22–40 dengan alasan ini. Pengguna menerima usul ini.
- **Max win di mode putar dekat pedoman 1 dari 10 juta.** Sampel ekor mode putar diperbesar
  (9.000 buku ≥ 2.000×): base 1 dari 8,4 juta (58 buku), flop_spin 1 dari 10,1 juta (48 buku).
  Flop Time keduanya identik; dari mode beli yang sama (flop_time 1 dari 24.160 sesi, snuggle
  1 dari 8.823) peluang per Flop Time sekitar 1 dari 22.500, yang memberi sekitar 1 dari 7,6
  juta untuk kedua mode. Selisihnya adalah derau sampel, dan sampel tidak diacak ulang sampai
  angkanya "lolos". Pedoman Engine berbunyi "typically", untuk max win yang relatif kecil.
- Batas Engine di `math_audit.py` dibaca 12 Nov 2026, lebih dari dua minggu lalu; perlu dibaca
  ulang dari halaman Studio sebelum submit.
- Event berubah (`rabbitsEnter`, `rabbitFlop`; event Hop & Flop hilang), jadi grey box
  `apps/floppy-rabbit` belum bisa memutar buku baru.

Risiko dari tahap desain:

- Model bukan SDK. Reel model berupa rantai Markov per reel (tumpukan simbol), bukan strip nyata,
  jadi tahap 3 bisa menggeser semua angka beberapa persen.
- Angka ekor masih tipis: 25.000× bertumpu pada 11 sesi di model.
- Lima bantal muncul alami hanya 0,15% dari pemicu, jadi mode fluffle hampir seluruhnya
  ditentukan oleh simulasi beli, bukan oleh permainan base.
