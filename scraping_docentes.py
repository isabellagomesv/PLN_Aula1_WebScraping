import requests, re, time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import pandas as pd

BASE = "https://bcc.ufabc.edu.br"
MAIN_URL = BASE + "/docentes"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

resp = requests.get(MAIN_URL, headers=headers, timeout=15)
resp.raise_for_status()
html = resp.text
soup = BeautifulSoup(html, "html.parser")

prof_list = []

for h in soup.find_all(['h3','h2']):
    name = h.get_text(strip=True)
    if name.lower().startswith("docentes") or len(name.split()) < 2:
        continue

    sala = None
    lattes_link = None
    profile_link = None

    sib = h.find_next_sibling()
    checks = 0
    while sib and checks < 8:
        text = sib.get_text(" ", strip=True)
        if 'Sala' in text:
            m = re.search(r"Sala[:\s]*([^|\n]+)", text)
            if m:
                sala = m.group(1).strip()
        for a in sib.find_all('a', href=True):
            href = a['href']
            if 'lattes.cnpq' in href and not lattes_link:
                lattes_link = href if href.startswith('http') else urljoin(MAIN_URL, href)
        sib = sib.find_next_sibling()
        checks += 1

    prof_list.append({
        "nome": name,
        "sala": sala,
        "lattes": lattes_link
    })

email_re = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+', flags=re.IGNORECASE)
final = []

for p in prof_list:
    email = None
    if p.get('lattes'):
        try:
            r = requests.get(p['lattes'], headers=headers, timeout=10)
            if r.status_code == 200:
                text = r.text
                m = email_re.search(text)
                if m:
                    email = m.group(0)
        except:
            pass
    final.append({
        "nome": p.get('nome','').strip(),
        "email": email or "",
        "sala": p.get('sala') or "",
        "lattes": p.get('lattes') or ""
    })

df = pd.DataFrame(final)
df.to_csv("docentes_bcc_ufabc.csv", index=False, encoding="utf-8-sig")
print("✅ Arquivo CSV salvo como 'docentes_bcc_ufabc.csv'")
print(df.head())