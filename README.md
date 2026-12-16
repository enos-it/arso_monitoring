# ARSO monitoring

## Spletni vmesnik za telemetrijo

Namestite odvisnosti in zaženite aplikacijo:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Odprite http://127.0.0.1:5000. Za vsako od treh vrst telemetrije uredite
vrednosti in kliknite **Pošlji**. Elemente seznamov z znano strukturo lahko
dodajate in odstranjujete; prazne sezname, za katere primer ne določa strukture,
uredite kot JSON. Vmesnik prikaže odgovor ali napako ARSO.

Privzete vrednosti, naslov API in prijavni podatki so določeni v `monitor.py`.
Trenutno je konfigurirano testno okolje ARSO. Pošiljanje dejansko kliče
konfigurirani API; aplikacija nima lastne prijave in je namenjena lokalni uporabi.
