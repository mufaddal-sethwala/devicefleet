#!/usr/bin/env python3
"""Entry point for running the DeviceFleet backend."""

import uvicorn

from app.config import get_settings


def main():
    """Run the backend server."""
    settings = get_settings()
    
    uvicorn.run(
        "app.main:socket_app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug,
        log_level="info",
    )


if __name__ == "__main__":
    main()
