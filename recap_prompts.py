"""Nodos que convierten las estadísticas en prompts: diapositivas para un modelo de imagen
(pensado para MOSS-Image, válido para cualquiera que escriba bien texto) y un vídeo corto
para MiniMax H3 (T2VA o I2VA)."""

import os

from .recap_common import CATEGORY, STATS_TYPE, LANGUAGES, RECAP_SUBFOLDER, build_slides, fmt, output_dir, MESES

STYLES = {
    "neon": {
        "scene": ("Retro synthwave motion-graphics poster with a deep indigo-to-magenta gradient background, "
                  "a glowing perspective grid floor fading toward a low horizon, and cyan and hot-pink neon accents with soft bloom."),
        "type": "chrome lettering outlined in glowing cyan neon",
        "small": "clean white sans-serif lettering",
        "neg": "daylight, muted colors, paper texture, medieval, photograph of a real room",
        "video": "retro synthwave look with an indigo-to-magenta gradient, a glowing grid floor and cyan and hot-pink neon accents",
    },
    "fantasy": {
        "scene": ("Dark fantasy tabletop illustration with painterly detail: an aged parchment card with gold-foil filigree borders "
                  "lies on a candlelit dark oak table, warm amber candlelight falls from the upper left, and golden dust motes float in the air."),
        "type": "embossed gilded serif lettering with a subtle bevel",
        "small": "dark brown engraved serif lettering",
        "neg": "modern UI, flat vector, sci-fi, neon, smartphone, photograph",
        "video": "dark fantasy look with an aged parchment card, gold-foil filigree, candlelight and floating golden dust",
    },
    "pop": {
        "scene": ("Flat bold graphic design for a music-app style year-in-review story: a saturated solid {color} background with "
                  "playful abstract geometric shapes (circles, squiggles, half-moons) in contrasting colors around the edges."),
        "type": "heavy black geometric sans-serif lettering",
        "small": "black geometric sans-serif lettering",
        "neg": "photograph, 3D render, gradient mesh, realistic texture, clutter",
        "video": "flat bold graphic look with saturated solid color backgrounds that change on every cut and playful geometric shapes",
    },
    "custom": {
        "scene": "{custom}",
        "type": "bold, highly legible lettering",
        "small": "clean, legible lettering",
        "neg": "",
        "video": "{custom}",
    },
}

POP_COLORS = ["electric green", "hot pink", "cobalt blue", "sunflower yellow", "tangerine orange", "violet", "turquoise"]

ICONS = {
    "intro": "a festive emblem of a glowing spark surrounded by confetti",
    "total": "a towering, slightly toppling stack of glowing picture cards and film frames",
    "images": "a fanned stack of instant photographs",
    "videos": "a curling strip of cinema film with sprocket holes",
    "audio": "a glowing sound waveform rising from a spinning vinyl record",
    "month": "a single large calendar page with a curled corner",
    "day": "a torn-off calendar sheet surrounded by small bursts of sparks",
    "night": "a crescent moon above a softly lit desk lamp and a glowing computer monitor",
    "hour": "a round wall clock with crisp hands",
    "streak": "a row of small flames, each burning brighter than the last",
    "model": "a glowing crystalline processor chip floating above a small pedestal",
    "lora": "a small glowing crystal shard slotted into a larger crystal like a cartridge",
    "maxres": "a giant ornate picture frame so large it bursts past the card's edges, with a magnifying glass leaning against it",
    "resolution": "an empty picture frame with corner crop marks and measuring guides",
    "word": "a quill pen leaving a trail of sparks over an open notebook",
    "end": "an explosion of confetti and curling streamers",
    "megapixels": "a wall being wallpapered with countless tiny pictures",
    "format": "three picture frames side by side, portrait, landscape and square, with one of them glowing",
    "longest_video": "an extra-long strip of cinema film unrolling across the scene",
    "longest_audio": "a very long ribbon of sound waveform stretching into the distance",
    "storage": "a stack of hard drives with a gauge needle pushed into the red",
    "chart": "a rising bar chart made of glowing blocks",
    "weekday": "a weekly planner page with one day circled",
    "latest": "a crescent moon above a glowing monitor and a steaming mug of coffee",
    "firstlast": "a winding path marked by two small flags, one at each end",
    "steps": "a pair of running shoes beside a finish-line ribbon",
    "variety": "a shelf of glowing crystal cores in different colours",
    "words": "a tall stack of thick old books beside a quill",
}

ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
            "eleventh", "twelfth"]

NEG_BASE = "nsfw, worst quality, bad anatomy, watermark, jpeg artifact"
NEG_TEXT = "misspelled text, distorted letters, blurry text, extra text, wrong numbers, duplicated words, gibberish"
NEG_NOTEXT = "text, letters, words, numbers, typography, captions, logo, signature, signs"

PROMPT_MODES = ["full_slide", "background_only"]


def _style(estilo, custom):
    st = dict(STYLES.get(estilo, STYLES["neon"]))
    if estilo == "custom":
        custom = custom.strip() or "Bold modern graphic design with a dark background and vivid accent colors."
        st["scene"] = custom
        st["video"] = custom.rstrip(".")
    return st


