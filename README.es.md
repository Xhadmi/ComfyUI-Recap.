# ComfyUI Recap

**Tu año en ComfyUI, resumido.** Un resumen del año estilo "Wrapped" de todo lo que has generado, convertido en un vídeo vertical listo para stories o reels. 100 % local: lee tu carpeta `output` y nunca se conecta a internet.

[Read in English](README.md)

<p align="center">
  <img src="assets/preview.gif" alt="Vista previa de ComfyUI Recap" width="300">
</p>

## Qué saca

- **Totales:** imágenes, vídeos y audios, con los minutos de vídeo y de audio, y tu vídeo y tu audio más largos.
- **Calendario:** un gráfico de barras animado mes a mes, tu mes más productivo, tu día récord y tu día de la semana favorito.
- **Costumbres:** tu generación más tardía ("04:37, la noche del 6 de agosto seguía generando"), la primera y la última del año, el porcentaje de madrugada y tu racha más larga.
- **Imágenes:** tu imagen más grande, tu formato favorito (vertical, horizontal o cuadrado), los megapíxeles totales ("empapelarían 1,8 campos de fútbol"), el espacio en disco y el archivo más pesado.
- **Workflows:** los pasos de sampler totales ("a paso humano, 22 maratones"), cuántos modelos y LoRAs distintos has usado y el máximo de LoRAs a la vez.
- **Favoritos:** tu modelo favorito (por familia: Krea 2, FLUX.2 Klein, MOSS…), tu LoRA favorito, la palabra que más escribes y cuánto has escrito en prompts ("3 Quijotes").

La interfaz (nombres de nodos, entradas, tooltips y desplegables) sigue el idioma de tu ComfyUI: **español o inglés**. El texto del vídeo se elige aparte, también en español o inglés.

## Empezar en un minuto

1. Instala el nodo (abajo) y reinicia ComfyUI.
2. Arrastra `example_workflows/recap_basic.json` a ComfyUI.
3. Dale a **Ejecutar**. El vídeo se guarda en `output/recap/`.

## Instalación

**Opción A: ComfyUI Manager**
Abre el Manager, elige **Install via Git URL** y pega:

```
https://github.com/YOUR_USERNAME/ComfyUI-Recap
```

(Si el nivel de seguridad de tu Manager no permite URLs de Git, usa la opción B o C.)

**Opción B: git**

```
cd ComfyUI/custom_nodes
git clone https://github.com/YOUR_USERNAME/ComfyUI-Recap
```

**Opción C: ZIP**
Pulsa **Code → Download ZIP** en esta página, descomprímelo en `ComfyUI/custom_nodes/` y cambia el nombre de la carpeta de `ComfyUI-Recap-main` a `ComfyUI-Recap`.

No hace falta instalar nada más: usa Pillow, NumPy y PyAV, que ya vienen con ComfyUI. En una instalación muy antigua, si da un error con `av`, ejecuta `pip install av` con el Python de ComfyUI.

## Los nodos

Todos están en la categoría **Recap**.

| Nodo | Qué hace |
|---|---|
| **Recap · Escanear outputs** | Recorre `output` (u otra carpeta), filtra por año y calcula las estadísticas. Aquí también eliges qué diapositivas salen: modelo favorito por familia, por nombre de archivo o sin mostrar; LoRA favorito; palabra más escrita; y el máximo de diapositivas. Guarda un resumen de texto en `output/recap/`. |
| **Recap · Animar y guardar vídeo** | Monta el MP4 vertical con las cifras animadas (contadores, barras que crecen, transiciones). Admite música. |
| **Recap · Prompts de diapositivas (MOSS)** | Un prompt por diapositiva para un modelo de imagen. Pensado para MOSS-Image; sirve para cualquier modelo que escriba bien texto. |
| **Recap · Prompt de vídeo (MiniMax H3)** | Un prompt de vídeo corto con tus cifras principales, en formato MiniMax H3 (de texto a vídeo o desde un primer fotograma). |

## Tres formas de hacer tu vídeo

**1. Sin IA (funciona en cualquier ComfyUI)**
Escanear → Animar en modo *Texto animado (sin IA)*. Tres looks: Neón, Fantasía y Pop. Se genera en menos de un minuto.

**2. Fondos con IA + cifras exactas (la recomendada)**
Los modelos de imagen y vídeo a veces se equivocan con los números. Así la IA pinta el estilo y el nodo pone las cifras encima:

1. Prompts de diapositivas en modo *Solo fondo*. Conecta `prompts` al encoder de texto de tu modelo (positivo), `negativo` al negativo y `ancho` / `alto` a la imagen latente vacía. `prompts` es una lista, así que todo lo que va detrás se ejecuta una vez por diapositiva.
2. Guarda las imágenes en una subcarpeta de `output`, por ejemplo con el prefijo de nombre `recap_fondos/slide`.
3. Animar en modo *Fondos generados + texto animado*, con `carpeta de diapositivas` = `recap_fondos` (o conectando las imágenes a `imágenes`). La lista de diapositivas sale del nodo Escanear, así que cada fondo cae en su diapositiva.

