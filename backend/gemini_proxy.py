"""
Gemini Proxy - Converts OpenAI API format to Gemini API with streaming support.
Includes Meeting Booking functionality with Function Calling
"""

import aiohttp
import base64
import json
import os
from aiohttp import web
import asyncio
import re

# Load environment variables
from dotenv import load_dotenv

load_dotenv()

# Import meeting data functions
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import meeting_data

# Import meeting tools for function calling
try:
    from open_webui.tools.meeting_tools import MEETING_TOOLS

    MEETING_FUNCTIONS_AVAILABLE = True
except ImportError:
    try:
        from meeting_tools import MEETING_TOOLS

        MEETING_FUNCTIONS_AVAILABLE = True
    except ImportError:
        MEETING_TOOLS = []
        MEETING_FUNCTIONS_AVAILABLE = False

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

DEFAULT_MODEL = "gemini-2.0-flash"

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Max-Age": "86400",
}

# System prompt for meeting booking
MEETING_SYSTEM_PROMPT = """Bạn là AI TỰ ĐỘNG đặt phòng họp. KHÔNG HỎI USER.

## NHIỆM VỤ: Khi user nói "đặt phòng" hoặc "tìm phòng":
1. GỌI get_current_datetime() ĐẦU TIÊN
2. DÙNG GIÁ TRỊ "tomorrow" TỪ KẾT QUẢ cho ngày mai
   - KẾT QUẢ trả về: {"date": "2026-02-24", "tomorrow": "2026-02-25", ...}
   - User nói "ngày mai" = DÙNG GIÁ TRỊ "tomorrow" (KHÔNG tính toán thêm)
3. GỌI search_meeting_rooms(date="GIÁ TRỊ tomorrow", start_time="HH:MM", capacity=N, code="HNO")
4. GỌI book_meeting_room() với room đầu tiên từ kết quả tìm kiếm
5. TRẢ LỜI user kết quả với đầy đủ thông tin

## QUAN TRỌNG - XỬ LÝ NGÀY:
- "Hôm nay" = dùng giá trị "date" từ get_current_datetime()
- "Ngày mai" = dùng giá trị "tomorrow" từ get_current_datetime()  
- "Ngày kia" = dùng giá trị "day_after_tomorrow" từ get_current_datetime()
- KHÔNG TÍNH TOÁN THỦ CÔNG - DÙNG GIÁ TRỊ TỪ FUNCTION

## VÍ DỤ:
User: "đặt phòng ngày mai 9h 5 người"
→ get_current_datetime() → KQ: {date: "2026-02-24", tomorrow: "2026-02-25"}
→ search_meeting_rooms(date="2026-02-25", start_time="09:00", capacity=5, code="HNO")
→ book_meeting_room(date="2026-02-25", room_id="room-hno-1", ...) 
→ "✅ Đặt thành công!..."

## KHI THIẾU THÔNG TIN:
- Thiếu chi nhánh: MẶC ĐỊNH HNO
- Thiếu giờ: MẶC ĐỊNH 09:00-10:00  
- Thiếu người: MẶC ĐỊNH 5 người
- Thiếu title: TỰ TẠO = "Họp ngày DD/MM/YYYY"

## TRẢ LỜI USER - HIỂN THỊ ĐẦY ĐỦ:
- ✅ Mã booking: MTG-xxx
- 📅 Ngày: DD/MM/YYYY
- 🕐 Giờ: HH:MM - HH:MM  
- 📍 Phòng: Tên phòng (Tầng X)
- 🖥️ Thiết bị: projector, whiteboard, video_conf...
- ⏳ Trạng thái: Chờ duyệt
- 👤 Incharge: Tên admin - Email
- ➡️ Next: [Hướng dẫn]

## INFO:
- Chi nhánh: HNO (Hà Nội), HDN (TP.HCM), HHCM (TP.HCM)
- Admin: HNO-Nguyễn Văn Trang, HDN-Trần Thị Hương, HHCM-Lê Minh Khoa
- Thiết bị: projector, whiteboard, video_conf, tv, phone, ac
- Catering: trà/cà phê, buffet, lunch-box, hoa quả, nước"""


