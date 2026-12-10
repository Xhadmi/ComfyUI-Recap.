"""Nodo que monta el vídeo final del Recap: cifras exactas animadas contando, sobre fondos propios
o sobre imágenes generadas (por ejemplo con MOSS-Image), y lo guarda como MP4 en output/recap."""

import glob
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .recap_common import (CATEGORY, STATS_TYPE, LANGUAGES, RECAP_SUBFOLDER, build_slides, fmt,
                             get_font, output_dir)

RENDER_MODES = ["animated_text", "ai_backgrounds", "ai_slides"]
MODOS = RENDER_MODES

LOOKS = {
    "neon": {"family": "sans", "big": (255, 255, 255), "glow": (0, 235, 255), "label": (255, 90, 190),
             "sub": (235, 225, 255), "bg": [((16, 8, 46), (92, 14, 96)), ((10, 14, 52), (20, 80, 120)),
                                            ((30, 6, 40), (130, 20, 70))], "grid": True},
    "fantasy": {"family": "serif", "big": (240, 200, 115), "glow": (120, 60, 10), "label": (215, 170, 105),
                 "sub": (235, 222, 196), "bg": [((22, 14, 9), (74, 46, 24)), ((18, 16, 20), (60, 40, 50)),
                                                ((16, 20, 14), (52, 58, 30))], "grid": False},
    "pop": {"family": "sans", "big": None, "glow": None, "label": None, "sub": None,
            "bg": [((30, 215, 96),) * 2, ((255, 72, 150),) * 2, ((45, 85, 255),) * 2, ((255, 210, 45),) * 2,
                   ((255, 125, 40),) * 2, ((145, 85, 255),) * 2, ((20, 200, 200),) * 2], "grid": False},
}


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_out_back(x):
    x = min(max(x, 0.0), 1.0)
    c = 1.4
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _cover(img, w, h, zoom=1.0):
    """Recorta la imagen para llenar w×h (como object-fit: cover), con zoom centrado."""
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    nw, nh = max(w, int(math.ceil(iw * s))), max(h, int(math.ceil(ih * s)))
    img = img.resize((nw, nh), Image.BICUBIC)
    l, t = (nw - w) // 2, (nh - h) // 2
    return img.crop((l, t, l + w, t + h))


ONE_LINE = {"maxres", "model", "lora", "word", "resolution", "storage", "megapixels", "firstlast"}  # nombres que no conviene partir


