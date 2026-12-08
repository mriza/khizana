"""Local Research API (FastAPI) Khizana — port 23120, dengan SSE stream."""

import asyncio
import json
import queue
import threading

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse, StreamingResponse

from khizana.core.events import EventBus
from khizana.core.state import AppState


class ResearchApi:
    """HTTP API lokal untuk integrasi alat analisis kustom pengguna."""

    def __init__(
        self,
        app_state: AppState,
        query_service=None,
        event_bus: EventBus | None = None,
    ) -> None:
        self._app_state = app_state
        self._query_service = query_service
        self._event_bus = event_bus or EventBus()
        self._server = None
        self._thread: threading.Thread | None = None
        self.app = self._build_app()

    def _build_app(self) -> FastAPI:
        app = FastAPI(title="Khizana Research API")
        state = self._app_state

        @app.get("/health")
        def health() -> dict:
            return {"status": "ok", "mode": state.mode}

        @app.get("/search")
        def search(q: str = Query(default=""), limit: int = Query(default=10)) -> dict:
            if self._query_service is None or not q.strip():
                return {"query": q, "results": []}
            return {"query": q, "results": self._query_service.search(q, limit=limit)}

        @app.get("/events")
        async def events(request: Request) -> StreamingResponse:
            events_queue: queue.Queue = queue.Queue()

            def handler(data: dict) -> None:
                events_queue.put(data)

            self._event_bus.subscribe("on_item_added", handler)
            self._event_bus.subscribe("on_pdf_indexed", handler)
            self._event_bus.subscribe("on_mode_changed", handler)

            async def generator():
                try:
                    yield 'data: {"event": "connected"}\n\n'
                    while not await request.is_disconnected():
                        try:
                            data = events_queue.get_nowait()
                        except queue.Empty:
                            await asyncio.sleep(0.1)
                            continue
                        yield f"data: {json.dumps(data)}\n\n"
                finally:
                    self._event_bus.unsubscribe("on_item_added", handler)
                    self._event_bus.unsubscribe("on_pdf_indexed", handler)
                    self._event_bus.unsubscribe("on_mode_changed", handler)

            return StreamingResponse(generator(), media_type="text/event-stream")

        return app

    def start(self, host: str = "127.0.0.1", port: int = 23120) -> None:
        """Jalankan server di thread latar belakang (uvicorn)."""
        import uvicorn

        config = uvicorn.Config(self.app, host=host, port=port, log_level="warning")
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
