# Página personal de Neyem Cares

Presentación, proyectos y contacto. Está en [neyemc.github.io](https://neyemc.github.io).

![Portada de la página](sitio/img/vista.jpg)

## Editarla

Los textos están en `sitio/index.html` y el diseño en `sitio/estilo.css`. No necesita instalar nada: para verla en tu computador, abre `sitio/index.html`.

Para publicar los cambios, entra a la pestaña Actions, elige "publicar" y toca "Run workflow".

## Las imágenes de los mapas

`scripts/dibujar_mapas.py` las dibuja con los datos ya publicados del [mapa socioeconómico abierto](https://github.com/NeyemC/mapa-socioeconomico-abierto) y del [mapa de acceso a servicios](https://github.com/NeyemC/mapa-acceso-servicios). Con ambos repositorios descargados al lado de este:

```bash
pip install cairocffi mapbox-vector-tile pillow pmtiles
python3 scripts/dibujar_mapas.py ../mapa-socioeconomico-abierto ../mapa-acceso-servicios
```

## Créditos

Desarrollada con apoyo de inteligencia artificial (Claude). Los mapas usan datos del INE, Casen, Minsal, Mineduc y OpenStreetMap (© sus colaboradores), con licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es). Las letras Libre Franklin y Source Serif 4 tienen licencia OFL 1.1.
