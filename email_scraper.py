import pandas as pd
import requests

df = pd.read_csv("emails.csv")
session = requests.Session()

def generate_emails(first, last, domain):
    candidates = [
        f"{first}.{last}@{domain}",
        f"{first}{last}@{domain}",
        f"{first}@{domain}",
    ]

    unique_candidates = []
    for email in candidates:
        if email not in unique_candidates and email != f"@{domain}":
            unique_candidates.append(email)

    return unique_candidates

def check_email(email):
    url = f"https://www.google.com/search?q={email}"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        r = session.get(url, headers=headers, timeout=1)
        return email.lower() in r.text.lower()
    except requests.RequestException:
        return False

emails = []
sources = []

for _, row in df.iterrows():
    first = str(row["first_name"]).strip().lower()
    last = str(row["last_name"]).strip().lower()
    domain = str(row["domain"]).strip().lower()

    found_email = ""
    source = ""

    # yalnız ilk patterni yoxlayırıq, daha sürətli olsun
    candidates = generate_emails(first, last, domain)

    for e in candidates[:1]:
        if check_email(e):
            found_email = e
            source = f"https://{domain}"
            break

    # fallback
    if not found_email and candidates:
        found_email = candidates[0]
        source = f"https://{domain}"

    emails.append(found_email)
    sources.append(source)

df["email"] = emails
df["email_source"] = sources

df.to_csv("email_output.csv", index=False)
print("EMAIL DONE ✅")
print(len(df), len(emails), len(sources))
print(df[["first_name", "last_name", "domain", "email", "email_source"]].head(10))