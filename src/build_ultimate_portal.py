import os
import json
import fitz

root_dir = '/Users/kambiztabrizi/Desktop/Rulltrappor'
app_dir = '/Users/kambiztabrizi/Desktop/rulltrappor-app'

def detect_type(fn, text):
    combined = (fn + ' ' + text).lower()
    if any(k in combined for k in ['felkod', 'error', 'fault', 'troubleshooting', 'diagnos', 'lathund', 'tsg', 'problembehebung']):
        return 'Felkoder & Felsökning'
    elif any(k in combined for k in ['schema', 'drawing', 'ritning', 'diagram', 'kopplingsschema']):
        return 'Elscheman & Ritningar'
    elif any(k in combined for k in ['spare part', 'reservdel', 'parts leaflet', 'ersatzteil', 'spare-parts']):
        return 'Reservdelskatalog'
    elif any(k in combined for k in ['commissioning', 'igångkörning', 'driftsättning', 'startupp', 'programming', 'parameter', 'dipswitch', 'set-up']):
        return 'Driftsättning & Parametrar'
    elif any(k in combined for k in ['maintenance', 'underhåll', 'service', 'reparation', 'repair', 'smörj', 'lubricat', 'oljebyte', 'checklista']):
        return 'Service & Underhåll'
    elif any(k in combined for k in ['manual', 'handbok', 'anvisning', 'instruction', 'operating', 'bruksanvisning', 'drifthandbok']):
        return 'Manualer & Instruktioner'
    return 'Övrig teknisk info'

def detect_lang(fn, text):
    combined = (fn + ' ' + text).lower()
    if '_se' in fn.lower() or 'svenska' in combined or 'underhåll' in combined or 'rulltrappa' in combined or 'felsökning' in combined:
        return 'Svenska'
    elif '_de' in fn.lower() or 'betriebsanleitung' in combined:
        return 'Tyska'
    elif '_en' in fn.lower() or 'manual' in combined or 'escalator' in combined:
        return 'Engelska'
    return 'Svenska / Engelska'

def detect_model(brand, rel_path, fn):
    import unicodedata
    low = unicodedata.normalize('NFC', (rel_path + " " + fn).lower())
    if brand == "TKE":
        if "velino" in low: return "Velino"
        if "tugela" in low: return "Tugela"
        if "victoria" in low: return "Victoria"
        if "orinoco" in low: return "Orinoco"
        if "iwalk" in low: return "iWalk"
        if "gec" in low: return "GEC Styrning"
        if "s7" in low: return "S7 Styrning"
        if "ect-" in low or "ect " in low or "ect_" in low or "ect styrning" in low or "/ect" in low: return "ECT Styrning"
        if "ft900" in low or "ft90" in low: return "FT900"
        if "smörj" in low or "smorj" in low or "lubricat" in low or "pump" in low: return "Smörjsystem"
        if "vacon" in low or "frekvens" in low or "rsgd" in low or "mjukstart" in low: return "Drivsystem & VFD"
        return "Allmänt / Komponenter"
    elif brand == "Kone":
        if "eco3000" in low or "501" in low: return "ECO3000 / 501"
        if "travelmaster" in low or "transitmaster" in low: return "TransitMaster"
        if "vario" in low or "o&k" in low or "401" in low or "301" in low: return "Vario / O&K"
        return "Allmänt / Instruktioner"
    elif brand == "Schindler":
        if "9300" in low: return "Schindler 9300"
        if "9500" in low or "9700" in low: return "Schindler 9700"
        if "miconic" in low or "mic-" in low or "mic_" in low: return "Miconic F"
        return "Allmänt / Service"
    elif brand == "Otis":
        if "506" in low: return "506 NCE / NPE"
        if "513" in low: return "513 BPE / NPE"
        if "606" in low: return "606 NCT / Travolator"
        if "ecs-3" in low or "ecs3" in low: return "ECS-3 Kontroller"
        if "otec" in low: return "OTEC 2020"
        return "Allmänt"
    elif brand == "ALT Hiss":
        if "omron" in low: return "OMRON Styrsystem"
        return "Allmänt"
    elif brand == "Cibe Kalea":
        return "A5000 / A7000"
    elif brand == "Rullab":
        return "M238"
    return "Allmänt"

