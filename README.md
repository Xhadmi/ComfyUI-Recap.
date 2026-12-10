# ComfyUI Recap

**Your year in ComfyUI, recapped.** A "Wrapped"-style year in review of everything you generated, turned into a vertical video ready for stories or reels. 100% local: it reads your `output` folder and never connects to the internet.

[Leer en español](README.es.md)

<p align="center">
  <img src="assets/preview.gif" alt="ComfyUI Recap preview" width="300">
</p>

## What it finds

- **Totals:** images, videos and audio files, with total video and audio minutes, and your longest video and audio.
- **Calendar:** an animated month-by-month bar chart, your busiest month, record day and favourite day of the week.
- **Habits:** your latest generation ("04:37, still generating"), your first and last of the year, night-owl percentage and longest streak.
- **Images:** your biggest image, favourite format (portrait, landscape or square), total megapixels ("enough to wallpaper 1.8 football pitches"), disk space and heaviest file.
- **Workflows:** total sampler steps ("walked, that's 22 marathons"), how many different models and LoRAs you used and the most LoRAs stacked at once.
- **Favourites:** your favourite model (by family: Krea 2, FLUX.2 Klein, MOSS…) and LoRA, the word you typed most, and how much you wrote in prompts ("3 Don Quixotes").

The interface (node names, inputs, tooltips and dropdowns) follows your ComfyUI language: **English or Spanish**. The text inside the video is chosen separately, also in English or Spanish.

## Quick start

1. Install the node (see below) and restart ComfyUI.
2. Drag `example_workflows/recap_basic.json` into ComfyUI.
3. Press **Run**. Your video is saved in `output/recap/`.

## Installation

**Option A: ComfyUI Manager**
Open the Manager, choose **Install via Git URL** and paste:

```
https://github.com/YOUR_USERNAME/ComfyUI-Recap
```

