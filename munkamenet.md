# Munkamenet-napló — eSIM kalauz

> Fordított időrend: a **legújabb bejegyzés legfelül**. A stabil kiindulópont a
> `kezdes.md`; ide a munkamenetek konkrét, változó részletei (javítások, módosított
> fájlok, ellenőrzések, nyitott feladatok) kerülnek. A `[LEZÁRVA]` feladatok készen
> vannak; a nyitottak a „Nyitott feladatok" alatt.

---

## 2026-12-11

### Feladat: teljes audit + javítás (nagy brief), egy menetben
Feri döntései: §11 (repo-láthatóság/hosting) és backend **napolva**; teszt-tooling
a meglévő harness bővítése; most egyben megy, de a fázisos rend a jövőre marad.

### Fázis 1 – kritikus JS-hibák (mind LEZÁRVA, böngészőben tesztelve)
- Listener-halmozódás: `device-picker.js` `.oninput` (nem addEventListener) → 6
  nyelvváltás után is **1** keresőhívás/input (mérve).
- URL-param allowlist (`app.js` `readParam`): `?os=banana` → `ios/qr/modern`, az
  URL is tisztára íródik, nincs üres útmutató (tesztelve).
- Delivery auto-továbblépés megszüntetve (`delivery-picker.js` `setLinkAvailable`
  nem hív `onSelect`-et; `app.js` `updateContent` a hatékony módot setLinkAvailable
  UTÁN olvassa) → legacy-re váltva a delivery panelen marad (tesztelve).
- `applyDetection` átadja `onModelPick`/`onModelNoMatch`-et.
- `updateContent` load-hiba fallback (rossz OS → default, nincs blank).
- Fallback-jelzés a statikus UI-stringekre is kiterjed (`uiFallbackSeen`).

### Fázis 2 – tartalom (LEZÁRVA)
- **iOS manuális APN eltávolítva**: SVG-ből a mező + tap-point, `ios.json` tap-point,
  4 nyelvű body (az APN-mondat nélkül); screenshot igazolja (2 mező). APN-t a
  hibaelhárító `ts/apn.svg` kezeli külön, ha kell.
- **Roaming időzítés-figyelmeztetés** (a megadott HU + en/sr/hr) az 5 OS roaming
  lépésénél; mobil screenshot: teljesen megjelenik, „Következő" látszik.
- **Ismeretlen készülék** semleges cím + „nincs a listán ≠ nem támogatott" +
  EID≠régiós/szolgáltatói garancia (4 nyelv).
- **Forrás-őszinteség**: `compat.disclaimer` és `guide.verified` már nem „csak
  hivatalos gyártói", hanem gyártói+szolgáltatói+közösségi / hivatalos+megbízható.
- **us-samsung** jegyzet nem kategorikus (US S21/Note20 kapott eSIM-et firmware-rel);
  **státusz nem változott** (marad region).
- **iOS QR hosszú-nyomás**: mely appokban működik (Mail/Fotók/Safari) + Kamera-fallback.
- §2.6 profil-törlés: a meglévő figyelmeztetések már biztonságosan kommunikálnak
  (csak biztosat, aktívat ne) — a §13 „ne zsúfolj" elve miatt nem bővítettem.

### Fázis 3/8 – hibaelhárító (LEZÁRVA)
- Gráf-integritás ellenőrizve (data-audit): nincs lógó hivatkozás/zsákutca/
  elérhetetlen; minden kérdés yes/no, minden fix solved/notsolved.
- **`troubleshoot.js` load-hibakezelés** hozzáadva (törött/hiányzó JSON →
  használható üzenet + support gomb, nem üres képernyő) + `ui.ts.load-error` (4 nyelv).
- Support-levél tartalmazza a készülék(család)ot és a hibaelhárítási lépéseket.

### Fázis 5 – tesztek (LEZÁRVA)
- Playwright nincs beállítva → **`tools/data-audit.py`** (logikai teszt): 4-nyelv
  paritás, placeholder-egyezés, katalógus kód-feloldás, hibaelhárító-gráf,
  struktúra↔string + SVG data-key lefedettség. CI-barát (exit≠0 hibánál). **Zöld.**

