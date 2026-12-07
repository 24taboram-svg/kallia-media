#!/usr/bin/env python3
"""Carrusel de Instagram con el mismo estilo que los reels (fondo azul noche, titular con la última palabra
en cursiva, mascota Kal, colores de marca). 1080×1350, una imagen JPG por pantalla.

   python3 tools/carrusel.py contenido.json ig/AAAA-MM-DD      → ig/AAAA-MM-DD-1.jpg, -2.jpg, …

Regla del formato: POCO TEXTO Y MUCHO DIBUJO. Cada paso es un título corto, un dibujo grande y, como mucho, una frase.

contenido.json:
{
  "etiqueta": "TUTORIAL",                       (chip de la portada; "TRUCO DE IA" en los virales)
  "titulo1": "EL GUION DE TU REEL",             (blanco, MAYÚSCULAS, máx. ~20 caracteres)
  "titulo2": "ESCRITO CON IA",                  (azul; la última palabra sale en cursiva)
  "pasos": [                                    (2 a 4)
    {"titulo": "Dile qué vendes",               (máx. 4 palabras)
     "visual": "chat",                          (el dibujo grande del paso; ver la lista de abajo)
     "ejemplo": "Vendo velas artesanales para regalar",   (solo con visual "chat": lo que se le escribe a la IA, máx. 8 palabras)
     "frase": "Cuanto más concreto, mejor"}     (opcional, máx. 7 palabras)
  ],
  "remate": ["Folio en blanco", "Horas pensando"],   (opcional: lo que te ahorras, 2 o 3 líneas de 2-3 palabras)
  "cuenta": "@kalliastudio.ai"
}

Dibujos disponibles ("visual"):
  "chat"           ventana de la IA con el mensaje que se le escribe ("ejemplo") y su respuesta
  "documento"      hoja con las partes de un texto; "items": hasta 3 etiquetas de una palabra (p. ej. ["Gancho","Idea","Cierre"])
  "movil"          un móvil con un reel en pantalla
  "antes_despues"  la foto de un producto antes y después; opcional "items": ["ANTES","DESPUÉS"]
  "lista"          hasta 3 casillas marcadas en verde; "items": frases de 2-3 palabras
No repitas el mismo dibujo en dos pasos seguidos si se puede evitar.
"""
import sys, json, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
S = 2; W, H = 1080 * S, 1350 * S
C = dict(blanco='#f2f5ff', azul='#3b6cff', claro='#5aa8ff', gris='#8f9bb8', verde='#2fd67b', rojo='#ff4d5e',
         amarillo='#ffc93c', panel='#0e1424', borde='#2a3a63', texto='#cfd8f5')
def F(peso, px): return ImageFont.truetype(os.path.join(AQUI, f'archivo-{peso}.ttf'), int(px * S))
def FI(px): return ImageFont.truetype(os.path.join(AQUI, 'serif-italic.ttf'), int(px * S))
def hexa(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def fondo(tono='noche'):
    pal = {'noche': ('#1a2a52', '#0b1020', '#06080f'), 'azul': ('#2a4f86', '#152c52', '#0a1730'), 'alerta': ('#4a1f33', '#1b1024', '#0a0710')}[tono]
    y, x = np.mgrid[0:H, 0:W]; d = np.clip(np.hypot(x - W / 2, y - H * 0.42) / (H * 0.95), 0, 1)
    a, b, c = (np.array(hexa(p), float) for p in pal)
    t1 = np.clip(d / 0.55, 0, 1)[..., None]; t2 = np.clip((d - 0.55) / 0.45, 0, 1)[..., None]
    img = np.where(d[..., None] < 0.55, a + (b - a) * t1, b + (c - b) * t2)
    im = Image.fromarray(img.astype('uint8'), 'RGB'); dr = ImageDraw.Draw(im, 'RGBA')
    rng = np.random.default_rng(11)
    for _ in range(70):
        px, py, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4.5) * S
        dr.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, int(rng.uniform(18, 70))))
    return im

