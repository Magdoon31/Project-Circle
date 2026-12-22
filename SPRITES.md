# Sprite'y – lista i opisy (13.11)

Każdy folder ma też plik `_README.txt` z tą samą listą. Brakujący plik = gra rysuje jak dotąd (kształt/kolor), więc możesz wrzucać sprite'y pojedynczo. **F5** w grze wczytuje grafiki od nowa (bez restartu).

**Co gra już wczytuje (13.11):** walka – gracz (8 kierunków + klatki chodu), przeciwnicy, bossowie (z fazami), podłogi (z wariantami), przeszkody (filary 3 rozmiary, ściany z kawałków), lodowa ściana Frost Golema; Bestiary bierze sprite z walki, gdy nie ma własnego obrazka. **Jeszcze nie:** mapa (kafle, gracz, NPC, obiekty, budynki) i reszta `combat/objects` (taśma, nasiona światła, wieżyczki Voida, mina Milo).

**Widok w walce: od góry po skosie (3/4)** – widać przód postaci. Postać stoi stopami na dole swojego koła (hitboxu), głowa może wystawać ponad nie. Przeciwnika gra sama odbija lewo/prawo, w stronę, w którą idzie (rysuj go patrzącego w prawo). Filar/ściana: kolizja to podstawa, górna część może wystawać w górę. Pociski i podłogi – czysto z góry.

