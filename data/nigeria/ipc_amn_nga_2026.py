"""IPC Acute Malnutrition, Nigeria (NE, NW, North Central), analysis released 2 Dec 2026.
Periods: Oct-Dec 2026 (current), Jan-Apr 2027, May-Sep 2027 (projections).
Transcribed from Annex 3 of IPC_Nigeria_Acute_Malnutrition_Oct2026_Sep2027_Report.pdf
(ipcinfo.org). GAM = GAM-WHZ % for the analysis domain (most values are domain estimates
from SMART surveys / NFSS Round 16, applied to every LGA in the domain). None = inadequate
evidence (IE)."""

IE = None
# (state, domain, gam, [(lga, cur, jan, may), ...])  gam may be per-LGA via tuple 5th elem
ROWS = []


def dom(state, domain, gam, items):
    for it in items:
        if len(it) == 5:
            lga, g, c, j, m = it
        else:
            lga, c, j, m = it
            g = gam
        ROWS.append(dict(state=state, domain=domain, lga=lga, gam=g, cur=c, jan=j, may=m))


def same(names, c, j, m):
    return [(n, c, j, m) for n in names]


# ---- Adamawa
dom("Adamawa", "Northern Adamawa", 7.1, [("Gombi", 2, 2, 2), ("Hong", 2, 2, 3), ("Madagali", 2, 2, 3),
    ("Maiha", 2, 2, 2), ("Michika", 2, 2, 3), ("Mubi North", 2, 2, 3), ("Mubi South", 2, 2, 2), ("Song", 2, 2, 3)])
dom("Adamawa", "Southern Adamawa", 5.4, same(["Demsa", "Fufore", "Ganye", "Girei", "Guyuk", "Jada", "Lamurde",
    "Mayo-Belwa", "Numan", "Shelleng", "Toungo", "Yola North", "Yola South"], 2, 2, 2))
# ---- Borno
dom("Borno", "Central Borno", 19.4, same(["Damboa", "Gubio", "Kaga", "Konduga", "Mafa", "Magumeri", "Marte",
    "Monguno"], 4, 4, 4))
dom("Borno", "Eastern Borno", 14.5, [("Bama", 3, 3, 4), ("Dikwa", 3, 3, 4), ("Gwoza", 3, 3, 4),
    ("Kala/Balge", 3, 4, 4), ("Ngala", 3, 3, 4)])
dom("Borno", "MMC and Jere", None, [("Jere", 12.4, 3, 3, 4), ("Maiduguri", 12.9, 3, 3, 4)])
dom("Borno", "Northern Borno", 12.6, [("Abadam", None, IE, IE, IE), ("Guzamala", None, IE, IE, IE),
    ("Kukawa", None, IE, IE, IE), ("Mobbar", 3, 3, 4), ("Nganzai", 3, 3, 4)])
dom("Borno", "Southern Borno", 5.7, same(["Askira/Uba", "Bayo", "Biu", "Chibok", "Hawul", "Kwaya Kusar",
    "Shani"], 2, 2, 2))
# ---- Yobe
dom("Yobe", "Central Yobe", 9.9, same(["Bade", "Bursari", "Geidam", "Jakusko"], 2, 2, 3))
dom("Yobe", "Northern Yobe", 12.6, same(["Karasuwa", "Machina", "Nguru", "Yunusari", "Yusufari"], 3, 3, 3))
dom("Yobe", "Southern Yobe", None, [("Damaturu", 9.7, 2, 3, 3), ("Fika", 9.2, 2, 2, 3), ("Fune", 9.2, 2, 2, 3),
    ("Gujba", 9.7, 2, 3, 3), ("Gulani", 9.7, 2, 3, 3), ("Nangere", 9.7, 2, 2, 2), ("Potiskum", 9.7, 2, 2, 2),
    ("Tarmuwa", 9.7, 2, 3, 3)])
# ---- Kaduna
dom("Kaduna", "Central Kaduna", 8.1, [("Chikun", 2, 2, 3), ("Igabi", 2, 2, 3), ("Kaduna North", 2, 2, 3),
    ("Kaduna South", 2, 2, 3), ("Kajuru", 2, 2, 3), ("Kauru", 2, 2, 3), ("Kubau", 2, 2, 2), ("Lere", 2, 2, 2),
    ("Soba", 2, 2, 3)])
dom("Kaduna", "Northern Kaduna", 9.0, [("Birnin Gwari", None, IE, IE, IE)] + same(["Giwa", "Ikara", "Kudan",
    "Makarfi", "Sabon Gari", "Zaria"], 2, 2, 3))
dom("Kaduna", "Southern Kaduna", 3.0, same(["Jaba", "Jema'a", "Kachia", "Kagarko", "Kaura", "Sanga",
    "Zangon Kataf"], 1, 1, 1))
# ---- Katsina
dom("Katsina", "Central Katsina 1", None, [("Batagarawa", 6.3, 2, 2, 2), ("Batsari", 4.7, 1, 1, 2),
    ("Jibia", 11.3, 3, 3, 3), ("Kaita", 6.3, 2, 2, 2), ("Katsina", 9.0, 2, 2, 2)])
dom("Katsina", "Central Katsina 2", None, [("Danmusa", 3.6, 1, 2, 3), ("Dutsinma", 6.2, 2, 3, 3),
    ("Kurfi", 3.6, 1, 2, 2), ("Rimi", 3.6, 1, 1, 2), ("Safana", 3.5, 1, 2, 3)])
