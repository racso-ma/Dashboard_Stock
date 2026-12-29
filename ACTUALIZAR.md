# Cómo actualizar el dashboard ("actualiza")

Los datos precargados del `index.html` salen de 4 reportes de MasterKey (MK). Receta completa:

## 1. Descargar los 4 reportes desde MK (Chrome con sesión iniciada)
Entrar a https://puertomontt.masterkey.cl/Principal → **Abastecimiento** → sociedad **CLINICA PUERTO MONTT S.P.A.**
(OJO: no usar el módulo "Bodega Administrativa": exporta otra bodega y no sirve.)

| Archivo (nombre final) | Ruta en MK | Filtros |
|---|---|---|
| `Articulos.xlsx` | Procesos → Insumos / Fármacos → **Exportar** | Tal cual (Sociedad TODAS, "Ocultar inactivos" marcado) |
| `Demanda_por_cantidad_o_valor.xls` | Listados fin de mes → Salidas → **Resumen demanda** | Por cantidad, Desde **Enero** Hasta **Diciembre** (o el mes actual), Año vigente, Sociedad **CLINICA PUERTO MONTT S.P.A.** (¡no "Centro Médico"!) → Buscar → Exportar |
| `Detalle_ordenes_de_compra.xlsx` | Ingresos → Órdenes de compra → **Listado órdenes de compra** | Marcar **Detalle** y **Pendientes**, Desde = hoy menos 2 meses, Hasta = hoy → Buscar → Exportar |
| `Detalle.xls` | Bodegas Periféricas → Consultas → **Existencia bodega** → pestaña **Detalle** | Bodega TODAS, Activos marcado → Exportar |

MK guarda las descargas como `GUID.tmp` en Descargas: son los archivos reales (Excel o HTML). Renombrarlos a los nombres de la tabla.

Validar formato: OC debe tener `Bodega = CENTRAL` y columna `Homologado`; Artículos 65 columnas; Detalle 10 columnas.

## 2. Construir y verificar
```
cd tools && npm install && cd ..
node tools/build.js <carpeta_reportes> index.html <DD-MM-AAAA>
python3 -I tools/verificar.py <carpeta_reportes> index.html
```
`build.js` corre la misma lógica del dashboard sobre los reportes y reemplaza `_ALL_DATA`, `_PARETO_DATA` y la fecha del pie.
`verificar.py` recalcula todo con pandas por separado; debe decir OK en alertas y Pareto antes de publicar.

## 3. Publicar
Commit a `main` (GitHub Pages actualiza solo en 1–2 minutos). Revisar https://racso-ma.github.io/Dashboard_Stock/

## Reglas de negocio (resumen)
- prom20 = promedio mensual (solo meses con movimiento) × 20/30; alerta si stock_total ≤ 0,75 × prom20.
- stock_total = `actual` de Artículos + bodegas periféricas (Médico Quirúrgico, Pabellón, UPC, Urgencia).
- Inventario selectivo (Pareto 80/20): solo columna `actual` × max(PCGA, IFRS).
- Ubicaciones (`UBIC_MAP`) salen de las listas de Farmacia y Bodega (versión 23-09-2026); actualizar cuando haya nuevas.
