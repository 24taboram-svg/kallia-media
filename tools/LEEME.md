# Herramientas

- `carrusel.py` — **el formato vigente de las publicaciones de imagen**: un carrusel de 4 a 7 pantallas (1080×1350) con el mismo estilo que los reels y muy poco texto: cada paso es un título corto y un dibujo grande (fondo azul noche, titular con la última palabra en cursiva, mascota Kal). Se le pasa un JSON con el contenido; las instrucciones están al principio del archivo.
  `python3 tools/carrusel.py contenido.json ig/AAAA-MM-DD` → `ig/AAAA-MM-DD-1.jpg`, `-2.jpg`…
- `igcard.py` — formato antiguo (una tarjeta oscura con una frase). Ya no se usa: el dueño descartó ese estilo el 7 de diciembre de 2026.
- `archivo-400.ttf`, `archivo-800.ttf`, `serif-italic.ttf` — tipografías que usan las herramientas.
