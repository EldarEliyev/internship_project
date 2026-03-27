import pandas as pd  
import csv 

df = pd.read_csv("process_list.csv",  sep=",",  engine="python", quotechar='"',  on_bad_lines="skip")

def normalize(x):
    if pd.isna(x):
        return ""
    return str(x).lower().strip()

def check_row(row):
    sub_status = normalize(row.get("sub status"))
    title = normalize(row.get("title"))
    location = normalize(row.get("location"))

    keywords = ["director",  "head",  "chief",  "vp",  "vice president",  "controller"]

    if "title" in sub_status:
        if any(k in title for k in keywords):
            return "VALID",  "Correct title"
        elif title:
            return "INVALID",  "Wrong title"
        else:
            return "RECHECK",  "No title"
        
    if "country" in sub_status or "geo" in sub_status:
        if "australia" in location:
            return "VALID",  "Correct location"
        elif location:
            return "INVALID",  "Wrong location"
        else:
            return "RECHECK",  "No location"
        
    if "other" in sub_status:
        return "RECHECK",  "Auto case"
    
    return "RECHECK",  "Unknown case"

results = []
comments = []

for _, row in df.iterrows():
    res, com = check_row(row)
    results.append(res)
    comments.append(com)

df["Result"] = results
df["Comment"] = comments

df.to_csv("output_comparison_fixed.csv",  index=False, quoting=csv.QUOTE_ALL)

print("DONE ✅")
print(df["Result"].value_counts())