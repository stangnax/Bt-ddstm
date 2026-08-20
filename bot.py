from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import os
import re
import time
import cloudscraper

def cargar_archivo(nombre_archivo):
    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, "r", encoding="utf-8") as f:
            return set(line.strip() for line in f if line.strip())
    return set()

def guardar_linea(nombre_archivo, texto):
    with open(nombre_archivo, "a", encoding="utf-8") as f:
        f.write(texto + "\n")

def bot_github():
    archivo_visitados = "dominios_visitados.txt"
    archivo_cola = "cola_pendiente.txt"
    archivo_comunidades = "comunidades_descubiertas.txt"

    visitados = cargar_archivo(archivo_visitados)
    cola = list(cargar_archivo(archivo_cola))
    comunidades_encontradas = cargar_archivo(archivo_comunidades)

    # CAMBIA ESTA URL POR LA WEB DONDE QUIERES EMPEZAR:
    seed_inicial = "https://sxyprn.com/"

    if not cola and not visitados:
        cola.append(seed_inicial)

    patron_dood = re.compile(r"dood\.[a-z]{2,10}/[ed]/[a-zA-Z0-9]+")
    scraper = cloudscraper.create_scraper()
    limite_paginas_por_sesion = 30
    contador = 0

    while cola and contador < limite_paginas_por_sesion:
        url_actual = cola.pop(0)
        if url_actual in visitados: continue
        try:
            response = scraper.get(url_actual, timeout=10)
            visitados.add(url_actual)
            guardar_linea(archivo_visitados, url_actual)
            if response.status_code != 200: continue
            
            # --- Lógica de detección y numeración ---
            if patron_dood.search(response.text):
                parsed = urlparse(url_actual)
                dominio = f"{parsed.scheme}://{parsed.netloc}"
                # Comprobamos si ya lo teníamos (limpiando el número previo para comparar)
                if not any(dominio in linea for linea in comunidades_encontradas):
                    comunidades_encontradas.add(dominio)
                    numero_sitio = len(comunidades_encontradas)
                    linea_numerada = f"{numero_sitio}. {dominio}"
                    guardar_linea(archivo_comunidades, linea_numerada)

            soup = BeautifulSoup(response.text, "html.parser")
            for link in soup.find_all("a", href=True):
                full_url = urljoin(url_actual, link["href"])
                if urlparse(full_url).netloc and full_url not in visitados and full_url not in cola:
                    cola.append(full_url)
                    guardar_linea(archivo_cola, full_url)
            contador += 1
            time.sleep(3)
        except Exception: continue

if __name__ == "__main__":
    bot_github()
