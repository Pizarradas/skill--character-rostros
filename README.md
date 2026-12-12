# Personajes de character-rostros

Web: https://pizarradas.github.io/skill--character-rostros/

Esta rama la genera `scripts/web/publicar.py` desde la rama `main` y se sustituye entera en cada publicación: no se edita a mano.
Cada carpeta es un personaje: `<nombre>.glb` (el modelo, con sus claves de forma), `<nombre>.html` (página three.js suelta, con el modelo
y el visor dentro: se abre con doble clic) y `<nombre>__web-frente.png` (captura).

- `luchador_cinta/luchador_cinta.glb` · [verlo](https://pizarradas.github.io/skill--character-rostros/luchador_cinta/luchador_cinta.html)
- `priya/priya.glb` · [verlo](https://pizarradas.github.io/skill--character-rostros/priya/priya.html)
- `rubia_macarra/rubia_macarra.glb` · [verlo](https://pizarradas.github.io/skill--character-rostros/rubia_macarra/rubia_macarra.html)
- `variante_referencia/variante_referencia.glb` · [verlo](https://pizarradas.github.io/skill--character-rostros/variante_referencia/variante_referencia.html)

El GLB no trae animación: las expresiones son claves de forma y las reglas que el visor añade (parpadeo en tres tramos, expresiones de 0 a 2,
gravedad del pelo…) están en `docs/guias/web-threejs.md` de la rama `main`.