class TextLayer:
    """Texto pre-renderizado en RGBA (con sombra o resplandor) que se pega con opacidad y escala."""
    cache = {}

    @classmethod
    def get(cls, lines, font, color, glow, spacing):
        key = (tuple(lines), id(font), color, glow, spacing)
        if key in cls.cache:
            return cls.cache[key]
        if len(cls.cache) > 600:
            cls.cache.clear()
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        widths, heights = [], []
        for ln in lines:
            b = d.textbbox((0, 0), ln, font=font)
            widths.append(b[2] - b[0])
            heights.append(b[3] - b[1])
        asc, desc = font.getmetrics()
        lh = asc + desc
        pad = max(8, lh // 4)
        W = max(widths) + pad * 2
        H = lh * len(lines) + spacing * (len(lines) - 1) + pad * 2
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        y = pad
        for ln, wdt in zip(lines, widths):
            md.text(((W - wdt) // 2, y), ln, font=font, fill=255)
            y += lh + spacing
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if glow is not None:
            g = mask.filter(ImageFilter.GaussianBlur(max(3, lh // 10)))
            glow_img = Image.new("RGBA", (W, H), glow + (0,))
            glow_img.putalpha(g.point(lambda v: min(255, int(v * 1.6))))
            layer = Image.alpha_composite(layer, glow_img)
        fill = Image.new("RGBA", (W, H), color + (0,))
        fill.putalpha(mask)
        layer = Image.alpha_composite(layer, fill)
        cls.cache[key] = layer
        return layer


def fit_lines(text, family, max_w, max_size, min_size, custom_font, max_lines=2):
    """Elige tamaño y cortes de línea para que el texto quepa en max_w."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = text.split()
    candidates = [[text]]
    if len(words) > 1 and max_lines >= 2:
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            diff = abs(len(a) - len(b))
            if best is None or diff < best[0]:
                best = (diff, [a, b])
        candidates.append(best[1])
    size = max_size
    while size >= min_size:
        font = get_font(size, family, custom_font)
        for lines in candidates:
            if all(d.textlength(ln, font=font) <= max_w for ln in lines):
                return lines, font
        size = int(size * 0.92)
    font = get_font(min_size, family, custom_font)
    return candidates[-1], font


def paste_layer(frame, layer, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01:
        return
    if abs(scale - 1.0) > 0.005:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if alpha < 0.99:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer = layer.copy()
        layer.putalpha(a)
    frame.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


class SlideRenderer:
    def __init__(self, slide, idx, w, h, look_name, bg_image, darken, fps, dur, footer, custom_font, draw_text=True, lang="es"):
        self.lang = lang
        self.s, self.w, self.h, self.fps, self.dur = slide, w, h, fps, dur
        self.look = LOOKS[look_name]
        self.bg_image = bg_image
        self.draw_text = draw_text
        self.rng = random.Random(1000 + idx)
        fam = self.look["family"]
        bg_pair = self.look["bg"][idx % len(self.look["bg"])]
        self.base = None
        if bg_image is None:
            self.base = self._gradient(bg_pair)
        if look_name == "pop":
            c = bg_pair[0]
            dark = _lum(c) > 150
            ink = (18, 18, 18) if dark else (255, 255, 255)
            self.cols = {"big": ink, "label": ink, "sub": ink, "glow": None}
            others = [p[0] for p in self.look["bg"] if p[0] != c]
            self.shapes = []
            for _ in range(7):
                # solo en los bordes, para no tapar el texto central
                if self.rng.random() < 0.5:
                    x, y = self.rng.choice([self.rng.uniform(-0.05, 0.1), self.rng.uniform(0.9, 1.05)]), self.rng.random()
                else:
                    x, y = self.rng.random(), self.rng.choice([self.rng.uniform(-0.03, 0.12), self.rng.uniform(0.82, 1.0)])
                self.shapes.append((self.rng.choice(others), x, y, self.rng.uniform(0.05, 0.13), self.rng.random() * 6.28))
        else:
            self.cols = {k: self.look[k] for k in ("big", "label", "sub", "glow")}
            self.shapes = None
        if bg_image is not None:
            # sobre fondos ajenos: texto claro con sombra oscura para que se lea siempre
            self.cols = {"big": (255, 255, 255), "label": (255, 255, 255), "sub": (240, 240, 240), "glow": (0, 0, 0)}
        self.darken = darken if bg_image is not None else 0.0
        self.particles = [(self.rng.random(), self.rng.random(), self.rng.uniform(2, 6), self.rng.uniform(0.02, 0.08))
                          for _ in range(40)]

        self.custom_font = custom_font
        self.label_lines, self.label_font = fit_lines(slide["label"], fam, w * 0.84, int(w * 0.055), 18, custom_font)
        self.big_lines, self.big_font = fit_lines(slide["big"] or " ", fam, w * 0.86, int(w * 0.24), 28, custom_font,
                                                  max_lines=1 if slide["kind"] in ONE_LINE else 2)
        self.sub_lines, self.sub_font = fit_lines(slide["sub"], fam, w * 0.82, int(w * 0.05), 16, custom_font)
        self.footer = footer
        self.footer_font = get_font(max(14, int(w * 0.026)), fam, custom_font)

    def _gradient(self, pair):
        top, bot = np.array(pair[0], np.float32), np.array(pair[1], np.float32)
        t = np.linspace(0, 1, self.h, dtype=np.float32)[:, None, None]
        arr = (top * (1 - t) + bot * t).repeat(self.w, axis=1)
        img = Image.fromarray(arr.astype(np.uint8), "RGB")
        if self.look.get("grid"):
            d = ImageDraw.Draw(img)
            horizon = int(self.h * 0.72)
            col = (255, 60, 190)
            for i in range(-12, 13):
                d.line([(self.w / 2 + i * self.w * 0.02, horizon), (self.w / 2 + i * self.w * 0.35, self.h)], fill=col, width=2)
            y, step = horizon, 6
            while y < self.h:
                d.line([(0, y), (self.w, y)], fill=col, width=2)
                step *= 1.35
                y += int(step)
        return img

    def background(self, t):
        if self.bg_image is not None:
            zoom = 1.0 + 0.08 * (t / self.dur)
            frame = _cover(self.bg_image, self.w, self.h, zoom)
            if self.darken > 0:
                frame = Image.blend(frame, Image.new("RGB", frame.size, (0, 0, 0)), self.darken)
            return frame.convert("RGBA")
        frame = self.base.copy().convert("RGBA")
        d = ImageDraw.Draw(frame)
        if self.shapes:
            for col, x, y, r, ph in self.shapes:
                cx = (x + 0.02 * math.sin(t * 1.3 + ph)) * self.w
                cy = (y + 0.02 * math.cos(t * 1.1 + ph)) * self.h
                rr = r * self.w
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
        else:
            pc = self.cols["glow"] or (255, 255, 255)
            for x, y, r, sp in self.particles:
                yy = ((y - sp * t) % 1.0) * self.h
                xx = x * self.w + 6 * math.sin(t * 2 + y * 10)
                d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=pc + (110,))
        return frame

    def big_text_at(self, t):
        v = self.s.get("value")
        if v is None:
            return self.big_lines
        p = ease_out(t / max(0.1, self.dur * 0.55))
        n = int(round(v * p))
        return [fmt(n, self.lang) + self.s.get("suffix", "")]

    def chart_frame(self, img, t):
        """Gráfico de barras por meses: las barras crecen una tras otra y la más alta se resalta."""
        w, h = self.w, self.h
        bars = self.s["bars"]
        top = max(bars) or 1
        peak = bars.index(top)
        a_label = ease_out((t - 0.05) / 0.35)
        paste_layer(img, TextLayer.get(self.label_lines, self.label_font, self.cols["label"], self.cols["glow"], 4),
                    w / 2, h * 0.24 + (1 - a_label) * 30, a_label)

        x0, x1, y_top, y_base = w * 0.08, w * 0.92, h * 0.33, h * 0.66
        slot = (x1 - x0) / 12
        bw = slot * 0.62
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        base_col, peak_col = self.cols["sub"], self.cols["big"]
        init_font = get_font(max(12, int(w * 0.032)), self.look["family"], self.custom_font)
        for i, v in enumerate(bars):
            g = ease_out((t - 0.25 - i * 0.07) / 0.55)
            bh = (y_base - y_top) * (v / top) * g
            cx = x0 + slot * (i + 0.5)
            col = peak_col if i == peak else base_col
            alpha = 255 if i == peak else 150
            if bh >= 2:
                d.rounded_rectangle([cx - bw / 2, y_base - bh, cx + bw / 2, y_base], radius=max(2, int(bw * 0.18)),
                                    fill=col + (alpha,))
            ini = self.s["initials"][i]
            tw = d.textlength(ini, font=init_font)
            d.text((cx - tw / 2, y_base + h * 0.012), ini, font=init_font, fill=col + (230 if i == peak else 170,))
        if self.cols["glow"] is not None:
            glow = overlay.filter(ImageFilter.GaussianBlur(max(2, w // 120)))
            img.alpha_composite(glow)
        img.alpha_composite(overlay)

        # cifra encima de la barra más alta, cuando ya ha crecido
        a_peak = ease_out((t - 0.25 - peak * 0.07 - 0.45) / 0.3)
        peak_font = get_font(max(16, int(w * 0.06)), self.look["family"], self.custom_font)
        paste_layer(img, TextLayer.get([fmt(top, self.lang)], peak_font, self.cols["big"], self.cols["glow"], 0),
                    x0 + slot * (peak + 0.5), y_top - h * 0.035, a_peak)

        a_sub = ease_out((t - 0.9) / 0.4)
        paste_layer(img, TextLayer.get(self.sub_lines, self.sub_font, self.cols["sub"], self.cols["glow"], 4),
                    w / 2, h * 0.76 + (1 - a_sub) * 20, a_sub)
        if self.footer:
            paste_layer(img, TextLayer.get([self.footer], self.footer_font, self.cols["sub"], self.cols["glow"], 0),
                        w / 2, h * 0.93, 0.8)
        return img.convert("RGB")

    def frame(self, t):
        img = self.background(t)
        if not self.draw_text:
            return img.convert("RGB")
        if self.s["kind"] == "chart":
            return self.chart_frame(img, t)
        w, h = self.w, self.h
        cy_big = h * 0.47
        big_layer_final = TextLayer.get(self.big_lines, self.big_font, self.cols["big"], self.cols["glow"], int(h * 0.01))
        big_h = big_layer_final.height

        a_label = ease_out((t - 0.05) / 0.35)
        paste_layer(img, TextLayer.get(self.label_lines, self.label_font, self.cols["label"], self.cols["glow"], 4),
                    w / 2, cy_big - big_h / 2 - h * 0.05 + (1 - a_label) * 30, a_label)

        a_big = ease_out((t - 0.15) / 0.35)
        sc = 0.75 + 0.25 * ease_out_back((t - 0.15) / 0.45)
        if self.s.get("value") is not None:
            # pequeño "golpe" de escala cuando el contador llega al final
            end = self.dur * 0.55
            if end < t < end + 0.25:
                sc *= 1 + 0.05 * math.sin(math.pi * (t - end) / 0.25)
        lines = self.big_text_at(t)
        paste_layer(img, TextLayer.get(lines, self.big_font, self.cols["big"], self.cols["glow"], int(h * 0.01)),
                    w / 2, cy_big, a_big, sc)

        a_sub = ease_out((t - 0.5) / 0.4)
        paste_layer(img, TextLayer.get(self.sub_lines, self.sub_font, self.cols["sub"], self.cols["glow"], 4),
                    w / 2, cy_big + big_h / 2 + h * 0.045 + (1 - a_sub) * 20, a_sub)

        if self.footer and self.s["kind"] not in ("intro", "end"):
            paste_layer(img, TextLayer.get([self.footer], self.footer_font, self.cols["sub"], self.cols["glow"], 0),
                        w / 2, h * 0.93, 0.8)
        return img.convert("RGB")


def _to_pil_list(imagenes):
    out = []
    for item in imagenes or []:
        if item is None:
            continue
        arr = item.cpu().numpy() if hasattr(item, "cpu") else np.asarray(item)
        if arr.ndim == 3:
            arr = arr[None]
        for a in arr:
            out.append(Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8)[..., :3], "RGB"))
    return out


def _load_folder(folder):
    folder = folder.strip().strip('"')
    if not folder:
        return []
    if not os.path.isabs(folder):
        folder = os.path.join(output_dir(), folder)
    files = []
    for ext in ("png", "jpg", "jpeg", "webp"):
        files += glob.glob(os.path.join(folder, f"*.{ext}"))
    return [Image.open(f).convert("RGB") for f in sorted(files)]


def _next_path(name, year):
    out = os.path.join(output_dir(), RECAP_SUBFOLDER)
    os.makedirs(out, exist_ok=True)
    base = f"{name}_{year or 'total'}"
    i = 1
    while os.path.exists(os.path.join(out, f"{base}_{i:03d}.mp4")):
        i += 1
    return out, f"{base}_{i:03d}.mp4"


def _audio_numpy(audio):
    if not audio:
        return None, None
    wf = audio["waveform"]
    arr = wf.cpu().numpy() if hasattr(wf, "cpu") else np.asarray(wf)
    if arr.ndim == 3:
        arr = arr[0]
    return arr.astype(np.float32), int(audio["sample_rate"])


def encode_video(frames_iter, path, w, h, fps, total_frames, audio=None, progress=None):
    import av
    container = av.open(path, "w")
    stream = None
    for codec in ("libx264", "h264", "mpeg4"):
        try:
            stream = container.add_stream(codec, rate=fps)
            break
        except Exception:
            continue
    stream.width, stream.height, stream.pix_fmt = w, h, "yuv420p"
    try:
        stream.options = {"crf": "18", "preset": "medium"}
    except Exception:
        pass

    astream = None
    wav, sr = _audio_numpy(audio)
    if wav is not None:
        astream = container.add_stream("aac", rate=sr)
        astream.layout = "stereo" if wav.shape[0] >= 2 else "mono"

    for i, frame in enumerate(frames_iter):
        vf = av.VideoFrame.from_ndarray(np.asarray(frame, dtype=np.uint8), format="rgb24")
        for p in stream.encode(vf):
            container.mux(p)
        if progress:
            progress(i + 1, total_frames)
    for p in stream.encode():
        container.mux(p)

    if astream is not None:
        ch = 2 if wav.shape[0] >= 2 else 1
        wav = wav[:ch]
        n = int(total_frames / fps * sr)
        wav = wav[:, :n]
        fade = min(wav.shape[1], sr)  # 1 s de fundido al final
        if fade:
            wav[:, -fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
        step = 1024
        for start in range(0, wav.shape[1], step):
            chunk = wav[:, start:start + step]
            if chunk.shape[1] < step:
                chunk = np.pad(chunk, ((0, 0), (0, step - chunk.shape[1])))
            af = av.AudioFrame.from_ndarray(np.ascontiguousarray(chunk), format="fltp",
                                            layout="stereo" if ch == 2 else "mono")
            af.sample_rate = sr
            af.pts = start
            for p in astream.encode(af):
                container.mux(p)
        for p in astream.encode():
            container.mux(p)
    container.close()


def render_recap(stats, modo, look, titulo, idioma, ancho, alto, fps, segundos, oscurecer, nombre, imagenes=None, carpeta="", fuente="", audio=None,
                   progress=None):
    w, h = ancho // 2 * 2, alto // 2 * 2
    bgs = _to_pil_list(imagenes) or _load_folder(carpeta)
    need_bg = modo != MODOS[0]
    if need_bg and not bgs:
        raise ValueError("This mode needs images: connect 'images' or set 'slides_folder'. / Este modo necesita imágenes.")

    year = (stats or {}).get("año", 0)
    if modo == MODOS[2]:
        slides = [{"kind": "image", "label": "", "big": "", "sub": "", "value": None} for _ in bgs]
    else:
        if not stats:
            raise ValueError("Connect 'stats' (Recap · Scan outputs). / Conecta 'stats'.")
        slides = build_slides(stats, titulo, idioma)
    footer = f"{titulo} {year}" if year else titulo

    renderers = []
    for i, s in enumerate(slides):
        bg = bgs[i % len(bgs)] if (need_bg and bgs) else None
        renderers.append(SlideRenderer(s, i, w, h, look, bg, oscurecer, fps, segundos, footer, fuente,
                                       draw_text=(modo != MODOS[2]), lang=idioma))

    xf = min(0.35, segundos / 4)  # duración del fundido entre diapositivas
    per = int(round(segundos * fps))
    xfn = int(round(xf * fps))
    total = per * len(renderers) - xfn * (len(renderers) - 1)

    def frames():
        for i, r in enumerate(renderers):
            start = xfn if i > 0 else 0
            nxt = renderers[i + 1] if i + 1 < len(renderers) else None
            for f in range(start, per):
                t = f / fps
                img = r.frame(t)
                if nxt is not None and f >= per - xfn:
                    k = (f - (per - xfn) + 1) / (xfn + 1)
                    img = Image.blend(img, nxt.frame((f - (per - xfn)) / fps), k)
                yield img

    folder, fname = _next_path(nombre or "recap", year)
    path = os.path.join(folder, fname)
    encode_video(frames(), path, w, h, fps, total, audio, progress)
    return path, fname, total / fps


class RecapAnimate:
    INPUT_IS_LIST = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (RENDER_MODES, {"tooltip": "Animated text: no model needed. AI backgrounds: your generated backgrounds with the "
                                                   "exact numbers animated on top. AI slides: assembles finished slides with zoom and fades."}),
                "look": (list(LOOKS.keys()), {"tooltip": "Colours and typography for Animated text mode."}),
                "title": ("STRING", {"default": "ComfyUI Recap"}),
                "language": (LANGUAGES, {"tooltip": "Language of the text in the video."}),
                "width": ("INT", {"default": 1080, "min": 256, "max": 3840, "step": 2}),
                "height": ("INT", {"default": 1920, "min": 256, "max": 3840, "step": 2}),
                "fps": ("INT", {"default": 30, "min": 12, "max": 60}),
                "seconds_per_slide": ("FLOAT", {"default": 2.6, "min": 1.0, "max": 10.0, "step": 0.1}),
                "darken_background": ("FLOAT", {"default": 0.3, "min": 0.0, "max": 0.9, "step": 0.05}),
                "filename": ("STRING", {"default": "recap"}),
            },
            "optional": {
                "stats": (STATS_TYPE,),
                "images": ("IMAGE", {"tooltip": "Backgrounds or slides, in order (one per slide)."}),
                "slides_folder": ("STRING", {"default": "", "tooltip": "Alternative to 'images': a folder of images, in alphabetical "
                                                                       "order. Relative to output, or a full path."}),
                "audio": ("AUDIO", {"tooltip": "Optional music; trimmed to the video length with a fade-out."}),
                "font": ("STRING", {"default": "", "tooltip": "Path to your own .ttf/.otf (optional)."}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("video_path",)
    FUNCTION = "run"
    CATEGORY = CATEGORY
    OUTPUT_NODE = True
    DESCRIPTION = "Builds the Recap video (vertical MP4) with the exact numbers animated."

    def run(self, **kw):
        one = {k: (v[0] if isinstance(v, list) and k != "images" else v) for k, v in kw.items()}
        progress = None
        try:
            import comfy.utils
            bar = {}

            def progress(i, n):
                if "b" not in bar:
                    bar["b"] = comfy.utils.ProgressBar(n)
                bar["b"].update_absolute(i, n)
        except Exception:
            pass
        path, fname, secs = render_recap(
            one.get("stats"), one["mode"], one["look"], one["title"], one["language"], one["width"], one["height"],
            one["fps"], one["seconds_per_slide"], one["darken_background"], one["filename"], kw.get("images"), one.get("slides_folder", ""),
            one.get("font", ""), one.get("audio"), progress)
        print(f"[Recap] Video saved: {path} ({secs:.1f} s)")
        return {"ui": {"images": [{"filename": fname, "subfolder": RECAP_SUBFOLDER, "type": "output", "format": "video/h264-mp4"}],
                       "animated": (True,)},
                "result": (path,)}
