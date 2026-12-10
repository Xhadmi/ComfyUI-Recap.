"""Textos, formato de números, diapositivas y fuentes compartidos por los nodos de ComfyUI Recap."""

import datetime
import os

CATEGORY = "Recap"
STATS_TYPE = "RECAP_STATS"

MESES = {
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
           "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
}

# Textos visibles de las diapositivas. {n}, {y}, {d} se rellenan al construirlas.
T = {
    "es": {
        "intro_sub": "Mi año creando en ComfyUI",
        "intro_sub_all": "Todo lo que he creado en ComfyUI",
        "all_time": "TODO",
        "total_label": "ESTE AÑO HE CREADO",
        "total_label_all": "EN TOTAL HE CREADO",
        "total_sub": "archivos generados",
        "img_label": "IMÁGENES",
        "vid_label": "VÍDEOS",
        "aud_label": "AUDIOS",
        "pct_sub": "el {n}% de todo lo que creé",
        "min_video": "{n} minutos de vídeo",
        "sec_video": "{n} segundos de vídeo",
        "min_audio": "{n} minutos de audio",
        "sec_audio": "{n} segundos de audio",
        "min_video_1": "1 minuto de vídeo",
        "min_audio_1": "1 minuto de audio",
        "month_label": "MI MES MÁS PRODUCTIVO",
        "month_sub": "{n} archivos",
        "day_label": "MI DÍA RÉCORD",
        "day_sub": "{n} archivos en un solo día",
        "owl_label": "MODO BÚHO",
        "owl_sub": "creado entre las 00:00 y las 06:00",
        "hour_label": "MI HORA FAVORITA",
        "hour_sub": "la hora en que más genero",
        "streak_label": "MI MEJOR RACHA",
        "streak_big": "{n} DÍAS",
        "streak_sub": "seguidos generando",
        "model_label": "MI MODELO FAVORITO",
        "model_sub": "usado en {n} imágenes",
        "lora_label": "MI LORA FAVORITO",
        "lora_sub": "usado en {n} imágenes",
        "maxres_label": "MI IMAGEN MÁS GRANDE",
        "maxres_sub": "{n} megapíxeles",
        "res_label": "MI TAMAÑO FAVORITO",
        "res_sub": "{n} imágenes a esta resolución",
        "word_label": "LA PALABRA QUE MÁS ESCRIBÍ",
        "word_sub": "aparece en {n} prompts",
        "lvideo_label": "MI VÍDEO MÁS LARGO",
        "lvideo_sub": "de {n} vídeos generados",
        "laudio_label": "MI AUDIO MÁS LARGO",
        "laudio_sub": "de {n} audios generados",
        "weekday_label": "MI DÍA DE LA SEMANA",
        "weekday_sub": "los {d} son lo mío",
        "latest_label": "MI GENERACIÓN MÁS TARDÍA",
        "latest_sub": "el {d} seguía generando",
        "latest_sub_night": "la noche del {d} seguía generando",
        "firstlast_label": "MI AÑO, DE PRINCIPIO A FIN",
        "firstlast_sub": "primera a las {a} · última a las {b}",
        "storage_label": "ESPACIO EN DISCO",
        "storage_sub": "el archivo más pesado: {n}",
        "format_label": "MI FORMATO FAVORITO",
        "format_sub": "el {n}% de mis imágenes",
        "formats": {"vertical": "VERTICAL", "horizontal": "HORIZONTAL", "square": "CUADRADO"},
        "mp_label": "MEGAPÍXELES GENERADOS",
        "mp_sub": "a tamaño pantalla, empapelarían {n} {u}",
        "mp_units": (("campo de fútbol", "campos de fútbol"), ("pista de baloncesto", "pistas de baloncesto"),
                     ("mesa de ping-pong", "mesas de ping-pong")),
        "chart_label": "MI AÑO MES A MES",
        "chart_sub": "una media de {n} archivos al mes",
        "steps_label": "PASOS DE SAMPLER",
        "steps_sub": "a paso humano, {n} {u}",
        "steps_units": (("vuelta al mundo", "vueltas al mundo"), ("maratón", "maratones"), ("kilómetro", "kilómetros")),
        "variety_label": "MODELOS DISTINTOS",
        "variety_sub": "{l} LoRAs distintos · hasta {m} a la vez",
        "variety_sub_nolora": "en todo el año",
        "words_label": "EN PROMPTS HE ESCRITO",
        "words_units": (("QUIJOTE", "QUIJOTES"), ("PRINCIPITO", "PRINCIPITOS")),
        "words_sub": "unas {n} palabras",
        "words_big_plain": "{n} PALABRAS",
        "words_sub_plain": "unas {n} páginas de libro",
        "end_big": "NOS VEMOS EN {y}",
        "end_big_all": "SEGUIMOS CREANDO",
        "end_sub": "{n} días creando",
    },
    "en": {
        "intro_sub": "My year creating in ComfyUI",
        "intro_sub_all": "Everything I've made in ComfyUI",
        "all_time": "ALL TIME",
        "total_label": "THIS YEAR I CREATED",
        "total_label_all": "IN TOTAL I CREATED",
        "total_sub": "generated files",
        "img_label": "IMAGES",
        "vid_label": "VIDEOS",
        "aud_label": "AUDIO",
        "pct_sub": "{n}% of everything I made",
        "min_video": "{n} minutes of video",
        "sec_video": "{n} seconds of video",
        "min_audio": "{n} minutes of audio",
        "sec_audio": "{n} seconds of audio",
        "min_video_1": "1 minute of video",
        "min_audio_1": "1 minute of audio",
        "month_label": "MY MOST PRODUCTIVE MONTH",
        "month_sub": "{n} files",
        "day_label": "MY RECORD DAY",
        "day_sub": "{n} files in a single day",
        "owl_label": "NIGHT OWL MODE",
        "owl_sub": "made between midnight and 6 AM",
        "hour_label": "MY FAVOURITE HOUR",
        "hour_sub": "when I generate the most",
        "streak_label": "MY LONGEST STREAK",
        "streak_big": "{n} DAYS",
        "streak_sub": "in a row generating",
        "model_label": "MY FAVOURITE MODEL",
        "model_sub": "used in {n} images",
        "lora_label": "MY FAVOURITE LORA",
        "lora_sub": "used in {n} images",
        "maxres_label": "MY BIGGEST IMAGE",
        "maxres_sub": "{n} megapixels",
        "res_label": "MY FAVOURITE SIZE",
        "res_sub": "{n} images at this resolution",
        "word_label": "THE WORD I TYPED THE MOST",
        "word_sub": "appears in {n} prompts",
        "lvideo_label": "MY LONGEST VIDEO",
        "lvideo_sub": "out of {n} videos generated",
        "laudio_label": "MY LONGEST AUDIO",
        "laudio_sub": "out of {n} audio files generated",
        "weekday_label": "MY DAY OF THE WEEK",
        "weekday_sub": "{d} are my thing",
        "latest_label": "MY LATEST GENERATION",
        "latest_sub": "still generating on {d}",
        "latest_sub_night": "still generating on the night of {d}",
        "firstlast_label": "MY YEAR, START TO FINISH",
        "firstlast_sub": "first at {a} · last at {b}",
        "storage_label": "DISK SPACE",
        "storage_sub": "heaviest file: {n}",
        "format_label": "MY FAVOURITE FORMAT",
        "format_sub": "{n}% of my images",
        "formats": {"vertical": "PORTRAIT", "horizontal": "LANDSCAPE", "square": "SQUARE"},
        "mp_label": "MEGAPIXELS GENERATED",
        "mp_sub": "at screen size, enough to wallpaper {n} {u}",
        "mp_units": (("football pitch", "football pitches"), ("basketball court", "basketball courts"),
                     ("ping-pong table", "ping-pong tables")),
        "chart_label": "MY YEAR MONTH BY MONTH",
        "chart_sub": "an average of {n} files a month",
        "steps_label": "SAMPLER STEPS",
        "steps_sub": "walked, that's {n} {u}",
        "steps_units": (("trip around the world", "trips around the world"), ("marathon", "marathons"), ("kilometre", "kilometres")),
        "variety_label": "DIFFERENT MODELS",
        "variety_sub": "{l} different LoRAs · up to {m} at once",
        "variety_sub_nolora": "across the whole year",
        "words_label": "IN PROMPTS I WROTE",
        "words_units": (("DON QUIXOTE", "DON QUIXOTES"), ("LITTLE PRINCE", "LITTLE PRINCES")),
        "words_sub": "about {n} words",
        "words_big_plain": "{n} WORDS",
        "words_sub_plain": "about {n} book pages",
        "end_big": "SEE YOU IN {y}",
        "end_big_all": "STILL CREATING",
        "end_sub": "{n} days creating",
    },
}