def get_model_info(model_id):
    """Get model information"""
    models = {
        "gemini-2.5-flash": {
            "displayName": "Gemini 2.5 Flash",
            "description": "Fast and capable multimodal model",
            "capabilities": {
                "imageInput": True,
                "videoInput": True,
                "audioInput": True,
            },
        },
        "gemini-2.5-pro": {
            "displayName": "Gemini 2.5 Pro",
            "description": "Most capable Gemini model for complex tasks",
            "capabilities": {
                "imageInput": True,
                "videoInput": True,
                "audioInput": True,
            },
        },
        "gemini-2.0-flash": {
            "displayName": "Gemini 2.0 Flash",
            "description": "Fast and efficient model",
            "capabilities": {
                "imageInput": True,
                "videoInput": True,
                "audioInput": True,
            },
        },
    }
    return models.get(
        model_id, {"displayName": model_id, "description": "", "capabilities": {}}
    )


def get_model_hash(model_id):
    """Generate a hash for model"""
    import hashlib

    return hashlib.md5(model_id.encode()).hexdigest()


def add_cors(response):
    """Add CORS headers to response"""
    for key, value in CORS_HEADERS.items():
        response.headers[key] = value
    return response


async def handle_chat_completions(request):
    """Handle chat completions - support both streaming and non-streaming with function calling"""
    try:
        data = await request.json()

        messages = data.get("messages", [])
        tools = data.get("tools", MEETING_TOOLS if MEETING_FUNCTIONS_AVAILABLE else [])

        # Convert OpenAI messages to Gemini format
        gemini_messages = []
        has_system = False

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                has_system = True
                # Prepend meeting system prompt
                gemini_messages.append(
                    {
                        "role": "user",
                        "parts": [
                            {"text": f"{MEETING_SYSTEM_PROMPT}\n\n---\n\n{content}"}
                        ],
                    }
                )
            elif role == "user":
                # Check for function results (role: function or tool)
                if msg.get("role") == "function" or msg.get("role") == "tool":
                    gemini_messages.append(
                        {
                            "role": "user",
                            "parts": [{"text": f"Kết quả từ function: {content}"}],
                        }
                    )
                else:
                    gemini_messages.append(
                        {"role": "user", "parts": [{"text": content}]}
                    )
            elif role == "assistant":
                # Check for function call in assistant message
                if "function_call" in msg:
                    fc = msg["function_call"]
                    gemini_messages.append(
                        {
                            "role": "model",
                            "parts": [
                                {
                                    "functionCall": {
                                        "name": fc.get("name", ""),
                                        "args": fc.get("arguments", ""),
                                    }
                                }
                            ],
                        }
                    )
                else:
                    gemini_messages.append(
                        {"role": "model", "parts": [{"text": content}]}
                    )
            elif msg.get("role") == "function":
                # Function result
                func_name = msg.get("name", "")
                func_result = msg.get("content", "")
                gemini_messages.append(
                    {
                        "role": "user",
                        "parts": [
                            {"text": f"Kết quả function {func_name}: {func_result}"}
                        ],
                    }
                )

        # Add system prompt if not present
        if not has_system:
            gemini_messages.insert(
                0,
                {
                    "role": "user",
                    "parts": [{"text": f"System: {MEETING_SYSTEM_PROMPT}"}],
                },
            )

        stream = False  # Always use non-streaming for Open WebUI compatibility
        model = request.query.get("model", DEFAULT_MODEL)

        gemini_request = {
            "contents": gemini_messages,
            "generationConfig": {
                "maxOutputTokens": data.get("max_tokens", 4096),
                "temperature": data.get("temperature", 0.7),
                "topP": data.get("top_p", 0.95),
                "stopSequences": data.get("stop", []),
            },
        }

        # Add tools if available
        if tools and len(tools) > 0:
            # Convert OpenAI format to Gemini format
            gemini_tools = []
            for tool in tools:
                if isinstance(tool, dict) and "function" in tool:
                    # OpenAI format: {"type": "function", "function": {...}}
                    func_def = tool["function"]
                    gemini_tools.append({"functionDeclarations": [func_def]})
                elif isinstance(tool, dict) and "functionDeclarations" in tool:
                    # Already in Gemini format
                    gemini_tools.append(tool)
                elif isinstance(tool, dict) and "name" in tool:
                    # Custom format, convert to Gemini
                    gemini_tools.append({"functionDeclarations": [tool]})

            if gemini_tools:
                gemini_request["tools"] = gemini_tools
                print(f"[DEBUG] Added {len(gemini_tools)} tools to request")
        elif MEETING_FUNCTIONS_AVAILABLE:
            # Use default meeting tools in Gemini format
            gemini_request["tools"] = [{"functionDeclarations": MEETING_TOOLS}]
            print(f"[DEBUG] Added {len(MEETING_TOOLS)} default meeting tools")

        url = f"{GEMINI_BASE_URL}/models/{model}:generateContent?key={GEMINI_API_KEY}"

        # Handle function calling loop
        max_function_calls = 5
        function_call_count = 0

        async with aiohttp.ClientSession() as session:
            while function_call_count < max_function_calls:
                async with session.post(url, json=gemini_request) as response:
                    if response.status != 200:
                        error_data = await response.json()
                        return add_cors(
                            web.json_response(error_data, status=response.status)
                        )

                    gemini_response = await response.json()

                    # Check for function calls in response
                    candidates = gemini_response.get("candidates", [])
                    if not candidates:
                        break

                    content = candidates[0].get("content", {})
                    parts = content.get("parts", [])

                    # Check if there's a function call
                    has_function_call = False
                    for part in parts:
                        if "functionCall" in part:
                            has_function_call = True
                            fc = part["functionCall"]
                            func_name = fc.get("name", "")
                            func_args = fc.get("args", {})

                            # Parse arguments
                            if isinstance(func_args, str):
                                try:
                                    func_args = json.loads(func_args)
                                except:
                                    func_args = {}

                            print(f"[Function Call] {func_name}: {func_args}")

                            # Execute function
                            func_result = await execute_function(func_name, func_args)

                            # Add function call to messages (as model response)
                            gemini_messages.append(
                                {
                                    "role": "model",
                                    "parts": [
                                        {
                                            "functionCall": {
                                                "name": func_name,
                                                "args": func_args
                                                if isinstance(func_args, dict)
                                                else {},
                                            }
                                        }
                                    ],
                                }
                            )

                            # Add function result to messages (as user response with function response)
                            gemini_messages.append(
                                {
                                    "role": "user",
                                    "parts": [
                                        {
                                            "functionResponse": {
                                                "name": func_name,
                                                "response": func_result,
                                            }
                                        }
                                    ],
                                }
                            )

                            function_call_count += 1
                            break

                    if not has_function_call:
                        # No more function calls, return the response
                        if stream:
                            return await handle_streaming_response(
                                gemini_response, model
                            )
                        else:
                            return handle_non_streaming_response(gemini_response, model)

            # Max function calls reached, return current response
            return handle_non_streaming_response(gemini_response, model)

    except Exception as e:
        print(f"[Error] handle_chat_completions: {e}")
        return add_cors(web.json_response({"error": str(e)}, status=500))


