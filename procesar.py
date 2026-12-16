import urllib.request
import zipfile
import io
import csv
import json
import sys

csv.field_size_limit(sys.maxsize)

URL = "http://rss.epublibre.org/csv"

print("Descargando ZIP desde epublibre...")
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as response:
    zip_data = response.read()

with zipfile.ZipFile(io.BytesIO(zip_data)) as z:
    csv_filename = [name for name in z.namelist() if name.lower().endswith('.csv')][0]
    with z.open(csv_filename) as f:
        text_stream = io.TextIOWrapper(f, encoding='utf-8', errors='replace')
        reader = csv.DictReader(text_stream, delimiter=',')
        
        libros = []
        for row in reader:
            titulo = (row.get('Título') or '').strip()
            enlaces = (row.get('Enlace(s)') or '').strip()
            
            if not titulo or not enlaces:
                continue
                
            # Si hay varios hashes separados por coma, tomamos el primero
            magnet_hash = enlaces.split(',')[0].strip()
            
            # Recortar sinopsis a 280 caracteres para que el JSON no pese demasiado
            sinopsis = (row.get('Sinopsis') or '').strip()
            if len(sinopsis) > 280:
                sinopsis = sinopsis[:277] + "..."
                
            libros.append({
                "id": (row.get('EPL Id') or '').strip(),
                "t": titulo,
                "a": (row.get('Autor') or '').strip(),
                "g": (row.get('Géneros') or '').strip(),
                "c": (row.get('Colección') or '').strip(),
                "vol": (row.get('Volumen') or '').strip(),
                "y": (row.get('Año publicación') or '').strip(),
                "pag": (row.get('Páginas') or '').strip(),
                "i": (row.get('Idioma') or '').strip(),
                "v": (row.get('Valoración') or '').strip(),
                "s": sinopsis,
                "m": magnet_hash
            })

print(f"Guardando {len(libros)} libros en catalogo.json...")
with open("catalogo.json", "w", encoding="utf-8") as out:
    json.dump(libros, out, ensure_ascii=False, separators=(',', ':'))

print("¡Catálogo generado con éxito!")