def ancho(dr, t, f): return dr.textlength(t, font=f)
def ajusta(dr, texto, peso, px, maxw, minpx=40):
    f = F(peso, px)
    while ancho(dr, texto, f) > maxw * S and px > minpx: px -= 2; f = F(peso, px)
    return f, px
def envolver(dr, texto, f, maxw):
    out, cur = [], ''
    for p in texto.split():
        t = (cur + ' ' + p).strip()
        if ancho(dr, t, f) <= maxw * S: cur = t
        else: out.append(cur); cur = p
    if cur: out.append(cur)
    return out

def titular(dr, y, l1, l2, px=96, color=None, maxw=920):
    f1, p1 = ajusta(dr, l1, 800, px, maxw); dr.text((W / 2, y * S), l1, font=f1, fill=C['blanco'], anchor='mm')
    if not l2: return y + p1
    pal = l2.split(' '); ult = pal.pop(); ini = ' '.join(pal) + (' ' if pal else '')
    q = px
    while True:
        fa, fb = F(800, q), FI(q * 1.08); w1, w2 = ancho(dr, ini, fa), ancho(dr, ult, fb)
        if w1 + w2 <= maxw * S or q <= 40: break
        q -= 2
    x0 = W / 2 - (w1 + w2) / 2; yy = (y + p1 * 1.12) * S; col = color or C['claro']
    dr.text((x0, yy), ini, font=fa, fill=col, anchor='lm'); dr.text((x0 + w1, yy), ult, font=fb, fill=col, anchor='lm')
    return y + p1 * 1.12 + q

def chip(dr, texto, cx, cy, color, tinta, px=30):
    f = F(800, px); w = ancho(dr, texto, f) + px * 1.3 * S; h = px * 1.8 * S
    dr.rounded_rectangle((cx * S - w / 2, cy * S - h / 2, cx * S + w / 2, cy * S + h / 2), 14 * S, fill=color)
    dr.text((cx * S, cy * S), texto, font=f, fill=tinta, anchor='mm')