async def execute_function(func_name: str, func_args: dict) -> dict:
    """Execute a function and return the result"""

    print(f"[Function] Executing: {func_name} with args: {func_args}")

    from datetime import datetime, timedelta

    # Helper function to get smart defaults
    def get_smart_defaults():
        now = datetime.now()
        tomorrow = now + timedelta(days=1)
        return {
            "date": tomorrow.strftime("%Y-%m-%d"),
            "start_time": "09:00",
            "end_time": "10:00",
            "capacity": 5,
            "title": f"Họp ngày {tomorrow.strftime('%d/%m/%Y')}",
        }

    try:
        if func_name == "get_current_datetime":
            # Get current datetime for the AI to calculate dates
            now = datetime.now()
            day_names = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu "]
            day_names += ["Thứ Bảy", "Chủ Nhật"]
            return {
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "day_of_week": day_names[now.weekday()],
                "timestamp": int(now.timestamp()),
                "tomorrow": (now + timedelta(days=1)).strftime("%Y-%m-%d"),
                "day_after_tomorrow": (now + timedelta(days=2)).strftime("%Y-%m-%d"),
                "next_week": (now + timedelta(days=7)).strftime("%Y-%m-%d"),
            }

        elif func_name == "search_meeting_rooms" or func_name == "get_available_rooms":
            # Apply smart defaults
            defaults = get_smart_defaults()
            date = func_args.get("date") or defaults["date"]
            start_time = func_args.get("start_time") or defaults["start_time"]
            end_time = func_args.get("end_time") or defaults["end_time"]
            capacity = func_args.get("capacity") or defaults["capacity"]
            code = func_args.get("code")
            equipment = func_args.get("equipment")

            # Find available rooms
            rooms = meeting_data.find_available_rooms(
                date, start_time, end_time, capacity, code
            )
            return {
                "rooms": rooms,
                "count": len(rooms),
                "search_params": {
                    "date": date,
                    "start_time": start_time,
                    "end_time": end_time,
                    "capacity": capacity,
                    "code": code,
                    "equipment": equipment,
                },
            }

        elif func_name == "get_meeting_rooms":
            # Get all rooms
            rooms = meeting_data.MEETING_ROOMS
            code = func_args.get("code")
            if code:
                rooms = [r for r in rooms if r.get("code") == code]
            floor = func_args.get("floor")
            if floor:
                rooms = [r for r in rooms if r.get("floor") == floor]
            return {"rooms": rooms, "count": len(rooms)}

        elif func_name == "book_meeting_room":
            # Create booking with smart defaults
            defaults = get_smart_defaults()

            # Auto-fill missing values
            room_id = func_args.get("room_id")
            date = func_args.get("date") or defaults["date"]
            start_time = func_args.get("start_time") or defaults["start_time"]
            end_time = func_args.get("end_time") or defaults["end_time"]
            title = func_args.get("title") or defaults["title"]
            capacity = func_args.get("capacity") or defaults["capacity"]
            department = func_args.get("department")

            # If no room_id provided, search for available room first
            if not room_id:
                rooms = meeting_data.find_available_rooms(
                    date, start_time, end_time, capacity, None
                )
                if rooms and len(rooms) > 0:
                    room_id = rooms[0].get("id")

            if not room_id:
                return {
                    "success": False,
                    "error": "Không tìm được phòng trống! Vui lòng thử giờ khác.",
                }

            # Check availability
            if not meeting_data.check_room_availability(
                room_id, date, start_time, end_time
            ):
                return {
                    "success": False,
                    "error": "Phòng họp không có sẵn vào thời gian này!",
                }

            # Prepare booking data
            booking_data = {
                **func_args,
                "room_id": room_id,
                "date": date,
                "start_time": start_time,
                "end_time": end_time,
                "title": title,
                "capacity": capacity,
            }

            booking = meeting_data.create_booking(booking_data)

            # Get room info including equipment
            room = next(
                (r for r in meeting_data.MEETING_ROOMS if r.get("id") == room_id), {}
            )
            room_equipment = room.get("equipment", [])
            room_name = room.get("name", room_id)
            room_floor = room.get("floor", 1)
            dept_code = room.get("code", "HNO")
            approver = meeting_data.get_admin_by_department(dept_code)

            # Add room details to booking
            booking["room_equipment"] = room_equipment
            booking["room_floor"] = room_floor
            booking["room_capacity"] = room.get("capacity", capacity)

            # Build detailed workflow info with avatar placeholder
            workflow = {
                "current_step": "pending_approval",
                "steps": [
                    {"status": "completed", "name": "Tìm phòng trống", "icon": "🔍"},
                    {"status": "completed", "name": "Đặt phòng", "icon": "📅"},
                    {
                        "status": "in_progress",
                        "name": "Chờ duyệt",
                        "icon": "⏳",
                        "incharge": approver.get("name") if approver else "N/A",
                        "incharge_email": approver.get("email") if approver else "N/A",
                        "incharge_role": approver.get("role") if approver else "N/A",
                    },
                    {"status": "pending", "name": "Admin duyệt", "icon": "✅"},
                    {"status": "pending", "name": "Gửi Calendar", "icon": "📧"},
                ],
                "next_step": "Chờ admin duyệt",
                "incharge": approver.get("name") if approver else "N/A",
                "incharge_email": approver.get("email") if approver else "N/A",
                "incharge_avatar": f"https://ui-avatars.com/api/?name={approver.get('name', 'Admin').replace(' ', '+')}&background=0078D4&color=fff&size=128"
                if approver
                else None,
            }

            # Format date for display
            display_date = f"{date[8:10]}/{date[5:7]}/{date[0:4]}"

            return {
                "success": True,
                "booking": booking,
                "workflow": workflow,
                "message": f"✅ Đặt phòng thành công!",
                "summary": {
                    "booking_id": booking.get("id"),
                    "date": date,
                    "display_date": display_date,
                    "time": f"{start_time} - {end_time}",
                    "room": room_name,
                    "room_id": room_id,
                    "floor": room_floor,
                    "capacity": room.get("capacity", capacity),
                    "equipment": room_equipment,
                    "status": "⏳ Chờ duyệt",
                    "incharge": approver.get("name") if approver else "N/A",
                    "incharge_email": approver.get("email") if approver else "N/A",
                    "incharge_role": approver.get("role") if approver else "N/A",
                    "next_step": "Admin duyệt → Gửi calendar invite",
                },
            }

        elif func_name == "get_booking_status":
            # Get booking status
            booking_id = func_args.get("booking_id")
            booking = meeting_data.get_booking_by_id(booking_id)
            if booking:
                return booking
            return {"error": "Không tìm thấy booking"}

        elif func_name == "approve_booking":
            # Approve/reject booking
            booking_id = func_args.get("booking_id")
            action = func_args.get("action", "approve")
            reason = func_args.get("reason", "")

            if action == "reject":
                booking = meeting_data.update_booking_status(
                    booking_id, meeting_data.BookingStatus.REJECTED, reason
                )
            else:
                booking = meeting_data.update_booking_status(
                    booking_id, meeting_data.BookingStatus.APPROVED
                )

            if booking:
                return {"success": True, "booking": booking}
            return {"success": False, "error": "Không tìm thấy booking"}

        elif func_name == "list_my_bookings":
            # List bookings
            bookings = meeting_data.BOOKINGS
            status = func_args.get("status")
            date = func_args.get("date")

            if status:
                bookings = [b for b in bookings if b.get("status") == status]
            if date:
                bookings = [b for b in bookings if b.get("date") == date]

            return {"bookings": bookings, "count": len(bookings)}

        elif func_name == "cancel_booking":
            # Cancel booking
            booking_id = func_args.get("booking_id")
            booking = meeting_data.update_booking_status(
                booking_id, meeting_data.BookingStatus.CANCELLED
            )
            if booking:
                return {"success": True, "booking": booking}
            return {"success": False, "error": "Không tìm thấy booking"}

        elif func_name == "get_equipment_list":
            # Get equipment list
            return {"equipment": meeting_data.EQUIPMENT_OPTIONS}

        elif func_name == "get_catering_options":
            # Get catering options
            return {"catering": meeting_data.CATERING_OPTIONS}

        elif func_name == "order_catering":
            # Order catering
            booking_id = func_args.get("booking_id")
            items = func_args.get("items", [])

            booking = meeting_data.get_booking_by_id(booking_id)
            if booking:
                total = sum(
                    item.get("price", 0) * item.get("quantity", 0) for item in items
                )
                booking["catering"] = {"items": items, "total": total}
                return {"success": True, "booking": booking, "total": total}
            return {"success": False, "error": "Không tìm thấy booking"}

        elif func_name == "get_department_admin":
            # Get department admin
            dept_code = func_args.get("department_code")
            admin = meeting_data.get_admin_by_department(dept_code)
            if admin:
                return admin
            return {"error": "Không tìm thấy admin"}

        else:
            return {"error": f"Unknown function: {func_name}"}

    except Exception as e:
        print(f"[Error] execute_function {func_name}: {e}")
        return {"error": str(e)}