(If your Manager's security level blocks Git URLs, use option B or C.)

**Option B: git**

```
cd ComfyUI/custom_nodes
git clone https://github.com/YOUR_USERNAME/ComfyUI-Recap
```

**Option C: ZIP**
Click **Code → Download ZIP** on this page, unzip it into `ComfyUI/custom_nodes/` and rename the folder from `ComfyUI-Recap-main` to `ComfyUI-Recap`.

No extra dependencies: it uses Pillow, NumPy and PyAV, which ship with ComfyUI. On a very old install, if you get an error about `av`, run `pip install av` with ComfyUI's Python.

## Nodes

All of them are in the **Recap** category.

| Node | What it does |
|---|---|
| **Recap · Scan outputs** | Walks `output` (or another folder), filters by year and computes the stats. Here you also choose which slides appear: favourite model by family, by file name or off; favourite LoRA; most-typed word; and the maximum number of slides. Saves a text summary to `output/recap/`. |
| **Recap · Animate & save video** | Builds the vertical MP4 with animated numbers (counters, growing bars, transitions). Optional music input. |
| **Recap · Slide prompts (MOSS)** | One prompt per slide for an image model. Designed for MOSS-Image; works with any model that renders text well. |
| **Recap · Video prompt (MiniMax H3)** | A prompt for a short video with your headline numbers, in MiniMax H3 format (text-to-video or from a first frame). |

## Three ways to make your video

**1. No AI (works in any ComfyUI)**
Scan → Animate in *Animated text (no AI)* mode. Three looks: Neon, Fantasy and Pop. Renders in under a minute.

**2. AI backgrounds + exact numbers (recommended)**
Image and video models sometimes get digits wrong. Here the AI paints the look and the node draws the numbers on top:

1. Slide prompts in *Background only* mode. Connect `prompts` to your model's text encoder (positive), `negative` to the negative, and `width` / `height` to the empty latent. `prompts` is a list, so everything after it runs once per slide.
2. Save the images into a subfolder of `output`, for example with the filename prefix `recap_backgrounds/slide`.
3. Animate in *AI backgrounds + animated text* mode, with `slides folder` set to `recap_backgrounds` (or connect the images to `images`). The slide list comes from the Scan node, so each background lands on its own slide.

**3. Fully AI-generated slides**
Slide prompts in *Full slide (with text)* mode → your image model → Animate in *AI slides as they are* mode (gentle zoom and crossfades). Check the numbers before posting.

**Bonus: a video intro with MiniMax H3**
The video prompt node writes a ~10-second prompt (cover, counter, images/videos/audio cards, top month, ending). Turn on `first frame` to use your generated cover as the first frame.

## FAQ

**A slide I expected doesn't appear.**
There are up to about 28 possible slides and `max slides` is 18 by default. When there are too many, the least interesting ones are dropped first (favourite size, hour, audio…). Raise `max slides`, or check the text summary: if a stat isn't there, there was no data for it (for example, no PNG metadata).

**My favourite model shows a file name instead of a family.**
The family is detected from the file and folder name. If it isn't recognised, the file name is used. Open an issue with the file name and I'll add it.

**The dates look wrong.**
The scan uses each file's modification date. If you copied your `output` folder from another drive, the dates may be those of the copy.

**It's slow on a huge folder.**
Reading PNG metadata is the slow part. Lower `max metadata` (it reads a random sample and scales the counts) or turn off `read metadata`.

**The video is too long.**
Lower `max slides` in the Scan node or `seconds per slide` in the Animate node.

**I want my own font.**
Set `font` in the Animate node to the path of a `.ttf` or `.otf` file.

## How things are counted

- **No double counting:** the metadata PNGs that Video Helper Suite saves next to each video don't count as images (their models and prompts are still read), and `X.mp4` / `X-audio.mp4` pairs count as one video.
- **Model families:** Krea 2, MOSS-Image, FLUX.2 Klein, FLUX.2, FLUX.1 (and Kontext / Krea), MiniMax H3, Qwen-Image, HiDream, Z-Image, Chroma, Wan, LTX, HunyuanVideo, SDXL, Pony, Illustrious, SD 1.5, SD 3.5 and more.
- **Biggest image and formats:** every image is checked (header only, fast), not just a sample.
- **Sampler steps:** summed from the sampler and scheduler nodes in each workflow. Split samplers (KSamplerAdvanced with start/end steps) are counted once; each image in a batch counts its own steps.
- **Words written:** each different prompt counts once, however many times you reused it.
- **Comparisons** are playful approximations: a step is 0.75 m, a pixel is printed at 96 ppi, Don Quixote is about 380,000 words and The Little Prince about 16,000.
- The `output/recap` folder itself is excluded from the scan.

## Privacy

- **No internet, ever.** The nodes make no network connections: no downloads, no telemetry, no update checks. They only use local libraries (Pillow, NumPy and PyAV, which ship with ComfyUI) and the fonts already on your computer.
- **What it reads:** the files in your `output` folder (or the folder you choose): their date, size and image dimensions, the duration of videos and audio, and the workflow ComfyUI embeds in each PNG. Files are only read, never modified, moved or deleted.
- **No file list is stored.** The list of files exists only in memory while scanning and is discarded afterwards. No index or cache is created.
- **What it writes**, all inside `output/recap/`: the summary (`recap_<year>.json` and `recap_<year>.txt`), the generated prompts (`image_prompts_<year>.txt`, `video_prompt_<year>.txt`) and the MP4 video.
- **No full paths.** Paths appear as `output/subfolder/file.png`, never as `C:\Users\<name>\...`. The summary does include the names of your subfolders, models and LoRAs and your most-typed words, so check it before sharing a screenshot, and turn off the top-word slide if your prompts are private.
- The summary is also printed to the ComfyUI console, which ComfyUI saves in its own log file.

## License

MIT. Made by Xadmai Ads Studio.

Not affiliated with Spotify or any other app; "Wrapped" is only used to describe the kind of year-in-review this is.
