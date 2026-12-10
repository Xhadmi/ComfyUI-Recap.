"""Nodo que recorre la carpeta output de ComfyUI y calcula las estadísticas del año."""

import collections
import datetime
import json
import os
import random
import re
import wave

from .recap_common import CATEGORY, STATS_TYPE, RECAP_SUBFOLDER, LANGUAGES, MODEL_SLIDE, MESES, WEEKDAYS, T, fmt, output_dir

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".avif", ".jxl"}
VID_EXT = {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v", ".gif"}
AUD_EXT = {".wav", ".mp3", ".flac", ".ogg", ".opus", ".m4a", ".aac"}
OTHER_EXT = {".glb", ".gltf", ".obj", ".ply", ".fbx", ".stl", ".usdz", ".safetensors", ".txt", ".json"}

MODEL_EXT = (".safetensors", ".ckpt", ".gguf", ".pt", ".pth", ".sft", ".bin")
MODEL_KEYS = {"ckpt_name", "unet_name", "model_name", "model", "model_path", "diffusion_model", "base_model"}
SKIP_MODEL_HINTS = ("vae", "clip", "t5", "text_encoder", "umt5", "qwen_2.5", "llava", "upscale", "lora")
TEXT_KEYS = {"text", "prompt", "positive", "text_g", "text_l", "user_prompt", "positive_prompt", "caption", "string"}

STOPWORDS = set("""
the and with from that this into onto over under very more most some their there they them your have has
been were what when where which while about above below between after before during through without within
image photo picture style quality detailed details detail high highly best masterpiece ultra realistic
realism photorealistic resolution sharp focus background foreground lighting light shot camera view
looking wearing standing sitting front side left right center centre small large big long short wide
other each only also just like such than then here well even much many make made using used show shows
para como pero este esta esto estos estas sobre entre desde hasta donde cuando todo toda todos todas
tiene tienen muy más menos con sin por los las una unos unas del que qué ella ellos ellas imagen foto
estilo calidad fondo plano cámara luz delante detrás izquierda derecha
""".split())

WORD_RE = re.compile(r"[a-záéíóúñüàèìòùçäëïö]{4,}", re.IGNORECASE)


def _clean_model(name):
    base = os.path.basename(name.replace("\\", "/"))
    for ext in MODEL_EXT:
        if base.lower().endswith(ext):
            base = base[: -len(ext)]
    return base


def _image_size(path, ext):
    """Ancho y alto leyendo solo la cabecera (rápido incluso con miles de imágenes)."""
    try:
        if ext == ".png":
            with open(path, "rb") as f:
                head = f.read(24)
            if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
                return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def _media_seconds(path, ext):
    try:
        if ext == ".wav":
            with wave.open(path, "rb") as w:
                return w.getnframes() / float(w.getframerate() or 1)
        import av
        with av.open(path) as c:
            if c.duration:
                return c.duration / 1_000_000
            for s in c.streams:
                if s.duration and s.time_base:
                    return float(s.duration * s.time_base)
    except Exception:
        pass
    return 0.0


NOT_MAIN_MODEL = ("vae", "clip", "t5", "encoder", "control", "upscale", "esrgan", "lora", "ipadapter", "ip_adapter",
                  "style", "sam", "yolo", "bbox", "segm", "detector", "depth", "pose", "embedding", "audio_encoder", "llm")

# Familias de modelo por nombre de archivo o carpeta, de lo más concreto a lo más general.
FAMILIES = [(re.compile(rx), name) for rx, name in [
    (r"krea[\s._-]?2", "Krea 2"),
    (r"moss", "MOSS-Image"),
    (r"flux[\s._-]?2.*klein|klein", "FLUX.2 Klein"),
    (r"flux[\s._-]?2", "FLUX.2"),
    (r"kontext", "FLUX.1 Kontext"),
    (r"flux.*krea|krea.*flux", "FLUX.1 Krea"),
    (r"flux", "FLUX.1"),
    (r"minimax|(^|[\\/_\s-])h3([\s._-]|$)", "MiniMax H3"),
    (r"qwen[\s._-]?image.*edit", "Qwen-Image Edit"),
    (r"qwen[\s._-]?image", "Qwen-Image"),
    (r"hidream", "HiDream"),
    (r"z[\s._-]?image", "Z-Image"),
    (r"chroma", "Chroma"),
    (r"lumina", "Lumina"),
    (r"hunyuan.*video", "HunyuanVideo"),
    (r"hunyuan", "Hunyuan Image"),
    (r"wan[\s._-]?2[\s._]?5", "Wan 2.5"),
    (r"wan[\s._-]?2[\s._]?2", "Wan 2.2"),
    (r"wan[\s._-]?2[\s._]?1", "Wan 2.1"),
    (r"(^|[\\/_\s-])wan", "Wan"),
    (r"ltx[\s._-]?2", "LTX-2"),
    (r"ltx", "LTX-Video"),
    (r"cosmos", "Cosmos"),
    (r"omnigen", "OmniGen"),
    (r"sd[\s._-]?3|stable[\s._-]?diffusion[\s._-]?3", "SD 3.5"),
    (r"pony", "Pony (SDXL)"),
    (r"illustrious|noob", "Illustrious (SDXL)"),
    (r"sdxl|xl([_.-]|$)|(^|[_-])xl", "SDXL"),
    (r"sd[\s._-]?1[\s._]?5|v1-5|sd15", "SD 1.5"),
    (r"stable[\s._-]?audio", "Stable Audio"),
    (r"ace[\s._-]?step", "ACE-Step"),
    (r"cascade", "Stable Cascade"),
    (r"auraflow", "AuraFlow"),
    (r"pixart", "PixArt"),
    (r"kolors", "Kolors"),
    (r"sana", "Sana"),
]]


def model_family(path):
    low = path.replace("\\", "/").lower()
    for rx, name in FAMILIES:
        if rx.search(low):
            return name
    return None


def _steps_of(inputs):
    """Pasos de sampler de un nodo (KSampler, KSamplerAdvanced por tramos, schedulers…)."""
    steps = inputs.get("steps")
    if not isinstance(steps, int) or steps <= 0:
        return 0
    start, end = inputs.get("start_at_step"), inputs.get("end_at_step")
    if isinstance(start, int) and isinstance(end, int):
        return max(0, min(end, steps) - max(start, 0))
    return steps


def _read_png_meta(path, models, families, loras, nodes, words, resolutions, count_resolution=True, extra=None):
    from PIL import Image
    try:
        with Image.open(path) as im:
            if count_resolution:
                resolutions[f"{im.width}x{im.height}"] += 1
            raw = im.info.get("prompt")
    except Exception:
        return False
    if not raw:
        return True
    try:
        prompt = json.loads(raw)
    except Exception:
        return True
    if not isinstance(prompt, dict):
        return True

    file_models, file_fams, file_loras, file_nodes, file_words = set(), set(), set(), set(), set()
    file_steps, file_prompts = 0, set()
    for node in prompt.values():
        if not isinstance(node, dict):
            continue
        ctype = str(node.get("class_type") or "")
        if ctype:
            file_nodes.add(ctype)
        title = str((node.get("_meta") or {}).get("title", "")).lower()
        negative_node = "neg" in title or "negative" in ctype.lower()
        inputs = node.get("inputs") or {}
        file_steps += _steps_of(inputs)
        for k, v in inputs.items():
            if not isinstance(v, str):
                continue
            kl = k.lower()
            vl = v.lower().strip()
            if vl.endswith(MODEL_EXT):
                if "lora" in kl or "lora" in ctype.lower():
                    file_loras.add(_clean_model(v))
                elif not any(h in kl for h in NOT_MAIN_MODEL) and not any(h in ctype.lower() for h in ("vae", "clip", "upscale", "controlnet")):
                    file_models.add(_clean_model(v))
                    fam = model_family(v)
                    if fam:
                        file_fams.add(fam)
                continue
            if negative_node or "neg" in kl:
                continue
            # texto de prompt: entradas típicas, o cualquier texto con frases (no rutas ni JSON)
            looks_like_prose = len(vl.split()) >= 4 and not vl.startswith(("{", "[")) and "\\" not in vl
            if kl in TEXT_KEYS or looks_like_prose:
                file_prompts.add(v.strip())
                for w in WORD_RE.findall(vl):
                    if w not in STOPWORDS:
                        file_words.add(w)
    for c, st in ((models, file_models), (families, file_fams), (loras, file_loras), (nodes, file_nodes), (words, file_words)):
        c.update(st)
    if extra is not None:
        extra["steps"] += file_steps
        extra["prompts"].update(file_prompts)
        extra["max_loras"] = max(extra["max_loras"], len(file_loras))
    return True


def _longest_streak(days):
    if not days:
        return 0
    days = sorted(days)
    best = run = 1
    for a, b in zip(days, days[1:]):
        run = run + 1 if (b - a).days == 1 else 1
        best = max(best, run)
    return best


def scan_outputs(carpeta="", año=0, subcarpetas=True, leer_metadatos=True, max_metadatos=4000,
                 medir_duracion=True, progress=None):
    root_dir = carpeta.strip().strip('"') or output_dir()
    if not os.path.isdir(root_dir):
        raise FileNotFoundError(f"Folder not found / No existe la carpeta: {root_dir}")

    # Nunca se guarda la ruta completa (puede llevar el nombre de usuario): solo "output/..."
    # o el nombre de la carpeta escaneada.
    same_as_output = os.path.normcase(os.path.abspath(root_dir)) == os.path.normcase(os.path.abspath(output_dir()))
    display_root = "output" if same_as_output else os.path.basename(os.path.normpath(root_dir))

    def shown(path):
        return display_root + "/" + os.path.relpath(path, root_dir).replace(os.sep, "/")

    counts = collections.Counter()
    by_month = {m: collections.Counter() for m in range(1, 13)}
    by_day = collections.Counter()
    by_hour = collections.Counter()
    by_ext = collections.Counter()
    by_folder = collections.Counter()
    size_bytes = 0
    seconds = collections.Counter()
    png_files, media_files, img_files, meta_only = [], [], [], []
    by_weekday = collections.Counter()
    first_dt = last_dt = latest_dt = None
    biggest = None  # [bytes, ruta relativa]

    def lateness(d):
        # minutos desde las 06:00: las 04:37 cuentan como más tarde que las 23:50
        return (d.hour * 60 + d.minute - 360) % 1440

    for current, dirs, files in os.walk(root_dir):
        rel = os.path.relpath(current, root_dir)
        top = "" if rel == "." else rel.split(os.sep)[0]
        if top and (top == RECAP_SUBFOLDER or top.startswith(".")):
            dirs[:] = []
            continue
        if not subcarpetas:
            dirs[:] = []
        names = set(files)
        video_stems = {os.path.splitext(f)[0] for f in files if os.path.splitext(f)[1].lower() in VID_EXT}
        for f in files:
            stem, ext = os.path.splitext(f)
            ext = ext.lower()
            if ext in IMG_EXT:
                # PNG de metadatos que Video Helper Suite guarda junto a cada vídeo
                if stem in video_stems or stem.replace("-audio", "") in video_stems:
                    if ext == ".png":
                        meta_only.append(os.path.join(current, f))
                    continue
                kind = "imagenes"
            elif ext in VID_EXT:
                # VHS guarda X.mp4 (mudo) y X-audio.mp4: se cuenta solo uno
                if stem.endswith("-audio") and (stem[:-6] + ext) in names:
                    continue
                kind = "videos"
            elif ext in AUD_EXT:
                kind = "audios"
            elif ext in OTHER_EXT and ext not in (".txt", ".json"):
                kind = "otros"
            else:
                continue
            path = os.path.join(current, f)
            try:
                st = os.stat(path)
            except OSError:
                continue
            dt = datetime.datetime.fromtimestamp(st.st_mtime)
            if año and dt.year != año:
                continue
            counts[kind] += 1
            by_month[dt.month][kind] += 1
            by_day[dt.date()] += 1
            by_hour[dt.hour] += 1
            by_ext[ext] += 1
            by_folder["(raíz)" if rel == "." else top] += 1
            size_bytes += st.st_size
            by_weekday[dt.weekday()] += 1
            if first_dt is None or dt < first_dt:
                first_dt = dt
            if last_dt is None or dt > last_dt:
                last_dt = dt
            if latest_dt is None or lateness(dt) > lateness(latest_dt):
                latest_dt = dt
            if biggest is None or st.st_size > biggest[0]:
                biggest = [st.st_size, shown(path)]
            if kind == "imagenes":
                img_files.append((path, ext))
                if ext == ".png":
                    png_files.append(path)
            if kind in ("videos", "audios") and ext != ".gif":
                media_files.append((path, ext, kind))

    total = sum(counts.values())

    longest = {"videos": None, "audios": None}
    if medir_duracion:
        for i, (path, ext, kind) in enumerate(media_files):
            sec = _media_seconds(path, ext)
            seconds[kind] += sec
            if sec and (longest[kind] is None or sec > longest[kind][0]):
                longest[kind] = [round(sec, 1), shown(path)]
            if progress:
                progress("duración", i + 1, len(media_files))

    res_max = None
    formats = collections.Counter()
    total_px = 0
    for i, (path, ext) in enumerate(img_files):
        size = _image_size(path, ext)
        if size and size[0] and size[1]:
            total_px += size[0] * size[1]
            ratio = size[1] / size[0]
            formats["vertical" if ratio > 1.05 else "horizontal" if ratio < 0.95 else "square"] += 1
        if size and (res_max is None or size[0] * size[1] > res_max[0] * res_max[1]):
            res_max = [size[0], size[1], shown(path)]
        if progress and i % 200 == 0:
            progress("resolución", i + 1, len(img_files))

    models, families, loras, nodes, words, resolutions = (collections.Counter() for _ in range(6))
    extra = {"steps": 0, "prompts": set(), "max_loras": 0}
    sample = png_files
    if leer_metadatos and png_files:
        if max_metadatos and len(png_files) > max_metadatos:
            sample = random.Random(año or 1).sample(png_files, max_metadatos)
        for i, p in enumerate(sample):
            _read_png_meta(p, models, families, loras, nodes, words, resolutions, extra=extra)
            if progress:
                progress("metadatos", i + 1, len(sample))
        # PNG que Video Helper Suite guarda junto a cada vídeo: aportan modelos y palabras de los vídeos
        for p in meta_only[:max_metadatos or None]:
            if año:
                try:
                    if datetime.datetime.fromtimestamp(os.path.getmtime(p)).year != año:
                        continue
                except OSError:
                    continue
            _read_png_meta(p, models, families, loras, nodes, words, resolutions, count_resolution=False, extra=extra)
    else:
        sample = []

    scale = (len(png_files) / len(sample)) if sample else 1.0

    def top(counter, n=5):
        return [(k, int(round(v * scale))) for k, v in counter.most_common(n)]

    month_tot = {m: sum(c.values()) for m, c in by_month.items()}
    mes_top = max(month_tot.items(), key=lambda kv: kv[1]) if total else None
    dia_top = by_day.most_common(1)[0] if by_day else None
    night = sum(by_hour[h] for h in range(0, 6))

    stats = {
        "año": int(año or 0),
        "carpeta": display_root,
        "total": total,
        "imagenes": counts["imagenes"],
        "videos": counts["videos"],
        "audios": counts["audios"],
        "otros": counts["otros"],
        "por_mes": {m: dict(c, total=month_tot[m]) for m, c in by_month.items()},
        "mes_top": list(mes_top) if mes_top and mes_top[1] else None,
        "dia_top": [dia_top[0].isoformat(), dia_top[1]] if dia_top else None,
        "hora_top": by_hour.most_common(1)[0][0] if by_hour else None,
        "pct_noche": round(100 * night / total) if total else 0,
        "racha_max": _longest_streak(list(by_day)),
        "dias_activos": len(by_day),
        "gb": round(size_bytes / 1024 ** 3, 2),
        "segundos_video": round(seconds["videos"], 1),
        "segundos_audio": round(seconds["audios"], 1),
        "top_extensiones": by_ext.most_common(5),
        "top_carpetas": by_folder.most_common(5),
        "top_modelos": top(models),
        "top_familias": top(families),
        "top_loras": top(loras),
        "top_nodos": top(nodes),
        "top_palabras": top(words, 10),
        "top_resoluciones": top(resolutions),
        "res_max": res_max,
        "video_mas_largo": longest["videos"],
        "audio_mas_largo": longest["audios"],
        "dia_semana": list(by_weekday.most_common(1)[0]) if by_weekday else None,
        "mas_tardia": latest_dt.isoformat(timespec="minutes") if latest_dt else None,
        "primera": first_dt.isoformat(timespec="minutes") if first_dt else None,
        "ultima": last_dt.isoformat(timespec="minutes") if last_dt else None,
        "bytes_total": size_bytes,
        "mas_pesado": biggest,
        "formatos": dict(formats),
        "megapixeles": round(total_px / 1e6, 1),
        "pasos": int(round(extra["steps"] * scale)),
        "modelos_distintos": len(models),
        "loras_distintos": len(loras),
        "max_loras_apilados": extra["max_loras"],
        "palabras_escritas": int(round(sum(len(t.split()) for t in extra["prompts"]) * scale)),
        "prompts_unicos": len(extra["prompts"]),
        "pngs_analizados": len(sample),
        "pngs_totales": len(png_files),
    }
    return stats


SUMMARY = {
    "es": {"title": "=== ComfyUI Recap · {y} ===", "all": "todos los años", "folder": "Carpeta", "total": "Total: {n} archivos ({gb} GB) en {d} días activos",
           "kinds": "  Imágenes: {i} · Vídeos: {v} · Audios: {a} · Otros: {o}", "mins": "  Minutos de vídeo: {v} · Minutos de audio: {a}",
           "month": "Mes más productivo", "day": "Día récord", "hour": "Hora favorita: {h}:00 · De madrugada (00-06 h): {p}%",
           "streak": "Racha más larga: {n} días seguidos", "per_month": "Por mes", "maxres": "Imagen más grande",
           "longest_video": "Vídeo más largo", "longest_audio": "Audio más largo", "biggest": "Archivo más pesado",
           "first_last": "Primera → última", "latest": "más tardía", "weekday": "Día de la semana", "formats": "Formatos",
           "numbers": "Megapíxeles: {mp} · Pasos de sampler: {st} · Modelos distintos: {m} · LoRAs distintos: {l} (hasta {ml} a la vez) · Palabras en prompts: {w}",
           "lists": ("Familias", "Modelos", "LoRAs", "Resoluciones", "Nodos", "Palabras", "Carpetas"), "root": "(raíz)",
           "sample": "(Metadatos leídos de {a} de {b} PNG; si es una muestra, los recuentos de modelos y palabras son estimados)"},
    "en": {"title": "=== ComfyUI Recap · {y} ===", "all": "all years", "folder": "Folder", "total": "Total: {n} files ({gb} GB) over {d} active days",
           "kinds": "  Images: {i} · Videos: {v} · Audio: {a} · Other: {o}", "mins": "  Video minutes: {v} · Audio minutes: {a}",
           "month": "Busiest month", "day": "Record day", "hour": "Favourite hour: {h}:00 · Late night (00-06): {p}%",
           "streak": "Longest streak: {n} days in a row", "per_month": "Per month", "maxres": "Biggest image",
           "longest_video": "Longest video", "longest_audio": "Longest audio", "biggest": "Heaviest file",
           "first_last": "First → last", "latest": "latest", "weekday": "Weekday", "formats": "Formats",
           "numbers": "Megapixels: {mp} · Sampler steps: {st} · Different models: {m} · Different LoRAs: {l} (up to {ml} at once) · Words in prompts: {w}",
           "lists": ("Families", "Models", "LoRAs", "Resolutions", "Nodes", "Words", "Folders"), "root": "(root)",
           "sample": "(Metadata read from {a} of {b} PNGs; if sampled, model and word counts are estimates)"},
}


def stats_summary(stats, lang="en"):
    S = SUMMARY[lang]
    f = lambda n: fmt(n, lang)
    L = [S["title"].format(y=stats["año"] or S["all"]),
         f"{S['folder']}: {stats['carpeta']}",
         S["total"].format(n=f(stats["total"]), gb=stats["gb"], d=stats["dias_activos"]),
         S["kinds"].format(i=f(stats["imagenes"]), v=f(stats["videos"]), a=f(stats["audios"]), o=f(stats["otros"]))]
    if stats["segundos_video"] or stats["segundos_audio"]:
        L.append(S["mins"].format(v=f"{stats['segundos_video'] / 60:.1f}", a=f"{stats['segundos_audio'] / 60:.1f}"))
    if stats["mes_top"]:
        m, n = stats["mes_top"]
        L.append(f"{S['month']}: {MESES[lang][m - 1]} ({f(n)})")
    if stats["dia_top"]:
        L.append(f"{S['day']}: {stats['dia_top'][0]} ({f(stats['dia_top'][1])})")
    if stats["hora_top"] is not None:
        L.append(S["hour"].format(h=f"{stats['hora_top']:02d}", p=stats["pct_noche"]))
    L.append(S["streak"].format(n=stats["racha_max"]))
    L.append(f"{S['per_month']}: " + ", ".join(f"{MESES[lang][m - 1][:3]} {f(c['total'])}"
                                              for m, c in sorted(stats["por_mes"].items(), key=lambda kv: int(kv[0]))))
    if stats.get("res_max"):
        w, h, name = stats["res_max"]
        L.append(f"{S['maxres']}: {w}x{h} ({w * h / 1e6:.1f} MP) · {name}")
    for key, label in (("video_mas_largo", "longest_video"), ("audio_mas_largo", "longest_audio")):
        if stats.get(key):
            L.append(f"{S[label]}: {stats[key][0]} s · {stats[key][1]}")
    if stats.get("mas_pesado"):
        L.append(f"{S['biggest']}: {stats['mas_pesado'][0] / 1024 ** 2:.1f} MB · {stats['mas_pesado'][1]}")
    if stats.get("primera"):
        L.append(f"{S['first_last']}: {stats['primera'].replace('T', ' ')} → {stats['ultima'].replace('T', ' ')} · "
                 f"{S['latest']}: {stats['mas_tardia'].replace('T', ' ')}")
    if stats.get("dia_semana"):
        L.append(f"{S['weekday']}: {WEEKDAYS[lang][stats['dia_semana'][0]]} ({f(stats['dia_semana'][1])})")
    if stats.get("formatos"):
        L.append(f"{S['formats']}: " + ", ".join(f"{T[lang]['formats'][k].lower()} {f(v)}" for k, v in sorted(stats['formatos'].items(), key=lambda kv: -kv[1])))
    L.append(S["numbers"].format(mp=f(stats.get("megapixeles", 0)), st=f(stats.get("pasos", 0)), m=stats.get("modelos_distintos", 0),
                                 l=stats.get("loras_distintos", 0), ml=stats.get("max_loras_apilados", 0), w=f(stats.get("palabras_escritas", 0))))
    keys = ("top_familias", "top_modelos", "top_loras", "top_resoluciones", "top_nodos", "top_palabras", "top_carpetas")
    for key, name in zip(keys, S["lists"]):
        if stats.get(key):
            L.append(f"{name}: " + ", ".join(f"{S['root'] if k == '(raíz)' else k} ({f(v)})" for k, v in stats[key]))
    if stats["pngs_totales"]:
        L.append(S["sample"].format(a=f(stats["pngs_analizados"]), b=f(stats["pngs_totales"])))
    return "\n".join(L)


class RecapScan:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "year": ("INT", {"default": datetime.date.today().year, "min": 0, "max": 2100,
                                 "tooltip": "Year to summarise (by file modification date). 0 = all years."}),
                "subfolders": ("BOOLEAN", {"default": True}),
                "read_metadata": ("BOOLEAN", {"default": True,
                                              "tooltip": "Reads the workflow embedded in PNGs to find models, LoRAs, resolutions and words."}),
                "max_metadata": ("INT", {"default": 4000, "min": 0, "max": 1000000,
                                         "tooltip": "Maximum PNGs to open (random sample). 0 = all."}),
                "measure_duration": ("BOOLEAN", {"default": True, "tooltip": "Adds up video and audio minutes."}),
                "language": (LANGUAGES, {"tooltip": "Language of the text summary."}),
                "model_slide": (MODEL_SLIDE, {"tooltip": "Favourite model slide: by family (Krea 2, FLUX.2 Klein…), by file name, or off."}),
                "lora_slide": ("BOOLEAN", {"default": True, "tooltip": "Show the favourite LoRA slide."}),
                "top_word_slide": ("BOOLEAN", {"default": True, "tooltip": "Show the most-typed word slide. Turn off if your prompts are private."}),
                "max_slides": ("INT", {"default": 18, "min": 3, "max": 30,
                                       "tooltip": "Includes cover and ending. If there are more, the least interesting ones are dropped first."}),
            },
            "optional": {
                "folder": ("STRING", {"default": "", "tooltip": "Empty = ComfyUI's output folder."}),
            },
        }

    RETURN_TYPES = (STATS_TYPE, "STRING")
    RETURN_NAMES = ("stats", "summary")
    FUNCTION = "run"
    CATEGORY = CATEGORY
    OUTPUT_NODE = True
    DESCRIPTION = "Counts what you generated this year (images, videos, audio) and finds your records."

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")  # la carpeta cambia aunque las entradas no

    def run(self, year, subfolders, read_metadata, max_metadata, measure_duration, language="en", model_slide="family",
            lora_slide=True, top_word_slide=True, max_slides=18, folder=""):
        pbar = None
        try:
            import comfy.utils
            pbar_holder = {}

            def progress(stage, i, n):
                if stage not in pbar_holder:
                    pbar_holder[stage] = comfy.utils.ProgressBar(n)
                pbar_holder[stage].update_absolute(i, n)
            pbar = progress
        except Exception:
            pass
        stats = scan_outputs(folder, year, subfolders, read_metadata, max_metadata, measure_duration, pbar)
        stats["slides"] = {"model": model_slide, "lora": lora_slide, "word": top_word_slide, "max": max_slides}
        summary = stats_summary(stats, language)
        out = os.path.join(output_dir(), RECAP_SUBFOLDER)
        os.makedirs(out, exist_ok=True)
        tag = stats["año"] or "total"
        with open(os.path.join(out, f"recap_{tag}.json"), "w", encoding="utf-8") as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        with open(os.path.join(out, f"recap_{tag}.txt"), "w", encoding="utf-8") as f:
            f.write(summary)
        print(summary)
        return {"ui": {"text": [summary]}, "result": (stats, summary)}