LANGUAGES = ["en", "es"]


def fmt(n, lang="es"):
    """12483 -> '12.483' (es) o '12,483' (en)."""
    s = f"{int(round(n)):,}"
    return s.replace(",", ".") if lang == "es" else s


MESES_CORTOS = {
    "es": ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
    "en": ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"],
}
INICIALES = {"es": list("EFMAMJJASOND"), "en": list("JFMAMJJASOND")}
WEEKDAYS = {
    "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
WEEKDAYS_PLURAL = {
    "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos"],
    "en": ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays"],
}

# Comparaciones (aproximadas, para jugar)
STRIDE_M = 0.75                 # un paso humano
MARATHON_KM = 42.195
EARTH_KM = 40075.0
SCREEN_PX_M2 = (0.0254 / 96) ** 2   # un píxel a 96 ppp
AREAS_M2 = (7140.0, 420.0, 4.18)    # campo de fútbol 105×68, pista de baloncesto 28×15, mesa de ping-pong
QUIJOTE_WORDS = 380000
PRINCIPITO_WORDS = 16000
WORDS_PER_PAGE = 250


def fmt_dec(x, lang="es", digits=1):
    """Número con decimales solo si es pequeño: 1,8 / 21 / 1.234."""
    if abs(x) >= 10:
        return fmt(x, lang)
    s = f"{x:.{digits}f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") if lang == "es" else s


