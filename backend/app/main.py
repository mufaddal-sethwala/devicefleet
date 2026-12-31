"""DeviceFleet Backend Application."""

import asyncio
import logging
from contextlib import asynccontextmanager

import socketio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    activity_router,
    analytics_router,
    devices_router,
    groups_router,
    jobs_router,
)
from app.config import get_settings
from app.database import close_db, init_db
from app.services.scheduler import get_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.cors_origins_list,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    logger.info("Starting DeviceFleet backend...")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Discover and sync devices
    from app.database import async_session_maker
    from app.services.device_service import DeviceService
    from app.services.activity_service import ActivityService
    
    async with async_session_maker() as db:
        device_service = DeviceService(db)
        activity_service = ActivityService(db)
        
        devices = await device_service.discover_and_sync_devices()
        logger.info(f"Discovered {len(devices)} devices")
        
        await activity_service.log_activity(
            action="system_startup",
            entity_type="system",
            description=f"DeviceFleet started with {len(devices)} devices",
        )
    
    # Start scheduler
    scheduler = get_scheduler()
    scheduler.start()
    logger.info("Job scheduler started")
    
    # Start screenshot streaming task
    screenshot_task = asyncio.create_task(screenshot_stream_loop())
    
    yield
    
    # Shutdown
    logger.info("Shutting down DeviceFleet backend...")
    screenshot_task.cancel()
    scheduler.stop()
    await close_db()


# Create FastAPI application
app = FastAPI(
    title="DeviceFleet API",
    description="API for managing Android test devices and emulators",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(devices_router)
app.include_router(jobs_router)
app.include_router(groups_router)
app.include_router(analytics_router)
app.include_router(activity_router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "DeviceFleet API",
        "version": "1.0.0",
        "status": "running",
        "mode": settings.device_mode,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "device_mode": settings.device_mode,
        "scheduler_running": get_scheduler().is_running,
    }


# Socket.IO events

@sio.event
async def connect(sid, environ):
    """Handle client connection."""
    logger.info(f"Client connected: {sid}")
    await sio.emit("connected", {"sid": sid}, to=sid)


@sio.event
async def disconnect(sid):
    """Handle client disconnection."""
    logger.info(f"Client disconnected: {sid}")


@sio.event
async def subscribe_device(sid, data):
    """Subscribe to device updates."""
    device_id = data.get("device_id")
    if device_id:
        await sio.enter_room(sid, f"device_{device_id}")
        logger.info(f"Client {sid} subscribed to device {device_id}")


@sio.event
async def unsubscribe_device(sid, data):
    """Unsubscribe from device updates."""
    device_id = data.get("device_id")
    if device_id:
        await sio.leave_room(sid, f"device_{device_id}")
        logger.info(f"Client {sid} unsubscribed from device {device_id}")


@sio.event
async def subscribe_job(sid, data):
    """Subscribe to job updates."""
    job_id = data.get("job_id")
    if job_id:
        await sio.enter_room(sid, f"job_{job_id}")
        logger.info(f"Client {sid} subscribed to job {job_id}")


@sio.event
async def request_screenshot(sid, data):
    """Request a screenshot from a device."""
    device_id = data.get("device_id")
    if device_id:
        await sio.enter_room(sid, f"screenshot_{device_id}")
        logger.info(f"Client {sid} requested screenshots for device {device_id}")


async def screenshot_stream_loop():
    """Background task to stream screenshots to subscribed clients."""
    from app.adapters import get_device_adapter
    import base64
    
    adapter = get_device_adapter()
    
    while True:
        try:
            # Get all devices
            devices = await adapter.discover_devices()
            
            for device_info in devices:
                if device_info.is_online:
                    room = f"screenshot_{device_info.serial}"
                    
                    # Check if anyone is in the room
                    # Note: Socket.IO ASGI doesn't have rooms() method readily available
                    # We'll emit anyway; clients handle if subscribed
                    
                    capture = await adapter.capture_screenshot(device_info.serial)
                    if capture:
                        await sio.emit(
                            "screenshot",
                            {
                                "device_serial": device_info.serial,
                                "image_base64": base64.b64encode(capture.data).decode(),
                                "width": capture.width,
                                "height": capture.height,
                                "timestamp": capture.timestamp.isoformat(),
                            },
                            room=room,
                        )
            
            await asyncio.sleep(2)  # Stream every 2 seconds
            
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Screenshot stream error: {e}")
            await asyncio.sleep(5)


async def emit_device_update(device_id: int, data: dict):
    """Emit device update to subscribed clients."""
    await sio.emit("device_update", data, room=f"device_{device_id}")


async def emit_job_update(job_id: int, data: dict):
    """Emit job update to subscribed clients."""
    await sio.emit("job_update", data, room=f"job_{job_id}")


# Create ASGI application with Socket.IO
socket_app = socketio.ASGIApp(sio, app)
