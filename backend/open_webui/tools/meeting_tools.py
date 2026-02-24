"""
Meeting Booking Tools for Gemini Function Calling
Defines all available functions for meeting room booking
"""

# Tool definitions for Gemini format
MEETING_TOOLS = [
    {
        "name": "get_current_datetime",
        "description": "Lấy ngày giờ hiện tại của hệ thống. GỌI TOOL NÀY TRƯỚC TIÊN khi người dùng yêu cầu đặt phòng để tính toán ngày mai, ngày kia, v.v.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "search_meeting_rooms",
        "description": "Tìm kiếm phòng họp trống theo ngày, giờ, số người và thiết bị yêu cầu. Trả về danh sách các phòng có thể đặt. Tất cả parameters đều optional - AI tự suy luận giá trị mặc định nếu người dùng không cung cấp.",
        "parameters": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Ngày họp (định dạng YYYY-MM-DD). Nếu người dùng nói 'ngày mai', gọi get_current_datetime() trước rồi cộng thêm 1 ngày",
                },
                "start_time": {
                    "type": "string",
                    "description": "Giờ bắt đầu (định dạng HH:MM). Mặc định 09:00 nếu không có",
                },
                "end_time": {
                    "type": "string",
                    "description": "Giờ kết thúc (định dạng HH:MM). Mặc định 10:00 nếu không có",
                },
                "capacity": {
                    "type": "integer",
                    "description": "Số người tham dự. Mặc định 5 nếu không có",
                },
                "code": {
                    "type": "string",
                    "description": "Mã chi nhánh (HNO, HDN, hoặc HHCM)",
                },
                "equipment": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Danh sách thiết bị cần thiết (projector, whiteboard, video_conf, tv, phone)",
                },
            },
            "required": [],
        },
    },
    {
        "name": "get_meeting_rooms",
        "description": "Lấy danh sách tất cả các phòng họp có sẵn",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Lọc theo chi nhánh (HNO, HDN, HHCM)",
                },
                "floor": {
                    "type": "integer",
                    "description": "Lọc theo tầng",
                },
            },
        },
    },
    {
        "name": "book_meeting_room",
        "description": "Đặt phòng họp với đầy đủ thông tin. Tự động gửi yêu cầu duyệt tới admin phụ trách.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Tiêu đề cuộc họp (nếu không có, tự động tạo từ thông tin khách hàng)",
                },
                "date": {"type": "string", "description": "Ngày họp (YYYY-MM-DD)"},
                "start_time": {"type": "string", "description": "Giờ bắt đầu (HH:MM)"},
                "end_time": {"type": "string", "description": "Giờ kết thúc (HH:MM)"},
                "room_id": {"type": "string", "description": "ID phòng họp đã chọn"},
                "attendees": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Danh sách email người tham dự",
                },
                "capacity": {"type": "integer", "description": "Số người tham dự"},
                "equipment": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Danh sách thiết bị cần (projector, whiteboard, video_conf, tv, phone)",
                },
                "department": {
                    "type": "string",
                    "description": "Phòng ban tổ chức (HNO, HDN, HHCM)",
                },
                "description": {
                    "type": "string",
                    "description": "Mô tả chi tiết cuộc họp",
                },
                "customer_info": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "company": {"type": "string"},
                        "phone": {"type": "string"},
                        "email": {"type": "string"},
                    },
                    "description": "Thông tin khách hàng (nếu có cuộc họp với khách)",
                },
            },
            "required": [],
        },
    },
    {
        "name": "get_booking_status",
        "description": "Kiểm tra trạng thái đặt phòng hiện tại (đang chờ duyệt, đã duyệt, hoặc bị từ chối)",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {
                    "type": "string",
                    "description": "ID booking cần kiểm tra (bắt đầu bằng MTG-)",
                }
            },
            "required": ["booking_id"],
        },
    },
    {
        "name": "approve_booking",
        "description": "Duyệt hoặc từ chối một booking (chỉ dành cho admin)",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {
                    "type": "string",
                    "description": "ID booking cần duyệt/từ chối",
                },
                "action": {
                    "type": "string",
                    "description": "Hành động: approve (duyệt) hoặc reject (từ chối)",
                },
                "reason": {
                    "type": "string",
                    "description": "Lý do từ chối (bắt buộc nếu action là reject)",
                },
            },
            "required": ["booking_id", "action"],
        },
    },
    {
        "name": "list_my_bookings",
        "description": "Liệt kê tất cả các booking của người dùng hiện tại",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": "Lọc theo trạng thái (pending, approved, rejected, completed, cancelled)",
                },
                "date": {
                    "type": "string",
                    "description": "Lọc theo ngày cụ thể (YYYY-MM-DD)",
                },
            },
        },
    },
    {
        "name": "cancel_booking",
        "description": "Hủy một booking đã đặt",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {"type": "string", "description": "ID booking cần hủy"}
            },
            "required": ["booking_id"],
        },
    },
    {
        "name": "get_equipment_list",
        "description": "Lấy danh sách các thiết bị có sẵn trong phòng họp",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_catering_options",
        "description": "Lấy danh sách các option đồ ăn tiếp khách",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "order_catering",
        "description": "Đặt đồ ăn tiếp khách cho cuộc họp",
        "parameters": {
            "type": "object",
            "properties": {
                "booking_id": {
                    "type": "string",
                    "description": "ID booking cần đặt đồ ăn",
                },
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "name": {"type": "string"},
                            "quantity": {"type": "integer"},
                            "price": {"type": "integer"},
                        },
                    },
                    "description": "Danh sách đồ ăn và số lượng",
                },
                "delivery_time": {
                    "type": "string",
                    "description": "Thời gian giao hàng (HH:MM)",
                },
            },
            "required": ["booking_id", "items"],
        },
    },
    {
        "name": "get_department_admin",
        "description": "Lấy thông tin admin phụ trách một phòng ban/department",
        "parameters": {
            "type": "object",
            "properties": {
                "department_code": {
                    "type": "string",
                    "description": "Mã phòng ban/chi nhánh",
                }
            },
            "required": ["department_code"],
        },
    },
]


# Convert to Gemini format (functionDeclarations)
def get_gemini_tools():
    """Convert tools to Gemini format"""
    return [{"functionDeclarations": MEETING_TOOLS}]


# Tool definitions for OpenAI format (for reference)
OPENAI_TOOLS_FORMAT = [
    {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["parameters"],
        },
    }
    for tool in MEETING_TOOLS
]