**3. Diapositivas completas generadas por IA**
Prompts de diapositivas en modo *Diapositiva completa (con texto)* → tu modelo de imagen → Animar en modo *Diapositivas generadas tal cual* (zoom suave y fundidos). Revisa las cifras antes de publicar.

**Extra: una intro de vídeo con MiniMax H3**
El nodo de prompt de vídeo escribe un prompt de unos 10 segundos (portada, contador, tarjetas de imágenes/vídeos/audios, mes top y cierre). Activa `primer fotograma` para usar tu portada generada como primer fotograma.

## Preguntas frecuentes

**No sale una diapositiva que esperaba.**
Hay unas 28 diapositivas posibles y `máx. diapositivas` es 18 por defecto. Si sobran, se quitan primero las menos interesantes (tamaño favorito, hora, audios…). Sube `máx. diapositivas` o mira el resumen de texto: si un dato no aparece, es que no había datos (por ejemplo, PNG sin metadatos).

**Mi modelo favorito sale con el nombre del archivo y no con la familia.**
La familia se averigua por el nombre del archivo y de su carpeta. Si no la reconoce, usa el nombre del archivo. Abre una issue con el nombre y la añado.

**Las fechas no cuadran.**
Se usa la fecha de modificación de cada archivo. Si copiaste la carpeta `output` de otro disco, las fechas pueden ser las de la copia.

**Va lento con una carpeta enorme.**
Lo lento es leer los metadatos de los PNG. Baja `máx. metadatos` (lee una muestra aleatoria y escala los recuentos) o desactiva `leer metadatos`.

**El vídeo es demasiado largo.**
Baja `máx. diapositivas` en Escanear o `segundos por diapositiva` en Animar.

**Quiero usar mi propia fuente.**
Pon en `fuente`, en el nodo Animar, la ruta a un archivo `.ttf` u `.otf`.

## Cómo se cuenta

- **Sin duplicados:** los PNG de metadatos que Video Helper Suite guarda junto a cada vídeo no cuentan como imágenes (aunque sí se leen sus modelos y prompts), y los pares `X.mp4` / `X-audio.mp4` cuentan como un solo vídeo.
- **Familias de modelo:** Krea 2, MOSS-Image, FLUX.2 Klein, FLUX.2, FLUX.1 (y Kontext / Krea), MiniMax H3, Qwen-Image, HiDream, Z-Image, Chroma, Wan, LTX, HunyuanVideo, SDXL, Pony, Illustrious, SD 1.5, SD 3.5 y más.
- **Imagen más grande y formatos:** se revisan todas las imágenes (solo la cabecera, es rápido), no una muestra.
- **Pasos de sampler:** se suman los de los nodos de sampler y scheduler de cada workflow. Un sampler partido en tramos (KSamplerAdvanced con pasos de inicio y fin) no cuenta doble; cada imagen de un lote cuenta sus propios pasos.
- **Palabras escritas:** cada prompt distinto cuenta una sola vez, aunque lo hayas reutilizado mil veces.
- **Las comparaciones** son aproximaciones para jugar: un paso son 0,75 m, cada píxel se imprime a 96 ppp, El Quijote tiene unas 380.000 palabras y El Principito unas 16.000.
- La propia carpeta `output/recap` no se escanea.

## Privacidad

- **Nunca se conecta a internet.** Los nodos no hacen ninguna conexión de red: ni descargas, ni telemetría, ni comprobación de actualizaciones. Solo usan librerías locales (Pillow, NumPy y PyAV, que vienen con ComfyUI) y las fuentes que ya tienes en el ordenador.
- **Qué lee:** los archivos de tu carpeta `output` (o la que elijas): su fecha, tamaño y dimensiones, la duración de vídeos y audios, y el workflow que ComfyUI incrusta en cada PNG. Solo los lee; nunca los modifica, mueve ni borra.
- **No guarda ningún listado.** La lista de archivos solo existe en memoria durante el escaneo y se descarta al terminar. No se crea ningún índice ni caché.
- **Qué escribe**, todo dentro de `output/recap/`: el resumen (`recap_<año>.json` y `recap_<año>.txt`), los prompts generados (`image_prompts_<año>.txt`, `video_prompt_<año>.txt`) y el vídeo MP4.
- **Sin rutas completas.** Las rutas aparecen como `output/subcarpeta/archivo.png`, nunca como `C:\Users\<nombre>\...`. El resumen sí incluye los nombres de tus subcarpetas, modelos y LoRAs y tus palabras más usadas: revísalo antes de compartir una captura, y desactiva la diapositiva de palabra top si tus prompts son privados.
- El resumen también se imprime en la consola de ComfyUI, que ComfyUI guarda en su propio archivo de log.

## Licencia

MIT. Hecho por Xadmai Ads Studio.

Sin relación con Spotify ni con ninguna otra app; "Wrapped" solo se usa para describir el tipo de resumen anual que es.