def kal(im, cx, cy, alto, gesto='normal', brazos='abajo', mira=0):
    """La mascota: el punto azul del logotipo con ojos, brazos y piernas. gesto: normal|feliz|sorpresa|gafas · brazos: abajo|arriba|saluda|senala"""
    R = alto * 0.36 * S; cx *= S; cy *= S
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.ellipse((cx - R * 0.8, cy + R * 1.30, cx + R * 0.8, cy + R * 1.56), fill=(0, 0, 0, 90))
    for s in (-1, 1):   # piernas y pies
        d.line((cx + s * R * 0.34, cy + R * 0.8, cx + s * R * 0.36, cy + R * 1.3), fill='#16307e', width=int(R * 0.2))
        d.ellipse((cx + s * R * 0.44 - R * 0.2, cy + R * 1.24, cx + s * R * 0.44 + R * 0.2, cy + R * 1.44), fill='#0f2466')
    for s in (-1, 1):   # brazos
        ang = -0.95
        if brazos == 'arriba' or (brazos == 'saluda' and s == 1): ang = 1.05
        if brazos == 'senala' and s == (mira or 1): ang = 0.12
        L = R * (0.85 if ang == 0.12 else 0.62); x0, y0 = cx + s * R * 0.86, cy + R * 0.05
        x1, y1 = x0 + s * math.cos(ang) * L, y0 - math.sin(ang) * L
        d.line((x0, y0, x1, y1), fill='#2a55e8', width=int(R * 0.2)); d.ellipse((x1 - R * 0.15, y1 - R * 0.15, x1 + R * 0.15, y1 + R * 0.15), fill='#5e86ff')
    im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(0.6 * S)))
    # cuerpo con volumen
    n = int(R * 2.2); yy, xx = np.mgrid[0:n, 0:n]; ox, oy = n / 2, n / 2
    dist = np.hypot(xx - (ox - R * 0.35), yy - (oy - R * 0.45)) / (R * 1.5)
    a, b, c = np.array(hexa('#7fa2ff'), float), np.array(hexa('#3b6cff'), float), np.array(hexa('#1b3bb5'), float)
    t = np.clip(dist, 0, 1)[..., None]; col = np.where(t < 0.45, a + (b - a) * (t / 0.45), b + (c - b) * ((t - 0.45) / 0.55))
    alfa = (np.hypot(xx - ox, yy - oy) <= R).astype('uint8') * 255
    bola = Image.fromarray(np.dstack([col.astype('uint8'), alfa]), 'RGBA')
    halo = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((cx - R * 1.15, cy - R * 1.15, cx + R * 1.15, cy + R * 1.15), fill=(59, 108, 255, 90))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(R * 0.3))); im.alpha_composite(bola, (int(cx - n / 2), int(cy - n / 2)))
    d = ImageDraw.Draw(im); ey = cy - R * 0.12; dx = mira * R * 0.1
    for s in (-1, 1):
        ex = cx + s * R * 0.34 + dx * 0.5
        if gesto == 'feliz': d.arc((ex - R * 0.17, ey - R * 0.11, ex + R * 0.17, ey + R * 0.23), 200, 340, fill='white', width=int(R * 0.09)); continue
        eh = 0.34 if gesto == 'sorpresa' else 0.27
        d.ellipse((ex - R * 0.2, ey - R * eh, ex + R * 0.2, ey + R * eh), fill='white')
        d.ellipse((ex + dx - R * 0.1, ey - R * 0.13, ex + dx + R * 0.1, ey + R * 0.13), fill='#0a1230')
        if gesto == 'gafas': d.ellipse((ex - R * 0.27, ey - R * 0.27, ex + R * 0.27, ey + R * 0.27), outline='#0a1230', width=int(R * 0.07))
    if gesto == 'gafas': d.line((cx - R * 0.08 + dx * .5, ey, cx + R * 0.08 + dx * .5, ey), fill='#0a1230', width=int(R * 0.07))
    by = cy + R * 0.38
    if gesto == 'sorpresa': d.ellipse((cx - R * 0.11, by - R * 0.15, cx + R * 0.11, by + R * 0.15), fill='#0a1230')
    elif gesto == 'feliz': d.pieslice((cx - R * 0.26, by - R * 0.36, cx + R * 0.26, by + R * 0.16), 0, 180, fill='#0a1230')
    else: d.arc((cx - R * 0.22, by - R * 0.34, cx + R * 0.22, by + R * 0.10), 25, 155, fill='#0a1230', width=int(R * 0.075))

def pie(dr, i, n, desliza=True):
    f = F(800, 30); t1, t2 = 'kallia', ' studio'; w1 = ancho(dr, t1, f); f2 = F(400, 30); w2 = ancho(dr, t2, f2)
    x, y = 70 * S, (1350 - 72) * S
    dr.text((x, y), t1, font=f, fill=C['blanco'], anchor='lm'); dr.text((x + w1, y), t2, font=f2, fill=C['gris'], anchor='lm')
    dr.ellipse((x + w1 + w2 + 8 * S, y + 4 * S, x + w1 + w2 + 18 * S, y + 14 * S), fill=C['azul'])
    for k in range(n):   # puntos de progreso
        cxp = W / 2 + (k - (n - 1) / 2) * 26 * S; r = (7 if k == i else 5) * S
        dr.ellipse((cxp - r, y - r, cxp + r, y + r), fill=C['claro'] if k == i else '#33405f')
    if desliza and i < n - 1:   # «Desliza» con la flecha dibujada (la tipografía no trae ese carácter)
        x1 = W - 70 * S; dr.line((x1 - 44 * S, y, x1, y), fill=C['claro'], width=5 * S)
        dr.line((x1 - 16 * S, y - 13 * S, x1, y, x1 - 16 * S, y + 13 * S), fill=C['claro'], width=5 * S, joint='curve')
        dr.text((x1 - 62 * S, y), 'Desliza', font=F(800, 32), fill=C['claro'], anchor='rm')

def nueva(tono): im = fondo(tono).convert('RGBA'); return im, ImageDraw.Draw(im)