def plural(x, pair):
    return pair[0] if abs(x - 1) < 0.05 else pair[1]


def fmt_size(nbytes, lang="es"):
    gb = nbytes / 1024 ** 3
    if gb >= 1:
        return f"{fmt_dec(gb, lang)} GB"
    return f"{fmt_dec(nbytes / 1024 ** 2, lang)} MB"


def fmt_duration(sec):
    sec = int(round(sec))
    if sec < 60:
        return f"{sec} s"
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def short_date(d, lang, with_year=False):
    txt = f"{d.day} {MESES_CORTOS[lang][d.month - 1]}" if lang == "es" else f"{MESES_CORTOS[lang][d.month - 1]} {d.day}"
    return f"{txt} {d.year}" if with_year else txt


def long_date(d, lang):
    return f"{d.day} de {MESES[lang][d.month - 1]}" if lang == "es" else f"{MESES[lang][d.month - 1]} {d.day}"


def dur_text(seconds, kind, lang):
    t = T[lang]
    if 60 <= seconds < 90:
        return t[f"min_{kind}_1"]
    if seconds >= 60:
        return t[f"min_{kind}"].format(n=fmt(seconds / 60, lang))
    return t[f"sec_{kind}"].format(n=fmt(seconds, lang))


# Si sobran diapositivas, se quitan en este orden (primero las menos interesantes).
DROP_ORDER = ["resolution", "hour", "night", "audio", "firstlast", "storage", "longest_audio", "format", "videos",
              "streak", "day", "variety", "lora", "megapixels", "maxres", "steps", "latest", "weekday",
              "longest_video", "words", "month", "chart", "word", "model", "images", "total"]

MODEL_SLIDE = ["family", "filename", "off"]


