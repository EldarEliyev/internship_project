import pandas as pd
import requests
import re

df = pd.read_csv("phones.csv")

session = requests.Session()

def extract_phone(text):
    phones = re.findall(r"\+?\d[\d\s\-\(\)]{7,}", text)
    return phones[0] if phones else None


def search_phone(domain):
    headers = {"User-Agent": "Mozilla/5.0"}

    urls = [
        f"https://{domain}",
        f"https://www.{domain}",
        f"https://{domain}/contact",
        f"https://www.{domain}/contact",
        f"https://{domain}/about",
        f"https://www.{domain}/about"
    ]

    for url in urls:
        try:
            r = session.get(url, headers=headers, timeout=3)
            text = r.text

            phone = extract_phone(text)
            if phone:
                return phone, url

        except requests.RequestException:
            continue

    return None, None


phones = []
sources = []
status = []

used = set()

for _, row in df.iterrows():
    email = row["email"]
    domain = email.split("@")[-1]

    phone, link = search_phone(domain)

    if not phone:
        phones.append("")
        sources.append("")
        status.append("CANNOT_VERIFY")
        continue

    clean = re.sub(r"\D", "", phone)

    if not (8 <= len(clean) <= 15):
        phones.append("")
        sources.append("")
        status.append("CANNOT_VERIFY")
        continue

    # ❗ BURANI YUMŞALTDIQ (country restriction silindi)
    if clean in used:
        phones.append("")
        sources.append("")
        status.append("DUPLICATE")
        continue

    used.add(clean)

    phones.append("'" + clean)   # excel üçün
    sources.append(link)
    status.append("VALID")


df["phone"] = phones
df["phone_source"] = sources
df["status"] = status

df.to_csv("phones_output_fixed.csv", index=False)

print("PHONE DONE ✅")
print(df["status"].value_counts())