def portada(c, n):
    im, dr = nueva('azul')
    chip(dr, c.get('etiqueta', 'TUTORIAL'), 540, 190, C['amarillo'], '#231a00', 30)
    titular(dr, 360, c['titulo1'], c.get('titulo2', ''), 104)
    np_ = len(c['pasos']); chip(dr, f'EN {np_} PASOS', 540, 640, C['azul'], '#ffffff', 34)
    kal(im, 540, 900, 380, 'feliz', 'saluda'); pie(ImageDraw.Draw(im), 0, n); return im

def degradado(im, caja, c1, c2, radio):
    x0, y0, x1, y1 = (int(v * S) for v in caja); w, h = x1 - x0, y1 - y0
    t = (np.mgrid[0:h, 0:w][0] / max(h - 1, 1) * 0.7 + np.mgrid[0:h, 0:w][1] / max(w - 1, 1) * 0.3)[..., None]
    a, b = np.array(hexa(c1), float), np.array(hexa(c2), float)
    g = Image.fromarray((a + (b - a) * t).astype('uint8'), 'RGB').convert('RGBA')
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), int(radio * S), fill=255)
    im.paste(g, (x0, y0), m)

def brillo(dr, cx, cy, r, color='#ffffff'):
    cx *= S; cy *= S; r *= S; q = r * 0.22
    dr.polygon([(cx, cy - r), (cx + q, cy - q), (cx + r, cy), (cx + q, cy + q), (cx, cy + r), (cx - q, cy + q), (cx - r, cy), (cx - q, cy - q)], fill=color)

def producto(dr, cx, cy, h, cuerpo, tapa, etiqueta):
    """Un frasco sencillo: el «producto» de los dibujos."""
    w = h * 0.46; x0, x1 = (cx - w / 2) * S, (cx + w / 2) * S
    dr.rounded_rectangle((x0, (cy - h * 0.28) * S, x1, (cy + h / 2) * S), int(h * 0.09 * S), fill=cuerpo)
    dr.rectangle(((cx - w * 0.22) * S, (cy - h * 0.40) * S, (cx + w * 0.22) * S, (cy - h * 0.26) * S), fill=cuerpo)
    dr.rounded_rectangle(((cx - w * 0.30) * S, (cy - h / 2) * S, (cx + w * 0.30) * S, (cy - h * 0.38) * S), int(h * 0.03 * S), fill=tapa)
    dr.rounded_rectangle((x0 + w * 0.12 * S, (cy - h * 0.06) * S, x1 - w * 0.12 * S, (cy + h * 0.26) * S), int(h * 0.03 * S), fill=etiqueta)

def v_chat(im, dr, p, y0, y1):
    f = F(800, 50); le = envolver(dr, p.get('ejemplo', 'Hazme un guion para un reel'), f, 620)[:3]
    hb = len(le) * 66 + 56; alto = 96 + hb + 36 + 170 + 44; y = y0 + max(0, (y1 - y0 - alto) / 2)
    dr.rounded_rectangle((90 * S, y * S, 990 * S, (y + alto) * S), 34 * S, fill=C['panel'], outline=C['borde'], width=3 * S)
    for j, col in enumerate(('#ff5f57', '#febc2e', '#28c840')): dr.ellipse(((128 + j * 30) * S, (y + 34) * S, (148 + j * 30) * S, (y + 54) * S), fill=col)
    dr.text((540 * S, (y + 44) * S), 'Asistente de IA', font=F(800, 28), fill=C['gris'], anchor='mm')
    wb = max(ancho(dr, l, f) for l in le) / S + 76; yb = y + 96      # lo que escribes tú, a la derecha
    dr.rounded_rectangle(((950 - wb) * S, yb * S, 950 * S, (yb + hb) * S), 30 * S, fill=C['azul'])
    for j, l in enumerate(le): dr.text(((950 - wb + 38) * S, (yb + 28 + 33 + j * 66) * S), l, font=f, fill='white', anchor='lm')
    yr = yb + hb + 36                                               # la respuesta de la IA, a la izquierda
    dr.ellipse((130 * S, yr * S, 200 * S, (yr + 70) * S), fill=C['claro']); brillo(dr, 165, yr + 35, 22)
    dr.rounded_rectangle((220 * S, yr * S, 760 * S, (yr + 170) * S), 30 * S, fill='#1a2440')
    for j, wl in enumerate((460, 400, 250)): dr.rounded_rectangle((258 * S, (yr + 36 + j * 40) * S, (258 + wl) * S, (yr + 54 + j * 40) * S), 9 * S, fill='#3a4a78' if j else '#5a6da8')
    dr.ellipse((690 * S, (yr + 104) * S, 790 * S, (yr + 204) * S), fill=C['verde'])
    dr.line((715 * S, (yr + 156) * S, 734 * S, (yr + 175) * S, 767 * S, (yr + 136) * S), fill='#062814', width=9 * S, joint='curve')

