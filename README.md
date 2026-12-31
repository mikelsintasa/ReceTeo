# ReceTeo

Recetario colaborativo estático escrito en formato [Cooklang](https://cooklang.org/) y compilado con Python (sin dependencias externas) para publicarse automáticamente en GitHub Pages.

- **Web publicada:** https://mikelsintasa.github.io/ReceTeo/
- **Enviar una receta:** https://tally.so/r/rDVvA5

## Estructura del proyecto

- `recipes/`: archivos `.cook` con las recetas (y sus imágenes opcionales con el mismo nombre).
- `build.py`: generador estático que compila las recetas en HTML dentro de `site/`.
- `.github/workflows/deploy.yml`: workflow de GitHub Actions que compila y despliega en GitHub Pages.

## Añadir una receta manualmente

Crea un archivo `.cook` dentro de `recipes/` con frontmatter YAML al principio:

```cooklang
---
title: Nombre de la receta
author: Tu nombre
servings: 4
time: 30 min
tags: [principal, facil]
---

== Preparación ==

Mezcla @harina{200%g} con @agua{150%ml} en un #bol{} y deja reposar ~{10%minutos}.

> Puedes añadir notas o trucos en líneas que empiecen por >.
```

También se aceptan metadatos con `>> clave: valor`. Los ingredientes repetidos con la misma unidad y cantidad numérica se suman automáticamente en la lista lateral.

## Compilar en local

```bash
python build.py
```

El resultado se genera en `site/` (carpeta ignorada por Git). Para probar funciones como el bloqueo de pantalla (*Wake Lock*) en local, sirve la carpeta con:

```bash
python -m http.server -d site 8000
```
