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

Polja `siParameterSifra` ponujajo šifrant iz ARSO
`readSiParameterSeznam` (brez časovnega filtra). Če nalaganje ne uspe,
vmesnik prikaže napako in omogoča ponovni poskus; trenutna vrednost ostane
nespremenjena. Neaktivni parametri so posebej označeni.

Polja `siMerskaEnotaSifra` ponujajo šifrant merskih enot iz ARSO
`readSiMerskaEnotaSeznam` (brez časovnega filtra). Ob napaki je na voljo
ponovni poskus, trenutna vrednost pa ostane ohranjena.

Polja `siTipMejeSifra` ponujajo šifrant tipov mej iz ARSO
`readSiTipMejeSeznam` (brez časovnega filtra). Ob napaki je na voljo ponovni
poskus, trenutna vrednost pa ostane ohranjena.

Privzete vrednosti, naslov API in prijavni podatki so določeni v `monitor.py`.
Trenutno je konfigurirano testno okolje ARSO. Pošiljanje dejansko kliče
konfigurirani API; aplikacija nima lastne prijave in je namenjena lokalni uporabi.