def v_documento(im, dr, p, y0, y1):
    it = (p.get('items') or ['Gancho', 'Idea', 'Cierre'])[:3]; fila = 150; alto = 70 + len(it) * fila; y = y0 + max(0, (y1 - y0 - alto) / 2)
    dr.rounded_rectangle((204 * S, (y + 16) * S, 904 * S, (y + alto + 16) * S), 30 * S, fill='#050810')
    dr.rounded_rectangle((190 * S, y * S, 890 * S, (y + alto) * S), 30 * S, fill='#f2f5ff')
    cols = ((C['amarillo'], '#231a00'), (C['azul'], '#ffffff'), (C['verde'], '#062814'))
    for j, t in enumerate(it):
        yy = y + 50 + j * fila; f = F(800, 34); w = ancho(dr, t.upper(), f) / S + 44
        dr.rounded_rectangle((236 * S, yy * S, (236 + w) * S, (yy + 60) * S), 16 * S, fill=cols[j][0])
        dr.text(((236 + w / 2) * S, (yy + 30) * S), t.upper(), font=f, fill=cols[j][1], anchor='mm')
        dr.rounded_rectangle(((236 + w + 24) * S, (yy + 20) * S, 844 * S, (yy + 40) * S), 10 * S, fill='#b9c3e0')
        dr.rounded_rectangle((236 * S, (yy + 84) * S, (700 - j * 90) * S, (yy + 104) * S), 10 * S, fill='#d3daee')
    brillo(dr, 905, y + 10, 46, C['amarillo']); brillo(dr, 160, y + alto - 20, 30, C['claro'])

def v_movil(im, dr, p, y0, y1):
    h = min(640, y1 - y0); w = h * 0.54; cx = 540; y = y0 + (y1 - y0 - h) / 2; x0 = cx - w / 2
    dr.rounded_rectangle((x0 * S, y * S, (x0 + w) * S, (y + h) * S), int(h * 0.09 * S), fill='#05070d', outline='#3a4a78', width=4 * S)
    m = h * 0.025; degradado(im, (x0 + m, y + m, x0 + w - m, y + h - m), '#3b6cff', '#8a4dff', h * 0.07); dr = ImageDraw.Draw(im)
    r = h * 0.105; cy = y + h * 0.43
    dr.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill='white')
    dr.polygon([((cx - r * .32) * S, (cy - r * .48) * S), ((cx + r * .52) * S, cy * S), ((cx - r * .32) * S, (cy + r * .48) * S)], fill=C['azul'])
    dr.rounded_rectangle(((cx - w * .30) * S, (y + h * .70) * S, (cx + w * .30) * S, (y + h * .77) * S), 10 * S, fill='#0a1020')   # subtítulo
    dr.rounded_rectangle(((cx - w * .24) * S, (y + h * .725) * S, (cx + w * .24) * S, (y + h * .745) * S), 5 * S, fill='white')
    for j in range(3): rr = h * .032; yy = y + h * (.50 + j * .09); dr.ellipse(((x0 + w - m - rr * 3) * S, (yy - rr) * S, (x0 + w - m - rr) * S, (yy + rr) * S), fill=C['rojo'] if j == 0 else 'white')
    dr.rounded_rectangle(((cx - w * .16) * S, (y + m * 1.6) * S, (cx + w * .16) * S, (y + m * 2.6) * S), 8 * S, fill='#05070d')
    brillo(dr, x0 - 90, y + h * .22, 52, C['amarillo']); brillo(dr, x0 + w + 100, y + h * .16, 36, C['claro']); brillo(dr, x0 - 60, y + h * .72, 30, C['claro']); brillo(dr, x0 + w + 80, y + h * .62, 48, C['amarillo'])

