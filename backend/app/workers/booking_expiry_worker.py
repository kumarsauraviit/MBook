import asyncio
import logging

from anyio import to_thread

from app.services.booking_service import expire_pending_bookings
from app.core.socket_manager import sio


logger = logging.getLogger(__name__)

POLL_INTERVAL = 10
BATCH_SIZE = 50

import asyncio
import logging

from anyio import to_thread

from app.services.booking_service import expire_pending_bookings
from app.core.socket_manager import sio


logger = logging.getLogger(__name__)

POLL_INTERVAL = 10
BATCH_SIZE = 50


async def booking_expiry_worker():

    logger.info("Booking expiry worker started")

    try:

        while True:

            try:

                events = await to_thread.run_sync(
                    expire_pending_bookings,
                    BATCH_SIZE
                )

                for event in events:

                    try:

                        await sio.emit(
                            "seats_status_changed",
                            event,
                            room=f"showtime_{event['showtime_id']}"
                        )

                    except Exception:

                        logger.exception(
                            "Expiration broadcast failed"
                        )

                if events:

                    logger.info(
                        "Expired %s bookings",
                        len(events)
                    )

            except Exception:

                logger.exception(
                    "Booking expiry worker iteration failed"
                )

            await asyncio.sleep(POLL_INTERVAL)

    except asyncio.CancelledError:

        logger.info("Booking expiry worker stopped")

        raise