def slide_caption(slide, idx, st, footer, solo_fondo):
    scene = st["scene"].format(color=POP_COLORS[idx % len(POP_COLORS)], custom="")
    icon = ICONS.get(slide["kind"], ICONS["intro"])
    if solo_fondo:
        return (f"{scene} A vertical 9:16 year-in-review story background with no text at all. "
                f"{icon[0].upper() + icon[1:]} sits in the lower third, rendered with care and rich detail. "
                "The upper and central two thirds are a calm, uncluttered, slightly darker area with only soft texture "
                "and gentle light, left empty so large text can be laid over it later. "
                "There are no letters, numbers, words, logos or signs anywhere in the image.")
    if slide["kind"] == "chart":
        bars = slide["bars"]
        top = max(bars) or 1
        peak = bars.index(top)
        heights = ", ".join(f"{round(100 * b / top)}%" for b in bars)
        center = (f"In the center, a clean vertical bar chart with twelve rounded bars, labeled underneath with the month initials "
                  f"\"{' '.join(slide['initials'])}\". From left to right the bar heights are {heights} of the tallest. "
                  f"The tallest bar, the {ORDINALS[peak]} one (above \"{slide['initials'][peak]}\"), is highlighted in {st['type']} "
                  f"and topped with the number \"{slide.get('peak_txt', fmt(top))}\"; "
                  "the other bars are plainer and slightly translucent.")
    else:
        center = (f"In the center, an enormous headline in {st['type']} reads \"{slide['big']}\", "
                  "the dominant element, filling most of the width.")
    parts = [
        scene,
        "A vertical 9:16 year-in-review story slide, composed as one bold graphic card with generous margins.",
        f"Near the top, a small uppercase label in {st['small']} reads \"{slide['label']}\".",
        center,
        f"Directly below it, a shorter line in {st['small']} reads \"{slide['sub']}\".",
        f"Below the text, {icon} adds a small illustrative accent without covering any words.",
    ]
    if footer and slide["kind"] not in ("intro", "end"):
        parts.append(f"Along the bottom edge, a tiny footer reads \"{footer}\".")
    parts.append("Every word and digit is crisp, correctly spelled and fully legible, and there is no other text on the slide.")
    return " ".join(parts)


def _negative(st, solo_fondo):
    extra = NEG_NOTEXT if solo_fondo else NEG_TEXT
    return ", ".join(x for x in (NEG_BASE, st["neg"], extra) if x)


def _save_txt(name, content):
    out = os.path.join(output_dir(), RECAP_SUBFOLDER)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(content)


