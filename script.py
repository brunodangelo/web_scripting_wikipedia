import requests
import pandas as pd
from bs4 import BeautifulSoup

rowsAux = []
rows = []
for i in list(range(1960, 2025, 1)):
    response = requests.get("https://es.wikipedia.org/wiki/Copa_Libertadores_{}".format(i))

    soup = BeautifulSoup(response.content, 'html.parser')

    tables1 = soup.find_all("table", class_="vevent")
    tables2 = soup.find_all(attrs={"style": "background-color:#F5FAFF; border:1px solid #AAA; border-collapse:collapse; font-size:100%;"})
    title = soup.title

    titleCup = title.get_text().split(" - ")

    ##Fases de Grupos
    for i,table in enumerate(tables2):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        stage = table.find_previous("h3").get_text()
        if "Resultados" in stage:
            continue
        for tr in [table.find_all("tr")[1:]]:
            for td in tr:
                cells = [td2.get_text(strip=True) for td2 in td.find_all("td")]
                cells2 = [td2.get('title') for td2 in td.find_all("a")] ##Nombres completos de los equipos
                if cells:
                    try:
                        cellsAux2 = cells[3].split(":")
                    except:
                        continue
                    try:
                        cells[3] = cellsAux2[0]
                        cells.insert(5,cellsAux2[1][0])
                    except:
                        cells[3] = cellsAux2[0]
                        cells.insert(5,cellsAux2[0])
                    cells.append(cells[1])
                    cells.remove(cells[1])
                    cells.insert(0,titleCup[0])
                    cells.insert(1,stage)
                    cells.insert(3,cells2[1])
                    cells.insert(6,cells2[-1])
                    rows.append(cells)

    ##Fases finales
    for i,table in enumerate(tables1):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        stage = table.find_previous("h3").get_text()
        if "Resultados" in stage:
            continue
        for tr in [table.find_all("tr")[0]]:
            penales = False
            ts = False
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            cells2 = [td.get('title') for td in tr.find_all("a")] ##Nombres completos de los equipos
            if cells:
                result = cells[2]
                if ("t." in result):
                    ts = True
                if ("p." in result):
                    rAux = result.split("(")
                    rAux2 = rAux[-1].split(":")
                    penales = True
                cellsAux = cells[2].split("(")
                cellsAux2 = cellsAux[0].split(":")
                cells[2] = cellsAux2[0]
                cells.insert(4,cellsAux2[1])
                cells.insert(0,titleCup[0])
                cells.insert(1,stage)
                if "UTC-" in cells2[0] or "UTC+" in cells2[0]: 
                    cells.insert(3,cells2[1])
                    cells.insert(6,cells2[-3])
                else:
                    cells.insert(3,cells2[0])
                    cells.insert(6,cells2[-3])
                cells.append(ts)
                cells.append(penales)
                if penales:
                    cells.append(rAux2[0])
                    cells.append(rAux2[1][0])
                rows.append(cells)

print(rows)

df = pd.DataFrame(rows)
df.to_csv("output_pandas.csv", encoding='utf-8', index=False)
