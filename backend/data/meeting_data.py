"""
Mock Data for Meeting Booking System
Hardcoded data for rooms, admins, departments, equipment, and catering
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid

# ============================================================================
# ADMIN DATA
# ============================================================================

ADMINS = [
    {
        "id": "admin-hno",
        "name": "Nguyễn Văn Trang",
        "email": "nvtrang3@cmcglobal.vn",
        "role": "Admin Văn phòng HNO",
        "department_code": "HNO",
        "floor": 1,
    },
    {
        "id": "admin-hdn",
        "name": "Trần Thị Hương",
        "email": "thuong5@cmcglobal.vn",
        "role": "Admin Văn phòng HDN",
        "department_code": "HDN",
        "floor": 2,
    },
    {
        "id": "admin-hhcm",
        "name": "Lê Minh Khoa",
        "email": "lmkhoa2@cmcglobal.vn",
        "role": "Admin Văn phòng HHCM",
        "department_code": "HHCM",
        "floor": 3,
    },
]

# ============================================================================
# DEPARTMENTS
# ============================================================================

DEPARTMENTS = [
    {
        "id": "dept-hno-1",
        "name": "Phòng Kỹ Thuật",
        "code": "HNO",
        "floor": 1,
        "admin_id": "admin-hno",
    },
    {
        "id": "dept-hno-2",
        "name": "Phòng Kinh Doanh",
        "code": "HNO",
        "floor": 1,
        "admin_id": "admin-hno",
    },
    {
        "id": "dept-hno-3",
        "name": "Phòng Marketing",
        "code": "HNO",
        "floor": 1,
        "admin_id": "admin-hno",
    },
    {
        "id": "dept-hdn-1",
        "name": "Phòng Marketing",
        "code": "HDN",
        "floor": 2,
        "admin_id": "admin-hdn",
    },
    {
        "id": "dept-hdn-2",
        "name": "Phòng HR",
        "code": "HDN",
        "floor": 2,
        "admin_id": "admin-hdn",
    },
    {
        "id": "dept-hdn-3",
        "name": "Phòng Sale",
        "code": "HDN",
        "floor": 2,
        "admin_id": "admin-hdn",
    },
    {
        "id": "dept-hhcm-1",
        "name": "Phòng Tài Chính",
        "code": "HHCM",
        "floor": 3,
        "admin_id": "admin-hhcm",
    },
    {
        "id": "dept-hhcm-2",
        "name": "Phòng Pháp lý",
        "code": "HHCM",
        "floor": 3,
        "admin_id": "admin-hhcm",
    },
    {
        "id": "dept-hhcm-3",
        "name": "Phòng Đối ngoại",
        "code": "HHCM",
        "floor": 3,
        "admin_id": "admin-hhcm",
    },
]

# ============================================================================
# MEETING ROOMS
# ============================================================================

MEETING_ROOMS = [
    {
        "id": "room-hno-1",
        "name": "Phòng Họp A1",
        "code": "HNO",
        "floor": 1,
        "capacity": 10,
        "equipment": ["projector", "whiteboard", "video_conf"],
        "size": "large",
        "available": True,
    },
    {
        "id": "room-hno-2",
        "name": "Phòng Họp A2",
        "code": "HNO",
        "floor": 1,
        "capacity": 6,
        "equipment": ["whiteboard", "tv"],
        "size": "medium",
        "available": True,
    },
    {
        "id": "room-hno-3",
        "name": "Phòng Họp A3",
        "code": "HNO",
        "floor": 1,
        "capacity": 4,
        "equipment": ["whiteboard"],
        "size": "small",
        "available": True,
    },
    {
        "id": "room-hno-4",
        "name": "Phòng Họp A4",
        "code": "HNO",
        "floor": 1,
        "capacity": 8,
        "equipment": ["projector", "whiteboard", "tv"],
        "size": "medium",
        "available": True,
    },
    {
        "id": "room-hdn-1",
        "name": "Phòng Họp B1",
        "code": "HDN",
        "floor": 2,
        "capacity": 12,
        "equipment": ["projector", "whiteboard", "video_conf", "phone"],
        "size": "large",
        "available": True,
    },
    {
        "id": "room-hdn-2",
        "name": "Phòng Họp B2",
        "code": "HDN",
        "floor": 2,
        "capacity": 8,
        "equipment": ["projector", "whiteboard"],
        "size": "medium",
        "available": True,
    },
    {
        "id": "room-hdn-3",
        "name": "Phòng Họp B3",
        "code": "HDN",
        "floor": 2,
        "capacity": 6,
        "equipment": ["whiteboard", "tv"],
        "size": "small",
        "available": True,
    },
    {
        "id": "room-hhcm-1",
        "name": "Phòng VIP",
        "code": "HHCM",
        "floor": 3,
        "capacity": 20,
        "equipment": ["projector", "whiteboard", "video_conf", "phone", "tv"],
        "size": "conference",
        "available": True,
    },
    {
        "id": "room-hhcm-2",
        "name": "Phòng Họp C1",
        "code": "HHCM",
        "floor": 3,
        "capacity": 10,
        "equipment": ["projector", "whiteboard", "video_conf"],
        "size": "large",
        "available": True,
    },
    {
        "id": "room-hhcm-3",
        "name": "Phòng Họp C2",
        "code": "HHCM",
        "floor": 3,
        "capacity": 6,
        "equipment": ["whiteboard", "tv"],
        "size": "small",
        "available": True,
    },
]

# ============================================================================
# EQUIPMENT OPTIONS
# ============================================================================

EQUIPMENT_OPTIONS = [
    {"id": "projector", "name": "Máy chiếu", "icon": "📽️", "available": True},
    {"id": "whiteboard", "name": "Bảng trắng", "icon": "📋", "available": True},
    {"id": "tv", "name": "TV 55 inch", "icon": "📺", "available": True},
    {"id": "video_conf", "name": "Hội nghị video", "icon": "🎥", "available": True},
    {"id": "phone", "name": "Điện thoại hội nghị", "icon": "📞", "available": True},
    {"id": "ac", "name": "Điều hòa", "icon": "❄️", "available": True},
]

# ============================================================================
# CATERING OPTIONS
# ============================================================================

CATERING_OPTIONS = [
    {
        "id": "tea-coffee",
        "name": "Trà + Cà phê + Bánh",
        "price": 35000,
        "per_person": True,
        "icon": "☕",
    },
    {
        "id": "coffee",
        "name": "Cà phê + Bánh",
        "price": 30000,
        "per_person": True,
        "icon": "🥐",
    },
    {
        "id": "water",
        "name": "Nước suối",
        "price": 10000,
        "per_person": True,
        "icon": "💧",
    },
    {
        "id": "buffet",
        "name": "Buffet Trưa",
        "price": 150000,
        "per_person": True,
        "icon": "🍱",
    },
    {
        "id": "lunch-box",
        "name": "Cơm hộp",
        "price": 50000,
        "per_person": True,
        "icon": "🍚",
    },
    {
        "id": "fruit",
        "name": "Trái cây",
        "price": 25000,
        "per_person": True,
        "icon": "🍎",
    },
]

# ============================================================================
# BOOKING STATUS
# ============================================================================


class BookingStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


STATUS_LABELS = {
    BookingStatus.PENDING: "Chờ duyệt",
    BookingStatus.APPROVED: "Đã duyệt",
    BookingStatus.REJECTED: "Từ chối",
    BookingStatus.COMPLETED: "Hoàn thành",
    BookingStatus.CANCELLED: "Đã hủy",
}

# ============================================================================
# BOOKINGS STORAGE (In-memory)
# ============================================================================

BOOKINGS = []

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def get_admin_by_department(department_code: str) -> Optional[Dict]:
    """Get admin by department code"""
    for admin in ADMINS:
        if admin["department_code"] == department_code:
            return admin
    return ADMINS[0]  # Default to HNO admin


def get_admin_by_floor(floor: int) -> Optional[Dict]:
    """Get admin by floor"""
    for admin in ADMINS:
        if admin["floor"] == floor:
            return admin
    return ADMINS[0]


def get_rooms_by_code(code: str) -> List[Dict]:
    """Get all rooms by department code"""
    return [room for room in MEETING_ROOMS if room["code"] == code]


def get_room_by_id(room_id: str) -> Optional[Dict]:
    """Get room by ID"""
    for room in MEETING_ROOMS:
        if room["id"] == room_id:
            return room
    return None


def check_room_availability(
    room_id: str, date: str, start_time: str, end_time: str
) -> bool:
    """Check if room is available at given time"""
    for booking in BOOKINGS:
        if booking["room_id"] == room_id and booking["date"] == date:
            # Check time overlap
            if not (
                booking["end_time"] <= start_time or booking["start_time"] >= end_time
            ):
                return False
    return True


def find_available_rooms(
    date: str, start_time: str, end_time: str, capacity: int = None, code: str = None
) -> List[Dict]:
    """Find available rooms based on criteria"""
    available = []
    for room in MEETING_ROOMS:
        # Filter by department code
        if code and room["code"] != code:
            continue
        # Filter by capacity
        if capacity and room["capacity"] < capacity:
            continue
        # Check availability
        if check_room_availability(room["id"], date, start_time, end_time):
            available.append(room)
    return available


def create_booking(booking_data: dict) -> Dict:
    """Create a new booking"""
    # Auto-assign admin based on room code
    room = get_room_by_id(booking_data["room_id"])
    admin = get_admin_by_department(room["code"]) if room else ADMINS[0]

    booking = {
        "id": f"MTG-{uuid.uuid4().hex[:8].upper()}",
        "title": booking_data.get("title", "Cuộc họp"),
        "description": booking_data.get("description", ""),
        "date": booking_data["date"],
        "start_time": booking_data["start_time"],
        "end_time": booking_data["end_time"],
        "room_id": booking_data["room_id"],
        "room_name": room["name"] if room else "Unknown",
        "room_code": room["code"] if room else "HNO",
        "floor": room["floor"] if room else 1,
        "capacity": booking_data.get("capacity", 1),
        "attendees": booking_data.get("attendees", []),
        "equipment": booking_data.get("equipment", []),
        "catering": booking_data.get("catering", None),
        "department": booking_data.get("department", ""),
        "requester": booking_data.get("requester", "user@cmcglobal.vn"),
        "customer_info": booking_data.get("customer_info", None),
        "status": BookingStatus.PENDING,
        "approver": admin,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        # Include room equipment
        "room_equipment": room.get("equipment", []) if room else [],
        "room_capacity": room.get("capacity", 10) if room else 10,
    }

    BOOKINGS.append(booking)
    return booking


def update_booking_status(
    booking_id: str, status: str, reason: str = None
) -> Optional[Dict]:
    """Update booking status"""
    for booking in BOOKINGS:
        if booking["id"] == booking_id:
            booking["status"] = status
            booking["updated_at"] = datetime.now().isoformat()
            if reason:
                booking["rejection_reason"] = reason
            return booking
    return None


def get_booking_by_id(booking_id: str) -> Optional[Dict]:
    """Get booking by ID"""
    for booking in BOOKINGS:
        if booking["id"] == booking_id:
            return booking
    return None


def get_pending_bookings() -> List[Dict]:
    """Get all pending bookings"""
    return [b for b in BOOKINGS if b["status"] == BookingStatus.PENDING]


def get_bookings_by_date(date: str) -> List[Dict]:
    """Get all bookings on a specific date"""
    return [b for b in BOOKINGS if b["date"] == date]


def generate_meeting_title(user_message: str, customer_info: dict = None) -> str:
    """Generate meeting title from user message and customer info"""
    # This would be done by Gemini, but we provide a fallback
    if customer_info and customer_info.get("company"):
        return f"Họp với {customer_info['company']}"
    return "Cuộc họp"
