"""
Meeting Booking API Router
Mock API endpoints for meeting room booking, catering, and admin management
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.meeting_data import (
    MEETING_ROOMS,
    EQUIPMENT_OPTIONS,
    CATERING_OPTIONS,
    ADMINS,
    DEPARTMENTS,
    BookingStatus,
    STATUS_LABELS,
    BOOKINGS,
    get_admin_by_department,
    get_admin_by_floor,
    get_room_by_id,
    check_room_availability,
    find_available_rooms,
    create_booking,
    update_booking_status,
    get_booking_by_id,
    get_pending_bookings,
    get_bookings_by_date,
)

router = APIRouter(prefix="/api/v1/meetings", tags=["meetings"])

# ============================================================================
# REQUEST MODELS
# ============================================================================


class BookingRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    date: str  # YYYY-MM-DD
    start_time: str  # HH:MM
    end_time: str  # HH:MM
    room_id: str
    capacity: int = 1
    attendees: List[str] = []
    equipment: List[str] = []
    catering: Optional[Dict] = None
    department: str = ""
    requester: str = "user@cmcglobal.vn"
    customer_info: Optional[Dict] = None


class ApprovalRequest(BaseModel):
    action: str  # "approve" or "reject"
    reason: Optional[str] = None


class CateringRequest(BaseModel):
    items: List[Dict]
    delivery_time: str


# ============================================================================
# ROOM ENDPOINTS
# ============================================================================


@router.get("/rooms")
async def get_rooms(code: str = None, floor: int = None):
    """Get all meeting rooms"""
    rooms = MEETING_ROOMS
    if code:
        rooms = [r for r in rooms if r["code"] == code]
    if floor:
        rooms = [r for r in rooms if r["floor"] == floor]
    return {"rooms": rooms}


@router.get("/rooms/{room_id}")
async def get_room(room_id: str):
    """Get room details by ID"""
    room = get_room_by_id(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.get("/rooms/available")
async def get_available_rooms(
    date: str, start_time: str, end_time: str, capacity: int = None, code: str = None
):
    """Find available rooms"""
    rooms = find_available_rooms(date, start_time, end_time, capacity, code)
    return {"rooms": rooms, "count": len(rooms)}


# ============================================================================
# EQUIPMENT ENDPOINTS
# ============================================================================


@router.get("/equipment")
async def get_equipment():
    """Get all available equipment"""
    return {"equipment": EQUIPMENT_OPTIONS}


# ============================================================================
# CATERING ENDPOINTS
# ============================================================================


@router.get("/catering")
async def get_catering():
    """Get all catering options"""
    return {"catering": CATERING_OPTIONS}


# ============================================================================
# BOOKING ENDPOINTS
# ============================================================================


@router.post("/book")
async def book_meeting(booking: BookingRequest):
    """Create a new meeting booking"""
    # Check room availability
    if not check_room_availability(
        booking.room_id, booking.date, booking.start_time, booking.end_time
    ):
        raise HTTPException(
            status_code=400, detail="Room is not available at this time"
        )

    # Create booking
    booking_data = booking.dict()
    new_booking = create_booking(booking_data)

    return {
        "success": True,
        "booking": new_booking,
        "message": "Đặt phòng thành công! Chờ admin duyệt.",
    }


@router.get("/{booking_id}")
async def get_booking(booking_id: str):
    """Get booking details"""
    booking = get_booking_by_id(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@router.get("")
async def get_bookings(date: str = None, status: str = None, room_code: str = None):
    """Get all bookings with optional filters"""
    bookings = BOOKINGS

    if date:
        bookings = [b for b in bookings if b["date"] == date]
    if status:
        bookings = [b for b in bookings if b["status"] == status]
    if room_code:
        bookings = [b for b in bookings if b.get("room_code") == room_code]

    return {"bookings": bookings, "count": len(bookings)}


@router.get("/pending/list")
async def get_pending():
    """Get all pending bookings"""
    bookings = get_pending_bookings()
    return {"bookings": bookings, "count": len(bookings)}


@router.post("/{booking_id}/approve")
async def approve_booking(booking_id: str):
    """Approve a booking"""
    booking = update_booking_status(booking_id, BookingStatus.APPROVED)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {"success": True, "booking": booking, "message": "Đã duyệt đặt phòng!"}


@router.post("/{booking_id}/reject")
async def reject_booking(booking_id: str, request: ApprovalRequest):
    """Reject a booking"""
    booking = update_booking_status(booking_id, BookingStatus.REJECTED, request.reason)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {
        "success": True,
        "booking": booking,
        "message": f"Đã từ chối: {request.reason or 'Không có lý do'}",
    }


@router.post("/{booking_id}/cancel")
async def cancel_booking(booking_id: str):
    """Cancel a booking"""
    booking = update_booking_status(booking_id, BookingStatus.CANCELLED)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return {"success": True, "booking": booking, "message": "Đã hủy đặt phòng"}


@router.post("/{booking_id}/catering")
async def order_catering(booking_id: str, catering: CateringRequest):
    """Order catering for a booking"""
    booking = get_booking_by_id(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    # Calculate total
    total = sum(item["price"] * item["quantity"] for item in catering.items)

    # Update booking
    booking["catering"] = {
        "items": catering.items,
        "delivery_time": catering.delivery_time,
        "total": total,
    }
    booking["updated_at"] = datetime.now().isoformat()

    return {
        "success": True,
        "booking": booking,
        "message": f"Đặt đồ ăn thành công! Tổng: {total:,} VNĐ",
    }


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================


@router.get("/admin/departments")
async def get_departments():
    """Get all departments"""
    return {"departments": DEPARTMENTS}


@router.get("/admin/departments/{dept_code}/admin")
async def get_admin_for_department(dept_code: str):
    """Get admin responsible for a department"""
    admin = get_admin_by_department(dept_code)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return admin


@router.get("/admin/admins")
async def get_admins():
    """Get all admins"""
    return {"admins": ADMINS}


# ============================================================================
# CALENDAR ENDPOINTS
# ============================================================================


@router.get("/calendar/{month}/{year}")
async def get_calendar(month: int, year: int):
    """Get calendar view for a month"""
    from calendar import monthrange

    # Get number of days in month
    num_days = monthrange(year, month)[1]

    # Get all bookings for the month
    month_bookings = []
    for booking in BOOKINGS:
        booking_date = booking.get("date", "")
        try:
            b_year, b_month, b_day = booking_date.split("-")
            if int(b_year) == year and int(b_month) == month:
                month_bookings.append(booking)
        except:
            pass

    return {"month": month, "year": year, "days": num_days, "bookings": month_bookings}
