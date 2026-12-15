# Actualización diaria (datos hasta ayer)

Procedimiento que sigue la tarea programada cada noche. Se repite **una marca a la vez** para cada marca de `marcas.json` que tenga `ad_account_id` y no tenga `aviso` (hoy: hidalgo-tours, palacio-de-sal, jardines-de-uyuni, tika, suenos-y-leyendas). Mallku Cueva queda pendiente.

## Fechas

- `AYER` = fecha de ayer en America/Managua. `MES` = AAAA-MM de AYER. `DESDE` = primer día de MES. `HASTA` = AYER.
- Si AYER no es el último día de MES, el mes es parcial: también se extrae la comparación contra el mes anterior, del día 1 al mismo día (`PDESDE`–`PHASTA`; si ese día no existe en el mes anterior, usar su último día).
- Si hoy es día 1, 2 o 3 del mes, vuelve a extraer también el mes anterior completo (Meta termina de atribuir resultados un par de días después).

## Llamadas a Meta Ads (ads_get_ad_entities)

Siempre: `include_additional_context: false`, `reporting_purpose: ["metric_lookup"]`, `advertiser_job: "report_measure_or_look_up"`, `time_range` = DESDE–HASTA.
Guarda cada respuesta en una carpeta RAW nueva por marca (fuera del repo) con el JSON tal cual (clave `ad_entities`). Si la respuesta llega a un archivo de resultados, cópialo. Si llega en línea, escríbela a un archivo con Python sin modificar los valores.
**Importante:** las respuestas con `time_increment: "all_days"` no traen `date_start`; agrégale `"date_start": "<DESDE>"` a cada fila antes de guardarla (el mes se toma de ese campo). Para `cmpacct_*` y `cmpcamps_*` usa `"date_start": "<PDESDE>"`.

| Archivo | level | time_increment | otros parámetros | fields |
|---|---|---|---|---|
| `acct_MES.json` | ad_account | all_days | — | reach, frequency, impressions, amount_spent, cpm, post_engagement, video_thruplay_watched_actions, link_click, lead, actions:onsite_conversion.messaging_conversation_started_7d |
| `daily_MES.json` | ad_account | "1" | — | reach, impressions, amount_spent, post_engagement, video_thruplay_watched_actions, link_click, lead, actions:onsite_conversion.messaging_conversation_started_7d |
| `camps_MES.json` | campaign | all_days | filtering amount_spent GREATER_THAN ["0"] | name, objective, amount_spent, reach, impressions, frequency, cpm, results, cost_per_result, lead, actions:onsite_conversion.messaging_conversation_started_7d, post_engagement |
| `agegender_MES.json` | ad_account | all_days | breakdowns ["age","gender"] | reach, impressions, amount_spent, lead, actions:onsite_conversion.messaging_conversation_started_7d |
| `country_MES.json` | ad_account | all_days | breakdowns ["country"] | igual que agegender |
| `platacct_MES.json` | ad_account | all_days | breakdowns ["publisher_platform"] | impressions, amount_spent, lead, actions:onsite_conversion.messaging_conversation_started_7d, post_engagement, link_click |
| `ads_MES.json` | ad | all_days | filtering impressions GREATER_THAN ["0"], sort "impressions_descending", limit 12 | name, campaign_name, amount_spent, impressions, results, post_engagement, link_click, lead, actions:onsite_conversion.messaging_conversation_started_7d |
| `platads_MES.json` | ad | all_days | object_ids = los id de ads_MES, breakdowns ["publisher_platform"] | impressions |
| `cmpacct_MES.json` (solo mes parcial) | ad_account | all_days | time_range PDESDE–PHASTA | igual que acct |
| `cmpcamps_MES.json` (solo mes parcial) | campaign | all_days | time_range PDESDE–PHASTA, filtering amount_spent GREATER_THAN ["0"] | igual que camps |

El daily tiene como máximo 31 filas por mes, así que entra en una sola llamada. Si una llamada falla, reinténtala una vez; si sigue fallando, no actualices esa marca y avisa.

## Construir y revisar

```
python3 build/build_data.py RAW <slug>/data.json
```

Revisa la línea de MES en la salida: `gasto` debe ser igual a `camp` (± Bs 1), `dias` debe ser el día de AYER, `parcial` = AYER (o None si el mes cerró) y `cmp` = PHASTA. La suma de inversión del daily debe coincidir con el total del mes.

Luego escribe en `<slug>/data.json` → `months[MES]`:
- `title`: titular de una línea del mes (ejemplo: "Hidalgo Tours: más leads y conversaciones más baratas a mitad de mes").
- `findings`: 4 o 5 hallazgos `{"h": título corto, "p": texto con cifras clave en <b></b>, "alert": true solo si es un problema}`. Compara contra `cmpPrev` (mismos días del mes anterior) si el mes es parcial, o contra el mes anterior completo. Cubre inversión y CPM, leads y costo por lead (campañas con rtype "Leads"), conversaciones y costo por conversación (rtype "Conversaciones"), campaña principal, mejor creativo, país con más resultados y cualquier caída o pico en los últimos días. Calcula los porcentajes con código.
- `updated` (nivel raíz) = fecha de hoy en español, por ejemplo "15 de diciembre de 2026".

Cuando termines todas las marcas: `python3 build/render.py` y abre en Playwright (Chrome en /usr/bin/google-chrome) la página de cada marca actualizada: no debe haber errores de JavaScript. No modifiques `build/template.html`, `build/portada.html` ni `marcas.json`.
