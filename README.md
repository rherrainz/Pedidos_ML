# Pedidos ML

Aplicación web ligera en Python/NiceGUI que calcula pronósticos y “sugeridos” de compra a partir de un CSV de ventas y stock, y permite guardar snapshots en SQLite.

## Requisitos
- Python 3.11+ y `pip`.
- Dependencias: `pip install -r requirements.txt` (NiceGUI y pandas).

## Puesta en marcha
1. (Opcional) Crear/usar el entorno virtual existente `venv`:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # En Windows
   # o
   source venv/bin/activate  # En Linux/macOS
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Ejecutar la app:
   ```bash
   python app.py
   ```
4. Abrir en el navegador `http://localhost:8080`.

## Flujo de uso
- Completar sucursal y fecha de snapshot (se guardan junto al CSV procesado).
- Ajustar parámetros: `Lead time (días)` y `Stock de seguridad (días)`; afectan el cálculo de `forecast` y `suggested`.
- Subir el CSV separado por `|` (pipe). La tabla muestra stock, tránsito, ventas de los últimos períodos, forecast calculado y sugerido.
- Botón **Recalcular sugeridos**: aplica los parámetros actuales al CSV cargado.
- Botón **Guardar snapshot**: persiste el dataset en `orders.db` (SQLite).

## Formato del CSV
- Codificación `latin1`, separado por `|`. Se ignora la columna `Unnamed: 19` si existe.
- Columnas requeridas (se aceptan alias en paréntesis):
  - `item_code` (`itemcode`, `codart`, `codarticulo`, `codigo`)
  - `description` (`descripcion`)
  - `brand` (`marca`)
  - `unit` (`um`, `unidad`)
  - `transit` (`stktransito`, `transito`)
  - `stock`
  - `cost_final` (`costofinal`)
  - `price_sale` (`preciovta`, `precioventa`)
  - `per3`, `per2`, `per1`, `last` (ventas por período)
  - `vta_media` (`promedio`)
- Valores numéricos no parseables se coercionan a `0`.

## Persistencia en SQLite (`orders.db`)
- `snapshots`: `id`, `snapshot_date`, `store_code`.
- `items`: catálogo único (`item_code`, `description`, `brand`, `unit`).
- `item_snapshot`: métricas del CSV asociadas a un snapshot (`per3/per2/per1/last`, `vta_media`, `stock`, `transit`, `cost_final`, `price_sale`).

## Notas técnicas
- La app se sirve con NiceGUI en `0.0.0.0:8080` (ver `src/ui/app.py`).
- El estado se mantiene en memoria por sesión de cliente; el almacenamiento se usa solo al guardar snapshots.