def v_antes_despues(im, dr, p, y0, y1):
    it = (p.get('items') or ['ANTES', 'DESPUÉS'])[:2]; h = min(600, y1 - y0 - 40); y = y0 + (y1 - y0 - h) / 2 + 20
    degradado(im, (90, y, 480, y + h), '#474e60', '#22262f', 34); degradado(im, (600, y, 990, y + h), '#3b6cff', '#8a4dff', 34); dr = ImageDraw.Draw(im)
    producto(dr, 285, y + h * .55, h * .5, '#7d8494', '#5c6270', '#949aa8')
    dr.ellipse((690 * S, (y + h * .80) * S, 900 * S, (y + h * .88) * S), fill='#2a2f9e')
    producto(dr, 795, y + h * .55, h * .56, '#ffffff', C['amarillo'], '#3b6cff')
    brillo(dr, 905, y + h * .26, 44); brillo(dr, 670, y + h * .38, 28); brillo(dr, 930, y + h * .62, 24, C['amarillo'])
    chip(dr, it[0].upper(), 285, y, '#8f9bb8', '#0a1020', 30); chip(dr, it[1].upper(), 795, y, C['verde'], '#062814', 30)
    dr.line((505 * S, (y + h / 2) * S, 575 * S, (y + h / 2) * S), fill='white', width=10 * S)
    dr.line((550 * S, (y + h / 2 - 26) * S, 578 * S, (y + h / 2) * S, 550 * S, (y + h / 2 + 26) * S), fill='white', width=10 * S, joint='curve')

def v_lista(im, dr, p, y0, y1):
    it = (p.get('items') or ['Listo'])[:3]; alto = len(it) * 130 + (len(it) - 1) * 30; y = y0 + max(0, (y1 - y0 - alto) / 2)
    for l in it:
        dr.rounded_rectangle((90 * S, y * S, 990 * S, (y + 130) * S), 26 * S, fill=C['panel'], outline=C['borde'], width=3 * S)
        dr.ellipse((126 * S, (y + 27) * S, 202 * S, (y + 103) * S), fill=C['verde'])
        dr.line((146 * S, (y + 67) * S, 160 * S, (y + 81) * S, 184 * S, (y + 52) * S), fill='#062814', width=8 * S, joint='curve')
        dr.text((236 * S, (y + 65) * S), l, font=ajusta(dr, l, 800, 56, 700)[0], fill='#e9eeff', anchor='lm'); y += 160

VISUALES = {'chat': v_chat, 'documento': v_documento, 'movil': v_movil, 'antes_despues': v_antes_despues, 'lista': v_lista}

