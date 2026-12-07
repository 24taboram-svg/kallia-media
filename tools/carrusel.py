#!/usr/bin/env python3
"""Carrusel de Instagram con el mismo estilo que los reels (fondo azul noche, titular con la última palabra
en cursiva, mascota Kal, colores de marca). 1080×1350, una imagen JPG por pantalla.

   python3 tools/carrusel.py contenido.json ig/AAAA-MM-DD      → ig/AAAA-MM-DD-1.jpg, -2.jpg, …

contenido.json:
{
  "etiqueta": "TUTORIAL",                       (chip de la portada; "TRUCO DE IA" en los virales)
  "titulo1": "EL GUION DE TU REEL",             (blanco, MAYÚSCULAS, máx. ~20 caracteres)
  "titulo2": "ESCRITO CON IA",                  (azul; la última palabra sale en cursiva)
  "pasos": [                                    (2 a 4)
    {"titulo": "Cuéntale qué vendes", "texto": "Abre un asistente de IA y dile qué vendes y a quién.",
     "ejemplo": "Vendo velas artesanales a gente que busca un regalo"}      (ejemplo: opcional)
  ],
  "remate": ["Sin folio en blanco", "Sin horas pensando"],   (opcional: lo que te ahorras, 2 o 3 líneas cortas)
  "cuenta": "@kalliastudio.ai"
}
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

def paso(c, k, n):
    p = c['pasos'][k]; im, dr = nueva('noche'); tot = len(c['pasos'])
    r = 56 * S; cx, cy = 126 * S, 200 * S
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#0d1832', outline=C['claro'], width=5 * S)
    dr.text((cx, cy + 2 * S), str(k + 1), font=F(800, 64), fill='white', anchor='mm')
    dr.text((cx + r + 26 * S, cy), f'PASO {k + 1} DE {tot}', font=F(800, 30), fill=C['gris'], anchor='lm')
    # mide primero todo el bloque para centrarlo en vertical entre la cabecera y el pie
    ft = F(800, 86); lt = envolver(dr, p['titulo'], ft, 900)
    if len(lt) > 3: ft = F(800, 70); lt = envolver(dr, p['titulo'], ft, 900)
    fx = F(400, 50); lx = envolver(dr, p['texto'], fx, 880)
    fe = F(400, 42); le = envolver(dr, p['ejemplo'], fe, 770) if p.get('ejemplo') else []
    alto_ej = (104 + len(le) * 60) if le else 0
    total = len(lt) * 98 + 30 + len(lx) * 70 + (50 + alto_ej if le else 0)
    y = max(330, 300 + (760 - total) / 2 + 49)
    for i, l in enumerate(lt):
        dr.text((90 * S, y * S), l, font=ft, fill=C['claro'] if i == len(lt) - 1 and len(lt) > 1 else C['blanco'], anchor='lm'); y += 98
    y += 30
    for l in lx: dr.text((90 * S, y * S), l, font=fx, fill=C['texto'], anchor='lm'); y += 70
    if le:
        y += 20
        dr.rounded_rectangle((90 * S, y * S, 990 * S, (y + alto_ej) * S), 26 * S, fill=C['panel'], outline=C['borde'], width=3 * S)
        for j, col in enumerate(('#ff5f57', '#febc2e', '#28c840')): dr.ellipse(((124 + j * 26) * S, (y + 28) * S, (140 + j * 26) * S, (y + 44) * S), fill=col)
        yy = y + 104
        for l in le: dr.text((126 * S, yy * S), l, font=fe, fill='#e9eeff', anchor='lm'); yy += 60
    kal(im, 880, 1130, 210, 'gafas' if k % 2 == 0 else 'normal', 'senala', -1); pie(ImageDraw.Draw(im), k + 1, n); return im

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
    kal(im, 540, 760, 360, 'feliz', 'saluda'); dr = ImageDraw.Draw(im)
    dr.text((W / 2, 1040 * S), 'Más tutoriales de IA para tu negocio', font=F(800, 44), fill='#e9eeff', anchor='mm')
    dr.text((W / 2, 1110 * S), 'Guarda esta publicación para cuando la necesites', font=F(400, 34), fill=C['gris'], anchor='mm')
    dr.text((W / 2, 1180 * S), 'Hacemos vídeos con IA para marcas · enlace en la bio', font=F(400, 30), fill=C['gris'], anchor='mm')
    pie(dr, n - 1, n, False); return im

def main():
    c = json.load(open(sys.argv[1], encoding='utf-8')); base = sys.argv[2]
    assert 2 <= len(c['pasos']) <= 4, 'tiene que haber entre 2 y 4 pasos'
    n = 1 + len(c['pasos']) + (1 if c.get('remate') else 0) + 1
    pant = [portada(c, n)] + [paso(c, k, n) for k in range(len(c['pasos']))]
    if c.get('remate'): pant.append(remate(c, len(pant), n))
    pant.append(cierre(c, n))
    os.makedirs(os.path.dirname(base) or '.', exist_ok=True)
    for i, im in enumerate(pant, 1):
        im.convert('RGB').resize((1080, 1350), Image.LANCZOS).save(f'{base}-{i}.jpg', quality=92); print(f'{base}-{i}.jpg')

if __name__ == '__main__': main()
