<a href="https://doupla.com"><img src="brand/doupla-logo-blue.png" alt="DOUPLA – Do more." height="56"></a>

# Szélcsend kreatívgép

Prediktív és proaktív marketing demó. Egy fiktív, 42 szobás balatonfüredi szálloda foglaltságát a Google TimesFM-3 modellje jelzi előre szegmensenként. A gép hetekkel előre látja, mely hetek maradnak el a céltól és melyek telnek túl, a foglalási idő szerint előre elindítja a kampányt, minden kampányhoz három előre legyártott változattal. Ha a valóság mégis meglepi, a reaktív réteg élőben vált.

A szálloda és az adatok kitaláltak. Az előrejelzés valódi modellfuttatás eredménye.

## Alap

Botond Boros nyílt kísérletére épül: [botondboros/timesfm3-hungary-tourism](https://github.com/botondboros/timesfm3-hungary-tourism) (MIT). Onnan jön a modellválasztás (`google/timesfm-3.0-pytorch`, zero-shot), a naptári covariate-ek használata és a „tavaly ugyanekkor” mérce. Ő országos havi Eurostat-adaton tesztelt, itt egy fiktív hotel szintetikus napi adata fut.

## Mi van a repóban

```
index.html        a weboldal (egyetlen fájl, statikus)
data.json         előrejelzés, "valóság", naptár, backteszt-eredmények
img/              25 előre gyártott hírfolyamkép (Nano Banana Pro, OpenArt, 4:5)
img/story/        24 Story-verzió (9:16), a hírfolyamképekből újrakomponálva
brand/            DOUPLA logók
pipeline/         az adat és az előrejelzés előállítása
  gen_data.py     szintetikus napi foglaltság 2022-01-01 – 2027-03-31, beépített sokkokkal
  forecast.py     TimesFM-3 backteszt és éles előrejelzés naptári covariate-ekkel
  build_data.py   a modellkimenetből összerakja a ../data.json-t
```

## Hogyan működik

- **Adat:** négy szegmens (párok, családok, céges, külföldi) napi foglalt szobái, szezonnal, hétvégékkel, ünnepekkel, iskolai szünetekkel. A 2026. december 3. utáni "valóságba" négy esemény van beépítve, amiről a modell nem tudhat (konkurens spa-nyitás, céges blokkfoglalás, ónos eső, osztrák utazási cikk).
- **Előrejelzés:** `google/timesfm-3.0-pytorch`, a négy szegmens együtt, a naptár (hétvége, ünnep, hosszú hétvége, iskolai szünet, szilveszter, Valentin-nap) ismert jövőbeli covariate-ként. Kimenet: 10–90%-os sáv és medián, 119 napra.
- **Proaktív réteg:** hetente összeveti a várható foglaltságot a céllal (tavalyi azonos hét +5%). Ahol egy vendégtípus elmarad, kitöltő kampányt ütemez, ahol túltelhet, védekezőt (nincs kedvezmény, felár, terelés). Indítás a foglalási idő szerint: párok 14, családok 28, céges 21, külföldi 35 nappal a hét előtt.
- **Három változat kampányonként:** A (pesszimista ág, erős ajánlat), B (várható), C (optimista ág, ajánlat nélkül). Az elmúlt 7 nap tempója dönti el, melyik fut. Minden változat: saját 4:5-ös kép, 9:16-os Story, hírlevél-tárgysor, HU vagy DE szöveg.
- **Reaktív réteg:** ha egy szegmens két egymást követő napon legalább 2 szobával a sáv alatt vagy felett van, élesedik a szegmenshez és irányhoz tartozó kreatív. Szegmensenként és irányonként 10 nap szünet.

Backteszt (2025-12-03 – 2026-03-31, napi WAPE): TimesFM-3 naptárral 11,2%, naptár nélkül 12,2%, "tavaly ugyanez a nap" 15,5%.

## Újragenerálás

```bash
cd pipeline
pip install -r requirements.txt
python gen_data.py
python forecast.py      # letölti a modellt a Hugging Face-ről, CPU-n kb. 20 mp
python build_data.py    # felülírja a ../data.json-t
```

## Nincs futásidejű AI-hívás

Az oldal teljesen statikus. Minden kép, Story és szöveg előre készült, futás közben a gép semmit nem generál, csak kiválaszt. Nyilvános megosztásnál így nem fogy semmilyen kredit vagy API-keret.

## Licenc-figyelmeztetés

A TimesFM-3 súlyai a Hugging Face-en nem kereskedelmi licenc alatt érhetők el. Ügyfélmunka vagy fizetős termék előtt ezt tisztázni kell.

## Saját domain

Az oldal GitHub Pages-en fut a `main` ág gyökeréből. Jelenleg: https://szelcsend.douplademo.com. Saját domainhez: Settings → Pages → Custom domain, a DNS-ben pedig egy `CNAME` rekord a `douplademo.github.io` címre (aldomainnél), vagy `A` rekordok a GitHub Pages IP-ire (gyökérdomainnél).

---

**Made by DOUPLA for demo purposes.** A szálloda, az adatok és a hirdetések kitaláltak, a képek AI-val készültek.

© 2026 DOUPLA Kft. · [doupla.com](https://doupla.com) · hello@doupla.com
