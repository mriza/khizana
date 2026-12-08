"""Server Connector Khizana (port 23119) untuk Zotero Connector."""

import asyncio
import threading

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from khizana import __version__
from khizana.config import CONNECTOR_PORT
from khizana.core.hooks import HookDispatcher
from khizana.core.models import Item, ItemType
from khizana.core.state import AppState


def _payload_to_item(payload: dict, index: int) -> Item:
    """Konversi payload Connector (dict) menjadi model Item."""
    try:
        item_type = ItemType(str(payload.get("itemType") or payload.get("item_type") or "other"))
    except ValueError:
        item_type = ItemType.OTHER
    creators = payload.get("creators") or []
    creators = [c for c in creators if isinstance(c, dict)]
    return Item(
        item_id=0,
        key=str(payload.get("key") or f"connector-{index}"),
        title=str(payload.get("title") or ""),
        item_type=item_type,
        creators=creators,
        tags=[str(t.get("tag", t)) if isinstance(t, dict) else str(t) for t in (payload.get("tags") or [])],
    )


class ConnectorServer:
    """HTTP server minimal untuk protokol Zotero Connector.

    Tulis diblokir (HTTP 403) saat mode READ_ONLY.
    """

    def __init__(
        self,
        app_state: AppState,
        hooks: HookDispatcher | None = None,
        port: int = CONNECTOR_PORT,
        repo=None,
    ) -> None:
        self._app_state = app_state
        self._hooks = hooks
        self._repo = repo
        self._port = port
        self._server = None
        self._thread: threading.Thread | None = None
        self.received_items: list[dict] = []
        self.app = self._build_app()

    def _build_app(self) -> FastAPI:
        app = FastAPI(title="Khizana Connector")
        state = self._app_state

        @app.get("/connector/ping")
        def ping() -> dict:
            return {"khizana": True, "version": __version__, "mode": state.mode}

        @app.post("/connector/saveItems")
        async def save_items(request: Request) -> JSONResponse:
            if state.is_read_only():
                return JSONResponse(
                    status_code=403,
                    content={"error": "READ_ONLY: Zotero sedang berjalan"},
                )
            try:
                payload = await request.json()
            except Exception:  # noqa: BLE001
                return JSONResponse(status_code=400, content={"error": "invalid_json"})
            items = payload.get("items") if isinstance(payload, dict) else payload
            if not isinstance(items, list):
                items = []
            saved = 0
            errors: list[str] = []
            for index, item in enumerate(items):
                if not isinstance(item, dict):
                    continue
                self.received_items.append(item)
                if self._repo is not None:
                    try:
                        self._repo.write_item(_payload_to_item(item, index))
                    except Exception as exc:  # noqa: BLE001
                        errors.append(str(exc))
                        continue
                saved += 1
                if self._hooks is not None:
                    self._hooks.on_item_added(item)
            body: dict = {"saved": saved}
            if errors:
                body["errors"] = errors
            return JSONResponse(content=body)

        return app

    def start(self, host: str = "127.0.0.1") -> None:
        import uvicorn

        config = uvicorn.Config(self.app, host=host, port=self._port, log_level="warning")
        self._server = uvicorn.Server(config)

        def _run() -> None:
            asyncio.run(self._server.serve())

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server is not None:
            self._server.should_exit = True
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None
