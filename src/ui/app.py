import logging
import os
import tempfile
from datetime import date

from nicegui import app, ui

from src.data.db import init_db, save_snapshot
from src.services.csv_loader import read_company_csv
from src.services.forecast import add_forecast_and_suggested

logging.basicConfig(level=logging.INFO)

# Estado en memoria por cliente (evita serializar DataFrames en storage persistente)
session_store: dict[str, dict] = {}


def get_state():
    client = ui.context.client
    key = str(getattr(client, "id", "default"))
    return session_store.setdefault(key, {"df": None})


@ui.page("/")
def main_page():
    ui.markdown("## Pedido inteligente (NiceGUI + SQLite)")

    # Will hold references to components
    store = snap_date = lead = safety = uploader = table = None  # type: ignore

    def format_number(val):
        if isinstance(val, (int, float)):
            return f"{val:.2f}"
        return val

    def refresh_table(df):
        out = add_forecast_and_suggested(df, float(lead.value), float(safety.value))
        view = out[[
            "item_code", "description", "stock", "transit",
            "per3", "per2", "per1", "last", "vta_media",
            "forecast", "suggested"
        ]].copy()
        for col in ["stock", "transit", "per3", "per2", "per1", "last", "vta_media", "forecast"]:
            view[col] = view[col].apply(format_number)
        view["suggested"] = view["suggested"].astype(int)

        column_labels = {
            "item_code": "CODIGO",
            "description": "DESCRIPCION",
            "stock": "STOCK",
            "transit": "TRANSITO",
            "per3": "PER3",
            "per2": "PER2",
            "per1": "PER1",
            "last": "ULT",
            "vta_media": "VTA_MEDIA",
            "forecast": "PRONOSTICO",
            "suggested": "SUGERIDO",
        }
        table.columns = [
            {
                "name": "item_code",
                "label": column_labels["item_code"],
                "field": "item_code",
                "sortable": True,
            },
            {
                "name": "description",
                "label": column_labels["description"],
                "field": "description",
                "sortable": True,
                "align": "left",
            },
        ] + [
            {"name": c, "label": column_labels.get(c, c.upper()), "field": c, "sortable": True, "align": "right"}
            for c in [
                "stock", "transit", "per3", "per2", "per1", "last", "vta_media", "forecast", "suggested"
            ]
        ]
        rows = view.to_dict(orient="records")
        logging.info("Refresh table with %s rows for client %s", len(rows), getattr(ui.context.client, "id", None))
        table.rows = rows
        table.update()

    async def on_upload(e):
        file = getattr(e, "file", None)
        files = getattr(e, "files", None)
        if file is None and files:
            file = files[0]
        logging.info(
            "Upload event client=%s file=%s files_count=%s",
            getattr(ui.context.client, "id", None),
            getattr(file, "name", None),
            len(files) if files else 0,
        )
        ui.notify(f"Upload recibido: name={getattr(file, 'name', None)}")
        state = get_state()
        try:
            if file is None:
                raise TypeError("No se recibio archivo en el evento")

            content = await file.read()
            if not isinstance(content, (bytes, bytearray)):
                raise TypeError(f"Formato inesperado de content: {type(content)}")

            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".csv", dir=tempfile.gettempdir())
            try:
                tmp_file.write(content)
                tmp_file.close()
                df = read_company_csv(tmp_file.name)
            finally:
                try:
                    os.remove(tmp_file.name)
                except OSError:
                    logging.warning("No se pudo borrar el CSV temporal")

            state["df"] = df
            refresh_table(df)
            ui.notify(f"CSV cargado OK: {len(df)} filas", type="positive")
        except Exception as ex:
            state["df"] = None
            ui.notify(f"Error al procesar CSV: {ex}", type="negative")
            logging.exception("Error al procesar CSV")

    def on_recalc():
        state = get_state()
        if state["df"] is None:
            ui.notify("Primero sube un CSV.", type="warning")
            return
        refresh_table(state["df"])

    def on_save():
        state = get_state()
        if state["df"] is None:
            ui.notify("Primero sube un CSV.", type="warning")
            return
        save_snapshot(state["df"], store.value.strip(), snap_date.value.strip())
        ui.notify("Snapshot guardado en SQLite", type="positive")

    with ui.row().classes("items-start"):
        with ui.column().classes("gap-2"):
            store = ui.input("Sucursal (ej: 038)", value="038").props("outlined")
            snap_date = ui.input("Fecha de snapshot", value=str(date.today())).props("outlined")
            lead = ui.number("Lead time (dias)", value=7.0, min=0, step=1).props("outlined")
            safety = ui.number("Stock de seguridad (dias)", value=0.0, min=0, step=1).props("outlined")
            uploader = ui.upload(label="Subir CSV (|)", auto_upload=True, on_upload=on_upload).props("accept=.csv")

        with ui.column().classes("gap-2"):
            ui.button("Recalcular sugeridos", on_click=on_recalc)
            ui.button("Guardar snapshot", on_click=on_save)

    table = ui.table(columns=[], rows=[], row_key="item_code").props("dense")


def run():
    init_db()
    ui.run(title="Pedidos ML", reload=False, host="0.0.0.0", port=8080)
