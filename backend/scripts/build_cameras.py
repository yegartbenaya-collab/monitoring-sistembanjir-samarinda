"""Build daftar kamera jalan Samarinda (nama + URL stream m3u8).
Jalankan sekali:  python scripts/build_cameras.py
Hasil: data/cameras.json
"""
import re
import json
import time
import sys
import os
import requests

BASE = "https://atcsindonesia.com"
LIST_URL = f"{BASE}/cctv/samarinda"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FloodMonitor/1.0"}

# Kata kunci nama yang dianggap "jalan utama" / titik pantau banjir
INCLUDE_KW = [
    "Simpang", "Jembatan", "Fly Over", "Ringroad", "Ring Road", "Tol",
    "Bendungan", "Poros", "Tanjakan", "Teras",
    "Juanda", "Basuki", "Agus Salim", "A Yani", "Gatsu", "Katamso",
    "Suryanata", "MT Haryono", "Cipto", "Pramuka", "Diponegoro",
    "Merdeka", "Mahakam", "Antasari", "S Parman", "Kesuma", "Rapak",
    "Sempaja", "Bung Tomo", "M Yamin",
]
# Kecualikan yang jelas bukan jalan / kurang relevan
EXCLUDE_KW = [
    "Pengadilan", "PTSP", "Kantin", "Mushola", "Ruang Tunggu",
    "DPRD", "Kejaksaan", "Polresta", "GOR", "Pasar", "RSUD",
    "SMCS", " SMS", "RS ", "BalaiKota", "Kec ", "SMPN", "Islamic",
    "Citra Niaga", "Parkiran", "TPS", "Analytic",
]

CATEGORY_PRIORITY = ["Jembatan", "Fly Over", "Bendungan", "Tol",
                     "Simpang", "Ring Road", "Jalan", "Teras", "Lainnya"]
TERAS_LIMIT = 4
MAX_CAMERAS = 50

CATEGORY_RULES = [
    ("Jembatan", ["Jembatan"]),
    ("Fly Over", ["Fly Over"]),
    ("Bendungan", ["Bendungan"]),
    ("Tol", ["Tol"]),
    ("Ring Road", ["Ringroad", "Ring Road", "Ring Road"]),
    ("Simpang", ["Simpang"]),
    ("Jalan", ["Jalan", "Juanda", "Basuki", "Agus Salim", "A Yani", "Gatsu",
               "Katamso", "Suryanata", "MT Haryono", "Cipto", "Pramuka",
               "Diponegoro", "Merdeka", "Mahakam", "Antasari", "S Parman",
               "Kesuma", "Rapak", "Sempaja", "Bung Tomo", "M Yamin", "Poros", "Tanjakan", "Teras"]),
]

MAX_CAMERAS = 60


def categorize(name: str) -> str:
    for cat, kws in CATEGORY_RULES:
        for kw in kws:
            if kw.lower() in name.lower():
                return cat
    return "Lainnya"


def matches(name: str) -> bool:
    low = name.lower()
    if any(x.lower() in low for x in EXCLUDE_KW):
        return False
    return any(x.lower() in low for x in INCLUDE_KW)


def extract_m3u8(html: str):
    m = re.search(r"https?://[^\s\"'<>\\]+\.m3u8[^\s\"'<>\\]*", html)
    return m.group(0) if m else None


def main():
    s = requests.Session()
    s.headers.update(HEADERS)
    print("Mengambil daftar kamera Samarinda...")
    r = s.get(LIST_URL, timeout=40)
    r.raise_for_status()
    html = r.text

    anchors = re.findall(
        r'<a[^>]+href="(/cctv/samarinda/[^"]+)"[^>]*aria-label="([^"]+)"',
        html, re.S,
    )
    seen = set()
    candidates = []
    for href, label in anchors:
        slug = href.rstrip("/").split("/")[-1]
        name = label.replace(" - Samarinda", "").strip()
        name = re.sub(r"^CCTV\s+", "", name).strip()
        if slug in seen:
            continue
        seen.add(slug)
        if matches(name):
            candidates.append((slug, name))

    # kelompokkan & batasi Teras, urutkan berdasarkan prioritas kategori
    from collections import defaultdict
    buckets = defaultdict(list)
    for slug, name in candidates:
        buckets[categorize(name)].append((slug, name))

    ordered = []
    for cat in CATEGORY_PRIORITY:
        items = sorted(buckets.get(cat, []), key=lambda x: x[1].lower())
        if cat == "Teras":
            items = items[:TERAS_LIMIT]
        ordered.extend(items)
    candidates = ordered[:MAX_CAMERAS]

    print(f"Kandidat kamera jalan: {len(candidates)}. Mengambil URL stream...")
    cameras = []
    for i, (slug, name) in enumerate(candidates, 1):
        try:
            page = s.get(f"{BASE}/cctv/samarinda/{slug}", timeout=40)
            m3u8 = extract_m3u8(page.text)
            if m3u8:
                cameras.append({
                    "id": slug,
                    "name": name,
                    "category": categorize(name),
                    "stream_url": m3u8,
                })
                print(f"  [{i}/{len(candidates)}] OK  {name}")
            else:
                print(f"  [{i}/{len(candidates)}] --  {name} (tanpa stream)")
        except Exception as e:
            print(f"  [{i}/{len(candidates)}] ERR {name}: {e}")
        time.sleep(0.3)

    os.makedirs("data", exist_ok=True)
    out = os.path.join("data", "cameras.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cameras, f, ensure_ascii=False, indent=2)
    print(f"\nSelesai. {len(cameras)} kamera disimpan ke {out}")


if __name__ == "__main__":
    sys.exit(main())