### Módosított fájlok
- `js/app.js`, `js/device-picker.js`, `js/delivery-picker.js`, `js/troubleshoot.js`,
  `index.html` (?v=70), `assets/illustrations/ios/step-enter-manually.svg`,
  `content/structure/ios.json`, `content/strings/{hu,en,sr,hr}.json`,
  **új:** `tools/data-audit.py`, `docs/STATUS.md`, `munkamenet.md`.

### Ellenőrzések + eredmény
- flow-audit hu/en/sr/hr = **0** (többször); `data-audit.py` = **pass**;
  `node --check` minden JS = OK; böngésző-funkció: param-validálás, no-auto-advance,
  1 listener, APN-mentes manuális képernyő, roaming-figyelmeztetés mobilon,
  ismeretlen semleges cím. Paritás: ui 97 / steps 275.

### Napolva / nem ebben a menetben
- **§11 biztonság** (repo priváttá, hosting, history titok-szken, backend) — Feri
  elnapolta. Megjegyzés: a privát repo úgysem rejti el a kiszolgált frontendet.
- §9 Android Quick Link modellenkénti feltételessége + Samsung dual-SIM árnyalás:
  jelenleg a Quick Link kártya „Android 10+"-t jelez; modellenkénti képesség-DB
  nélkül nem teszek kategorikus állítást — a QR/manuális mindig elérhető alternatíva.
- UX/a11y (§13): a változott képernyőket ellenőriztem; teljes a11y-körüljárás és
  **valós eszközös teszt** külön kör (lásd jelentés).

### Következő
- Igény szerint: §9 finomhangolás, teljes a11y-audit, és a §11 ha Feri előveszi.

---

## 2026-11-26

### Feladat: modellkódok – szálkák (a 3. adag maradéka)
Feri: „1" = a maradék szálkák kódja, megbízható forrásból, egyesével.

