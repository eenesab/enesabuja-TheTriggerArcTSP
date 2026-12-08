# Problemi i shitësit udhëtues me harqe aktivizuese (Trigger Arc TSP)

Qëllimi është të gjendet turi me koston më të ulët në një graf të orientuar. Turi nis nga depoja (nyja 0), viziton çdo nyjë tjetër saktësisht një herë dhe kthehet në depo.

Kostoja e një harku mund të ndryshojë gjatë udhëtimit. Kur përshkohet një hark, përdoret kostoja e përcaktuar nga **harku i fundit aktivizues** që është përshkuar më herët dhe që ndikon tek ai hark. Nëse deri në atë çast nuk është përshkuar asnjë hark i tillë, përdoret kostoja fillestare. Ky rregull vlen edhe për harkun e kthimit në depo.

## Ekzekutimi i shembullit me pesë nyja

Nevojitet Python 3.11 ose një version më i ri. Ekzekutoji komandat nga dosja kryesore e projektit. Për zgjidhjen e problemit, verifikimin e tureve dhe testet mjafton biblioteka standarde e Python-it. Për grafikët nevojitet edhe Matplotlib.

Në PowerShell, ekzekuto testet dhe pastaj zgjidh instancën me pesë nyja.

```powershell
py -m unittest discover -s tests -v
py solve.py solve data/example.txt --method ils --seconds 1 --seed 0
```

Komandat e mëposhtme gjejnë dosjen e zgjidhjes më të fundit dhe verifikojnë turin e ruajtur.

```powershell
$dosja = Get-ChildItem .\runs -Directory -Filter "solve-*" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
py solve.py check data/example.txt (Join-Path $dosja.FullName "solution.json")
```

Për këtë shembull, rezultati i pritur është **`Verified cost: 62`**. Projekti përdor formatin e vet JSON për të ruajtur renditjen e nyjave nga nisja deri te kthimi në depo, identifikuesit e harqeve, koston e rillogaritur, metodën, farën e rastësisë (`seed`), kufirin kohor të kërkimit, gjurmën SHA-256 të instancës dhe versionin e kodit në Git, kur ai është i disponueshëm. Verifikuesi e lexon këtë skedar dhe e llogarit koston nga instanca origjinale.

## Instancat e MESS 2024