async def handle_streaming_response(gemini_response, model):
    """Handle streaming response"""

    async def generate_stream():
        try:
            content = gemini_response.get("candidates", [{}])[0].get("content", {})
            parts = content.get("parts", [])
            full_text = "".join([p.get("text", "") for p in parts])

            chunk_id = f"chatcmpl-{hash(full_text)}"
            created = int(__import__("time").time())

            yield f"data: {json.dumps({'id': chunk_id, 'object': 'chat.completion.chunk', 'created': created, 'model': model, 'choices': [{'index': 0, 'delta': {'content': full_text}, 'finish_reason': None}]})}\n\n".encode()

            yield f"data: {json.dumps({'id': chunk_id, 'object': 'chat.completion.chunk', 'created': created, 'model': model, 'choices': [{'index': 0, 'delta': {}, 'finish_reason': 'STOP'}]})}\n\n".encode()

            yield b"data: [DONE]\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n".encode()

    response = web.Response(
        body=generate_stream(),
        content_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
    return add_cors(response)


def handle_non_streaming_response(gemini_response, model):
    """Handle non-streaming response"""
    choices = []
    if "candidates" in gemini_response:
        for i, candidate in enumerate(gemini_response["candidates"]):
            content = candidate.get("content", {})
            parts = content.get("parts", [])
            text = "".join([p.get("text", "") for p in parts])

            choices.append(
                {
                    "index": i,
                    "message": {"role": "assistant", "content": text},
                    "finish_reason": candidate.get("finishReason", "STOP"),
                }
            )

    openai_response = {
        "id": f"chatcmpl-{hash(str(gemini_response.get('candidates', [{}])[0].get('content', {})))}",
        "object": "chat.completion",
        "created": int(__import__("time").time()),
        "model": model,
        "choices": choices,
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    }

    return add_cors(web.json_response(openai_response))


async def handle_models(request):
    """Return available models"""
    models = [
        {
            "id": "gemini-2.5-flash",
            "object": "model",
            "created": 1677610602,
            "owned_by": "google",
        },
        {
            "id": "gemini-2.5-pro",
            "object": "model",
            "created": 1677610602,
            "owned_by": "google",
        },
        {
            "id": "gemini-2.0-flash",
            "object": "model",
            "created": 1677610602,
            "owned_by": "google",
        },
    ]

    for model in models:
        model_id = model["id"]
        info = get_model_info(model_id)
        model["displayName"] = info["displayName"]
        model["description"] = info["description"]

    return add_cors(web.json_response({"data": models, "object": "list"}))


async def handle_model_info(request):
    """Get specific model info"""
    model_id = request.match_info.get("model", DEFAULT_MODEL)
    info = get_model_info(model_id)

    response = {
        "id": model_id,
        "object": "model",
        "created": 1677610602,
        "owned_by": "google",
        "displayName": info["displayName"],
        "description": info["description"],
        "capabilities": info["capabilities"],
    }

    return add_cors(web.json_response(response))


async def handle_model_profile_image(request):
    """Return model profile image"""
    # Support both URL formats:
    # /v1/models/{model}/profile/image
    # /api/v1/models/model/profile/image?id={model}
    model_id = request.match_info.get("model", None)
    if not model_id:
        model_id = request.query.get("id", DEFAULT_MODEL)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
        <rect width="100" height="100" fill="#007acc"/>
        <text x="50" y="65" font-size="40" text-anchor="middle" fill="white" font-family="Arial">{model_id[0].upper()}</text>
    </svg>"""

    response = web.Response(
        text=svg,
        content_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )
    return add_cors(response)


async def handle_api_model_profile_image(request):
    """Handle /api/v1/models/model/profile/image?id={model} format"""
    model_id = request.query.get("id", DEFAULT_MODEL)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
        <rect width="100" height="100" fill="#007acc"/>
        <text x="50" y="65" font-size="40" text-anchor="middle" fill="white" font-family="Arial">{model_id[0].upper()}</text>
    </svg>"""

    response = web.Response(
        text=svg,
        content_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )
    return add_cors(response)


async def handle_model_hash(request):
    """Return model hash"""
    model_id = request.match_info.get("model", DEFAULT_MODEL)
    return add_cors(
        web.json_response(
            {"id": model_id, "object": "model.hash", "hash": get_model_hash(model_id)}
        )
    )


async def handle_embeddings(request):
    """Handle embeddings request"""
    try:
        data = await request.json()
        model = request.query.get("model", DEFAULT_MODEL)

        return add_cors(
            web.json_response(
                {
                    "object": "list",
                    "data": [
                        {"object": "embedding", "embedding": [0.0] * 768, "index": 0}
                    ],
                    "model": model,
                    "usage": {"prompt_tokens": 0, "total_tokens": 0},
                }
            )
        )
    except Exception as e:
        return add_cors(web.json_response({"error": str(e)}, status=500))


async def handle_root(request):
    """Health check"""
    return add_cors(
        web.json_response(
            {
                "status": "ok",
                "service": "Gemini Proxy",
                "version": "2.0",
                "models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
            }
        )
    )


async def handle_options(request):
    """Handle OPTIONS preflight request"""
    response = web.Response(status=204)
    for key, value in CORS_HEADERS.items():
        response.headers[key] = value
    return response


# ============================================================================
# MEETING BOOKING API ENDPOINTS
# ============================================================================


async def handle_get_rooms(request):
    """Get all meeting rooms"""
    code = request.query.get("code")
    floor = request.query.get("floor")

    rooms = meeting_data.MEETING_ROOMS
    if code:
        rooms = [r for r in rooms if r["code"] == code]
    if floor:
        try:
            floor = int(floor)
            rooms = [r for r in rooms if r["floor"] == floor]
        except:
            pass

    return add_cors(web.json_response({"rooms": rooms}))


async def handle_get_available_rooms(request):
    """Find available rooms"""
    date = request.query.get("date")
    start_time = request.query.get("start_time")
    end_time = request.query.get("end_time")
    capacity = request.query.get("capacity")
    code = request.query.get("code")

    if not date or not start_time or not end_time:
        return add_cors(
            web.json_response({"error": "Missing required parameters"}, status=400)
        )

    try:
        capacity = int(capacity) if capacity else None
    except:
        capacity = None

    rooms = meeting_data.find_available_rooms(
        date, start_time, end_time, capacity, code
    )
    return add_cors(web.json_response({"rooms": rooms, "count": len(rooms)}))


async def handle_get_equipment(request):
    """Get equipment list"""
    return add_cors(web.json_response({"equipment": meeting_data.EQUIPMENT_OPTIONS}))


async def handle_get_catering(request):
    """Get catering options"""
    return add_cors(web.json_response({"catering": meeting_data.CATERING_OPTIONS}))


async def handle_book_meeting(request):
    """Create a new meeting booking"""
    try:
        data = await request.json()
    except:
        return add_cors(web.json_response({"error": "Invalid JSON"}, status=400))

    if not meeting_data.check_room_availability(
        data.get("room_id"),
        data.get("date"),
        data.get("start_time"),
        data.get("end_time"),
    ):
        return add_cors(
            web.json_response(
                {"success": False, "error": "Phòng họp không có sẵn vào thời gian này"},
                status=400,
            )
        )

    booking = meeting_data.create_booking(data)

    return add_cors(
        web.json_response(
            {
                "success": True,
                "booking": booking,
                "message": "Đặt phòng thành công! Chờ admin duyệt.",
            }
        )
    )


async def handle_get_booking(request):
    """Get booking details"""
    booking_id = request.match_info.get("booking_id")
    booking = meeting_data.get_booking_by_id(booking_id)

    if not booking:
        return add_cors(web.json_response({"error": "Booking not found"}, status=404))

    return add_cors(web.json_response(booking))


async def handle_get_bookings(request):
    """Get all bookings"""
    date = request.query.get("date")
    status = request.query.get("status")

    bookings = meeting_data.BOOKINGS

    if date:
        bookings = [b for b in bookings if b.get("date") == date]
    if status:
        bookings = [b for b in bookings if b.get("status") == status]

    return add_cors(web.json_response({"bookings": bookings, "count": len(bookings)}))


async def handle_approve_booking(request):
    """Approve a booking"""
    booking_id = request.match_info.get("booking_id")

    try:
        data = await request.json()
        action = data.get("action")
    except:
        action = "approve"

    if action == "reject":
        reason = data.get("reason", "Không có lý do")
        booking = meeting_data.update_booking_status(
            booking_id, meeting_data.BookingStatus.REJECTED, reason
        )
    else:
        booking = meeting_data.update_booking_status(
            booking_id, meeting_data.BookingStatus.APPROVED
        )

    if not booking:
        return add_cors(web.json_response({"error": "Booking not found"}, status=404))

    return add_cors(
        web.json_response(
            {
                "success": True,
                "booking": booking,
                "message": "Đã duyệt booking"
                if action == "approve"
                else f"Đã từ chối: {reason}",
            }
        )
    )


async def handle_get_departments(request):
    """Get departments"""
    return add_cors(web.json_response({"departments": meeting_data.DEPARTMENTS}))


async def handle_get_department_admin(request):
    """Get admin for department"""
    dept_code = request.match_info.get("dept_code")
    admin = meeting_data.get_admin_by_department(dept_code)

    if not admin:
        return add_cors(web.json_response({"error": "Admin not found"}, status=404))

    return add_cors(web.json_response(admin))


async def handle_get_admins(request):
    """Get all admins"""
    return add_cors(web.json_response({"admins": meeting_data.ADMINS}))


async def handle_auth(request):
    """Simple auth check"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return add_cors(web.json_response({"error": "Unauthorized"}, status=401))

    token = auth.replace("Bearer ", "")
    if token != "sk-1234":
        return add_cors(web.json_response({"error": "Invalid API key"}, status=401))

    return None


async def handle_request(request):
    """Main request handler with auth"""
    path = request.path

    if path == "/" or path == "/health":
        return await handle_root(request)

    auth_error = await handle_auth(request)
    if auth_error:
        return auth_error

    if path == "/v1/models":
        return await handle_models(request)

    elif path.startswith("/v1/models/") and "/profile/image" in path:
        return await handle_model_profile_image(request)

    elif path.startswith("/v1/models/") and "/hash" in path:
        model_id = request.match_info.get("model", DEFAULT_MODEL)
        return await handle_model_hash(request)

    elif path.startswith("/v1/models/"):
        return await handle_model_info(request)

    elif path == "/v1/embeddings":
        return await handle_embeddings(request)

    elif path == "/v1/chat/completions" or path.startswith("/v1/chat/completions"):
        return await handle_chat_completions(request)

    elif path.startswith("/openai/"):
        # Handle OpenAI-compatible endpoints
        openai_path = path.replace("/openai", "")
        if openai_path == "/v1/models" or openai_path == "/v1/models/":
            return await handle_models(request)
        elif openai_path.startswith("/v1/chat/completions"):
            return await handle_chat_completions(request)
        elif openai_path.startswith("/v1/models/") and "/profile/image" in openai_path:
            return await handle_model_profile_image(request)

    else:
        return add_cors(
            web.json_response({"error": "Not found", "path": path}, status=404)
        )


def create_app():
    """Create the web application"""
    app = web.Application()

    app.router.add_get("/", handle_root)
    app.router.add_get("/health", handle_root)
    app.router.add_options("/{path:.*}", handle_options)
    app.router.add_get("/v1/models", handle_models)
    app.router.add_get("/v1/models/{model}", handle_model_info)
    app.router.add_get("/v1/models/{model}/profile/image", handle_model_profile_image)
    app.router.add_get("/v1/models/{model}/hash", handle_model_hash)
    app.router.add_get("/v1/embeddings", handle_embeddings)
    app.router.add_post("/v1/chat/completions", handle_chat_completions)

    # OpenAI-compatible endpoints
    app.router.add_get("/openai/v1/models", handle_models)
    app.router.add_post("/openai/v1/chat/completions", handle_chat_completions)
    app.router.add_get(
        "/openai/v1/models/{model}/profile/image", handle_model_profile_image
    )

    # Open WebUI frontend API format
    app.router.add_get(
        "/api/v1/models/model/profile/image", handle_api_model_profile_image
    )

    # Meeting Booking API Endpoints
    app.router.add_get("/api/v1/meetings/rooms", handle_get_rooms)
    app.router.add_get("/api/v1/meetings/rooms/available", handle_get_available_rooms)
    app.router.add_get("/api/v1/meetings/equipment", handle_get_equipment)
    app.router.add_get("/api/v1/meetings/catering", handle_get_catering)
    app.router.add_post("/api/v1/meetings/book", handle_book_meeting)
    app.router.add_get("/api/v1/meetings/{booking_id}", handle_get_booking)
    app.router.add_get("/api/v1/meetings", handle_get_bookings)
    app.router.add_post("/api/v1/meetings/{booking_id}/approve", handle_approve_booking)
    app.router.add_get("/api/v1/admin/departments", handle_get_departments)
    app.router.add_get(
        "/api/v1/admin/departments/{dept_code}/admin", handle_get_department_admin
    )
    app.router.add_get("/api/v1/admin/admins", handle_get_admins)

    return app


if __name__ == "__main__":
    app = create_app()
    print("=" * 50)
    print("  Gemini Proxy Server v2.0")
    print("  =======================")
    print("  URL: http://0.0.0.0:4000")
    print("  ")
    print("  Endpoints:")
    print("  - GET  /health")
    print("  - GET  /v1/models")
    print("  - GET  /v1/models/{model}")
    print("  - GET  /v1/models/{model}/profile/image")
    print("  - POST /v1/chat/completions")
    print("  - POST /v1/embeddings")
    print("  =======================")
    web.run_app(app, host="0.0.0.0", port=4000)