def build_slides(stats, titulo, lang="en"):
    """Lista ordenada de diapositivas: dict(kind, label, big, sub, value, suffix[, bars]).

    value es el número que el render local anima contando (None si el texto grande no es
    una cifra) y suffix lo que va detrás de la cifra ("MP"). big ya va formateado como el final.
    """
    t = T[lang]
    year = stats.get("año") or 0
    total = stats.get("total", 0)
    opts = stats.get("slides") or {}
    maximo = int(opts.get("max", 18))
    middle = []

    def mid(kind, label, big, sub, value=None, suffix="", **extra):
        middle.append(dict(kind=kind, label=label, big=big, sub=sub, value=value, suffix=suffix, **extra))

    intro = dict(kind="intro", label=titulo.upper(), big=str(year) if year else t["all_time"],
                 sub=t["intro_sub"] if year else t["intro_sub_all"], value=None, suffix="")

    mid("total", t["total_label"] if year else t["total_label_all"], fmt(total, lang), t["total_sub"], total)

    # --- imágenes
    if stats.get("imagenes"):
        n = stats["imagenes"]
        mid("images", t["img_label"], fmt(n, lang), t["pct_sub"].format(n=round(100 * n / max(total, 1))), n)
    if stats.get("res_max"):
        w, h = stats["res_max"][:2]
        mp = w * h / 1e6
        mid("maxres", t["maxres_label"], f"{w} × {h}", t["maxres_sub"].format(n=fmt_dec(mp, lang) if mp < 10 else fmt(mp, lang)))
    if stats.get("megapixeles"):
        mp = stats["megapixeles"]
        area = mp * 1e6 * SCREEN_PX_M2
        for unit_area, names in zip(AREAS_M2, t["mp_units"]):
            if area >= unit_area or unit_area == AREAS_M2[-1]:
                k = area / unit_area
                break
        mid("megapixels", t["mp_label"], f"{fmt(mp, lang)} MP", t["mp_sub"].format(n=fmt_dec(k, lang), u=plural(k, names)),
            int(round(mp)), " MP")
    fm = stats.get("formatos") or {}
    if sum(fm.values()):
        k, n = max(fm.items(), key=lambda kv: kv[1])
        mid("format", t["format_label"], t["formats"][k], t["format_sub"].format(n=round(100 * n / sum(fm.values()))))

    # --- vídeo y audio
    if stats.get("videos"):
        n = stats["videos"]
        sub = dur_text(stats["segundos_video"], "video", lang) if stats.get("segundos_video") else \
            t["pct_sub"].format(n=round(100 * n / max(total, 1)))
        mid("videos", t["vid_label"], fmt(n, lang), sub, n)
    if stats.get("video_mas_largo"):
        mid("longest_video", t["lvideo_label"], fmt_duration(stats["video_mas_largo"][0]),
            t["lvideo_sub"].format(n=fmt(stats["videos"], lang)))
    if stats.get("audios"):
        n = stats["audios"]
        sub = dur_text(stats["segundos_audio"], "audio", lang) if stats.get("segundos_audio") else \
            t["pct_sub"].format(n=round(100 * n / max(total, 1)))
        mid("audio", t["aud_label"], fmt(n, lang), sub, n)
    if stats.get("audio_mas_largo"):
        mid("longest_audio", t["laudio_label"], fmt_duration(stats["audio_mas_largo"][0]),
            t["laudio_sub"].format(n=fmt(stats["audios"], lang)))
    if stats.get("bytes_total"):
        big_file = stats.get("mas_pesado") or [0, ""]
        mid("storage", t["storage_label"], fmt_size(stats["bytes_total"], lang), t["storage_sub"].format(n=fmt_size(big_file[0], lang)))

    # --- calendario
    por_mes = stats.get("por_mes") or {}
    bars = [int((por_mes.get(m) or por_mes.get(str(m)) or {}).get("total", 0)) for m in range(1, 13)]
    if sum(bars):
        active = [b for b in bars if b]
        mid("chart", t["chart_label"], "", t["chart_sub"].format(n=fmt(sum(active) / len(active), lang)),
            bars=bars, initials=INICIALES[lang], peak_txt=fmt(max(bars), lang))
    if stats.get("mes_top"):
        m, n = stats["mes_top"]
        mid("month", t["month_label"], MESES[lang][m - 1].upper(), t["month_sub"].format(n=fmt(n, lang)))
    if stats.get("dia_top"):
        d, n = stats["dia_top"]
        d = datetime.date.fromisoformat(d)
        big = f"{d.day} {MESES[lang][d.month - 1].upper()}" if lang == "es" else f"{MESES[lang][d.month - 1].upper()} {d.day}"
        mid("day", t["day_label"], big, t["day_sub"].format(n=fmt(n, lang)))
    if stats.get("dia_semana"):
        wd = stats["dia_semana"][0]
        mid("weekday", t["weekday_label"], WEEKDAYS[lang][wd].upper(), t["weekday_sub"].format(d=WEEKDAYS_PLURAL[lang][wd]))
    if stats.get("pct_noche", 0) >= 15:
        mid("night", t["owl_label"], f"{stats['pct_noche']}%", t["owl_sub"])
    elif stats.get("hora_top") is not None:
        mid("hour", t["hour_label"], f"{stats['hora_top']:02d}:00", t["hour_sub"])
    if stats.get("mas_tardia"):
        d = datetime.datetime.fromisoformat(stats["mas_tardia"])
        # pasada la medianoche, el "día" sigue siendo el de la noche anterior
        night_of = (d - datetime.timedelta(days=1)) if d.hour < 6 else d
        mid("latest", t["latest_label"], f"{d.hour:02d}:{d.minute:02d}", t["latest_sub_night" if d.hour < 6 else "latest_sub"].format(d=long_date(night_of, lang)))
    if stats.get("racha_max", 0) >= 2:
        mid("streak", t["streak_label"], t["streak_big"].format(n=stats["racha_max"]), t["streak_sub"])
    if stats.get("primera") and stats.get("ultima"):
        a = datetime.datetime.fromisoformat(stats["primera"])
        b = datetime.datetime.fromisoformat(stats["ultima"])
        wy = a.year != b.year
        mid("firstlast", t["firstlast_label"], f"{short_date(a, lang, wy)} – {short_date(b, lang, wy)}",
            t["firstlast_sub"].format(a=f"{a.hour:02d}:{a.minute:02d}", b=f"{b.hour:02d}:{b.minute:02d}"))

    # --- metadatos
    if stats.get("pasos"):
        n = stats["pasos"]
        km = n * STRIDE_M / 1000
        if km >= EARTH_KM:
            k, names = km / EARTH_KM, t["steps_units"][0]
        elif km >= MARATHON_KM:
            k, names = km / MARATHON_KM, t["steps_units"][1]
        else:
            k, names = km, t["steps_units"][2]
        mid("steps", t["steps_label"], fmt(n, lang), t["steps_sub"].format(n=fmt_dec(k, lang), u=plural(k, names)), n)

    model_mode = opts.get("model", "family")
    if model_mode == "family" and stats.get("top_familias"):
        name, n = stats["top_familias"][0]
        mid("model", t["model_label"], name, t["model_sub"].format(n=fmt(n, lang)))
    elif model_mode in ("filename", "family") and stats.get("top_modelos"):
        # sin familia reconocida, se usa el nombre de archivo
        name, n = stats["top_modelos"][0]
        mid("model", t["model_label"], name, t["model_sub"].format(n=fmt(n, lang)))
    if stats.get("modelos_distintos"):
        n = stats["modelos_distintos"]
        sub = t["variety_sub"].format(l=stats.get("loras_distintos", 0), m=stats.get("max_loras_apilados", 0)) \
            if stats.get("loras_distintos") else t["variety_sub_nolora"]
        mid("variety", t["variety_label"], fmt(n, lang), sub, n)
    if opts.get("lora", True) and stats.get("top_loras"):
        name, n = stats["top_loras"][0]
        mid("lora", t["lora_label"], name, t["lora_sub"].format(n=fmt(n, lang)))
    if stats.get("palabras_escritas"):
        w = stats["palabras_escritas"]
        if w >= QUIJOTE_WORDS * 0.9:
            k = w / QUIJOTE_WORDS
            big = f"{fmt_dec(k, lang)} {plural(k, t['words_units'][0])}"
            sub = t["words_sub"].format(n=fmt(w, lang))
        elif w >= PRINCIPITO_WORDS * 0.9:
            k = w / PRINCIPITO_WORDS
            big = f"{fmt_dec(k, lang)} {plural(k, t['words_units'][1])}"
            sub = t["words_sub"].format(n=fmt(w, lang))
        else:
            big = t["words_big_plain"].format(n=fmt(w, lang))
            sub = t["words_sub_plain"].format(n=fmt_dec(max(w / WORDS_PER_PAGE, 0.1), lang))
        mid("words", t["words_label"], big, sub)
    if opts.get("word", True) and stats.get("top_palabras"):
        wd, n = stats["top_palabras"][0]
        mid("word", t["word_label"], wd.upper(), t["word_sub"].format(n=fmt(n, lang)))
    if stats.get("top_resoluciones"):
        res, n = stats["top_resoluciones"][0]
        mid("resolution", t["res_label"], res.replace("x", " × "), t["res_sub"].format(n=fmt(n, lang)))

    end = dict(kind="end", label=titulo.upper(), big=t["end_big"].format(y=year + 1) if year else t["end_big_all"],
               sub=t["end_sub"].format(n=fmt(stats.get("dias_activos", 0), lang)), value=None, suffix="")

    room = max(0, maximo - 2)
    for kind in DROP_ORDER:
        if len(middle) <= room:
            break
        middle = [m for m in middle if m["kind"] != kind]
    return [intro] + middle[:room] + [end]


# ---------------------------------------------------------------- fuentes

FONT_CANDIDATES = {
    "sans": [
        r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ],
    "serif": [
        r"C:\Windows\Fonts\georgiab.ttf", r"C:\Windows\Fonts\timesbd.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
    ],
}

_font_cache = {}


def get_font(size, family="sans", custom_path=""):
    from PIL import ImageFont
    key = (size, family, custom_path)
    if key in _font_cache:
        return _font_cache[key]
    paths = ([custom_path] if custom_path else []) + FONT_CANDIDATES.get(family, []) + FONT_CANDIDATES["sans"]
    font = None
    for p in paths:
        if p and os.path.isfile(p):
            try:
                font = ImageFont.truetype(p, size)
                break
            except OSError:
                continue
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()
    _font_cache[key] = font
    return font


def output_dir():
    try:
        import folder_paths
        return folder_paths.get_output_directory()
    except Exception:
        return os.path.abspath("output")


RECAP_SUBFOLDER = "recap"
