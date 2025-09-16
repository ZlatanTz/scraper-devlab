import requests
from bs4 import BeautifulSoup
import csv
import re

urlObj = {
  'FMEFB' : 'https://fmefb.udg.edu.me/predavaci/',
  'FIST'  : 'https://fist.udg.edu.me/predavaci/',
  'FKT'   : 'https://fkt.udg.edu.me/predavaci/',
  'POL'   : 'https://politehnika.udg.edu.me/predavaci/',
  'FPN'   : 'https://fpn.udg.edu.me/predavaci/',
  'HS'    : 'https://hs.udg.edu.me/predavaci/',
  'FU'    : 'https://fu.udg.edu.me/predavaci/',
  'FPTBHE': 'https://fptbhe.udg.edu.me/predavaci/',
  'FSM'   : 'https://fsm.udg.edu.me/predavaci/',
  'FDM'   : 'https://fdm.udg.edu.me/predavaci/',
  'FLF'   : 'https://ff.udg.edu.me/predavaci/',
  'FPRN'  : 'https://fprn.udg.edu.me/predavaci/',

}

headers = {"User-Agent": "Mozilla/5.0"}

def skini_prefikse_iz_imena(txt):
    if not txt:
        return ""
    txt = re.sub(r"\s+", " ", txt).strip()
   
    while True:
        novi = re.sub(r"^(prof\.?|doc\.?|dr\.?|mr\.?|ms\.?|phd|dipl\.\w+|spec\.)\s*", "", txt, flags=re.IGNORECASE)
        if novi == txt:
            break
        txt = novi
    return txt.strip()

def kategorija_iz_titule(titula):
    t = (titula or "").lower()
    if "prof" in t:
        return "Profesor"
    if "doktor" in t or re.search(r"\bdr\b", t):
        return "Doktor"
    if "magistar" in t or re.search(r"\bmr\b", t):
        return "Magistar"
    return "Ostalo"

svi_redovi = []

for faks, url in urlObj.items():
    try:
        r = requests.get(url, headers=headers, timeout=20)
        r.raise_for_status()
    except Exception as e:
        print("ne otvara", url, e)
        continue

    soup = BeautifulSoup(r.text, "html.parser")
    kartice = soup.find_all("div", class_="teacher-banner")

  
    if not kartice:
        print("nema", faks)
        continue

    validno_nadjeno = False

    for k in kartice:
        a = k.find("a", class_="teacher-name")
        p = k.find("p", class_="designation")
        if not a or not p:
            continue

        validno_nadjeno = True
        full_name = a.get_text(strip=True)
        ime = skini_prefikse_iz_imena(full_name)
        titula = p.get_text(strip=True)
        kat = kategorija_iz_titule(titula)

        svi_redovi.append([ime, faks, titula, kat])

    if not validno_nadjeno:
        print("preskoci", faks)


with open("profesori_det.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Ime i prezime", "Fakultet", "Titula", "Kategorija"])
    for r in svi_redovi:
        w.writerow(r)

broj_po_faks_kat = {}
broj_sirovih_titula = {}
broj_funkcija = {}

for ime, faks, titula, kat in svi_redovi:
  
    key1 = (faks, kat)
    broj_po_faks_kat[key1] = broj_po_faks_kat.get(key1, 0) + 1


    if faks not in broj_sirovih_titula:
        broj_sirovih_titula[faks] = {}
    broj_sirovih_titula[faks][titula] = broj_sirovih_titula[faks].get(titula, 0) + 1

    
    tlow = (titula or "").lower()
    for rola in ["dekan", "prodekan"]:
        if rola in tlow:
            if faks not in broj_funkcija:
                broj_funkcija[faks] = {}
            broj_funkcija[faks][rola] = broj_funkcija[faks].get(rola, 0) + 1

with open("counts_by_faculty.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Fakultet", "Kategorija", "Broj"])
    for (faks, kat), n in sorted(broj_po_faks_kat.items()):
        w.writerow([faks, kat, n])

    w.writerow([])
    w.writerow(["Fakultet", "Sirova titula", "Broj"])
    for faks in sorted(broj_sirovih_titula.keys()):
        for tit, n in sorted(broj_sirovih_titula[faks].items(), key=lambda x: -x[1]):
            w.writerow([faks, tit, n])

    w.writerow([])
    w.writerow(["Fakultet", "Funkcija", "Broj"])
    for faks in sorted(broj_funkcija.keys()):
        for rola, n in sorted(broj_funkcija[faks].items(), key=lambda x: -x[1]):
            w.writerow([faks, rola, n])

ukupno_prof = sum(n for (f, k), n in broj_po_faks_kat.items() if k == "Profesor")
ukupno_dr = sum(n for (f, k), n in broj_po_faks_kat.items() if k == "Doktor")
ukupno_mr = sum(n for (f, k), n in broj_po_faks_kat.items() if k == "Magistar")

