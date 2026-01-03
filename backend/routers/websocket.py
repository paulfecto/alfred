"""
Alfred - WebSocket Router
Real-time update endpoints
"""

import asyncio
import logging
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from config import settings
from dependencies import get_data_store, get_ws_manager

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


async def websocket_handler(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates.

    Message types:
    - data_update: New card data available
    - ranking_change: Card ranking changed
    - heartbeat: Keep-alive message
    """
    data_store = get_data_store()
    ws_manager = get_ws_manager()

    await ws_manager.connect(websocket)

    # Send initial stats
    await websocket.send_json(
        {
            "type": "connected",
            "payload": data_store.get_stats(),
            "timestamp": datetime.now().isoformat(),
        }
    )

    try:
        while True:
            # Wait for client messages or heartbeat interval
            try:
                data = await asyncio.wait_for(
                    websocket.receive_json(),
                    timeout=settings.ws_heartbeat_interval,
                )

                # Handle client messages
                if data.get("type") == "ping":
                    await websocket.send_json(
                        {
                            "type": "pong",
                            "timestamp": datetime.now().isoformat(),
                        }
                    )

            except TimeoutError:
                # Send heartbeat
                await websocket.send_json(
                    {
                        "type": "heartbeat",
                        "timestamp": datetime.now().isoformat(),
                    }
                )

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)


@router.websocket("/ws")
async def websocket_endpoint_short(websocket: WebSocket):
    """WebSocket endpoint alias for frontend compatibility"""
    await websocket_handler(websocket)


@router.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await websocket_handler(websocket)