**Styl:** walka = pixel art (rysuj w skali **1:4**, gra powiększy ×4 bez wygładzania; 19.11). **W walce wszystko (oprócz pocisków) ma piksele tej samej wielkości: 1 piksel pliku = 4 px na ekranie**, tak jak podłogi i `village_wall_h`. Gra niczego nie rozciąga do rozmiaru przeszkody – rozmiar pliku = rozmiar na ekranie ÷ 4. **Kontur (23.11, dla wszystkich nowych sprite'ów):** bardzo ciemny odcień koloru samego obiektu (np. prawie czarna czerwień przy lasce cukrowej, prawie czarny brąz przy pierniku), nie czysta czerń; cień pod obiektem = czarny półprzezroczysty, w prawo w dół, mapa = rysowany (gra zmniejsza z wygładzaniem). Wszystko PNG z przezroczystym tłem (oprócz podłóg i kafli ziemi). **Filary stoją na ziemi (23.11):** zamiast samego przesuniętego cienia mają cień rzucony na podłogę (w prawo w dół, tym dłuższy, im wyższy obiekt – świerk kładzie długi stożek), ciemniejszy cień styku tuż pod podstawą i 1–2 grudki śniegu/ziemi przy podstawie; plik ma przez to kilka pustych kolumn po bokach i parę wierszy pod spodem (przykład: `tools/make_tundra_obstacles.py`, funkcja `ground`).

**Przyciski na mapie (22.12):** `assets/img/menu/map_button_white.png` i `map_button_black.png` (24×24, **×3**, generator `tools/make_map_buttons.py`) – Inventory, Shop, Bestiary i Menu, w stylu panelu wygranej. Czarne w jasnych biomach (`BRIGHT_BIOMES` w `game/map/map_ui.py`: Tundra, Lunapark), białe w pozostałych. 9-slice: rogi 8 px z ćwiekiem, krawędzie i środek to kafle 8 px; bez barwienia.

**Czcionka pikselowa (27.11):** `assets/img/menu/pixel_font.png` – arkusz białych liter 5×7 (komórki 8×9, kolejność w `game/lib/pixel_font.py`, generator `tools/make_pixel_font.py`; można poprawiać ręcznie – szerokość litery = jej najbardziej prawy biały piksel + 1). Gra pogrubia litery, barwi gradientem krem→lawenda, daje ciemny obrys i cień, powiększa ×3. Na razie: nazwa bossa nad paskiem HP.

## WALKA – `assets/img/combat/`

**Foldery (02.12, Filip):** każdy przeciwnik i boss ma własny folder: `combat/enemies/<id>/…`, `combat/bosses/<id>/…` (np. `combat/bosses/frost_golem/frost_golem_f2_walk1.png`). Nazwy plików bez zmian; gra sama znajduje folder (najdłuższa nazwa folderu, od której zaczyna się nazwa pliku: `milo_core_beat1` → `milo_core/`, `milo_fallen` → `milo/`). Luźny plik w `combat/bosses` / `combat/enemies` też działa. Przeniesienie: `py tools/split_sprites.py` (`--dry` = tylko pokaż). Generatory uruchamiaj z folderem danego bossa / przeciwnika.

Rozmiar „na ekranie” = średnica hitboxa w 1080p. Plik pixel art = **ćwierć** (gra ×4). Rysunek może trochę wystawać poza okrąg (ok. ×1.2).

### Gracz – `combat/player/`  (pixel art, 8 kierunków)

Na ekranie ~50×50 px → plik **13×13** (albo 16×16 z marginesem). Pliki: `n.png`, `ne.png`, `e.png`, `se.png`, `s.png`, `sw.png`, `w.png`, `nw.png` – kierunek, w którym gracz idzie (n = w górę ekranu). Opcjonalnie animacja chodu: `<kierunek>_1.png`, `<kierunek>_2.png`… **(23.11)** Gracz jest rysowany **×3** (trochę mniejszy niż reszta). Przez 0,35 s po strzale gracz patrzy w stronę strzału.

### Przeciwnicy – `combat/enemies/<id>.png`  (pixel art)

Skoczkowie (slimy, pixie…): opcjonalnie `<id>_jump.png` (przykucnięty: ~0,3 s przed skokiem i ~0,1 s po wybiciu) i `<id>_fly.png` (w locie, do lądowania); po zatrzymaniu wraca zwykły (21.11). Rysuj w tym samym rozmiarze co zwykły sprite, gra stawia go tak samo (na dole kółka).

**Bossowie (24.11, Filip):** rysować ich większych niż dotychczasowy width (więcej detali) – i poprawić width w bazie. **(26.11, Filip) Cieniowanie zawsze z tej samej strony:** boss patrzący w lewo nie jest odbiciem lustrzanym, tylko ma własny obrazek `<nazwa>_left` (narysowany w lewo, ale oświetlony z lewej góry jak reszta); bez niego gra odbija obrazek jak dotąd. Generator robi oba. **(25.11) Bossów trafia się w ich narysowane piksele** (maska obrazka: piksele o alfie ≥ 127 – cień i poświaty się nie liczą; `sprites.body_hit`): pociski gracza, wybuchy i dotyk. Width zostaje do ruchu i odpychania. **Rozmiar (23.11, Filip):** gdy przeciwnika trudno narysować w danym rozmiarze, wolno go powiększyć: width w `enemy_database.py` (= połowa rozmiaru na ekranie) i rozmiar pliku tutaj.

**Pozy (23.11, opcjonalne, każdy przeciwnik):** `<id>_shoot.png` pokazuje się na chwilę (ok. 0,2 s) po strzale, a `<id>_walk1.png` i `<id>_walk2.png` na zmianę, gdy idzie (krok co ok. 14 px). Ten sam rozmiar co zwykły; patrzy w prawo, w lewo gra odbija. `<id>_spin1.png`, `_spin2.png`… pokazują się w pętli, dopóki trwa seria (np. zraszacz Candy Shroom). Narysowane: `flower_spitter` (+ `_shoot`), `rainbow_guard` (+ `_walk1`, `_walk2`) – `tools/make_rainbow_enemies.py`; Sugarwood Grove (23.11): `gum_goblin` (+ walk, shoot), `candy_shroom` (+ walk, spin1–3), `toffee_runner` (+ walk), `sugar_caster` (+ shoot), `shroom_guard` (+ shoot) – `tools/make_sugarwood_enemies.py`. `<id>_idle1.png`, `_idle2.png`… lecą w pętli cały czas, gdy nie ma innej pozy (np. lont Bomb Crate). Toy Factory (23.11): `toy_soldier` (+ walk, shoot), `scrap_beetle` (+ walk1/2 = lot, machanie skrzydłami), `line_soldier`, `line_beetle`, `belt_turret`, `bomb_crate` (+ idle1–3), `robo-tesla`, `robo-bomber`, `portable_factory` (+ shoot), `assembly_machine_1/2/3` – `tools/make_factory_enemies.py`. `<id>_aim.png` pokazuje się, gdy przeciwnik celuje (linia przed strzałem), a `_walk` może mieć dowolną liczbę klatek (`_walk1`, `_walk2`, `_walk3`…). Silverpine Tundra (23.11): `frost_wolf` (15×15, + walk1–3, galop), `ice_shooter` (+ aim, shoot), `frozen_orb` (+ idle1–5, krążące kryształki), `tundra_watcher` (+ walk1–2) – `tools/make_tundra_enemies.py`. Underground Garden (23.11): `pixie` (27×21) i `rainbow_pixie` (33×21, dłuższe tęczowe skrzydło, kula zmienia kolor) (+ idle1–4: świecąca kula ze skrzydełkiem jak pixie z Terrarii – wg rysunku Filipa, skrzydło macha; kula na środku obrazka – gra rysuje pixie środkiem na hitboxie, `sprites.CENTRED`, width 20), `inferno_flower`, `frost_flower`, `toxic_flower` (+ shoot, walk1–2 na korzonkach), `poison_skeleton` (17×16, ciemne kości, łuk; + aim, shoot), `firefly_queen` (+ idle1–4: skrzydła, pulsujący odwłok) – `tools/make_garden_enemies.py`. Skoczek bez narysowanego `_jump`/`_fly` zachowuje inne pozy (pixie macha skrzydłami w locie). The Core (24.11, organiczno-mechaniczne jak przeszkody Core): `skeleton` (+ walk1–2), `guard` (14×14; + walk1–2), `fly` (11×11; + idle1–4: skrzydła), `generator`, `liche` (+ shoot: kula laski błyska; spin1–4: obrót przy sprinklerze) – `tools/make_core_enemies.py`. The Void (24.11): `red_crystal`, `purple_crystal` (13×15), `blue_crystal` (15×17) (+ idle1–4: unoszą się, iskra biegnie po krawędzi; red: płonące krawędzie, + aim: żarzy się mocniej, shoot: błysk; rysowane środkiem na hitboxie – `sprites.CENTRED`), `voidling` (19×13, width 26; straszny: gniewne oczy, zęby, 4 macki po bokach jak ośmiornica, kontur dookoła; + walk1–2: macki falują), `void_soldier` i `void_beetle` = Toy Soldier i Scrap Beetle „zapamiętane źle” (przemalowane na fioletowo-czarno, poszarpane wiersze, te same pozy; generator czyta pliki z Factory) – `tools/make_void_enemies.py`.

| plik | gdzie | na ekranie | plik (1:4) | jak ma wyglądać |
|---|---|---|---|---|
| `slime_small.png` | Village | 36×36 | 9×9 | Mały zielony glut, błyszczący, prosta buzia. Skacze na gracza. `slime_small_jump.png` = przykucnięty tuż przed skokiem (21.11). |
| `slime_big.png` | Village | 72×72 | 18×18 | Duży zielony glut, w środku widać 2–3 małe gluty (po śmierci się rozpada). `slime_big_jump.png` = przed skokiem (21.11). |
| `shooter.png` | Village | 44×44 | 11×11 | Mały człowieczek z prostą procą/pistoletem, trzyma dystans. |
| `rainbow_slime.png` | Rainbow Fields | 48×48 | 12×12 | Glut z tęczowymi pasami w środku, lekko przezroczysty. |
| `flower_spitter.png` | Rainbow Fields | 46×46 | 12×12 | Kwiat z otwartą „paszczą” w środku, z której pluje nasionami; liście jak nóżki. |
| `rainbow_guard.png` | Rainbow Fields | 60×60 | 15×15 | Strażnik w tęczowej zbroi/hełmie z krótką strzelbą. |
| `gum_goblin.png` | Sugarwood Grove | 52×52 | 13×13 | Goblin z różowej gumy do żucia, nadmuchany balon gumy przy pysku. |
| `candy_shroom.png` | Sugarwood Grove | 48×48 | 12×12 | Grzyb z cukierkowym kapeluszem w kropki (lukier), kręci się w miejscu. |
| `toffee_runner.png` | Sugarwood Grove | 36×36 | 9×9 | Mały brązowy stworek z toffi, smukły, w biegu (rozmazane nóżki). |
| `sugar_caster.png` | Sugarwood Grove | 50×50 | 13×13 | Mag w szacie z cukru/lukru, trzyma cukrową bombę; czasem kryształ cukru. |
| `shroom_guard.png` | Sugarwood Grove | 60×60 | 15×15 | Duży grzyb-strażnik Shroom Mother, różowy z tarczą/hełmem z kapelusza. |
| `toy_soldier.png` | Toy Factory | 40×40 | 10×10 | Ołowiany żołnierzyk z kluczykiem nakręcającym na plecach, karabinek. |
| `portable_factory.png` | Toy Factory | 80×80 | 20×20 | Mała fabryka na nóżkach: komin, taśma, wyrzuca zabawki. |
| `robo-tesla.png` | Toy Factory | 46×46 | 12×12 | Robot z cewką Tesli na głowie, iskry wokół. |
| `robo-bomber.png` | Toy Factory | 46×46 | 12×12 | Robot z moździerzem/wyrzutnią bomb na plecach. |
| `scrap_beetle.png` | Toy Factory | 28×28 | 7×7 | Żuk poskładany ze złomu (śrubki, blacha), zostawia miny. |
| `line_soldier.png` | Toy Factory | 32×32 | 8×8 | Świeży żołnierzyk z taśmy Assembly Line – czerwony, błyszczący lakier. |
| `line_beetle.png` | Toy Factory | 24×24 | 6×6 | Niedokończony żuk z taśmy: brakuje części pancerza, widać druty. |
| `belt_turret.png` | Toy Factory | 48×48 | 12×12 | Ciemnoszara wieżyczka na podstawce jadąca po taśmie (rysowana jako kwadrat). |
| `bomb_crate.png` | Toy Factory | 44×44 | 11×11 | Drewniana skrzynka z napisem FRAGILE i lontem (rysowana jako kwadrat). |
| `frost_wolf.png` | Silverpine Tundra | 60×60 | 15×15 | Biały wilk ze szronem na sierści, lodowe oczy. |
| `ice_shooter.png` | Silverpine Tundra | 52×52 | 13×13 | Postać w futrze z lodową kuszą. |
| `frozen_orb.png` | Silverpine Tundra | 56×56 | 14×14 | Pulsująca kula lodu z kryształkami, lekko świeci. |
| `tundra_watcher.png` | Silverpine Tundra | 70×70 | 18×18 | Wysoka postać w kapturze/wieżyczka obserwacyjna z jednym wielkim okiem. |
| `pixie.png` | Underground Garden | 108×84 | 27×21 | Świecąca kula ze skrzydełkiem (jak pixie z Terrarii). |
| `rainbow_pixie.png` | Underground Garden | 132×84 | 33×21 | Jak pixie, kula zmienia kolory tęczy, dłuższe skrzydło. |
| `poison_skeleton.png` | Underground Garden | 68×64 | 17×16 | Ciemny szkielet ze świecącymi, trującymi plamami, z łukiem (czerwone strzały). |
| `inferno_flower.png` | Underground Garden | 60×60 | 15×15 | Kwiat w kolorach ognia (czerwień/pomarańcz), płatki jak płomienie. |
| `frost_flower.png` | Underground Garden | 60×60 | 15×15 | Kwiat z lodowymi płatkami (biel/błękit). |
| `toxic_flower.png` | Underground Garden | 60×60 | 15×15 | Raflezja: grube ciemnoczerwone płatki w kropki wokół bulgoczącego kwasu. |
| `firefly_queen.png` | Underground Garden | 60×60 | 15×15 | Duży świetlik z koroną, świecący odwłok (rzadka). |
| `skeleton.png` | The Core | 52×52 | 13×13 | Szkielet skręcony metalowymi płytkami, kabel zamiast szyi, czerwone światło w piersi; idzie prosto na gracza. |
| `liche.png` | The Core | 60×60 | 15×15 | Czaszka w ciemnym kapturze, szata z czerwonymi lamówkami, metalowa laska z upiorną kulą. |
| `guard.png` | The Core | 56×56 | 14×14 | Ciężki strażnik Core w pełnej zbroi: czerwony wizjer i lampka na piersi. |
| `fly.png` | The Core | 44×44 | 11×11 | Metalowa mucha z mięsistym odwłokiem w trujące, zielone plamki. |
| `generator.png` | The Core | 60×60 | 15×15 | Metalowa skrzynia z mięsistym, świecącym rdzeniem za ramą, czerwone kable, kapiący klej. |
| `voidling.png` | The Void | 76×52 | 19×13 | Straszna kulka pustki: gniewne świecące oczy, paszcza pełna zębów, 4 macki po bokach (jak ośmiornica), kontur dookoła. |
| `red_crystal.png` | The Void | 52×60 | 13×15 | Czerwony kryształ unoszący się w powietrzu, płonące krawędzie. |
| `purple_crystal.png` | The Void | 52×60 | 13×15 | Fioletowy kryształ, pęknięty (rozpada się na mniejsze). |
| `blue_crystal.png` | The Void | 60×68 | 15×17 | Niebieski, większy kryształ, zimna poświata. |
| `void_soldier.png` | The Void | 48×40 | 12×10 | Toy Soldier „zapamiętany źle” przez Void: większy, fioletowo-czarny, zniekształcony. |
| `void_beetle.png` | The Void | 36×28 | 9×7 | Scrap Beetle w wersji Void: ciemny, fioletowe żyłki. |
| `assembly_machine_1.png` | Toy Factory (boss) | 120×112 | 30×28 | (27.11, `tools/make_assembly_line.py`) Mini wersja rdzenia Assembly Line: lejek, kominek z parą, bulaj, gardziel; lampka zielona. `_idle1`–`_idle4` (para, mruganie lampki) (width 56). |
| `assembly_machine_2.png` | Toy Factory (boss) | 120×112 | 30×28 | (27.11, `tools/make_assembly_line.py`) Mini wersja rdzenia Assembly Line: lejek, kominek z parą, bulaj, gardziel; lampka pomarańczowa + paski ostrzegawcze. `_idle1`–`_idle4` (para, mruganie lampki) (width 56). |
| `assembly_machine_3.png` | Toy Factory (boss) | 120×112 | 30×28 | (27.11, `tools/make_assembly_line.py`) Mini wersja rdzenia Assembly Line: lejek, kominek z parą, bulaj, gardziel; lampka czerwona + więcej pasków. `_idle1`–`_idle4` (para, mruganie lampki) (width 56). |
| `milo_core.png` + `_beat1`, `_beat2`, `_shield` (+ `_beat1/2`), `_stopped`, `_broken` (+ `_beat1/2`) | The Core (boss) | 256×256 | 64×64 | (01.12) ✅ Serce złożone z części silnika (wg obrazka Filipa): ciemna stal i chrom, 3 rury i żebrowany cylinder u góry, sprzęgło, koło zębate, turbo, wał korbowy, gorący bursztynowy zawór (jego światło). `_beat1/2` = uderzenie (gra wybiera z rozmiaru serca), `_shield` = bursztynowa klatka światła póki Milo stoi, `_stopped` = zgaszone, `_broken` = popękane, światło wycieka, iskry. Przy każdym uderzeniu zasysa powietrze (smugi rysuje gra: `core_parts.HeartAir`). Generator: `tools/make_milo.py`. |

Kopie Night Bloom i Voida używają sprite'a bossa (nie trzeba osobnych).

### Bossowie – `combat/bosses/<id>.png`  (pixel art)

Opcjonalnie inne wyglądy faz: `<id>_f2.png`, `<id>_f3.png`… (bez nich gra użyje podstawowego i lekko przebarwi).

| plik | na ekranie | plik (1:4) | jak ma wyglądać |
|---|---|---|---|
| `slime_king.png` | 240×240 | 60×60 | (24.11) Królewski slime w stylu slime'ów Filipa (gładka kopuła, jasny rąbek, jaśniejsza góra, ciemniejszy dół): złota korona z klejnotami na czerwonym płaszczyku z gronostajem (width 104). Pozy: `_walk1`–`_walk3` (podskoki), `_windup` (przyczajenie przed szarżą, oczy zaciśnięte), `_dash` (rozciągnięty, pochylony). `_f2`: ciemniejsza zieleń, korona przekrzywiona; `_f3`: najciemniejsza, gniewne brwi, pęknięta korona (każda poza osobno, np. `slime_king_f2_walk1`). **25.11: fazę 1 Filip przerysował ręcznie (jego pliki są ostateczne)**; `_f2`/`_f3` robi z nich `tools/make_slime_king_phases.py` (przemalowanie + korona/brwi). `tools/make_slime_king.py` = stary generator, nie puszczać na `assets/`. |
| `prism.png` | 160×176 | 40×44 | (25.11) Szklany trójkątny pryzmat (jak Pink Floyd), unosi się: szkło jaśniejsze ku górze i światłu, jasne krawędzie, w środku białe światło rozszczepia się w tęczowy wachlarz, po ścianach przesuwają się tęczowe pasy; kontur ciemnofioletowy, fioletowy cień pod nim. Pozy: `_idle1`–`_idle4` (unoszenie, pasy się przesuwają), `_shoot` (rozbłysk na czubku), `_spin1`–`_spin4` (obrót przy sprinklerze). `_f2`: pęknięcia, z których wycieka tęcza; `_f3`: rozbity na 3 unoszące się kawałki połączone nićmi światła. (02.12, Filip) Na kawałkach F3 leciutkie, poszarpane pęknięcia – `tools/crack_prism.py` (po `make_prism.py`). Rysowany środkiem na hitboxie (`sprites.CENTRED`), width 76 – `tools/make_prism.py`. |
| `shroom_mother.png` | 224×256 | 56×64 | (26.11) Jak Candy Shroom, ale królowa: ogromny czerwono-różowy kapelusz z cieniowanymi białymi kropkami, falbana blaszek, kremowy trzon z łagodną twarzą (oczy, rumieńce, uśmiech), 3 małe grzybki na kapeluszu jak korona; każda część cieniowana po swoim kształcie, kontury w najciemniejszym odcieniu części. Pozy: `_walk1`/`_walk2`, `_leap` (spłaszczona z grymasem: przed skokiem i po wylądowaniu), `_fly` (wyciągnięta, w powietrzu – wzlot i opadanie), bez pozy strzału (strzela w marszu). `_f2` jak faza 1 + `_f2_shield`: cała schowana pod kapeluszem, póki stoją strażnicy; `_f3`: lekko zła – ciemniejsza, krótkie brwi, nadąsana, wokół zarodniki. Każdy obrazek także jako `_left` (patrzy w lewo, światło z tej samej strony) (width 100) – `tools/make_shroom_mother.py`. |
| `frost_golem.png` | 224×240 | 56×60 | (27.11, `tools/make_frost_golem.py`, wg obrazka Filipa) Golem z fasetowanych brył: mała głowa między ogromnymi barkami, szeroka pierś, długie ręce z brył, wielkie pięści przy ziemi, krótkie szeroko rozstawione nogi, kryształowe kolce na barkach, głowie i plecach. Materiał wg fazy: F1 kamień z odrobiną lodu (kolce = kamienne odłamki), `_f2` kamień z lodowymi pęknięciami (świecą) + trochę lodowych ścianek, `_f3` głównie lód z ciemnoniebieskimi pęknięciami. Coraz bardziej zły (F1 żółte oczy, F2 zmarszczone brwi, F3 pomarańczowo-czerwone oczy, para z ust, pochylony). Pozy: `_walk1`–`_walk4`, `_raise` (zamach: pięści nad głową, gdy stoi przed uderzeniem – `stop_move`; ściany, pęknięcie, a w F2/F3 też rząd sopli), `_stomp` (pięści w ziemi + śnieg). Każdy obrazek także jako `_left` (width 100). |
| `assembly_line.png` | 256×208 | 64×52 | (27.11, `tools/make_assembly_line.py`, wg obrazka Filipa) Rdzeń fabryki: fioletowo-różowa metalowa maszyna z miedzianym lejkiem na górze, miedziane kominki z gałkami i stalowe stożki (para), rury do ziemi z lewej, ramię dźwigu z hakiem z prawej, kratka wentylacyjna, bulaj, wskaźnik, panel lampek, miedziana gardziel z szynami na dole. Tylko idle: `_idle1`–`_idle4` (para, lampki, wskazówka, hak, iskry). `_f2`: wgniecenia, pęknięcia, osmalenia, pęknięty bulaj, wyciek pary, czerwone lampki; `_f3`: rozdarta ściana ze świecącym wnętrzem, zgnieciony lejek, złamane ramię, rozbity wskaźnik, iskry, czarny dym. Rysowany od środka, nie obraca się (width 100). Póki stoją maszyny: `assembly_line_field1`–`4` (80×58) – przezroczysta niebieska kopuła nad nim (migocze); w F3 trzęsie się (jakby miał wybuchnąć). |
| `night_bloom.png` | 208×208 | 52×52 | (01.12, `tools/make_night_bloom.py`, wg obrazka Filipa) Nocny lotos na dwóch liściach, pod nimi zwisają cierniste pnącza, iskierki wokół. Fazy: F1 półotwarty (złota torebka nasienna i pręciki), `_f2` w pełni otwarty, świeci, `_f3` ciemniejsze płatki, w środku cierniste „zęby”, `_f4` otwarta paszcza z cierni, grubsze pnącza, róż-fiolet. Od F3 liście ostre, z ząbkami, rozdarciami i dziurami. Pozy: `_idle1`–`_idle4` (płatki oddychają, iskierki), `_walk1`–`_walk4` (w ruchu: kołysze się, liście się przechylają, pnącza się wloką), `_shoot` (płatki szeroko – także w ruchu), `_spin1`–`_spin4` (obrót przy zraszaczu, liście lekko się wahają). Kopie mają tę samą fazę co on; w F3 też rzucają cień (cień słabszy: alpha 150, hard 80). Bez cienia w obrazku (cień rysuje gra – kopie go nie mają); patrzy na nas – nigdy nie odwracany. Rysowany od środka (width 90, kopie też). |
| `mascot.png` | 160×192 | 40×48 | (26.11, zrobione – `tools/make_mascot.py`) Klaun: słodki, ale lekko niepokojący; (27.11) róż + bordo jak podłoga piosenki (trochę jaśniejszy), szczupły, dłuższe ręce. Po końcu piosenki stoi prosto. Pozy: `mascot` / `_sway1` / `_sway2` (kołysanie do rytmu), `_leap` (przykuc przed skokiem i przy lądowaniu), `_fly` (lot, rysowany wyżej na łuku), `_spin1`–`_spin8` (obrót z rękami w bok, gdy kręcą się promienie; kierunek jak promienie). Od taktu 44 rozmazany makijaż: każda poza też jako `mascot_dark…`. Cień osobno: `mascot_shadow.png` (40×8, zostaje na ziemi przy skoku). Hitbox z maski. Bez `_left` (patrzy na nas). |
| `milo.png` + `_walk1`–`_walk4`, `_shoot`; `_f2`, `_f3`, `_f4` (to samo); `_f2_rewind`, `_f4_rewind`, `_fallen`; każdy też `_left` | 80×112 (`_fallen` 128×52) | 20×28 (32×13) | (01.12) ✅ Milo w walce (wg doc'a „Milo – projekt postaci”): brązowe włosy, fioletowa kamizelka z bursztynowymi guzikami, kremowa koszula, ciemne spodenki, bursztynowe oczy. Fazy: coraz bardziej zniszczone ubranie, oczy od bursztynu do czerwieni, F4 stały glitch. dłonie nie machają przy chodzie, `_shoot` = ręka do przodu ze światłem, `_rewind` = glitch podczas cofania czasu, `_fallen` = leży na brzuchu, unosi głowę i wyciąga rękę (otwarta dłoń) do serca (zwrócony w jego stronę). Patrzy na gracza (`look_left` z core_fight). |
| `void_boss.png` + `_idle1`–`_idle4`, `_shoot`; `_f2`, `_f3`, `_f5` (to samo); `_f4` + `_f4_<maska>_idle1–4` (maski: scream, grin, weep, still); `void_boss_interlude1–4`, `_breakup1–12`, `_god1–4`, `_death<1–6>_<1–4>`, `_burst1–8` | 320×320 | 80×80 (ciało 64×64) | (01.12) ✅ Void (wg Filipa): masa pustki pełna gwiazd z jednym wielkim okiem i wijącymi się mackami ze wszystkich stron (pod spodem frędzle cieńszych); idle wolniej (co 15 klatek, F5 szybciej); oddycha spokojnie (całe ciało z tym, co na nim, unosi się i opada). W każdej fazie ma w sobie bossów tej fazy: F1 śluz Slime Kinga i pryzmaty; F2 kapelusze grzybów duże i małe, lodowe kolce, lodowa skorupa, sople, zarodniki; F3 blachy z nitami, manometr, koła zębate, rura z dymem, lampka, skrzynia w żółto-czarne pasy, czapka żołnierzyka, kable z tyłu; F4 (Blady Świat) bardzo blady, bez konturu, w masce teatralnej – 4 rodzaje (krzyczy, szczerzy się podstępnie, płacze, spokojna); kopie mają jedną, prawdziwy inną (co pojawienie się losowo) – w niego strzelasz; F5 wszystko naraz, poszarpany, glitch. Interludium: wisi i mówi, potem rozpad – to, co pochłonął, odpada, glitch – i rozbłyska w ostatnią formę: ogromną, płonącą biało-fioletowo, zniszczoną (dziury z pustką, wyrwa w brzegu), oko-gwiazda, aureola – przez całą końcówkę. Po Twoim strzale pęka coraz bardziej (iskry lecą), potem szybki wybuch z mnóstwem odłamków. Rysowany środkiem, zawsze przodem (bez `_left`), width 120. Generator: `tools/make_void_boss.py`. |

### Podłogi – `combat/floors/<nazwa>.png`

Kafel, który się powtarza (bez szwów), **64×64** pixel art (już 1:4) – gra powiększy go **×4** (na ekranie 256×256) i ułoży. Opcjonalnie `<nazwa>_2.png`, `_3` jako warianty losowane.

| plik | jak ma wyglądać |
|---|---|
| `village.png` | Trawa wioski, jasna zieleń. |
| `rainbow_fields.png` | Łąka z drobnymi kwiatkami, pastelowa. |
| `sugarwood_grove.png` | Różowa ziemia cukierkowego lasu, okruszki cukru. |
| `toy_factory.png` | Metalowa podłoga fabryki, nity, linie bezpieczeństwa. |
| `silverpine_tundra.png` | Śnieg, ślady, gdzieniegdzie lód. |
| `underground_garden.png` | Ciemna ziemia jaskini z mchem. |
| `the_core.png` | Ciemny metal z kablami, czerwone światło. |
| `the_void.png` | Fioletowa „podłoga” Void, lekko przezroczysta. |
| `arena_ice.png` | Arena Frost Golema: śliski lód (faza z lodem). |
| `arena_core.png` | Arena Milo wokół serca (koncentryczne pierścienie). |
| `void_abyss.png` | Otchłań pod wyspami Voida (ciemna, gwiazdy/glitche). Kafel 64×64 jak inne podłogi, warianty `_2`, `_3`. |
| `song_floor.png` | Scena walki z Maskotką (piosenka). |

#### Arena Voida: wyspy i mosty (19.11), też w `combat/floors/`

To **całe obrazki**, nie kafle. Pixel art w skali 1:4 (gra ×4, bez rozciągania – trzymaj się wymiarów z tabeli). Brak pliku = stary wygląd (kółka i paski).

| plik | na ekranie | plik (1:4) | co to |
|---|---|---|---|
| `void_island_middle.png` | koło Ø 840 px | szer. 210 px | środkowa wyspa w największym rozmiarze (F5 i finał) |
| `void_island_middle_small.png` | koło Ø 660 px | szer. 165 px | środkowa wyspa w F1–F4 (bez niej gra pomniejszy dużą – wtedy piksele będą mniejsze) |
| `void_island_outer.png` | koło Ø 440 px | szer. 110 px | 8 zewnętrznych wysp, we wszystkich fazach ten sam rozmiar |
| `void_bridge_short.png` | 287×120 px | 72×30 px | krótki most (6 mostów) |
| `void_bridge_medium.png` | 600×120 px | 150×30 px | średni most (8 mostów) |
| `void_bridge_long.png` | 848×120 px | 212×30 px | długi most (2 mosty, w lewo i w prawo od środka) |
| `void_belt_short/medium/long.png` | ×190 px | ×48 px | F3: szerokie taśmociągi (te same długości); strzałki gra rysuje sama |

**Stan 23.11:** wszystkie powyższe są narysowane (`tools/make_void_arena.py`), razem z wersjami `_pale`. Wyspy są wyższe niż szerokie, bo pod okręgiem rozsypują się w piksele. Rozpad to **osobna warstwa** pod mostami i wyspami: `<wyspa>_crumble.png` + `_crumble_frame2.png` … `_frame10.png` (dla bieli `<wyspa>_pale_crumble…`). Ma ten sam rozmiar i miejsce co obrazek wyspy, a gra pokazuje klatki w pętli co 0,1 s. Same wyspy są statyczne. Mosty to lewitujące płytki bez konturu.

- **Wyspa:** szerokość obrazka = średnica wyspy. Góra obrazka = góra koła, po którym się chodzi. Wszystko, co jest niżej niż koło (skała pod wyspą, widok 3/4), wisi w dół.
- **Most:** rysuj **poziomo** (z lewej na prawą). Gra obraca go w stronę, w którą biegnie; mosty w lewo odbija lustrzanie, więc bok mostu zostaje na dole. Na obu końcach 24 px chowa się pod wyspami.
- Mosty o podobnej długości mają jeden wspólny obrazek (np. 230 i 239 px → `short`), krótszy chowa resztę pod wyspami.
- **Faza Pale:** opcjonalnie `<nazwa>_pale.png`. Bez tego ta faza zostaje przy białych kształtach.

### Przeszkody w walkach – `combat/obstacles/`

Przeszkody w grze mają różne rozmiary (filary 70–150 px, ściany grube 40–50 px i długie 180–640 px, krótkie grube ściany do ~300×85 px). Dlatego na każdy biom jest kilka plików (pixel art 1:4 – gra ×4, bez rozciągania). Ścianę gra układa z całych kawałków (ostatni środek przycina); filar i ściana stoją na dole swojej kolizji i mogą wystawać w górę (3/4):

| plik | na ekranie | plik (1:4) | co to |
|---|---|---|---|
| `<biom>_pillar_small.png` | 70–100 px | 20×20 px | mały filar / kamień |
| `<biom>_pillar_medium.png` | 100–130 px | 28×28 px | średni filar |
| `<biom>_pillar_large.png` | 130–150 px | 36×36 px | duży filar (sam na środku areny) |
| `<biom>_wall_h.png` | grubość ~45 px | 16×12 px | środek ściany poziomej, powtarzalny w poziomie |
| `<biom>_wall_h_end.png` | | 6×12 px | koniec ściany poziomej (lewy; prawy = odbicie) |
| `<biom>_wall_v_top.png` | | 12×6 px | **góra** ściany pionowej (19.11, osobna od dołu; bez niej środek idzie do samej góry) |
| `<biom>_wall_v.png` | grubość ~45 px | 12×16 px | środek ściany pionowej, powtarzalny w pionie |
| `<biom>_wall_v_end.png` | | 12×6 px | **dół** ściany pionowej |
| `<biom>_wall_thick_h.png` | grubość ~85 px | 16×22 px | środek grubej ściany poziomej, powtarzalny (jak `wall_h`) |
| `<biom>_wall_thick_h_end.png` | | 6×22 px | koniec grubej ściany poziomej (lewy; prawy = odbicie) |
| `<biom>_wall_thick_v_top.png`, `_wall_thick_v.png`, `_wall_thick_v_end.png` | grubość ~85 px | 22×6, 22×16, 22×6 px | (opcjonalnie) gruba ściana pionowa: góra + środek + dół; bez nich gra użyje `wall_v` |

Warianty: filary (`<biom>_pillar_medium_2.png`) i środki ścian (`<biom>_wall_h_2.png`, `_wall_v_2`, `_wall_thick_h_2`…) – gra losuje je kawałek po kawałku (filary: po miejscu filaru, 23.11; klawisz T pokazuje każdy wariant filaru, najwyżej 3). **Animacja (23.11):** każdy kawałek przeszkody może mieć klatki `<nazwa>_frame2.png`, `<nazwa>_frame3.png`… – gra pokazuje je w pętli co 0,3 s (np. `the_void_wall_thick_h_frame2.png`). Kształt (nieprzezroczyste piksele) ma być taki sam we wszystkich klatkach – kolizja bierze go z pierwszej. Filary małe i średnie stoją w losowych miejscach i mają losowy rozmiar (19.11), nie lustrzanie. Styl na biom:

| biom | styl |
|---|---|
| `village` | żywopłot |
| `rainbow_fields` | kryształy |
| `sugarwood_grove` | cukierkowe laski/paski |
| `toy_factory` | metalowe bloki |
| `silverpine_tundra` | bałwany / bryły lodu / ośnieżone świerki (filary), zaspy (cienkie), mur z bloków śniegu (grube) – 23.11 |
| `underground_garden` | świecące kwiaty / wielkie grzyby / drzewa jaskiniowe (filary), splątane korzenie (cienkie), stary mur ogrodu z mchem i pnączami (grube); świecące akcenty – 23.11 |
| `the_core` | rury-żyły / komory serca w metalu / kolumny z kabli jak mięśnie (filary), wiązki kabli (cienkie), metalowe panele z kratkami i lampkami (grube); czerwone świecące akcenty – 23.11 |
| `the_void` | planety (filary), galaktyki – pasmo gwiazd ze spiralą na każdym końcu, **animowane** (grube), pasy asteroid (cienkie); bez cienia, delikatna poświata – 23.11 |

### Inne rzeczy w walce – `combat/objects/`

Pixel art 1:4 jak reszta walki (gra ×4). Wymiary wzięte z kodu (22.11). **Gra wczytuje wszystkie poniższe (23.11)**; brak pliku = stary kształt. Pierwsze wersje (23.11) wygenerował `tools/make_combat_objects.py`. Rzeczy, które się ruszają albo migają, rysuj jako osobne pliki – animację robi gra.

| plik | na ekranie | plik (1:4) | co to i jak rysować |
|---|---|---|---|
| `ice_wall.png` | ściana dowolnej wielkości | 16×16 | Lodowa ściana Frost Golema – **powtarzalny kafel** (bez szwów z każdej strony), gra wypełnia nim ścianę. Pęknięta (po 5 trafieniach): `ice_wall_cracked.png`, ten sam rozmiar. |
| `belt.png` | pas 1920×108, 3 pasy | 20×27 | **Sama taśma, bez strzałek**: kawałek powtarzalny w poziomie (żeberka/rolki), z krawędziami u góry i u dołu. Gra układa go na całą szerokość i **przesuwa** w stronę ruchu taśmy. |
| `belt_arrow.png` | ok. 32×48 | 8×12 | **Strzałka osobno**, przezroczyste tło, skierowana **w prawo** (w lewo gra ją odbije). Gra stawia jedną co 80 px i przesuwa razem z taśmą. |
| `belt_arrow_warn.png` | ok. 32×48 | 8×12 | (opcjonalnie) strzałka ostrzegawcza (pomarańczowa) – miga, zanim taśma zmieni kierunek (F3). Bez niej gra przebarwi zwykłą. |
| `belt_nozzle.png` + `_hot.png` | 26×44 | 7×11 | Dysza w bocznej ścianie na początku każdej taśmy (lewa; prawą gra odbije). `_hot` = rozgrzana, chwilę przed strzałem. |
| `belt_vent.png` + `_hot.png` | 52×24 | 13×6 | Kratka w dolnej krawędzi (fazy 2–3, strzela klejem). `_hot` = przed strzałem. |
| `light_seed.png` | Ø 28 | 7×7 (albo 8×8) | Nasiono światła u Night Bloom: mała świecąca kulka/pestka. Pulsujący pierścień dookoła rysuje gra. |
| `void_turret.png` | 52×52 | 13×13 | Wieżyczka wyrastająca z wyspy w F5 Voida: kryształ z okiem **bez źrenicy** (oko na środku pliku, x 6, y 6–7). Wynurzanie (od dołu) i chowanie robi gra. |
| `void_turret_pupil.png` | 8×8 | 2×2 | (23.11) Źrenica – gra przesuwa ją w stronę strzału. |
| `hp_bar.png` + `hp_bar_fill.png`, `_fill_mid`, `_fill_low`, `hp_bar_lost.png` | 46×10 | 23×5 | (23.11) Pasek HP gracza nad jego spritem, **pokazywany ×2** (mniejsze piksele): ramka (bez serduszka) i wypełnienia tej samej wielkości (zielone / żółte poniżej 50% / czerwone poniżej 25%; `lost` = jasna część, która po trafieniu powoli maleje). Wypełnienie stoi w kolumnach 1–21 pliku (gra je przycina). |
| `boss_bar.png` + `boss_bar_fill.png`, `boss_bar_lost.png`, `boss_bar_mark.png` | rozciągany | 24×11 (+ 8×5, 3×11) | (27.11, `tools/make_panels.py`) Pasek HP bossa, **×3**, w stylu panelu wygranej. Ramka w szarościach, gra mnoży ją przez (wyblakły) kolor bossa; 3-slice: końcówki 8 px z ćwiekiem, środek kafel 8 px powtarzany. Wnętrze (wiersze 3–7) wypełniają kafle `_fill` (czerwony) i `_lost` (jasny, opada po trafieniu) – nie barwione. `_mark` = kreska fazy. |
| `win_panel.png` | rozciągany | 32×32 | (27.11, `tools/make_panels.py`) Panel ekranu wygranej i wyniku piosenki, **×3**. Szarości mnożone przez kolor biomu (piosenka: śliwkowo-różowy); 9-slice: rogi 12 px (ozdobny narożnik + ćwiek), krawędzie i środek to kafle 8 px powtarzane (piksele zostają kwadratowe). |
| `effect_<efekt>.png` (slow, weakness, glued, confusion, binded, acid, poison, burn, speed, strength, boost, focus) | 14×14 | 7×7 | (23.11) Ikonki efektów na graczu, w rzędzie nad paskiem HP, ×2; migają, gdy efekt się kończy. Bez pliku = stare kółka. |
| `milo_mine.png` + `_blink.png` | Ø 32 | 8×8 | Mina Milo (Core). `_blink` = druga klatka mrugania (np. zapalona lampka); gra przełącza je coraz szybciej przed wybuchem. |
| `milo_core_veins.png` + `milo_core_veins_up.png`, `milo_core_stand.png` | 256×160 + 256×256, 48×52 | 64×40 + 64×64, 12×13 | (01.12) ✅ Żyły serca Core: nieregularne metalowe żyły z jego kominów w górę poza arenę – wyginają się i miejscami lekko zwężają (nigdy nie grubieją), dwie skręcają się wokół siebie, cienki drut owija wszystkie, tu i ówdzie złączki, środkowa karbowana; `_up` powtarzane do góry (zapętla się). Rysowane NAD graczem (można za nimi chodzić). Podstawka: cienki chromowany pręt z małą stopką (pod sercem). Generator: `tools/make_milo.py`. |
| `void_boss_bestiary.png` (w `combat/bosses/void_boss/`) | 320×320 | 80×80 | (02.12) ✅ Void do Bestiary: sama masa pustki z gwiazdami, macki i oko, bez niczego, co pochłonął (Bestiary bierze `<boss>_bestiary` przed zwykłym sprite'em). Generator: `tools/make_void_boss.py`. |
| `void_shard1.png`–`void_shard3.png` | 32×32 | 8×8 | (01.12) ✅ Świecące odłamki Voida odlatujące po jego wybuchu (gra je wygasza). Generator: `tools/make_void_boss.py`. |
| `milo_memory.png` + `_idle1`–`_idle4` | 44×48 | 11×12 | (24.11) Wspomnienie Milo w walce z Void: półprzezroczysty duszek-kula z oczami, unosi się (pierścień gotowości rysuje gra). |
| `void_hand.png` | 64×48 | 16×12 | (24.11) Pocisk Voida wytrącający broń: czarna dłoń z pazurami, fioletowa krawędź, sięga w prawo (gra obraca ją w stronę lotu). Wytrącona broń leży jako ikona twojej broni z ekwipunku. |

**Nie trzeba rysować:**
- `lost_weapon` – zamiast osobnego obrazka gra może pokazać ikonę wytrąconej broni z ekwipunku (ikony już są). Podepnę to.
- `lantern` (lampion Night Bloom) i `disarm_shot` (pocisk Voida wytrącający broń) to **pociski**, a pociski mają obrazki i nie podlegają zasadzie ×4. Lampion używa teraz `flower_orange`. Jeśli chcesz osobny: lampion ok. 36×36, pocisk Voida ok. 40×40 na ekranie.
- `crate` – skrzynki-osłony są wyłączone od 11.11 (`COVER_CHANCE = 0` w `rooms.py`).

**Pociski:** wszystkie typy pocisków mają już obrazki (`combat/projectiles/`) – nic nie brakuje. Wybuchy (boom, nova_boom, frost_boom) i zap też są.

## MAPA – `assets/img/map/`  (styl rysowany)

Kafel mapy na ekranie ≈ 83×83 px (1080p). Rysuj **128×128** (gra zmniejszy z wygładzaniem).

### Gracz – `map/player/`  (rysowany, 8 kierunków)

Plik **128×128**, postać ok. 80–90 px wysokości, stopy przy dolnej krawędzi. Pliki: `n.png`, `ne.png`, `e.png`, `se.png`, `s.png`, `sw.png`, `w.png`, `nw.png`. Opcjonalnie klatki chodu `<kierunek>_1.png`, `_2.png`.

### Kafle – `map/tiles/<biom>/<kafel>.png`  (128×128)

Tylko kafle, które naprawdę występują w danym biomie (sprawdzone na wygenerowanej mapie). Kafle ziemi bez przezroczystości; obiekty (drzewo, skała, studnia…) mogą mieć przezroczyste tło – gra położy je na trawie/podłodze. Pale World: gra sama odbarwi zwykłe kafle (nie trzeba osobnych).

| kafel | co to |
|---|---|
| `grass` | ziemia/trawa (podstawowy kafel, powinien się dobrze powtarzać) |
| `path` | ścieżka |
| `floor` | podłoga w budynkach i obozach |
| `flowers` | kwiaty |
| `dead_flowers` | zwiędłe kwiaty |
| `bridge` | most (deski) |
| `gate` | przejście zamknięte do pokonania bossa (bariera) |
| `tree` | drzewo (widziane z góry/z ukosa, może wystawać ponad kafel) |
| `rock` | skała |
| `wall` | ściana (jaskinia / fabryka / ruiny) |
| `fence` | płotek |
| `house` | ściana/dach domu (powtarzalny kawałek) |
| `door` | drzwi |
| `water` | woda (już jest assets/img/map/water.png) |
| `well` | studnia |
| `campfire` | ognisko |
| `cliff` | klif – granica między biomami |
| `mountain` | lita skała poza biomami |
| `metal_floor` | metalowa podłoga |
| `conveyor_right` | taśmociąg w prawo |
| `conveyor_left` | taśmociąg w lewo |
| `conveyor_up` | taśmociąg w górę |
| `conveyor_down` | taśmociąg w dół |
| `machine` | maszyna 1×1 |
| `cable` | świecący kabel na podłodze |
| `gold_cable` | złoty kabel (sekret Core) |
| `pipe` | rura |
| `crate` | skrzynka |
| `pale_stone` | bezbarwny kamień ołtarza (Pale Orb) |
| `glitch_stone` | glitchowy kamień Pale World |

Każdy biom ma **własny komplet** kafli w swoim folderze (np. `map/tiles/sugarwood_grove/tree.png`). Brakujący kafel w biomie = gra użyje kafla z `village`, a jak i tam go nie ma – koloru jak teraz.

**Warianty:** częste kafle mają kilka wersji (`grass.png`, `grass_2.png`, …) – gra losuje je po pozycji, żeby mapa nie była w kratkę. Warianty mają być podobne (ten sam kolor i jasność), różnić się szczegółami (kępka, kamyk, pęknięcie). Wystarczy narysować pierwszy – reszta opcjonalna.

**Pod spodem:** „pełny kafel” = rysujesz cały kwadrat bez przezroczystości. Kafel z podanym podłożem (np. drzewo → `grass`) rysujesz na przezroczystym tle – gra najpierw położy pod nim to podłoże z tego samego biomu (drzewo w Village stoi na trawie z Village, w Tundrze na śniegu). Drzewa i skały mogą wystawać poza kafel w górę.

#### village – `map/tiles/village/`

Ciepła, zwykła wieś: soczysta zieleń, drewno, czerwone dachy. Punkt odniesienia dla reszty.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Soczysta zielona trawa, kilka źdźbeł i drobnych plamek (kafel podstawowy – musi się ładnie powtarzać). |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Liściaste drzewo z okrągłą koroną, widziane z góry/ukosa, cień pod spodem. |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Niebieska woda stawu, lekkie fale (gra ma już water.png – możesz go zastąpić). |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Ubita brązowa ścieżka z kamyczkami. |
| `cliff.png` | pełny kafel | `cliff.png`, `cliff_2.png` | Kamienny klif / skarpa – granica biomu, szare skały z trawą na górze. |
| `fence.png` | `grass` (przezroczyste tło) | – | Drewniany płotek (sztachety), kafel łączy się w poziomie i pionie. |
| `house.png` | pełny kafel | – | Kawałek ściany/dachu domu (czerwone dachówki) – zapas, gdy budynek nie ma własnego sprite'a. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Deski podłogi w domach i stodole. |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Kolorowe kwiatki (różowe, żółte, białe) – trawa pod spodem jest z grass. |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Szary głaz. |
| `gate.png` | `path` (przezroczyste tło) | – | Brama/bariera przed bossem – świecąca biała zapora (zniknie po wygranej). |
| `door.png` | pełny kafel | – | Drewniane drzwi. |
| `bridge.png` | `water` (przezroczyste tło) | – | Drewniany mostek z desek nad wodą. |
| `crate.png` | `floor` (przezroczyste tło) | – | Drewniana skrzynka. |
| `well.png` | `grass` (przezroczyste tło) | – | Kamienna studnia z daszkiem i wiadrem. |

#### rainbow_fields – `map/tiles/rainbow_fields/`

Pastelowa łąka pełna kwiatów, jaśniej i weselej niż wioska; tęczowe akcenty.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Jasnozielona, pastelowa trawa, delikatniejsza niż w wiosce. |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Gęste kwiaty w różnych kolorach (róż, fiolet, żółty, błękit) – dużo, to biom kwiatów. |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Okrągłe drzewko o jasnej koronie, może z kwiatami. |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Jasna, piaskowa ścieżka. |
| `cliff.png` | pełny kafel | `cliff.png`, `cliff_2.png` | Klif z jasnego kamienia porośnięty kwiatami. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Biały marmur (pawilon bossa, ruiny). |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Jasny kamień, czasem z tęczowym połyskiem. |
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Ściany ruin z białego kamienia porośnięte kwiatami. |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Jasnoniebieska woda. |
| `dead_flowers.png` | `grass` (przezroczyste tło) | `dead_flowers.png`, `dead_flowers_2.png` | Szare, zwiędłe kwiaty (wokół kapliczki – coś je wysysa). |
| `gate.png` | `path` (przezroczyste tło) | – | Bariera przed bossem (jak w wiosce, w kolorach tęczy). |

#### sugarwood_grove – `map/tiles/sugarwood_grove/`

Cukierkowy las: różowa ziemia, drzewa jak lizaki i lukier, czekolada zamiast wody.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Drzewo-lizak / drzewo z waty cukrowej, czerwono-białe paski na pniu. |
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Różowa „ziemia” z okruszkami cukru i posypką. |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Rzeka płynnej czekolady (brązowa, błyszcząca). |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Ścieżka z jasnego, kremowego lukru lub kostki z herbatników. |
| `cliff.png` | pełny kafel | `cliff.png`, `cliff_2.png` | Klif z ciasta / czekolady, warstwy jak w torcie. |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Cukrowe kwiatki (żółte, jak cukierki). |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Podłoga z herbatników / wafli. |
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Ściana z piernika z lukrowymi zdobieniami (forteca bossa, ruina sklepu). |
| `fence.png` | `grass` (przezroczyste tło) | – | Płotek z lasek cukrowych (biało-czerwony). |
| `house.png` | pełny kafel | – | Ściana piernikowej chatki (zapas). |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Różowa skała z cukru / kamień z karmelu. |
| `gate.png` | `path` (przezroczyste tło) | – | Bariera przed bossem (różowa). |
| `door.png` | pełny kafel | – | Drzwi z czekolady. |

#### silverpine_tundra – `map/tiles/silverpine_tundra/`

Zimno: śnieg, srebrne świerki, lód, szare kamienie, ciepłe światło ognisk.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Śnieg, biały z niebieskawymi cieniami, gdzieniegdzie ślady. |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Ciemnozielony świerk przysypany śniegiem. |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Lód / zamarznięta woda (jasnoniebieski, pęknięcia). |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Wydeptana ścieżka w śniegu (szaroniebieska). |
| `cliff.png` | pełny kafel | `cliff.png`, `cliff_2.png` | Szare skały z czapą śniegu. |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Szary kamień ze śniegiem. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Deski chatki / ubity śnieg w obozie. |
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Ściany lodowej fortecy (bloki lodu). |
| `house.png` | pełny kafel | – | Ściana drewnianej chatki ze śniegiem na dachu (zapas). |
| `gate.png` | `path` (przezroczyste tło) | – | Bariera przed bossem (lodowa). |
| `bridge.png` | `water` (przezroczyste tło) | – | Drewniany most nad fosą fortecy. |
| `door.png` | pełny kafel | – | Drzwi chatki, oszronione. |
| `campfire.png` | `grass` (przezroczyste tło) | – | Ognisko w kręgu kamieni – ciepłe światło na tle śniegu. |

#### toy_factory – `map/tiles/toy_factory/`

Podziemna fabryka zabawek: szary metal, nity, żółto-czarne pasy, taśmociągi.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Ciemnoszara ściana fabryki, nity, rury. |
| `metal_floor.png` | pełny kafel | `metal_floor.png`, `metal_floor_2.png`, `metal_floor_3.png` | Metalowa podłoga hal (blacha ryflowana) – tu są walki. |
| `machine.png` | `metal_floor` (przezroczyste tło) | – | Maszyna 1×1 (prasa, panel z kontrolkami). |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Gładka podłoga pokoi (socjalny, magazyn). |
| `crate.png` | `metal_floor` (przezroczyste tło) | – | Skrzynka z zabawkami. |
| `conveyor_up.png` | pełny kafel | – | Taśmociąg – strzałki/rolki w górę. |
| `conveyor_down.png` | pełny kafel | – | Taśmociąg – w dół. |
| `conveyor_right.png` | pełny kafel | – | Taśmociąg – w prawo. |
| `conveyor_left.png` | pełny kafel | – | Taśmociąg – w lewo (wystarczy 1 taśmociąg, gra może obracać – ale 4 osobne wyglądają lepiej przy świetle z góry). |
| `gate.png` | `floor` (przezroczyste tło) | – | Bariera przed bossem (żółto-czarne pasy). |

#### underground_garden – `map/tiles/underground_garden/`

Ogromna jaskinia zarośnięta roślinami: ciemna zieleń, świecące grzyby (miętowa poświata), korzenie.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Ściana jaskini – ciemna skała z mchem i korzeniami. |
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Ciemnozielony mech na ziemi jaskini. |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Wielki świecący grzyb albo gruby korzeń (jasna zieleń) – drzewa tej jaskini. |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Świecące grzybki / kwiaty (miętowa poświata). |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Ciemna, spokojna woda podziemnego jeziora. |
| `dead_flowers.png` | `grass` (przezroczyste tło) | `dead_flowers.png`, `dead_flowers_2.png` | Zwiędłe, fioletowo-szare rośliny. |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Omszały kamień. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Kamienne płyty (świątynia, szklarnia, obozy). |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Wydeptana ścieżka w mchu. |
| `fence.png` | `grass` (przezroczyste tło) | – | Stary płotek oplątany pnączami (plac zabaw). |
| `house.png` | pełny kafel | – | Ściana chatki ogrodnika z pnączami (zapas). |
| `well.png` | `grass` (przezroczyste tło) | – | Stara studnia w jaskini. |
| `gate.png` | `path` (przezroczyste tło) | – | Bariera przed bossem (zielona poświata). |
| `bridge.png` | `water` (przezroczyste tło) | – | Kładka z desek nad wodą. |
| `machine.png` | `floor` (przezroczyste tło) | – | Porzucona maszyna (zabłąkana z Factory). |
| `door.png` | pełny kafel | – | Drzwi chatki ogrodnika. |

#### the_core – `map/tiles/the_core/`

Mechaniczne serce: ciemny fioletowo-szary metal, czerwone świecące kable, rury, para.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `wall.png` | pełny kafel | `wall.png`, `wall_2.png`, `wall_3.png` | Bardzo ciemna ściana z metalu, czerwone lampki. |
| `metal_floor.png` | pełny kafel | `metal_floor.png`, `metal_floor_2.png`, `metal_floor_3.png` | Ciemny fioletowo-szary metal – podłoga hal (walki). |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Płyty podłogi pokoi Core. |
| `cable.png` | `metal_floor` (przezroczyste tło) | `cable.png`, `cable_2.png` | Świecący czerwony kabel na podłodze (puls). |
| `gold_cable.png` | `metal_floor` (przezroczyste tło) | – | Złoty kabel – ten sam co cable, ale złoty (prowadzi do sekretu). |
| `pipe.png` | `metal_floor` (przezroczyste tło) | – | Gruba rura z parą (łączy się w poziomie i pionie). |
| `machine.png` | `metal_floor` (przezroczyste tło) | – | Maszyna Core (serwer, generator 1×1). |
| `crate.png` | `metal_floor` (przezroczyste tło) | – | Metalowa skrzynia z częściami. |

#### the_void – `map/tiles/the_void/`

Pustka: prawie czarny fiolet, wszystko jak zapamiętane źle – kolory przygaszone, lekko świecące krawędzie.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | „Podłoga” Void: ciemny fiolet z ledwo widocznymi glitchami / gwiazdkami. |
| `water.png` | pełny kafel | `water.png`, `water_2.png` | Szczeliny między wyspami – prawie czarne, głębia (mapa = labirynt, ma być widać przez nie, ale nie przejść). |
| `dead_flowers.png` | `grass` (przezroczyste tło) | `dead_flowers.png`, `dead_flowers_2.png` | Martwe kwiaty w szarym fiolecie. |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Fioletowe świecące kwiaty. |
| `bridge.png` | `water` (przezroczyste tło) | – | Mostek między wyspami, fioletowy, jakby z kryształu/światła. |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Fioletowe drzewo-kryształ, jasne (jedyne jasne rzeczy w Void). |
| `rock.png` | `grass` (przezroczyste tło) | `rock.png`, `rock_2.png`, `rock_3.png` | Fioletowy kamień. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Płyty kapliczki Void (obóz w połowie drogi). |

#### lunapark – `map/tiles/lunapark/`

Pastelowy lunapark: róż, krem, biel, niebieskie i żółte akcenty, wesoło ale trochę opuszczony.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `grass.png` | pełny kafel | `grass.png`, `grass_2.png`, `grass_3.png`, `grass_4.png` | Pastelowo-różowa trawa / sztuczna murawa. |
| `fence.png` | `grass` (przezroczyste tło) | – | Biały płotek lunaparku. |
| `path.png` | pełny kafel | `path.png`, `path_2.png`, `path_3.png` | Kremowa kostka brukowa. |
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Deski (w namiocie Maskotki). |
| `flowers.png` | `grass` (przezroczyste tło) | `flowers.png`, `flowers_2.png`, `flowers_3.png` | Różowe kwiaty w donicach / rabatach. |
| `tree.png` | `grass` (przezroczyste tło) | `tree.png`, `tree_2.png`, `tree_3.png` | Przystrzyżone, okrągłe drzewko (miętowe). |
| `crate.png` | `grass` (przezroczyste tło) | – | Drewniana skrzynka z balonami / nagrodami. |

#### hash – `map/tiles/hash/`

### – dno labiryntu Pale World (folder `hash`, bo biom nazywa się „###”). Prawie czarno, bez koloru, cisza. Pod podłogą śpi serce Core – czerwone światło pulsujące na podłodze rysuje gra, nie kafel.

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `floor.png` | pełny kafel | `floor.png`, `floor_2.png`, `floor_3.png` | Prawie czarna podłoga (gładki kamień / pustka), ledwo widoczne pęknięcia; bardzo ciemny szary, bez koloru. |
| `mountain.png` | pełny kafel | `mountain.png`, `mountain_2.png` | Lita czerń dookoła sali – ma wyglądać jak brak świata, nie jak skała. |
| `glitch_stone.png` | pełny kafel | – | Glitch stone – zepsuty kamień przejścia (ten sam co w Pale World), w ### ciemniejszy. |

#### outside – `map/tiles/outside/`

Teren poza biomami (nie do przejścia).

| plik | pod spodem | warianty | jak ma wyglądać |
|---|---|---|---|
| `mountain.png` | pełny kafel | `mountain.png`, `mountain_2.png` | Lita ciemna skała – wszystko poza biomami (i lita skała w cellar). Jeden plik dla całej gry; opcjonalnie wersja na biom w jego folderze. |


### Duże obiekty (jeden sprite na całość) – `map/objects/<nazwa>.png`

Rozmiar = dokładnie tyle pikseli, ile podano (podstawa). Mogą wystawać w górę (perspektywa) – wtedy dorysuj ponad, gra wyrówna do dołu.

| plik | rozmiar pliku | jak ma wyglądać |
|---|---|---|
| `antenna.png` | 384×512 px | Antena radiowa Hala (Tundra) – maszt ze skrzynką; ewentualnie antenna_fixed.png po naprawie. |
| `radio_antenna.png` | 128×256 px | Mała antena na chatce radiowej Hala. |
| `flower_tower.png` | 640×512 px | Wieża/stos kwiatów Sunny (Rainbow Fields). |
| `ferris_wheel.png` | 1920×1920 px | Diabelski młyn w lunaparku (widziany z ukosa). |
| `carousel.png` | 1664×1664 px | Karuzela w lunaparku (okrągła, z koniami). |
| `big_tent.png` | 2688×1408 px | Wielki namiot cyrkowy Maskotki w lunaparku (z wejściem na dole). |
| `booth.png` | 384×384 px | Budka z grą w lunaparku (koło Lucky'ego). |
| `the_core.png` | 640×896 px | Obiekt Core w komnacie Core (świecący, czerwony). |
| `pale_altar.png` | 640×384 px | Bezbarwny ołtarz Pale Orb w Garden. |
| `control_desk.png` | 896×128 px | Pulpit sterowniczy w Core. |
| `sigil_shrine.png` | 256×256 px | Kapliczka sigila: krąg kamieni, piedestał, świeci (Garden; kolor sigila nakłada gra). |
| `portal_open.png` | 128×128 px | Portal/zejście (otwarty, fioletowy). |
| `portal_sealed.png` | 128×128 px | Portal zamknięty (szary). |
| `gold_pile.png` | 128×128 px | Kupka złota do podniesienia. |
| `item_spot.png` | 128×128 px | Podkładka pod przedmiot leżący na ziemi (ikonę przedmiotu dorysuje gra). |
| `quest_mark.png` | 48×48 px | Znacznik questa nad NPC (wykrzyknik). |
| `marble_pillar.png` | 128×128 px | Rainbow Fields: biała marmurowa kolumna otwartego pawilonu bossa (Prism) – 8 sztuk w kręgu. |
| `slide.png` | 128×256 px | (dekoracja) zjeżdżalnia na zarośniętym placu zabaw (Garden), jaskrawa farba pod mchem. |
| `lamp_post.png` | 128×128 px | (dekoracja) stara latarnia przy ścieżce (lamp_path); może wystawać w górę. |
| `picnic_blanket.png` | 768×512 px | (dekoracja) koc piknikowy w kratkę z koszykiem i talerzami (picnic_spot). |
| `pier.png` | 128×512 px | (dekoracja) drewniany pomost nad wodą (sunken_pier, hook_pond – tam 256×256 px). |
| `ice_hole.png` | 128×128 px | (dekoracja) przerębel z wędką Olivera (ice_fishing_camp). |
| `stone_shrine.png` | 384×384 px | (dekoracja) kamienna kapliczka w kręgu kwiatów (flower_shrine) / blok w korzeniach (root_shrine: też 384×384 px). |

### Budynki – `map/buildings/<nazwa>.png`  (jeden sprite na budynek)

**Decyzja (13.11): „dach znika”.** Budynek z zewnątrz = jeden sprite (ściany + dach) położony na kaflach. Środek zostaje z kafli (podłoga, NPC, przedmioty, boss). Gdy gracz wejdzie przez drzwi, sprite płynnie robi się przezroczysty; po wyjściu wraca.

- rozmiar pliku = podany w tabeli (dach/komin/wieże mogą wystawać w górę – gra wyrówna do dołu),
- drzwi / bramy rysuj tam, gdzie w prefabie jest wejście,
- „WCHODZI SIĘ” = ma środek, reszta (małe domy i chatki) to pełne bryły, do których się nie wchodzi – zwykły sprite,
- opcjonalnie `<nazwa>_floor.png` – ładniejsza podłoga środka.

| plik | rozmiar pliku | jak ma wyglądać |
|---|---|---|
| `village_house.png` | 512×384 px / 384×256 px / 512×256 px | Domy w wiosce startowej (kilka rozmiarów – możesz dać village_house_4x3.png itd.). |
| `angler_shack.png` | 512×256 px | Chatka Anglera przy stawie. |
| `forest_cabin.png` | 384×256 px | Chatka w lesie. |
| `frozen_cabin.png` | 640×256 px | Zamarznięta chatka (Tundra). |
| `gardener_hut.png` | 640×256 px | Chatka ogrodnika (Garden). |
| `gingerbread_hut.png` | 384×384 px | Piernikowa chatka Gusa (Sugarwood). |
| `radio_hut.png` | 896×384 px | Chatka radiowa Hala (Tundra). |
| `boss_barn.png` | 1152×1024 px | WCHODZI SIĘ (dach znika). Village: stara stodoła bossa (Slime King), siano i 2 skrzynki w środku, drzwi przód i tył. |
| `boss_gingerbread_fortress.png` | 1664×1408 px | WCHODZI SIĘ. Sugarwood: piernikowa forteca z wieżami z lasek cukrowych w rogach; w środku mała piernikowa kaplica bossa (640×640 px) – może być osobno: boss_gingerbread_chapel.png. |
| `boss_ice_fortress.png` | 1408×1152 px | WCHODZI SIĘ. Tundra: lodowa forteca, bramy góra i dół (fosa i mosty zostają z kafli). |
| `boss_sunken_temple.png` | 1408×1408 px | WCHODZI SIĘ. Garden: zatopiona świątynia oplątana korzeniami, świecące grzyby, sadzawki; wejścia z lewej i prawej. |
| `greenhouse.png` | 1408×896 px | WCHODZI SIĘ. Garden: szklarnia, szklany dach przebity przez rośliny; drzwi na dole. |
| `wren_tent.png` | 640×384 px | WCHODZI SIĘ. Garden: namiot Wren, lampa, kartki przypięte do korzeni; wejście na dole. |

### NPC – `map/npcs/<id>.png`  (rysowany, 128×128, przodem)

| plik | kto |
|---|---|
| `milo.png` | Milo (we wszystkich miejscach ten sam sprite; wersja „scary” opcjonalnie milo_scary.png). |
| `angler.png` | Angler – stary rybak, wędka, kapelusz. |
| `bramble.png` | Mayor Bramble – burmistrz wioski. |
| `dot.png` | Dot – kobieta z wioski (memory). |
| `wanderer.png` | Wanderer – wędrowiec. |
| `sunny.png` | Sunny – dziewczyna przy wieży kwiatów. |
| `gus.png` | Gus – cukiernik z piernikowej chatki. |
| `hal.png` | Hal – radiowiec w Tundrze. |
| `foreman.png` | Foreman – brygadzista z Factory (kask). |
| `oliver.png` | Oliver – rybak z przerębla. |
| `wren.png` | Wren – badaczka z notesem. |
| `gardener.png` | Gardener – ogrodnik w Garden. |
| `lucky.png` | Lucky – NPC od koła fortuny w lunaparku. |
| `ferris.png` | Ferris – kurier z wielkim plecakiem. |
| `shopkeeper.png` | (opcjonalnie) sklepikarz na mapie, jeśli kiedyś się pojawi. |

### Bossowie na mapie – `map/bosses/<id>.png`  (rysowany, 128×128; stoją przy swoich bramach)

`slime_king.png`, `prism.png`, `shroom_mother.png`, `frost_golem.png`, `assembly_line.png`, `night_bloom.png`, `mascot.png`, `milo.png`, `void_boss.png`

### Bestiary

Obrazki do Bestiary: `assets/img/bestiary/<id>.png` (już działa). Gdy ich nie ma, podepnę sprite z `combat/enemies` / `combat/bosses`.