def clean_title(fn, brand):
    name = fn[:-4].strip() if (fn.lower().endswith(".pdf") or fn.lower().endswith(".png")) else fn.strip()
    for b in [f"{brand}_", f"{brand.upper()}_", f"{brand.lower()}_", "TKE_", "KONE_", "Schindler_", "Otis_", "ALT_", "Cibe_"]:
        if name.startswith(b):
            name = name[len(b):]
    name = name.replace("_", " ").replace("  ", " ").strip()
    return name

catalog = []
for root, dirs, files in os.walk(root_dir):
    if '_Dubbletter_Arkiv' in root:
        continue
    for f in sorted(files):
        if not (f.lower().endswith('.pdf') or f.lower().endswith('.png')):
            continue
        full_path = os.path.join(root, f)
        rel_path = os.path.relpath(full_path, root_dir)
        parts = rel_path.split(os.sep)
        brand = parts[0] if len(parts) > 1 else 'Övergripande'
        
        pages = 1
        sample = ''
        if f.lower().endswith('.pdf'):
            try:
                doc = fitz.open(full_path)
                pages = len(doc)
                for p in doc[:2]:
                    sample += (p.get_text() or '') + ' '
            except:
                pages = 0
                sample = ''
        else:
            sample = 'smörjtider smörjsystem underhåll skiss tabell'
            
        doc_type = detect_type(f, sample[:500])
        lang = detect_lang(f, sample[:500])
        model_name = detect_model(brand, rel_path, f)
        cleant = clean_title(f, brand)
        rel_folder = os.path.dirname(rel_path)
        
        catalog.append({
            'title': cleant,
            'filename': f,
            'rel_path': rel_path,
            'brand': brand,
            'model': model_name,
            'type': doc_type,
            'language': lang,
            'pages': pages,
            'folder': rel_folder if rel_folder else 'Rotmappen'
        })

catalog.sort(key=lambda x: (x['brand'], x['model'], x['title']))

# Load Blob URLs
blob_map_path = os.path.join(app_dir, 'blob_map.json')
blob_map = {}
if os.path.exists(blob_map_path):
    with open(blob_map_path, 'r', encoding='utf-8') as f:
        blob_map = json.load(f)
    print(f"Laddade {len(blob_map)} Blob URLs från {blob_map_path}")

for item in catalog:
    if item['rel_path'] in blob_map:
        item['rel_path'] = blob_map[item['rel_path']]

# Load KB
kb_path = os.path.join(app_dir, 'kb_felkoder.json')
with open(kb_path, 'r', encoding='utf-8') as f:
    kb_data = json.load(f)

for hit in kb_data:
    m = hit.get('manual', '')
    if m.startswith('http'):
        continue
    if m in blob_map:
        hit['manual'] = blob_map[m]
    else:
        for k, v in blob_map.items():
            if k.endswith(m) or m in k:
                hit['manual'] = v
                break

json_catalog = json.dumps(catalog, ensure_ascii=False)
json_kb = json.dumps(kb_data, ensure_ascii=False)

with open('/Users/kambiztabrizi/.gemini/antigravity/brain/91d98926-799f-4985-9b51-acf5b60c48e4/scratch/portal_template.html', 'r', encoding='utf-8') as f:
    template = f.read()

final_html = template.replace('JSON_CATALOG_PLACEHOLDER', json_catalog).replace('JSON_KB_PLACEHOLDER', json_kb)

out_path = os.path.join(root_dir, 'index.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(final_html)

app_index_path = os.path.join(app_dir, 'index.html')
with open(app_index_path, 'w', encoding='utf-8') as f:
    f.write(final_html)

print("Portal genererad!")
print(f"Storlek: {len(final_html)} bytes")