def paso(c, k, n):
    """Un paso: título corto, un dibujo grande y, como mucho, una frase."""
    p = c['pasos'][k]; im, dr = nueva('noche'); tot = len(c['pasos'])
    r = 50 * S; cx, cy = 126 * S, 150 * S
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#0d1832', outline=C['claro'], width=5 * S)
    dr.text((cx, cy + 2 * S), str(k + 1), font=F(800, 58), fill='white', anchor='mm')
    dr.text((cx + r + 24 * S, cy), f'PASO {k + 1} DE {tot}', font=F(800, 30), fill=C['gris'], anchor='lm')
    px = 104; ft = F(800, px); lt = envolver(dr, p['titulo'], ft, 900)
    while len(lt) > 2 and px > 64: px -= 8; ft = F(800, px); lt = envolver(dr, p['titulo'], ft, 900)
    y = 300
    for i, l in enumerate(lt[:2]):
        dr.text((90 * S, y * S), l, font=ft, fill=C['claro'] if i == len(lt[:2]) - 1 and len(lt) > 1 else C['blanco'], anchor='lm'); y += px * 1.1
    frase = p.get('frase') or ''; fx = F(400, 44); lf = envolver(dr, frase, fx, 640)[:2] if frase else []
    y1 = 1090 if lf else 1130
    tipo = p.get('visual') or ('chat' if p.get('ejemplo') else 'lista' if p.get('items') else 'movil')
    VISUALES.get(tipo, v_movil)(im, dr, p, y - px * 0.55 + 50, y1); dr = ImageDraw.Draw(im)
    for i, l in enumerate(lf): dr.text((90 * S, (1150 + i * 56 - (len(lf) - 1) * 14) * S), l, font=fx, fill=C['texto'], anchor='lm')
    if lf or tipo in ('chat', 'lista'): kal(im, 900, 1125 if lf else 1135, 170, 'gafas' if k % 2 == 0 else 'feliz', 'senala', -1)
    pie(ImageDraw.Draw(im), k + 1, n); return im

def remate(c, i, n):
    im, dr = nueva('alerta'); titular(dr, 250, 'TE AHORRAS', 'TODO ESTO', 96, C['rojo'])
    y = 520; f = F(800, 54)
    for l in c['remate'][:3]:
        dr.rounded_rectangle((120 * S, y * S, 960 * S, (y + 120) * S), 22 * S, fill=C['panel'], outline=C['borde'], width=3 * S)
        dr.text((160 * S, (y + 60) * S), l, font=ajusta(dr, l, 800, 54, 640)[0], fill='#e9eeff', anchor='lm')
        x, yy = 900 * S, (y + 60) * S; q = 18 * S
        dr.line((x - q, yy - q, x + q, yy + q), fill=C['rojo'], width=8 * S); dr.line((x + q, yy - q, x - q, yy + q), fill=C['rojo'], width=8 * S)
        y += 150
    kal(im, 540, 1120, 200, 'sorpresa', 'arriba'); pie(ImageDraw.Draw(im), i, n); return im

def cierre(c, n):
    im, dr = nueva('azul'); dr.text((W / 2, 300 * S), 'SÍGUENOS', font=F(800, 150), fill='white', anchor='mm')
    cuenta = c.get('cuenta', '@kalliastudio.ai'); f = F(800, 58); w = ancho(dr, cuenta, f) + 90 * S
    dr.rounded_rectangle((W / 2 - w / 2, 420 * S, W / 2 + w / 2, 520 * S), 50 * S, fill='#0a1020', outline=C['claro'], width=4 * S)
    dr.text((W / 2, 470 * S), cuenta, font=f, fill='white', anchor='mm')
    kal(im, 540, 780, 400, 'feliz', 'saluda'); dr = ImageDraw.Draw(im)
    dr.text((W / 2, 1080 * S), 'Guárdalo para luego', font=F(800, 56), fill='#e9eeff', anchor='mm')
    pie(dr, n - 1, n, False); return im

def main():
    c = json.load(open(sys.argv[1], encoding='utf-8')); base = sys.argv[2]
    assert 2 <= len(c["pasos"]) <= 5, 'tiene que haber entre 2 y 4 pasos'
    n = 1 + len(c['pasos']) + (1 if c.get('remate') else 0) + 1
    pant = [portada(c, n)] + [paso(c, k, n) for k in range(len(c['pasos']))]
    if c.get('remate'): pant.append(remate(c, len(pant), n))
    pant.append(cierre(c, n))
    os.makedirs(os.path.dirname(base) or '.', exist_ok=True)
    for i, im in enumerate(pant, 1):
        im.convert('RGB').resize((1080, 1350), Image.LANCZOS).save(f'{base}-{i}.jpg', quality=92); print(f'{base}-{i}.jpg')

if __name__ == '__main__': main()
