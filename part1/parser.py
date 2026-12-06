import argparse
import csv
import os
import re
import time

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://en.wikipedia.org/wiki/"
HEADERS = {
    "User-Agent": "PythonLab4Scraper/1.0 (contact@example.com)"
}
CACHE_DIR = "cache"


def read_countries(path):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def fetch_page(country):
    os.makedirs(CACHE_DIR, exist_ok=True)
    slug = country.replace(" ", "_")
    cache_file = os.path.join(CACHE_DIR, f"{slug}.html")

    if os.path.exists(cache_file):
        with open(cache_file, "r", encoding="utf-8") as f:
            return f.read(), True

    url = BASE_URL + slug
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as e:
        print(f"Ошибка сети для '{country}': {e}")
        return None, False

    if resp.status_code != 200:
        print(f"Не удалось загрузить '{country}': статус {resp.status_code}")
        return None, False

    with open(cache_file, "w", encoding="utf-8") as f:
        f.write(resp.text)

    return resp.text, False


def clean_cell(td):
    # убираем стили и сноски вида [1], но не трогаем <sup>2</sup> в km2
    for tag in td.find_all("style"):
        tag.decompose()
    for sup in td.find_all("sup"):
        cls = sup.get("class") or []
        txt = sup.get_text(strip=True)
        if "reference" in cls or txt.startswith("["):
            sup.decompose()


def extract_city(td):
    for bad in td.select("span.geo-inline, span.coordinates"):
        bad.decompose()
    clean_cell(td)

    for link in td.find_all("a"):
        txt = link.get_text(strip=True)
        if txt and not txt.startswith("[") and "°" not in txt:
            return txt

    lines = [line.strip() for line in td.get_text("\n").splitlines() if line.strip()]
    if not lines:
        return ""
    city = re.sub(r"\[.*?\]", "", lines[0]).strip()
    return city


def extract_area(rows, start_idx):
    candidates = []
    first_td = rows[start_idx].find("td")
    if first_td:
        candidates.append((rows[start_idx].find("th"), first_td))

    for row in rows[start_idx + 1:]:
        classes = row.get("class") or []
        th = row.find("th")
        td = row.find("td")
        if "mergedtoprow" in classes:
            break
        if th and "mergedrow" not in classes and "mergedbottomrow" not in classes:
            if not th.get_text(strip=True).startswith("•"):
                break
        if td:
            candidates.append((th, td))

    # сначала ищем строку Total, иначе берем первую подходящую
    ordered = sorted(
        candidates,
        key=lambda pair: 0 if (pair[0] and "total" in pair[0].get_text(strip=True).lower()) else 1,
    )
    for _, td in ordered:
        clean_cell(td)
        txt = td.get_text(" ", strip=True)
        m = re.search(r"(\d[\d,\s\xa0\u202f.]*)\s*(?:km²|km\s*2)", txt)
        if m:
            num = re.sub(r"[,\s\xa0\u202f]", "", m.group(1))
            if num.endswith(".0"):
                num = num[:-2]
            return num
    return ""


def extract_population(rows, start_idx):
    candidates = []
    first_td = rows[start_idx].find("td")
    if first_td:
        candidates.append((rows[start_idx].find("th"), first_td))

    for row in rows[start_idx + 1:]:
        classes = row.get("class") or []
        th = row.find("th")
        td = row.find("td")
        if "mergedtoprow" in classes:
            break
        if th and "mergedrow" not in classes and "mergedbottomrow" not in classes:
            if not th.get_text(strip=True).startswith("•"):
                break
        if th and "density" in th.get_text(strip=True).lower():
            continue
        if td:
            candidates.append((th, td))

    for _, td in candidates:
        clean_cell(td)
        txt = td.get_text(" ", strip=True)
        m = re.search(r"\d[\d,\s\xa0\u202f]*", txt)
        if m:
            return re.sub(r"[,\s\xa0\u202f]", "", m.group(0))
    return ""


def parse_infobox(html):
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", class_="infobox")
    if not table:
        return "", "", ""

    rows = table.find_all("tr")
    city = ""
    area = ""
    population = ""

    for i, row in enumerate(rows):
        th = row.find("th")
        if not th:
            continue
        label = th.get_text(" ", strip=True).lower()

        if not city and label.startswith("capital"):
            td = row.find("td")
            if td:
                city = extract_city(td)
        elif not area and label.startswith("area"):
            area = extract_area(rows, i)
        elif not population and label.startswith("population"):
            population = extract_population(rows, i)

    return city, area, population


def main():
    arg_parser = argparse.ArgumentParser(description="Парсер информации о странах из Википедии")
    arg_parser.add_argument("-i", "--input", default="countries.txt", help="Входной файл со списком стран")
    arg_parser.add_argument("-o", "--output", default="countries_data.csv", help="Выходной CSV-файл")
    args = arg_parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Файл не найден: {args.input}")
        return

    countries = read_countries(args.input)
    results = []
    did_network = False

    for country in countries:
        if did_network:
            time.sleep(1)

        html, from_cache = fetch_page(country)
        did_network = not from_cache

        if html is None:
            results.append([country, "", "", ""])
            continue

        city, area, population = parse_infobox(html)
        if not city or not area or not population:
            print(f"Не все данные найдены для '{country}': city={city!r}, area={area!r}, population={population!r}")
        results.append([country, city, area, population])

    with open(args.output, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["country", "city", "area", "population"])
        writer.writerows(results)


if __name__ == "__main__":
    main()
