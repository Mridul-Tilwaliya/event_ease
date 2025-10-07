from datetime import datetime
from fastapi import Request


async def booking_logging_middleware(request: Request, call_next):
    response = await call_next(request)
    # Log new bookings (if set by route) - could be replaced by DB or stdout logging
    if hasattr(request.state, "last_booking_log"):
        log = request.state.last_booking_log
        print(f"[BOOKING_LOG] user_id={log['user_id']} timestamp={log['timestamp']}")
    return response


