import urllib.request
import zipfile
import io
import csv
import json
import sys

# Aumentar límite de tamaño de campo CSV por si hay sinopsis muy largas
csv.field_size_limit(sys.maxsize)

URL = "http://rss.epublibre.org/csv"

print("Descargando ZIP desde epublibre...")
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as response:
    zip_data = response.read()

print("Descomprimiendo y leyendo CSV...")
with zipfile.ZipFile(io.BytesIO(zip_data)) as z:
    # Busca el primer archivo .csv dentro del zip
    csv_filename = [name for name in z.namelist() if name.lower().endswith('.csv')][0]
    with z.open(csv_filename) as f:
        # Decodificar en UTF-8 ignorando caracteres corruptos si los hubiera
        text_stream = io.TextIOWrapper(f, encoding='utf-8', errors='replace')
        
        # Detectar si usa coma o punto y coma como separador
        sample = text_stream.read(4096)
        text_stream.seek(0)
        delimiter = ';' if sample.count(';') > sample.count(',') else ','
        
        reader = csv.DictReader(text_stream, delimiter=delimiter)
        
        libros = []
        for row in reader:
            # Normalizar nombres de columnas (epublibre suele usar Título, Autor, Géneros, Magnet, Portada, Valoración, etc.)
            # Buscamos coincidencias flexibles por si llevan tilde o mayúsculas
            clean_row = {k.strip().lower(): (v.strip() if v else "") for k, v in row.items() if k}
            
            titulo = clean_row.get('título') or clean_row.get('titulo') or ''
            autor = clean_row.get('autor') or clean_row.get('autores') or ''
            generos = clean_row.get('géneros') or clean_row.get('generos') or ''
            magnet = clean_row.get('magnet') or clean_row.get('enlaces') or ''
            portada = clean_row.get('portada') or ''
            valoracion = clean_row.get('valoración') or clean_row.get('valoracion') or ''
            
            if titulo and magnet:
                libros.append({
                    "t": titulo,
                    "a": autor,
                    "g": generos,
                    "m": magnet,
                    "p": portada,
                    "v": valoracion
                })

# Invertir orden para que los últimos añadidos salgan primero (opcional)
libros.reverse()

print(f"Guardando {len(libros)} libros en catalogo.json...")
with open("catalogo.json", "w", encoding="utf-8") as out:
    json.dump(libros, out, ensure_ascii=False, separators=(',', ':'))

print("¡Proceso completado!")
