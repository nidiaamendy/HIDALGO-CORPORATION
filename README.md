# Reportes de Meta Ads · Hidalgo Corp

Reporte interactivo publicado con GitHub Pages: una portada con las 6 marcas y, por cada marca, una vista anual y un reporte por mes.

- `index.html`: la portada (se genera, no se edita a mano). Los enlaces antiguos `#mes-AAAA-MM` y `#anio` redirigen a `hidalgo-tours/`.
- `marcas.json`: las marcas, su carpeta (`slug`), su cuenta de Meta Ads (`ad_account_id`) y un `aviso` opcional para cuando no hay datos.
- `<slug>/data.json`: los datos por mes de cada marca (totales, diario, campañas, plataformas, audiencia, países y creativos), con `brand` y `account`.
- `<slug>/index.html`: el reporte de la marca, o una página de "datos pendientes" si su `data.json` aún no tiene meses.
- `build/template.html`: el diseño del reporte de marca. `build/portada.html` y `build/pendiente.html`: portada y página pendiente. `build/estilos_base.css`: colores y tipografía compartidos.
- `build/build_data.py`: convierte las extracciones de Meta Ads en el `data.json` de una marca y agrega o reemplaza los meses.
- `build/render.py`: genera todo el sitio (portada y las 6 marcas).

Marcas: Hidalgo Tours (`hidalgo-tours`), Tika (`tika`), Jardines de Uyuni (`jardines-de-uyuni`), Palacio de Sal (`palacio-de-sal`), Sueños y Leyendas Bolivia (`suenos-y-leyendas`), Mallku Cueva (`mallku-cueva`).

## Actualizar un mes de una marca

```
python3 build/build_data.py RAW_DIR <slug>/data.json
python3 build/render.py
```

`RAW_DIR` contiene las respuestas de Meta Ads del mes para la cuenta de esa marca. Los nombres de archivo de cada tipo están documentados al inicio de `build_data.py`.
Los hallazgos de un mes se pueden escribir a mano en `<slug>/data.json` → `months["AAAA-MM"].findings`. Si no hay, el reporte los calcula solo.

Procedimiento diario completo (todas las marcas, datos hasta ayer): `build/ACTUALIZAR.md`.

## Mes en curso

El reporte puede actualizarse a diario con el mes en curso hasta el día anterior. Ese mes se marca como parcial (`partial`), se compara contra los mismos días del mes anterior (`cmpPrev`, archivos `cmpacct_AAAA-MM.json` y `cmpcamps_AAAA-MM.json`) y muestra una sección con el rendimiento del último día frente al promedio de los 7 días anteriores. Cuando el mes se completa, la comparación vuelve a ser contra el mes anterior completo.