class RecapImagePrompts:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "stats": (STATS_TYPE,),
                "style": (list(STYLES.keys()),),
                "mode": (PROMPT_MODES, {"tooltip": "Full slide: the model writes the numbers. Background only: the model paints "
                                                   "the background and the Animate node draws the exact numbers on top."}),
                "title": ("STRING", {"default": "ComfyUI Recap"}),
                "language": (LANGUAGES, {"tooltip": "Language of the text on the slides."}),
                "width": ("INT", {"default": 1088, "min": 256, "max": 4096, "step": 16}),
                "height": ("INT", {"default": 1920, "min": 256, "max": 4096, "step": 16}),
            },
            "optional": {
                "custom_style": ("STRING", {"multiline": True, "default": "",
                                            "tooltip": "Only with the Custom style: describe the background and look in English."}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "INT", "INT", "STRING")
    RETURN_NAMES = ("prompts", "negative", "width", "height", "all_prompts")
    OUTPUT_IS_LIST = (True, False, False, False, False)
    FUNCTION = "run"
    CATEGORY = CATEGORY
    DESCRIPTION = ("One prompt per slide. 'prompts' is a list: whatever you connect after it "
                   "(encoder, sampler, save) runs once per slide.")

    def run(self, stats, style, mode, title, language, width, height, custom_style=""):
        width, height = (width // 16) * 16, (height // 16) * 16
        st = _style(style, custom_style)
        solo_fondo = mode == "background_only"
        slides = build_slides(stats, title, language)
        footer = f"{title} {stats['año']}" if stats.get("año") else title
        prompts = [slide_caption(s, i, st, footer, solo_fondo) for i, s in enumerate(slides)]
        neg = _negative(st, solo_fondo)
        joined = "\n\n".join(f"--- {i + 1:02d} · {s['kind']} ---\n{p}" for i, (s, p) in enumerate(zip(slides, prompts)))
        joined += f"\n\n--- NEGATIVE ---\n{neg}\n\n--- SIZE ---\n{width}x{height}"
        _save_txt(f"image_prompts_{stats.get('año') or 'total'}.txt", joined)
        return {"ui": {"text": [joined]}, "result": (prompts, neg, width, height, joined)}


def _ts(sec):
    m, s = divmod(sec, 60)
    return f"{int(m):02d}:{s:06.3f}"


def minimax_prompt(stats, st, titulo, lang, duracion, primer_fotograma, musica):
    y = stats.get("año") or 0
    year_txt = str(y) if y else ("TODO" if lang == "es" else "ALL TIME")
    tl = {"es": ("ARCHIVOS CREADOS", "IMÁGENES", "VÍDEOS", "AUDIOS", "MI MES TOP", "NOS VEMOS EN {y}", "SEGUIMOS CREANDO"),
          "en": ("FILES CREATED", "IMAGES", "VIDEOS", "AUDIO", "MY TOP MONTH", "SEE YOU IN {y}", "STILL CREATING")}[lang]
    total = fmt(stats["total"], lang)

    cards = [(tl[i], fmt(stats[k], lang), icon) for i, k, icon in
             ((1, "imagenes", "a stack of photos"), (2, "videos", "a film strip"), (3, "audios", "a sound wave"))
             if stats.get(k)]
    end_txt = tl[5].format(y=y + 1) if y else tl[6]

    head = ""
    if primer_fotograma:
        head = "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.\n\n"
        shot1 = (f"[Shot 1] 2D motion-graphics animation in a vertical 9:16 frame. The title card shown in <Picture 1> keeps its "
                 f"layout, colors and text exactly; its title glows brighter and the large year \"{year_txt}\" pulses once "
                 f"as small particles drift upward. The camera pushes in with small amplitude at slow speed.")
    else:
        shot1 = (f"[Shot 1] 2D motion-graphics animation in a vertical 9:16 frame, {st['video']}. The title \"{titulo.upper()}\" "
                 f"slides up from the bottom while the large year \"{year_txt}\" scales in behind it with a soft glow. "
                 "The camera pushes in with small amplitude at slow speed.")

    n_shots = 3 + bool(cards) + bool(stats.get("mes_top"))
    first = duracion * 0.18  # la portada dura algo menos; el resto se reparte igual
    gap = (duracion - first) / (n_shots - 1)
    cuts = [0.0] + [first + gap * k for k in range(n_shots - 1)]
    cuts[-1] = min(cuts[-1], duracion - 1.5)

    shots = [shot1,
             f"[Shot 2] At {_ts(cuts[1])}, the shot cuts to a single huge counter in the center: its digits roll upward quickly "
             f"like a mechanical odometer and lock on \"{total}\", then the label \"{tl[0]}\" slides in underneath. "
             "The camera holds a static shot."]
    if cards:
        desc = ", ".join(f"\"{a}\" with \"{b}\" and {c}" for a, b, c in cards)
        shots.append(f"[Shot 3] At {_ts(cuts[len(shots)])}, the shot changes to {len(cards)} rounded cards stacked vertically that pop in "
                     f"one after another from the left: {desc}. Each card bounces slightly as it lands.")
    if stats.get("mes_top"):
        m, n = stats["mes_top"]
        shots.append(f"[Shot {len(shots) + 1}] At {_ts(cuts[len(shots)])}, the shot switches to a large calendar page that flips over and "
                     f"reveals \"{MESES[lang][m - 1].upper()}\" with the label \"{tl[4]}\" above it and \"{fmt(n, lang)}\" below it.")
    shots.append(f"[Shot {len(shots) + 1}] At {_ts(cuts[len(shots)])}, the shot cuts to the closing card: \"{end_txt}\" appears in the "
                 "center as confetti bursts from both sides, and the camera holds a static shot until the end.")
    body = " ".join(shots) + (" All on-screen text stays exactly as written and correctly spelled, every number keeps "
                              "exactly the digits shown, and nothing else is written on screen. No people appear.")
    sound = ("A crisp whoosh accompanies each transition, a fast mechanical ticking runs while the counter rolls, soft pops "
             "mark each card landing, and a light confetti burst closes the video.")
    music = ("Upbeat electronic pop at about 120 BPM with a punchy kick drum, bright synth chords and claps, rising into a "
             "fuller final bar." if musica else "N/A")
    return f"{head}integrated_multimodal_description: {body}\n\noverall_soundscape: {sound}\n\nnon_diegetic_music: {music}"


class RecapVideoPrompt:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "stats": (STATS_TYPE,),
                "style": (list(STYLES.keys()),),
                "title": ("STRING", {"default": "ComfyUI Recap"}),
                "language": (LANGUAGES, {"tooltip": "Language of the on-screen text."}),
                "duration": ("FLOAT", {"default": 10.0, "min": 4.0, "max": 30.0, "step": 0.5}),
                "first_frame": ("BOOLEAN", {"default": False,
                                            "tooltip": "Turn on if you give the video model the cover (slide 1) as its first frame (I2VA)."}),
                "music": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "custom_style": ("STRING", {"multiline": True, "default": ""}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "run"
    CATEGORY = CATEGORY
    DESCRIPTION = "Prompt for a short video with your headline numbers, in MiniMax H3 format (T2VA or I2VA)."

    def run(self, stats, style, title, language, duration, first_frame, music, custom_style=""):
        st = _style(style, custom_style)
        p = minimax_prompt(stats, st, title, language, duration, first_frame, music)
        _save_txt(f"video_prompt_{stats.get('año') or 'total'}.txt", p)
        return {"ui": {"text": [p]}, "result": (p,)}