Shkarko arkivin `instances.zip` nga [publikimi v1.0.0 i instancave](https://github.com/jsalvasoler/trigger_arc_tsp/releases/tag/v1.0.0). Gjurmën SHA-256 të arkivit mund ta kontrollosh me komandën `Get-FileHash`. Vlera e pritur është `beb48b127f99b6d6759dc7b08b397c3623f737d2a39cfe5a08c38b904c4fe9df`.

| Familja | Dosja brenda arkivit | Dosja në projekt | Numri i instancave |
| --- | --- | --- | ---: |
| C1 – grafe të dendura | `instances/instances_release_1/` | `data/set1/` | 21 |
| C2 – grafe të rralla | `instances/instances_release_2/` | `data/set2/` | 34 |

Kopjo skedarët `.txt` siç janë. Skripti i krahasimit kontrollon gjurmën SHA-256 të secilit skedar para ekzekutimit. Të dyja dosjet e të dhënave përfshihen në `.gitignore`.

Brenda 55 instancave, çiftet `grf2/grf19`, `grf8/grf20` dhe `grf14/grf21` kanë përmbajtje identike. Nëse instancat ndahen në dy grupe, një për rregullimin e parametrave dhe një për vlerësimin përfundimtar, të dy skedarët e secilit çift duhen mbajtur në të njëjtin grup.

## Metodat dhe krahasimi i tyre

| Metoda | Vlera për `--method` ose `--methods` | Si funksionon |
| --- | --- | --- |
| Kërkimi lokal (LS) | `ls`, te `compare.py` | Zhvendos segmente ose shkëmben nyja dhe pranon lëvizjen e parë që ul koston e turit. |
| Kërkimi lokal i përsëritur (ILS) | `ils` | Nis nga një tur fillestar, e përmirëson me kërkim lokal dhe provon lëvizje të rastësishme për të dalë nga një optimum lokal. |
| ILS me rinisje të rastësishme | `restart` | Ndërton ture të reja fillestare, zbaton faza të shkurtra ILS dhe ruan turin më të mirë të gjetur gjatë gjithë kërkimit. |

Për secilën instancë, metodat nisen nga i njëjti tur fillestar. Gjatë ndërtimit, përpjekja e parë u jep përparësi harqeve me koston më të ulët sipas aktivizimeve të deriatëhershme. Koha e ndërtimit të këtij turi matet veçmas. Te metoda `restart`, ndërtimi i tureve pasuese përfshihet në kohën e kërkimit. Një fazë e kësaj metode merr deri në 0.20 sekonda si parazgjedhje. Skripti e kontrollon kohën midis hapave, ndaj kohëzgjatja e matur mund të ndryshojë pak nga kufiri i vendosur.

Komanda e parë krahason dy variantet e ILS-së në `grf101` me tri fara rastësie. E dyta përfshin edhe kërkimin lokal në katër instanca.

```powershell
py compare.py grf101 --seconds 5 --seeds 0 1 2
py compare.py grf1 grf10 grf101 grf134 --seconds 5 --seeds 0 1 2 3 4 --methods ls ils restart
```

Për të përsëritur krahasimin e plotë, përdor emrat e instancave nga skedari i referencave.

```powershell
$instancat = (Import-Csv .\benchmark\references.csv).instance
py compare.py $instancat --seconds 5 --seeds 0 1 2 3 4 --methods ils restart
```

Për çdo ekzekutim që prodhon një tur të vlefshëm ruhet një skedar JSON. Skedari `comparison.csv` përmban rezultatet sipas instancës, metodës dhe farës së rastësisë. Skedari `summary.csv` përmbledh numrin e tureve të vlefshme, koston më të mirë, medianën, devijimin standard dhe largësinë në përqindje nga vlera më e mirë e njohur (BKS). Vlerat historike të referencës ruhen në `benchmark/references.csv` dhe janë marrë nga Tabela 3 e punimit të Kadriut dhe Sylejmanit, të cituar më poshtë.

## Rezultatet për 55 instancat

Krahasuam ILS-në me një nisje dhe ILS-në me rinisje të rastësishme. Për secilën instancë përdorëm pesë fara rastësie (0 deri në 4) dhe pesë sekonda kërkim për secilën metodë dhe farë. Të **550 ekzekutimet** prodhuan ture të vlefshme.

| Familja | Instanca | Fitore pa rinisje | Fitore me rinisje | Barazime | Largësia nga BKS pa rinisje | Largësia nga BKS me rinisje |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C1 – grafe të dendura | 21 | 13 | 0 | 8 | **4.53%** | 11.34% |
| C2 – grafe të rralla | 34 | 0 | 34 | 0 | 8.26% | **0.88%** |

Një metodë fiton në një instancë kur mediana e kostos së pesë tureve të saj është më e ulët. Për secilën instancë, largësia nga referenca llogaritet si `100 × (mediana e kostos − BKS) / BKS`. Dy kolonat e fundit japin mesataren e këtyre përqindjeve brenda familjes, me peshë të barabartë për çdo instancë.

Me kufirin prej pesë sekondash, ILS me një nisje fitoi ose barazoi në të gjitha grafet e dendura. ILS me rinisje dha medianë më të ulët në të 34 grafet e rralla. Për shembull, në `grf101` mediana kaloi nga **17.13** në **16.97**, përballë referencës historike **16.96**.

Në instancën `grf110`, verifikimi i pesë tureve të ruajtura nga metoda me rinisje dha kostot **34.29, 34.29, 34.32, 34.27 dhe 34.27**, sipas rendit të farave nga 0 deri në 4. Katër ture kishin kosto më të ulët se referenca historike **34.31**. Kostoja më e mirë, **34.27**, u arrit me farat 3 dhe 4.

## Memoria dhe cilësia e tureve në 14 instanca

Versioni fillestar e lexonte të gjithë skedarin në memorie dhe pastaj e ndante në rreshta. Versioni i ri i përpunon rreshtat një nga një. Në të 14 instancat e eksperimentit, si kulmi gjatë ngarkimit, ashtu edhe kulmi i matjes së plotë dolën më të ulët se vlerat e arkivuara. Te `grf10`, leximi i 881 876 relacioneve kërkoi **69.6 MB**, rreth **82.8%** më pak se më parë. Kur u përfshi edhe kërkimi, kulmi arriti **134.8 MB**, një ulje prej **66.7%**.

Të gjitha vlerat janë në MB dhe tregojnë memorien e gjurmuar nga `tracemalloc`. Kolonat e ngarkimit përfundojnë matjen sapo lexohet instanca. Kolonat e fundit përfshijnë edhe ndërtimin e indeksit të harqeve aktivizuese, ndërtimin e turit dhe kërkimin. Të dhënat e vjetra vijnë nga `results/experiments.csv` në commit-in `40d410c`. Vlerat e reja janë ato që shfaqi `experiments.py` më 8 dhjetor 2026, të rrumbullakosura në një shifër pas pikës dhjetore.

| Instanca | Ngarkimi më parë | Ngarkimi tani | Kulmi i plotë më parë | Kulmi i plotë tani |
| --- | ---: | ---: | ---: | ---: |
| `grf1` | 2.33 | 0.6 | 2.33 | 1.0 |
| `grf4` | 23.59 | 4.4 | 23.59 | 8.6 |
| `grf6` | 0.78 | 0.3 | 0.78 | 0.3 |
| `grf10` | 404.66 | 69.6 | 404.66 | 134.8 |
| `grf14` | 76.37 | 13.3 | 76.37 | 27.9 |
| `grf18` | 25.62 | 4.5 | 25.62 | 9.9 |
| `grf101` | 0.53 | 0.2 | 0.53 | 0.2 |
| `grf104` | 1.44 | 0.4 | 1.44 | 0.5 |
| `grf110` | 3.01 | 0.6 | 3.01 | 1.2 |
| `grf114` | 15.67 | 2.3 | 15.67 | 5.7 |
| `grf120` | 24.92 | 3.4 | 24.92 | 9.8 |
| `grf125` | 24.88 | 3.5 | 24.88 | 8.9 |
| `grf131` | 35.16 | 5.4 | 35.16 | 14.0 |
| `grf134` | 99.11 | 14.8 | 99.11 | 39.6 |

Në të njëjtin eksperiment, LS e uli koston kundrejt turit fillestar mesatarisht me **19.0%** në gjashtë instancat C1 dhe me **3.1%** në tetë instancat C2. Për ILS me një nisje, uljet përkatëse ishin **25.8%** dhe **6.3%**. Për ILS, përmirësimi i çdo instance llogaritet duke përdorur koston mesatare të pesë farave. Më pas merret mesatarja e përmirësimeve brenda secilës familje.

Për të përsëritur matjen dhe për të vizatuar grafikët nga CSV-ja e sapokrijuar, ekzekuto komandat në këtë rend.

```powershell
py experiments.py
$matja = Get-ChildItem .\runs -Directory -Filter "experiments-*" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
py plots.py $matja.FullName
```

Te dosja që shfaq `plots.py`, grafiku `memory_vs_relations.png` paraqet numrin e relacioneve në boshtin horizontal dhe kulmin e memories gjatë ngarkimit në boshtin vertikal. Të dy boshtet kanë shkallë logaritmike. Vija e ndërprerë përdor medianën e raportit mes memories dhe numrit të relacioneve. Në këtë matje, mediana ishte **81 bajt për relacion**.

## Punime të mëparshme

Salvà Soler dhe de Lambertye studiuan metodën GRASP për këtë problem. Për ndërtimin e tureve përdorën programimin e përzier me numra të plotë. Për t’i përmirësuar, kombinuan lëvizjet 2-Opt me shkëmbimin dhe zhvendosjen e nyjave. [Salvà Soler dhe de Lambertye, 2025](https://arxiv.org/abs/2508.08477)

Kadriu dhe Sylejmani studiuan kërkimin lokal të përsëritur me lëvizje Or-opt dhe me një kriter pranimi të bazuar në ftohjen e simuluar (*simulated annealing*). Tabela 3 e punimit të tyre përmban vlerat historike të konkursit që përdoren si referencë në këtë projekt. [Kadriu dhe Sylejmani, 2026](https://patatconference.org/patat2026/submissions/PATAT_2026_paper_0141.pdf)

## Komanda të tjera

| Komanda | Rezultati |
| --- | --- |
| `py run.py` | Llogarit treguesit dhe ruan turet për të gjitha instancat që ndodhen në `data/`. |
| `py experiments.py grf1 grf101` | Ekzekuton eksperimentet me pesë fara për ILS-në me një nisje në instancat e zgjedhura dhe mat përdorimin e memories. |
| `py convergence.py` | Ekzekuton eksperimentin e konvergjencës për katër instancat e konfiguruara dhe krijon grafikun përkatës. |
| `py plots.py runs/DOSJA_E_EKSPERIMENTIT` | Krijon grafikët nga `experiments.csv` i eksperimentit të zgjedhur. |
| `py convergence.py plot runs/DOSJA_E_KONVERGJENCES` | Rivizaton grafikun nga `convergence.csv` i ekzekutimit të zgjedhur. |

Rezultatet e reja ruhen në nëndosje të veçanta brenda `runs/`. Në dy komandat e fundit, zëvendëso emrin e dosjes me atë që shfaqet në fund të ekzekutimit. Kur përdoren pa emër dosjeje, `py plots.py` dhe `py convergence.py plot` lexojnë CSV-të e arkivuara në `results/`. Për të instaluar bibliotekën e grafikëve, përdor `py -m pip install matplotlib`.