dom("Katsina", "Northern Katsina 1", None, [("Baure", 10.6, 3, 3, 3), ("Daura", 10.6, 3, 3, 3),
    ("Mai'Adua", 10.6, 3, 3, 3), ("Sandamu", 12.3, 3, 3, 4), ("Zango", 10.6, 3, 3, 3)])
dom("Katsina", "Northern Katsina 2", None, [("Bindawa", 8.3, 2, 2, 2), ("Charanchi", 11.8, 3, 3, 3),
    ("Dutsi", 8.3, 2, 2, 2), ("Mani", 10.6, 3, 3, 3), ("Mashi", 8.7, 2, 2, 3)])
dom("Katsina", "Southern Katsina 1", 5.9, same(["Dandume", "Faskari", "Funtua", "Sabuwa"], 2, 2, 2))
dom("Katsina", "Southern Katsina 2", None, [("Bakori", 3.5, 1, 2, 2), ("Danja", 3.5, 1, 2, 2),
    ("Kafur", 2.4, 1, 2, 2), ("Kankara", 3.5, 1, 2, 2), ("Malumfashi", 3.5, 1, 2, 2)])
dom("Katsina", "Southern Katsina 3", 8.3, same(["Ingawa", "Kankia", "Kusada", "Matazu", "Musawa"], 2, 2, 3))
# ---- Kebbi
dom("Kebbi", "Central Kebbi 1", 7.8, same(["Aleiro", "Arewa Dandi", "Argungu", "Augie", "Birnin Kebbi",
    "Gwandu", "Kalgo"], 2, 2, 2))
dom("Kebbi", "Central Kebbi 2", 8.8, same(["Bagudo", "Bunza", "Dandi", "Jega", "Koko/Besse", "Maiyama",
    "Suru"], 2, 2, 3))
dom("Kebbi", "Southern Kebbi", 7.2, [("Danko/Wasagu", 2, 2, 3), ("Fakai", 2, 2, 3), ("Ngaski", 2, 2, 2),
    ("Sakaba", 2, 2, 3), ("Shanga", 2, 2, 2), ("Yauri", 2, 2, 2), ("Zuru", 2, 2, 3)])
# ---- Sokoto
dom("Sokoto", "Central Sokoto 1", None, [("Bodinga", 16.9, 4, 4, 4), ("Dange Shuni", 11.1, 3, 3, 3),
    ("Sokoto North", None, 3, 3, 3), ("Sokoto South", None, 3, 3, 3), ("Wamakko", None, 3, 3, 3)])
dom("Sokoto", "Central Sokoto 2", 10.2, same(["Binji", "Gudu", "Silame", "Tangaza"], 3, 2, 3))
dom("Sokoto", "Eastern Sokoto 1", 10.5, same(["Goronyo", "Isa", "Rabah", "Sabon Birni"], 3, 3, 3))
dom("Sokoto", "Eastern Sokoto 2", 8.1, same(["Gada", "Gwadabawa", "Illela", "Kware", "Wurno"], 2, 2, 2))
dom("Sokoto", "Southern Sokoto", 9.0, same(["Kebbe", "Shagari", "Tambuwal", "Tureta", "Yabo"], 2, 2, 3))
# ---- Zamfara
dom("Zamfara", "Central Zamfara", 7.4, [("Bungudu", 2, 2, 3), ("Gusau", 2, 2, 2), ("Maru", 2, 2, 3),
    ("Tsafe", 2, 2, 3)])
dom("Zamfara", "Northern Zamfara", 8.1, same(["Bakura", "Birnin Magaji", "Kaura Namoda", "Shinkafi",
    "Zurmi"], 2, 2, 3))
dom("Zamfara", "Western Zamfara", 7.5, [("Anka", 2, 3, 3), ("Bukkuyum", 2, 3, 3), ("Gummi", 2, 2, 3),
    ("Maradun", 2, 2, 3), ("Talata Mafara", 2, 2, 3)])
# ---- Niger (North Central)
dom("Niger", "Niger North", None, [(n, None, IE, IE, IE) for n in ["Agwara", "Borgu", "Kontagora", "Magama",
    "Mariga", "Mashegu", "Rijau", "Wushishi"]])
dom("Niger", "Niger South East", 3.6, same(["Bosso", "Chanchaga", "Gurara", "Munya", "Paikoro", "Rafi",
    "Shiroro", "Suleja", "Tafa"], 1, 1, 1))
dom("Niger", "Niger South West", 7.1, same(["Agaie", "Bida", "Edati", "Gbako", "Katcha", "Lapai", "Lavun",
    "Mokwa"], 2, 2, 2))

REGION = {"Adamawa": "North East", "Borno": "North East", "Yobe": "North East", "Kaduna": "North West",
          "Katsina": "North West", "Kebbi": "North West", "Sokoto": "North West", "Zamfara": "North West",
          "Niger": "North Central"}

# Totals stated in the report, for checking the transcription.
REPORTED = {
    ("North East", "cur"): [0, 40, 14, 8, 0, 3], ("North East", "jan"): [0, 36, 17, 9, 0, 3],
    ("North East", "may"): [0, 25, 20, 17, 0, 3],
    ("North West", "cur"): [17, 76, 20, 1, 0, 1], ("North West", "jan"): [9, 85, 19, 1, 0, 1],
    ("North West", "may"): [7, 35, 70, 2, 0, 1],
    ("North Central", "cur"): [9, 8, 0, 0, 0, 8], ("North Central", "jan"): [9, 8, 0, 0, 0, 8],
    ("North Central", "may"): [9, 8, 0, 0, 0, 8],
}
