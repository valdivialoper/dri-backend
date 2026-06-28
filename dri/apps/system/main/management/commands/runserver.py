import asyncio
import logging
import multiprocessing

import uvicorn
from django.conf import settings
from django.core.management.commands.runserver import (
    Command as RunServerCommand,
)


class Command(RunServerCommand):

    help = "Runs the Django server with uvicorn"

    def inner_run(self, **options):
        from config.asgi import application

        config = uvicorn.Config(
            application,
            host=self.addr,
            port=int(self.port),
            backlog=2048,
            workers=(
                1
                if self._running_in_async_context()
                else (multiprocessing.cpu_count() * 2 + 1)
            ),
            log_level="info",
            lifespan="off",  # Disables lifespan to avoid warning
        )

        server = uvicorn.Server(config)
        self.on_setup(**options)

        try:
            if self._running_in_async_context():
                loop = asyncio.get_running_loop()
                loop.create_task(server.serve())
            else:
                asyncio.run(self._run_server(server))
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("Shutting down Uvicorn server..."))

    def _running_in_async_context(self):
        try:
            asyncio.get_running_loop()
            return True
        except RuntimeError:
            return False

    async def _run_server(self, server):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        await server.serve()

    def on_setup(self, **options):
        if getattr(settings, "DEBUG", True):
            logging.getLogger("uvicorn").info("Running on debug mode")
        else:
            logging.getLogger("uvicorn").info("Running on production mode")
