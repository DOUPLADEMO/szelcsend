<a href="https://doupla.com"><img src="brand/doupla-logo-blue.png" alt="DOUPLA – Do more." height="56"></a>

# Szélcsend kreatívgép

Demó arról, hogyan lesz egy idősor-előrejelzésből automatikusan hirdetés. Egy fiktív, 42 szobás balatonfüredi szálloda foglaltságát a Google TimesFM-3 modellje jelzi előre szegmensenként. A gép napról napra figyeli, kilóg-e a valóság az előrejelzési sávból, és ha igen, a helyzethez illő kreatívot élesíti: kép, hirdetésszöveg, Google-címsorok, médiaakció.

A szálloda és az adatok kitaláltak. Az előrejelzés valódi modellfuttatás eredménye.

## Mi van a repóban

```
index.html        a weboldal (egyetlen fájl, statikus)
data.json         előrejelzés, "valóság", naptár, backteszt-eredmények
img/              7 előre gyártott kép (Nano Banana Pro, OpenArt, 4:5)
pipeline/         az adat és az előrejelzés előállítása
  gen_data.py     szintetikus napi foglaltság 2022-01-01 – 2027-03-31, beépített sokkokkal
  forecast.py     TimesFM-3 backteszt és éles előrejelzés naptári covariate-ekkel
  build_data.py   a modellkimenetből összerakja a ../data.json-t
```

## Hogyan működik

- **Adat:** négy szegmens (párok, családok, céges, külföldi) napi foglalt szobái, szezonnal, hétvégékkel, ünnepekkel, iskolai szünetekkel. A 2026. december 3. utáni "valóságba" négy esemény van beépítve, amiről a modell nem tudhat (konkurens spa-nyitás, céges blokkfoglalás, ónos eső, osztrák utazási cikk).
- **Előrejelzés:** `google/timesfm-3.0-pytorch`, a négy szegmens együtt, a naptár (hétvége, ünnep, hosszú hétvége, iskolai szünet, szilveszter, Valentin-nap) ismert jövőbeli covariate-ként. Kimenet: 10–90%-os sáv és medián, 119 napra.
- **Trigger:** ha egy szegmens két egymást követő napon legalább 2 szobával a sáv alatt vagy felett van, élesedik a szegmenshez és irányhoz tartozó kreatív. Szegmensenként és irányonként 10 nap szünet.
- **Kreatív:** 11 forgatókönyv (szegmens × irány, plusz naptári kampányok). A képeken nincs szöveg, az üzenet a hirdetésmezőkbe kerül, így egy kép több helyzetet is kiszolgál.

Backteszt (2025-12-03 – 2026-03-31, napi WAPE): TimesFM-3 naptárral 11,2%, naptár nélkül 12,2%, "tavaly ugyanez a nap" 15,5%.

## Újragenerálás

```bash
cd pipeline
pip install -r requirements.txt
python gen_data.py
python forecast.py      # letölti a modellt a Hugging Face-ről, CPU-n kb. 20 mp
python build_data.py    # felülírja a ../data.json-t
```

## Élő funkciók

A Claude-os szöveg-újraírás és az OpenArt-os képgenerálás a claude.ai-on futó verzióban működik. A statikus oldalon ezek a gombok rejtve vannak, és az előre gyártott kép és szöveg látszik. Nyilvános oldalon ehhez egy kis szerveroldali függvény kellene (Anthropic API, OpenArt API).

## Licenc-figyelmeztetés

A TimesFM-3 súlyai a Hugging Face-en nem kereskedelmi licenc alatt érhetők el. Ügyfélmunka vagy fizetős termék előtt ezt tisztázni kell.

## Saját domain

Az oldal GitHub Pages-en fut a `main` ág gyökeréből. Saját domainhez: Settings → Pages → Custom domain, a DNS-ben pedig egy `CNAME` rekord a `douplademo.github.io` címre (aldomainnél), vagy `A` rekordok a GitHub Pages IP-ire (gyökérdomainnél).

---

**Made by DOUPLA for demo purposes.** A szálloda, az adatok és a hirdetések kitaláltak, a képek AI-val készültek.

© 2026 DOUPLA Kft. · [doupla.com](https://doupla.com) · hello@doupla.com