### Elvégzett
- **[LEZÁRVA] +19 ellenőrzött kód / 9 modell:**
  - Samsung **S26 FE** `SM-S741B`, **XCover7 Pro** `SM-G766B` (+ `/DS`) —
    samsung_global_en.md + GSMchoice/Samsung UK.
  - Fairphone **5** `FP5`, **4** `FP4` — Fairphone support/EU energy label +
    LineageOS (a literális modellszám).
  - Nokia **XR21** `TA-1486`, **X30** `TA-1443`/`TA-1450`, **G60 5G**
    `TA-1475/1479/1481/1490` — HMD Declaration of Conformity + Wikipedia + DeviceAtlas.
  - Xiaomi **17 Ultra** `2512BPNDAG` (+ `25128PNA1G`) — GSMArena/FCC/IMEI (globál „G").
  - Motorola **Moto G Stylus 5G** `XT2419-1/-2/-3/V` — ARYKTECH (2024-es variáns).
- `lastVerifiedDate` → 2026-11-26. **Lefedettség: 204/250 modell.**
- Ellenőrzés: minden kód 1 találat/modell; diff csak `aliases` + dátum. ✔

### Végleg kihagyva (nem ellenőrizhető megbízhatóan / nincs értelmes kód)
- **Motorola Razr (2025)** base – a forrás nem adja a nevet.
- **Oppo Find X3** – globálisan nem volt vanilla változat (csak Pro/Neo/Lite).
- **Honor Magic8 Pro Air** – túl új, nincs megerősített kód.
- **Asus ROG Phone 9 / 9 Pro** – megosztott, nem megkülönböztethető `AI2501` alap.
- **TCL 50 5G / 50 Pro NxtPaper / 60 XE NxtPaper** – a talált kód (T702D) más modell.
- **Oppo „A-series / Lite (most)"** – nem egyetlen modell, hanem kategória (esim=no).
- Mind működik **név szerint**; kód akkor kerül be, ha valós ügyfél jelzi.

### Következő
- A kód-feladat gyakorlatilag lezárva (204/250, a maradék niche/nem azonosítható).
- Hátra: a **support-projekt** integráció (`telemeteor-support`) – elnapolva.

---

## 2026-11-22

### Feladat: modellkódok – 3. adag (más márkák)
Feri választása: „1" = más márkák kódjai. 119 kód nélküli androidos modell volt.
Ez a **3a rész** (a MobileModels globál fájljaival lefedhető márkák).

### Elvégzett
- **[LEZÁRVA] +115 ellenőrzött GLOBAL kód / 72 modell** (`catalog.json` `aliases`):
  OnePlus (`CPH…`), Oppo Find/Reno (`CPH…`), Honor (`BVL-N49` stb.), Huawei
  (`ANA-NX9` stb.), Sony Xperia (`XQ-xx54` + APAC `xx72`), Nothing (`A024` stb.),
  Vivo (`V2…`), Asus Zenfone 12 Ultra, Realme (`RMX…`), régi Pixelek (6/5/4/3/2).
- Forrás: KHwang9883/MobileModels `*_global_en` / `*_en` / `sony.md` / `nothing.md`
  / `google.md` (a pontos fájlneveket a repó tree API-ból szedtem ki; a Samsung
  globál fájl neve `samsung_global_en.md`, ezért 404-elt korábban a `samsung.md`).
- **CN-only variánsok kihagyva** (EU-piac a cél). `lastVerifiedDate` → 2026-11-22.
- Lefedettség: **166/250 modell** kap most kódot.

### Döntés / finomítás
- **Asus ROG Phone 9 / 9 Pro kihagyva:** megosztott, nem megkülönböztethető
  `AI2501` alap, és a `_H` egykarakteres token miatt a Zenfone-kód keresése is
  felhozta a ROG-okat. Csak a tiszta, egyedi Zenfone 12 Ultra kód (`ASUS_AI2501_H`)
  ment be → 1 találat. ROG-ra a név szerinti keresés működik.

### Nem repó-fedett (következő adag, 3b – webes keresés kell)
- **Motorola (31)** – regionális XT-kódok szórása, saját gondos kör kell.
- **Nokia (3), TCL (3), Fairphone (2)** – nincs globál repófájl.
- **Szálkák:** Xiaomi 17 Ultra, Oppo Find X3 (repóban nincs), Honor Magic8 Pro Air
  (repóban nincs), Samsung S26 FE / XCover7 Pro.

### Ellenőrzések
- Keresés (JS `search()` reprodukálva): mintakódok 1 találat/modell (CPH2581→
  OnePlus 12, XQ-EC54→Xperia 1 VI, BKQ-N49→Honor Magic8 Pro, GLUOG→Pixel 6 Pro…). ✔
- JSON round-trip tiszta (csak dátum + `aliases`), 250 modell, nincs duplikátum. ✔
- Collision-guard a szkriptben (egy kód nem mehet két különböző modellre). ✔

### 3b (ugyanaznap) – Motorola
- **[LEZÁRVA] +96 ellenőrzött XT-kód / 29 Motorola modell** (Razr, Edge,
  ThinkPhone, Moto G). A teljes régiós suffixet tároltam (pl. `XT2507-1` = Edge
  60 Pro, `XT2551-2` = Razr 60 Ultra), mert a Beállítások a pontos variánst
  mutatja; a „China Edition" suffixek kihagyva.
- Forrás: **ARYKTECH** konszolidált Motorola model-ID lista, keresztellenőrizve
  DeviceAtlas/GSMArena-val a kulcsmodelleken (XT2551, XT2507-1, XT2527, XT2453).
- **Kihagyva:** `Razr (2025)` (nincs a forráson) és `Moto G Stylus 5G` (évszám
  nélküli, US-only, kétértelmű).
- Ellenőrzés: keresés 1 találat/kód (a Razr Ultra 2025 ↔ Razr 60 Ultra US/globál
  páros szándékosan 2 találat – ugyanaz a készülék). Diff csak `aliases`. ✔
- **Lefedettség: 195/250 modell** (a ~37 iPhone szándékosan kód nélküli).

### Nem vettem fel (nem ellenőrizhető megbízhatóan az EU-kódig)
- **Nokia (3), TCL (3), Fairphone (2)** – a keresések nem adtak megbízható
  EU-modellszámot; nincs globál repófájl. **Szálkák:** Xiaomi 17 Ultra, Oppo
  Find X3, Honor Magic8 Pro Air, Asus ROG 9/9 Pro, Samsung S26 FE / XCover7 Pro.
  Mind működik név szerint; kód akkor kerül be, ha valós ügyfél jelenti (support).

### Következő
- Opcionális: a fenti szálkák kódja egyesével, ha megbízható forrás kerül elő,
  vagy valós ügyfél-jelzésből. A support-projekt integráció továbbra is elnapolva.

---

## 2026-11-19

### Feladat: modellkód-lefedettség – 2. adag (Samsung hiányok)
A 2026-11-01-i 1. adag „következő lépés 2" tétele: a kimaradt Samsung sorok kódja.

### Elvégzett
- **[LEZÁRVA] +38 ellenőrzött Samsung kód / 14 modell** (`catalog.json` `aliases`,
  mind base + `/DS`): **S26** `SM-S942B`, **S26+** `SM-S947B`; **Z Fold8** `SM-F971B`,
  **Z Fold8 Ultra** `SM-F976B`, **Z Flip8** `SM-F776B`; **S21/S21+/S21 Ultra**
  `SM-G991B/G996B/G998B`; **S20/S20+/S20 Ultra** `SM-G981B`+`G980F` / `G986B`+`G985F`
  / `G988B`; **S20 FE** `G781B`+`G780F`; **Note 20 / Note 20 Ultra** `N981B`+`N980F`
  / `N986B`+`N985F`. `lastVerifiedDate` → 2026-11-19.
- Forrás: GSMArena / iFixit / GSMchoice / **DeviceAtlas** (a Fold8 vs Fold8 Ultra
  ütközést a DeviceAtlas + GSMchoice döntötte el: F971B = Fold8, F976B = Fold8 Ultra).
- **Tiszta adat:** nincs JS/CSS/HTML; `?v` marad `69` (a `catalog.json` no-cache).

### Nem vettem fel (ellenőrizhetőség hiánya)
- **Galaxy S26 FE** (valószínűleg még nincs piacon → nincs megbízható kód) és
  **Galaxy XCover7 Pro** (rugged, niche, nincs megerősített kód). A név szerinti
  keresés rájuk is működik.

### Ellenőrzések és eredmény
- **Keresés** (JS `search()` reprodukálva): mind a 12 tesztkód a helyes modellre
  visz, 1 találat/kód; Fold8 vs Fold8 Ultra jól szétválik. ✔
- **Valós app:** `SM-F976B/DS` → „Samsung Galaxy Z Fold8 Ultra" (1 találat). ✔
- **JSON round-trip** tiszta (csak dátum + a szándékolt `aliases`), 250 modell,
  nincs duplikátum. ✔ flow-audit nem érintett (nincs steps/strings változás).

### Nyitott / következő
- **Egyéb márkák kódjai** (Motorola, OnePlus, Oppo, Honor, Nothing, Sony, Asus,
  Vivo, Realme stb.) — jelenleg csak név szerinti keresés; külön adagban felvehető.
- **Support-projekt integráció** (`telemeteor-support`) — továbbra is elnapolva.

### Következő munkamenet – javasolt első lépés
`kezdes.md` + ez a bejegyzés. Új kód-adagnál: ellenőrzött forrás → `aliases` →
keresés-ellenőrzés → (tiszta adat esetén nincs `?v`) → push → Pages → élő.

---

## 2026-11-01

### Feladat: saját modellkód-kereső (Airalo-végpont kiváltása)
Feri kérte, hogy az Airalo „device compatibility" funkció fusson nálunk is,
**Airalo-kulcs nélkül, úgy hogy Airalo ne is „sejtse meg"**. Döntés (Ferivel):
**semmilyen Airalo-hívás** — 100% saját lista. A NAS-on lévő partner-kulcs erre
nem alkalmas (Feri jelezte). Itt, az eSIM guide-ban kezdtük.

### Elvégzett
- **[LEZÁRVA] 1. fázis – adat:** a kereső `aliases`-mezője már illesztette a
  kódokat (`js/model-catalog.js`), csak a lefedettség hiányzott (250-ből 3-nál
  volt kód). **+181 ellenőrzött gyári modellkód** (`Build.MODEL` / Beállítások →
  A telefonról → Modellszám) **77 modellhez**: Samsung (S22–S26 korszak „B"/`/DS`
  + A- és Z-család), Pixel 7–11, Xiaomi/Redmi/POCO. Forrás: gyártói/FCC/iFixit +
  KHwang9883/MobileModels (felvéve a `catalog.json` `sources`-ba). iPhone
  érintetlen (XS/XR+ = eSIM, a kód Beállításokban úgysem látszik).
- **[LEZÁRVA] 2. fázis – felület:** (a) kereső-tipp a modellkódról és hol
  található (`ui.os.search.hint`, 4 nyelv; `index.html` + `.model-search__hint`);
  (b) **szolgáltatói-zár figyelmeztetés** minden pozitív verdikten
  (`ui.compat.carrier-lock`, 4 nyelv; `compat.js` status≠no; semleges
  `.compat-card__note--lock` stílus, nem a borostyán warning). Airalo ezt nem nézi.
- `catalog.json` `lastVerifiedDate` → 2026-11-01; `?v=68` → **`?v=69`**.

### Módosított / létrehozott fájlok
- `content/models/catalog.json` (+181 alias 77 soron, dátum, forrás)
- `content/strings/{hu,en,sr,hr}.json` (+`os.search.hint`, +`compat.carrier-lock`)
- `index.html` (tipp-sor + `?v=69`), `css/main.css` (2 stílus), `js/compat.js` (zár-sor)
- `docs/STATUS.md` (DB-szekció + recent-work)

### Ellenőrzések és eredmény
- **Modellkód-keresés** (JS `search()` reprodukálva + élő app): minden tesztkód a
  helyes modellre visz, 1 találat/kód (pl. `SM-S921B/DS`→Galaxy S24, `GC3VE`→Pixel
  8 Pro, `2211133G`→Xiaomi 13, `2210129SG`→Xiaomi 13 Lite). ✔
- **Élő app (localhost):** kód → verdikt → a semleges zár-sor megjelenik a pozitív
  kártyán; a tipp látszik, helyes szöveggel. ✔ (képernyőképpel)
- **flow-audit** hu + sr: **0 probléma** ✔
- **JSON round-trip** (catalog + 4 string): csak a szándékolt sorok változtak;
  250 modell, nincs duplikátum, 4-nyelv paritás OK. ✔

### Nem vettem fel (ellenőrizhetőség hiánya)
- Samsung **S26 / S26+** és **S26 FE** kódja (a minta 942/947 ütközik a történeti
  941/946 mintával → bizonytalan; csak **S26 Ultra = SM-S948B** ment be). Z Fold8/
  Flip8, XCover7 Pro, valamint a régebbi **S21/S20/Note20** (eltérő „SM-G" prefix)
  → következő adagban, ellenőrzés után. A név szerinti keresés ezekre is működik.

### Nyitott / következő
- **Support-projekt integráció** (Feri eredeti kérése, most tudatosan elnapolva):
  ugyanez a kezelői felületen (`telemeteor-support`, `keszulek.py`/`keszulekek.json`),
  közös adatból. Külön chatben / külön kérésre.
- A kódlefedettség bővítése valós ügyfél-modellkódokból (a supportból visszacsatolva).
- Deploy: push → Pages build → élő ellenőrzés (ebben a bejegyzésben a push/Pages a
  commit után történik).

### Következő munkamenet – javasolt első lépés
`kezdes.md` + ez a bejegyzés beolvasása. Új modellkód-adagnál: `catalog.json`
`aliases` bővítése ellenőrzött forrásból → keresés-ellenőrzés → flow-audit → push.

---

## 2026-10-28

### Elvégzett feladatok / hibajavítások
- **[LEZÁRVA] Szöveghiba – első lépés címe (minden OS):** a „before-you-start"
  cím félrevezető volt — az oldal az eSIM-**KÉPESSÉGET** ellenőrzi (`*#06#`/EID),
  nem azt, hogy már van-e eSIM-ed. Javítva mind az **5 OS-variánsnál, 4 nyelven**:
  „…van eSIM a telefonodban?" → **„Először: eSIM-képes a telefonod?"**
  (en: „First: does your phone support eSIM?", sr/hr: „…podržava li…"; a Xiaomi
  megtartja a ROM-utalást: „…eSIM-képes a telefonod, és melyik ROM?").
- **[LEZÁRVA] iOS 27.2 utánajárás** (kiadva 2026-10-26): **nincs eSIM-telepítési
  változás** (Siri AI-nyelvek, Messages, FaceTime, Apple Pencil a Duo-hoz). A
  telepítési folyamat változatlan; az iOS 27-es **iPhone Handoff**-megjegyzés
  (az `add-cellular-plan-manual` lépésnél) érvényes marad. `ios.json`
  `lastVerifiedDate` → 2026-10-28 (verziótartomány „iOS 12.1–27" lefedi a 27.2-t).
- **[LEZÁRVA] Kompatibilitási lista bővítve:** +**Honor Magic8 Pro / Magic8 Pro
  Air / Magic8 Lite** (region, region-android) → **250 modell**. A többi friss
  csúcs már bent volt (OnePlus 15, Oppo Find X9/Pro, Galaxy S26 FE, Nothing
  Phone 3). `catalog.json` `lastVerifiedDate` → 2026-10-28; `check-sources.py
  --accept` újrabázisolva.
- **[LEZÁRVA] Projekt áthelyezve** ide: `…/Downloads/Claude projektek/eSIM
  telepítési és beállítási kalauz` (teljes git-munkamásolat; innen pusholva). A
  régi `…/Downloads/Feri Claude code` elavult, törölhető.
- **[LEZÁRVA] Munkamenet-dokumentáció létrehozva:** `kezdes.md` + `munkamenet.md`.

### Módosított / létrehozott fájlok
- `content/models/catalog.json` — +3 Honor Magic8, dátum
- `content/structure/ios.json` — dátum (iOS 27.2 ellenőrizve)
- `content/strings/{hu,en,sr,hr}.json` — before-you-start címek (5 OS-kulcs/nyelv)
- `tools/source-state.json` — újrabázisolt forrás-ujjlenyomatok
- `docs/STATUS.md` — frissítve
- **új:** `kezdes.md`, `munkamenet.md`

### Ellenőrzések és eredmény
- **flow-audit** hu + sr (minden OS): **0 probléma** ✔
- **JSON-paritás** 4 nyelven: OK; nincs duplikátum; **250 modell** ✔
- **Élő (GitHub Pages):** katalógus 2026-10-28 / 250 modell / Honor Magic8 kint;
  az új cím („Először: eSIM-képes a telefonod?") kint ✔
- **git:** tiszta working tree, 0 push-olatlan commit; local HEAD = origin/main ✔

### Feltöltés / deploy
- Push `origin/main` **OK**; GitHub Pages build elindítva és **élőben
  visszaigazolva**. Fő tartalmi commit: `69c3772` (+ ez a doc-commit).

### Sikertelen / nem ellenőrizhető
- **Nem vettem fel** (bizonytalan forrás): Oppo **Find X9 Ultra**, Vivo **X300**
  — nem erősíthető meg hivatalos/megbízható forrásból; később felvehető.
- **iOS 27.2 pontos menüfeliratok**: fizikai eszközön nem tudtam tesztelni; a
  szövegek hivatalos Apple-support (118669, szept. 17-i frissítés) + megbízható
  tudósítások alapján.

### Nyitott feladatok / ismert problémák
- **sr/hr fordítás** gépi vázlat (`reviewMeta.machineDraft`) → anyanyelvi
  lektorálás kell a nyilvános indulás előtt.
- **telemeteor.com éles bekötése** (devek; `docs/INTEGRATION.md` §3).
- **Opcionális készülékek:** Oppo Find X9 Ultra / Vivo X300 felvétele, ha
  megerősíthető; további mid-range modellek konkrét esetnél.
- **Android „adatváltás KI" lépés:** az iOS-ben megvan (`disable-data-switching`);
  Androidra (ahol van hasonló kapcsoló) még nincs — opcionális kiterjesztés.
- Megjegyzés: a 2026-09 közepi **animáció-kísérletet elvetettük** (git `ba2d6d0`);
  ne hozd vissza kéretlenül.

### Következő munkamenet – javasolt első lépés
1. Olvasd be a `kezdes.md`-t + ezt a bejegyzést.
2. Tartalmi frissítéshez: `python3 tools/check-sources.py` → nézd át a jelzett
   forrásokat → szerkeszd a `content/**`-ot → **flow-audit (0 elvárt)** → commit →
   push → Pages build → **élő ellenőrzés** (kemény frissítéssel). Konkrét új
   készüléknél: `catalog.json` (+ `code`/`aliases` ha azonos nevű variáns),
   4-nyelv paritás.

---

## Korábbi munkamenetek
A 2026-10-28 előtti munkafázisok részletei a **git-történetben** (`git log`) és a
`docs/STATUS.md` „Recent work" szakaszában találhatók (reskin / Montserrat,
Xiaomi-ág, modell-adatbázis, hibaelhárító, iPhone Duo, data-switching lépés stb.).
Ezeket itt nem ismétlem meg.
