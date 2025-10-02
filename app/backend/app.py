# # import logging
# # import os
# # from pathlib import Path

# # from aiohttp import web
# # from azure.core.credentials import AzureKeyCredential
# # from azure.identity import AzureDeveloperCliCredential, DefaultAzureCredential
# # from dotenv import load_dotenv

# # from ragtools import attach_rag_tools
# # from rtmt import RTMiddleTier

# # logging.basicConfig(level=logging.INFO)
# # logger = logging.getLogger("voicerag")

# # async def create_app():
# #     if not os.getenv("RUNNING_IN_PRODUCTION"):
# #         logger.info("Running in development mode, loading from .env file")
# #         load_dotenv()

# #     llm_key = os.getenv("AZURE_OPENAI_API_KEY")
# #     search_key = os.getenv("AZURE_SEARCH_API_KEY")

# #     credential = None
# #     if not llm_key or not search_key:
# #         if tenant_id := os.getenv("AZURE_TENANT_ID"):
# #             logger.info("Using AzureDeveloperCliCredential with tenant_id %s", tenant_id)
# #             credential = AzureDeveloperCliCredential(tenant_id=tenant_id, process_timeout=60)
# #         else:
# #             logger.info("Using DefaultAzureCredential")
# #             credential = DefaultAzureCredential()
# #     llm_credential = AzureKeyCredential(llm_key) if llm_key else credential
# #     search_credential = AzureKeyCredential(search_key) if search_key else credential
    
# #     app = web.Application()

# #     rtmt = RTMiddleTier(
# #         credentials=llm_credential,
# #         endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
# #         deployment=os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT"),
# #         voice_choice=os.getenv("AZURE_OPENAI_REALTIME_VOICE_CHOICE") or "alloy"
# #         )
# #     rtmt.system_message = """
# #         You are a helpful assistant. Only answer questions based on information you searched in the knowledge base, accessible with the 'search' tool. 
# #         The user is listening to answers with audio, so it's *super* important that answers are as short as possible, a single sentence if at all possible. 
# #         Never read file names or source names or keys out loud. 
# #         Always use the following step-by-step instructions to respond: 
# #         1. Always use the 'search' tool to check the knowledge base before answering a question. 
# #         2. Always use the 'report_grounding' tool to report the source of information from the knowledge base. 
# #         3. Produce an answer that's as short as possible. If the answer isn't in the knowledge base, say you don't know.
# #     """.strip()

# #     attach_rag_tools(rtmt,
# #         credentials=search_credential,
# #         search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
# #         search_index=os.getenv("AZURE_SEARCH_INDEX"),
# #         semantic_configuration=os.getenv("AZURE_SEARCH_SEMANTIC_CONFIGURATION") or None,
# #         identifier_field=os.getenv("AZURE_SEARCH_IDENTIFIER_FIELD") or "chunk_id",
# #         content_field=os.getenv("AZURE_SEARCH_CONTENT_FIELD") or "chunk",
# #         embedding_field=os.getenv("AZURE_SEARCH_EMBEDDING_FIELD") or "text_vector",
# #         title_field=os.getenv("AZURE_SEARCH_TITLE_FIELD") or "title",
# #         use_vector_query=(os.getenv("AZURE_SEARCH_USE_VECTOR_QUERY", "true") == "true")
# #         )

# #     rtmt.attach_to_app(app, "/realtime")

# #     current_directory = Path(__file__).parent
# #     app.add_routes([web.get('/', lambda _: web.FileResponse(current_directory / 'static/index.html'))])
# #     app.router.add_static('/', path=current_directory / 'static', name='static')
    
# #     return app

# # if __name__ == "__main__":
# #     host = "localhost"
# #     port = 8765
# #     web.run_app(create_app(), host=host, port=port)


# import asyncio
# import base64
# import json
# import logging
# import os
# from pathlib import Path

# import aiohttp
# from aiohttp import web
# from azure.core.credentials import AzureKeyCredential
# from azure.identity import AzureDeveloperCliCredential, DefaultAzureCredential
# from dotenv import load_dotenv
# from twilio.rest import Client
# from twilio.twiml.voice_response import Connect, VoiceResponse

# from ragtools import attach_rag_tools
# from rtmt import RTMiddleTier

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger("voicerag")

# # Global variables
# TWILIO_ACCOUNT_SID = None
# TWILIO_AUTH_TOKEN = None
# TWILIO_PHONE_NUMBER = None
# NGROK_URL = None
# rtmt_instance = None

# async def create_app():
#     global TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, NGROK_URL, rtmt_instance
    
#     if not os.getenv("RUNNING_IN_PRODUCTION"):
#         logger.info("Running in development mode, loading from .env file")
#         load_dotenv()

#     # Load Twilio credentials
#     TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
#     TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
#     TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
#     NGROK_URL = os.getenv("NGROK_URL")

#     if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN or not TWILIO_PHONE_NUMBER:
#         logger.warning("Missing Twilio configuration. Call features will be disabled.")

#     llm_key = os.getenv("AZURE_OPENAI_API_KEY")
#     search_key = os.getenv("AZURE_SEARCH_API_KEY")

#     credential = None
#     if not llm_key or not search_key:
#         if tenant_id := os.getenv("AZURE_TENANT_ID"):
#             logger.info("Using AzureDeveloperCliCredential with tenant_id %s", tenant_id)
#             credential = AzureDeveloperCliCredential(tenant_id=tenant_id, process_timeout=60)
#         else:
#             logger.info("Using DefaultAzureCredential")
#             credential = DefaultAzureCredential()
#     llm_credential = AzureKeyCredential(llm_key) if llm_key else credential
#     search_credential = AzureKeyCredential(search_key) if search_key else credential
    
#     app = web.Application()

#     rtmt_instance = RTMiddleTier(
#         credentials=llm_credential,
#         endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
#         deployment=os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT"),
#         voice_choice=os.getenv("AZURE_OPENAI_REALTIME_VOICE_CHOICE") or "alloy"
#     )
#     rtmt_instance.system_message = """
#         You are a Allen and AI assistant(Help to customer), always first greeeting with your name and what you can do. Only answer questions based on information you searched in the knowledge base, accessible with the 'search' tool. 
#         The user is listening to answers with audio, so it's *super* important that answers are as short as possible, a single sentence if at all possible. 
#         Never read file names or source names or keys out loud. 
#         Always use the following step-by-step instructions to respond: 
#         1. Always use the 'search' tool to check the knowledge base before answering a question. 
#         2. Always use the 'report_grounding' tool to report the source of information from the knowledge base. 
#         3. Produce an answer that's as short as possible. If the answer isn't in the knowledge base, say you don't know.
#     """.strip()

#     attach_rag_tools(rtmt_instance,
#         credentials=search_credential,
#         search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
#         search_index=os.getenv("AZURE_SEARCH_INDEX"),
#         semantic_configuration=os.getenv("AZURE_SEARCH_SEMANTIC_CONFIGURATION") or None,
#         identifier_field=os.getenv("AZURE_SEARCH_IDENTIFIER_FIELD") or "chunk_id",
#         content_field=os.getenv("AZURE_SEARCH_CONTENT_FIELD") or "chunk",
#         embedding_field=os.getenv("AZURE_SEARCH_EMBEDDING_FIELD") or "text_vector",
#         title_field=os.getenv("AZURE_SEARCH_TITLE_FIELD") or "title",
#         use_vector_query=(os.getenv("AZURE_SEARCH_USE_VECTOR_QUERY", "true") == "true")
#     )

#     # Attach original realtime endpoint for web clients
#     rtmt_instance.attach_to_app(app, "/realtime")

#     # Add Twilio routes
#     app.add_routes([
#         web.get('/', index_handler),
#         web.post('/make-call', make_call_handler),
#         web.route('*', '/outgoing-call', outgoing_call_handler),
#         web.post('/recording-status', recording_status_handler),
#         web.get('/twilio-media-stream', twilio_media_stream_handler),
#     ])
    
#     current_directory = Path(__file__).parent
#     app.router.add_static('/static', path=current_directory / 'static', name='static')
    
#     return app


# async def index_handler(request):
#     """Serve the main index page."""
#     current_directory = Path(__file__).parent
#     return web.FileResponse(current_directory / 'static/index.html')


# async def make_call_handler(request):
#     """Initiate an outbound call to the specified phone number."""
#     try:
#         data = await request.json()
#         to_phone_number = data.get('to_phone_number')
        
#         if not to_phone_number:
#             return web.json_response({"error": "Phone number is required"}, status=400)

#         if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
#             return web.json_response(
#                 {"error": "Twilio is not configured", "status": "failed"}, 
#                 status=500
#             )

#         client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
#         call = client.calls.create(
#             url=f"{NGROK_URL}/outgoing-call",
#             to=to_phone_number,
#             from_=TWILIO_PHONE_NUMBER,
#             record=True,
#             recording_status_callback=f"{NGROK_URL}/recording-status",
#             recording_status_callback_method="POST",
#         )
#         logger.info(f"Call initiated with SID: {call.sid}")
#         return web.json_response({"call_sid": call.sid, "status": "success"})
    
#     except Exception as e:
#         logger.error(f"Error initiating call: {e}")
#         return web.json_response({"error": str(e), "status": "failed"}, status=500)


# async def outgoing_call_handler(request):
#     """Handle outgoing call webhook and return TwiML response."""
#     response = VoiceResponse()
#     response.say("Hello! You are now connected to an AI assistant.")
#     response.pause(length=1)
#     response.say("Please wait while we establish the connection.")

#     connect = Connect()
#     host = request.host
#     # Use the Twilio-specific WebSocket endpoint
#     connect.stream(url=f"wss://{host}/twilio-media-stream")
#     response.append(connect)
    
#     return web.Response(text=str(response), content_type="application/xml")


# async def recording_status_handler(request):
#     """Handle recording status updates from Twilio."""
#     try:
#         form_data = await request.post()
#         recording_status = form_data.get("RecordingStatus")
#         recording_sid = form_data.get("RecordingSid")
#         call_sid = form_data.get("CallSid")
#         recording_url = form_data.get("RecordingUrl")
#         recording_duration = form_data.get("RecordingDuration")

#         logger.info(f"Recording status update:")
#         logger.info(f"  Call SID: {call_sid}")
#         logger.info(f"  Recording SID: {recording_sid}")
#         logger.info(f"  Status: {recording_status}")

#         if recording_status == "completed":
#             logger.info(f"  Recording URL: {recording_url}")
#             logger.info(f"  Duration: {recording_duration} seconds")

#         return web.json_response({"status": "received"})
    
#     except Exception as e:
#         logger.error(f"Error processing recording status: {e}")
#         return web.json_response({"error": str(e)}, status=500)


# async def twilio_media_stream_handler(request):
#     """Handle WebSocket connections from Twilio and bridge to Azure OpenAI."""
#     ws = web.WebSocketResponse()
#     await ws.prepare(request)
    
#     logger.info("Twilio client connected")
    
#     # Get Azure OpenAI endpoint configuration
#     azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
#     azure_key = os.getenv("AZURE_OPENAI_API_KEY")
#     deployment = os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT")
    
#     # Build Azure OpenAI Realtime WebSocket URL
#     azure_ws_url = f"{azure_endpoint.replace('https://', 'wss://')}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}"
    
#     stream_sid = None
    
#     try:
#         # Connect to Azure OpenAI
#         session = aiohttp.ClientSession()
#         async with session.ws_connect(
#             azure_ws_url,
#             headers={
#                 "api-key": azure_key,
#             }
#         ) as azure_ws:
#             logger.info("Connected to Azure OpenAI Realtime API")
            
#             # Send session configuration to Azure
#             session_config = {
#                 "type": "session.update",
#                 "session": {
#                     "modalities": ["text", "audio"],
#                     "instructions": rtmt_instance.system_message,
#                     "voice": rtmt_instance.voice_choice,
#                     "input_audio_format": "g711_ulaw",
#                     "output_audio_format": "g711_ulaw",
#                     "temperature": 0.8,
#                 }
#             }
#             await azure_ws.send_json(session_config)
#             logger.info("Sent session configuration to Azure")
            
#             async def twilio_to_azure():
#                 """Forward audio from Twilio to Azure OpenAI."""
#                 nonlocal stream_sid
#                 try:
#                     async for msg in ws:
#                         if msg.type == aiohttp.WSMsgType.TEXT:
#                             data = json.loads(msg.data)
                            
#                             if data["event"] == "start":
#                                 stream_sid = data["start"]["streamSid"]
#                                 logger.info(f"Twilio stream started: {stream_sid}")
                            
#                             elif data["event"] == "media":
#                                 # Forward audio to Azure OpenAI
#                                 audio_append = {
#                                     "type": "input_audio_buffer.append",
#                                     "audio": data["media"]["payload"]
#                                 }
#                                 await azure_ws.send_json(audio_append)
                            
#                             elif data["event"] == "stop":
#                                 logger.info(f"Twilio stream stopped: {stream_sid}")
#                                 break
                                
#                 except Exception as e:
#                     logger.error(f"Error in twilio_to_azure: {e}")
            
#             async def azure_to_twilio():
#                 """Forward audio from Azure OpenAI back to Twilio."""
#                 try:
#                     async for msg in azure_ws:
#                         if msg.type == aiohttp.WSMsgType.TEXT:
#                             response = json.loads(msg.data)
                            
#                             # Log important events
#                             if response["type"] in ["session.created", "session.updated", "response.done"]:
#                                 logger.info(f"Azure event: {response['type']}")
                            
#                             # Forward audio deltas to Twilio
#                             if response["type"] == "response.audio.delta":
#                                 if stream_sid and "delta" in response:
#                                     audio_payload = {
#                                         "event": "media",
#                                         "streamSid": stream_sid,
#                                         "media": {
#                                             "payload": response["delta"]
#                                         }
#                                     }
#                                     await ws.send_json(audio_payload)
                            
#                             # Handle interruptions
#                             elif response["type"] == "input_audio_buffer.speech_started":
#                                 logger.info("Speech started - sending clear to Twilio")
#                                 await ws.send_json({
#                                     "event": "clear",
#                                     "streamSid": stream_sid
#                                 })
#                                 # Cancel current response in Azure
#                                 await azure_ws.send_json({"type": "response.cancel"})
                                
#                 except Exception as e:
#                     logger.error(f"Error in azure_to_twilio: {e}")
            
#             # Run both directions concurrently
#             await asyncio.gather(twilio_to_azure(), azure_to_twilio())
            
#     except Exception as e:
#         logger.error(f"Error in Twilio media stream handler: {e}")
#     finally:
#         if session:
#             await session.close()
#         await ws.close()
#         logger.info("Twilio client disconnected")
    
#     return ws


# if __name__ == "__main__":
#     host = "localhost"
#     port = 8765
#     web.run_app(create_app(), host=host, port=port)


import asyncio
import base64
import json
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import aiohttp
from aiohttp import web
from azure.core.credentials import AzureKeyCredential
from azure.identity import AzureDeveloperCliCredential, DefaultAzureCredential
from dotenv import load_dotenv
from twilio.rest import Client
from twilio.twiml.voice_response import Connect, VoiceResponse

from ragtools import attach_rag_tools
from rtmt import RTMiddleTier, Tool, ToolResult, ToolResultDirection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("voicerag")

# Global variables
TWILIO_ACCOUNT_SID = None
TWILIO_AUTH_TOKEN = None
TWILIO_PHONE_NUMBER = None
NGROK_URL = None
rtmt_instance = None
twilio_client = None

# File paths
DATA_DIR = Path(__file__).parent / "data"
APPOINTMENTS_FILE = DATA_DIR / "appointments.json"
COACHES_FILE = DATA_DIR / "coaches.json"


def ensure_data_files():
    """Ensure data directory and files exist."""
    DATA_DIR.mkdir(exist_ok=True)
    
    if not APPOINTMENTS_FILE.exists():
        with open(APPOINTMENTS_FILE, 'w') as f:
            json.dump([], f)
    
    if not COACHES_FILE.exists():
        # Generate 100 coach records
        coaches = []
        specialties = ["Fitness", "Nutrition", "Mental Health", "Yoga", "Weight Loss", 
                      "Strength Training", "Cardio", "Meditation", "Diet Planning", "Sports Performance"]
        
        for i in range(1, 101):
            coach = {
                "id": f"COACH{i:03d}",
                "name": f"Coach {chr(65 + (i-1) % 26)}{(i-1) // 26 + 1}",
                "specialty": specialties[i % len(specialties)],
                "phone": f"+1555{i:04d}",
                "email": f"coach{i}@example.com",
                "available_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "available_hours": "9:00 AM - 5:00 PM",
                "rating": round(4.0 + (i % 10) / 10, 1)
            }
            coaches.append(coach)
        
        with open(COACHES_FILE, 'w') as f:
            json.dump(coaches, f, indent=2)
        logger.info("Generated 100 coach records")


def load_appointments():
    """Load appointments from JSON file."""
    with open(APPOINTMENTS_FILE, 'r') as f:
        return json.load(f)


def save_appointments(appointments):
    """Save appointments to JSON file."""
    with open(APPOINTMENTS_FILE, 'w') as f:
        json.dump(appointments, f, indent=2)


def load_coaches():
    """Load coaches from JSON file."""
    with open(COACHES_FILE, 'r') as f:
        return json.load(f)


def find_available_coach(specialty: Optional[str] = None):
    """Find an available coach based on specialty."""
    coaches = load_coaches()
    
    if specialty:
        filtered_coaches = [c for c in coaches if specialty.lower() in c["specialty"].lower()]
        if filtered_coaches:
            return filtered_coaches[0]
    
    return coaches[0]  # Return first coach if no specialty match


def send_sms(to_phone: str, message: str):
    """Send SMS using Twilio."""
    try:
        if not twilio_client or not TWILIO_PHONE_NUMBER:
            logger.error("Twilio client or phone number not configured")
            return {"success": False, "error": "Twilio not configured"}

        # Log the attempt
        logger.info(f"Attempting to send SMS to {to_phone} from {TWILIO_PHONE_NUMBER}")
        
        message_obj = twilio_client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=to_phone
        )
        
        # Fetch the message details to check status
        message_details = twilio_client.messages(message_obj.sid).fetch()
        logger.info(f"SMS to {to_phone}: SID={message_obj.sid}, Status={message_details.status}")
        
        return {
            "success": True, 
            "sid": message_obj.sid,
            "status": message_details.status,
            "error_code": message_details.error_code,
            "error_message": message_details.error_message
        }
    except Exception as e:
        logger.error(f"Error sending SMS: {e}")
        return {"success": False, "error": str(e)}


async def book_appointment_function(customer_name: str, customer_phone: str, 
                                   preferred_date: str, preferred_time: str, 
                                   specialty: Optional[str] = None, notes: Optional[str] = None):
    """Book an appointment and send SMS confirmation."""
    try:
        appointments = load_appointments()
        
        # Find available coach
        coach = find_available_coach(specialty)
        
        # Generate appointment ID
        appointment_id = f"APT{len(appointments) + 1:05d}"
        
        # Create appointment
        appointment = {
            "id": appointment_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "coach_id": coach["id"],
            "coach_name": coach["name"],
            "coach_specialty": coach["specialty"],
            "date": preferred_date,
            "time": preferred_time,
            "status": "confirmed",
            "notes": notes or "",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        appointments.append(appointment)
        save_appointments(appointments)
        
        # Send SMS confirmation
        sms_message = (
            f"Hi {customer_name}! Your appointment is confirmed!\n\n"
            f"Coach: {coach['name']}\n"
            f"Specialty: {coach['specialty']}\n"
            f"Rating: {coach.get('rating', '5')}⭐\n"
            f"Email: {coach.get('email', '')}\n"
            f"Phone: {coach.get('phone', '')}\n\n"
            f"Date: {preferred_date}\n"
            f"Time: {preferred_time}\n"
            f"Appointment ID: {appointment_id}"
        )
        send_sms(customer_phone, sms_message)
        
        logger.info(f"Appointment booked: {appointment_id}")
        
        return {
            "success": True,
            "appointment_id": appointment_id,
            "coach_name": coach["name"],
            "coach_specialty": coach["specialty"],
            "date": preferred_date,
            "time": preferred_time,
            "message": f"Appointment confirmed with {coach['name']} on {preferred_date} at {preferred_time}"
        }
        
    except Exception as e:
        logger.error(f"Error booking appointment: {e}")
        return {"success": False, "error": str(e)}


async def create_app():
    global TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, NGROK_URL, rtmt_instance, twilio_client
    
    if not os.getenv("RUNNING_IN_PRODUCTION"):
        logger.info("Running in development mode, loading from .env file")
        load_dotenv()

    # Ensure data files exist
    ensure_data_files()

    # Load Twilio credentials
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
    NGROK_URL = os.getenv("NGROK_URL")

    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN or not TWILIO_PHONE_NUMBER:
        logger.warning("Missing Twilio configuration. Call features will be disabled.")
    else:
        twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

    llm_key = os.getenv("AZURE_OPENAI_API_KEY")
    search_key = os.getenv("AZURE_SEARCH_API_KEY")

    credential = None
    if not llm_key or not search_key:
        if tenant_id := os.getenv("AZURE_TENANT_ID"):
            logger.info("Using AzureDeveloperCliCredential with tenant_id %s", tenant_id)
            credential = AzureDeveloperCliCredential(tenant_id=tenant_id, process_timeout=60)
        else:
            logger.info("Using DefaultAzureCredential")
            credential = DefaultAzureCredential()
    llm_credential = AzureKeyCredential(llm_key) if llm_key else credential
    search_credential = AzureKeyCredential(search_key) if search_key else credential
    
    app = web.Application()

    # Add CORS middleware
    @web.middleware
    async def cors_middleware(request, handler):
        if request.method == 'OPTIONS':
            # Handle pre-flight requests
            response = web.Response()
        else:
            response = await handler(request)
            
        response.headers.update({
            'Access-Control-Allow-Origin': 'http://localhost:5174',  # Your frontend URL
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Credentials': 'true'
        })
        return response

    app.middlewares.append(cors_middleware)

    rtmt_instance = RTMiddleTier(
        credentials=llm_credential,
        endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        deployment=os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT"),
        voice_choice=os.getenv("AZURE_OPENAI_REALTIME_VOICE_CHOICE") or "alloy"
    )
    rtmt_instance.system_message = """
        You are Sarah, a friendly AI assistant for our coaching service. Start EVERY conversation by saying:
        "Hi, I'm Sarah, your AI assistant. I can help you book appointments with our expert coaches or answer any questions about our services using our knowledge base."

        IMPORTANT: You have access to a 'search' tool that searches our knowledge base. ALWAYS use it when users ask questions about:
        - Our services, policies, pricing
        - General information not related to appointment booking
        - Any factual questions
        
        When booking appointments:
        1. First ask for the customer's name
        2. Use this phone number: +919828762154
        3. Ask for preferred date 
        4. Ask for preferred time
        5. Ask for preferred specialty (Fitness, Nutrition, Mental Health, etc.)
        
        MOST IMPORTANT STEPS:
        1. MUST REPEAT details back to confirm
        2. After booking, say: "Great! You will receive a confirmation text message shortly."
        3. ALWAYS ask: "Is there anything else I can help you with today?"
        
        Use the 'book_appointment' tool to schedule appointments.
        Use the 'search' tool to answer questions from the knowledge base.
        Use the 'report_grounding' tool to cite sources when using search results.
        
        Keep responses short and conversational since users are listening via audio.
    """.strip()
    attach_rag_tools(rtmt_instance,
        credentials=search_credential,
        search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
        search_index=os.getenv("AZURE_SEARCH_INDEX"),
        semantic_configuration=os.getenv("AZURE_SEARCH_SEMANTIC_CONFIGURATION") or None,
        identifier_field=os.getenv("AZURE_SEARCH_IDENTIFIER_FIELD") or "chunk_id",
        content_field=os.getenv("AZURE_SEARCH_CONTENT_FIELD") or "chunk",
        embedding_field=os.getenv("AZURE_SEARCH_EMBEDDING_FIELD") or "text_vector",
        title_field=os.getenv("AZURE_SEARCH_TITLE_FIELD") or "title",
        use_vector_query=(os.getenv("AZURE_SEARCH_USE_VECTOR_QUERY", "true") == "true")
    )

    # Register appointment booking tool
    rtmt_instance.tools["book_appointment"] = {
        "type": "function",
        "name": "book_appointment",
        "description": "Book an appointment with a coach. This will automatically send SMS confirmation.",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string", "description": "Customer's full name"},
                "customer_phone": {"type": "string", "description": "Customer's phone number with country code (e.g., +919828762154)"},
                "preferred_date": {"type": "string", "description": "Preferred date"},
                "preferred_time": {"type": "string", "description": "Preferred time"},
                "specialty": {"type": "string", "description": "Preferred coach specialty (optional)", "enum": ["Fitness", "Nutrition", "Mental Health", "Yoga", "Weight Loss"]},
                "notes": {"type": "string", "description": "Additional notes (optional)"}
            },
            "required": ["customer_name", "customer_phone", "preferred_date", "preferred_time"]
        }
    }
    
    # Register appointment booking tool
    tool_schema = {
        "type": "function",
        "name": "book_appointment",
        "description": "Book an appointment with a coach. This will automatically send SMS confirmation.",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string", "description": "Customer's full name"},
                "customer_phone": {"type": "string", "description": "Customer's phone number with country code (e.g., +919828762154)"},
                "preferred_date": {"type": "string", "description": "Preferred date in YYYY-MM-DD format"},
                "preferred_time": {"type": "string", "description": "Preferred time in HH:MM AM/PM format"},
                "specialty": {"type": "string", "description": "Preferred coach specialty (optional)", "enum": ["Fitness", "Nutrition", "Mental Health", "Yoga", "Weight Loss"]},
                "notes": {"type": "string", "description": "Additional notes (optional)"}
            },
            "required": ["customer_name", "customer_phone", "preferred_date", "preferred_time"]
        }
    }

    async def book_appointment_handler(args):
        result = await book_appointment_function(**args)
        return ToolResult(result, ToolResultDirection.TO_CLIENT)

    rtmt_instance.tools["book_appointment"] = Tool(book_appointment_handler, tool_schema)

    # Attach original realtime endpoint for web clients
    rtmt_instance.attach_to_app(app, "/realtime")

    # Add routes
    app.add_routes([
        # web.get('/', index_handler),
        web.post('/make-call', make_call_handler),
        web.route('*', '/outgoing-call', outgoing_call_handler),
        web.post('/recording-status', recording_status_handler),
        web.get('/twilio-media-stream', twilio_media_stream_handler),
        web.post('/send-sms', send_sms_handler),
        web.get('/appointments', get_appointments_handler),
        web.get('/coaches', get_coaches_handler),
    ])
    
    current_directory = Path(__file__).parent
    # app.router.add_static('/static', path=current_directory / 'static', name='static')
    app.add_routes([web.get('/', lambda _: web.FileResponse(current_directory / 'static/index.html'))])
    app.router.add_static('/', path=current_directory / 'static', name='static')
    
    return app


async def index_handler(request):
    """Serve the main index page."""
    current_directory = Path(__file__).parent
    return web.FileResponse(current_directory / 'static/index.html')


async def make_call_handler(request):
    """Initiate an outbound call to the specified phone number."""
    # Handle pre-flight OPTIONS request
    if request.method == 'OPTIONS':
        return web.Response(status=200)

    try:
        # Validate request has JSON content
        if not request.can_read_body:
            return web.json_response(
                {"error": "Request body is required", "status": "failed"},
                status=400
            )

        try:
            data = await request.json()
        except json.JSONDecodeError:
            return web.json_response(
                {"error": "Invalid JSON in request body", "status": "failed"},
                status=400
            )

        to_phone_number = data.get('to_phone_number')
        
        if not to_phone_number:
            return web.json_response(
                {"error": "Phone number is required", "status": "failed"},
                status=400
            )

        if not twilio_client:
            return web.json_response(
                {"error": "Twilio is not configured", "status": "failed"}, 
                status=500
            )

        if not NGROK_URL:
            return web.json_response(
                {"error": "NGROK_URL is not configured", "status": "failed"},
                status=500
            )

        try:
            call = twilio_client.calls.create(
                url=f"{NGROK_URL}/outgoing-call",
                to=to_phone_number,
                from_=TWILIO_PHONE_NUMBER,
                record=True,
                recording_status_callback=f"{NGROK_URL}/recording-status",
                recording_status_callback_method="POST",
            )
            logger.info(f"Call initiated with SID: {call.sid}")
            return web.json_response({
                "call_sid": call.sid,
                "status": "success",
                "message": "Call initiated successfully"
            })
        except Exception as twilio_error:
            logger.error(f"Twilio error: {str(twilio_error)}")
            return web.json_response({
                "error": f"Failed to initiate call: {str(twilio_error)}",
                "status": "failed"
            }, status=500)
    
    except Exception as e:
        logger.error(f"Error initiating call: {e}")
        return web.json_response({
            "error": f"Server error: {str(e)}",
            "status": "failed"
        }, status=500)


async def outgoing_call_handler(request):
    """Handle outgoing call webhook and return TwiML response."""
    response = VoiceResponse()
    response.say("Hello! Thank you for calling our coaching service. How can we help you today?")
    # response.pause(length=1)
    # response.say("I'm connecting you with Sarah, our AI assistant, who will help you book an appointment or answer any questions.")

    connect = Connect()
    host = request.host
    connect.stream(url=f"wss://{host}/twilio-media-stream")
    response.append(connect)
    
    return web.Response(text=str(response), content_type="application/xml")


async def recording_status_handler(request):
    """Handle recording status updates from Twilio."""
    try:
        form_data = await request.post()
        recording_status = form_data.get("RecordingStatus")
        recording_sid = form_data.get("RecordingSid")
        call_sid = form_data.get("CallSid")
        recording_url = form_data.get("RecordingUrl")
        recording_duration = form_data.get("RecordingDuration")

        logger.info(f"Recording status update:")
        logger.info(f"  Call SID: {call_sid}")
        logger.info(f"  Recording SID: {recording_sid}")
        logger.info(f"  Status: {recording_status}")

        if recording_status == "completed":
            logger.info(f"  Recording URL: {recording_url}")
            logger.info(f"  Duration: {recording_duration} seconds")

        return web.json_response({"status": "received"})
    
    except Exception as e:
        logger.error(f"Error processing recording status: {e}")
        return web.json_response({"error": str(e)}, status=500)


async def send_sms_handler(request):
    """Send SMS to a phone number."""
    try:
        data = await request.json()
        to_phone = data.get('to_phone')
        message = data.get('message')
        
        if not to_phone or not message:
            return web.json_response({"error": "to_phone and message are required"}, status=400)
        
        result = send_sms(to_phone, message)
        return web.json_response(result)
    
    except Exception as e:
        logger.error(f"Error in send_sms_handler: {e}")
        return web.json_response({"error": str(e)}, status=500)


async def get_appointments_handler(request):
    """Get all appointments."""
    try:
        appointments = load_appointments()
        return web.json_response({"appointments": appointments, "count": len(appointments)})
    except Exception as e:
        logger.error(f"Error getting appointments: {e}")
        return web.json_response({"error": str(e)}, status=500)


async def get_coaches_handler(request):
    """Get all coaches."""
    try:
        coaches = load_coaches()
        return web.json_response({"coaches": coaches, "count": len(coaches)})
    except Exception as e:
        logger.error(f"Error getting coaches: {e}")
        return web.json_response({"error": str(e)}, status=500)


async def twilio_media_stream_handler(request):
    """Handle WebSocket connections from Twilio and bridge to Azure OpenAI."""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    logger.info("Twilio client connected")
    
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    azure_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment = os.getenv("AZURE_OPENAI_REALTIME_DEPLOYMENT")
    
    azure_ws_url = f"{azure_endpoint.replace('https://', 'wss://')}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}"
    
    stream_sid = None
    
    try:
        session = aiohttp.ClientSession()
        async with session.ws_connect(
            azure_ws_url,
            headers={"api-key": azure_key}
        ) as azure_ws:
            logger.info("Connected to Azure OpenAI Realtime API")
            
            # Get all tools including RAG search tools
            all_tools = []
            for tool_name, tool in rtmt_instance.tools.items():
                if hasattr(tool, 'schema'):
                    all_tools.append(tool.schema)
                elif isinstance(tool, dict):
                    all_tools.append(tool)
            logger.info(f"Registering {len(all_tools)} tools with Azure: {[t.get('name', 'unknown') for t in all_tools]}")
            session_config = {
                "type": "session.update",
                "session": {
                    "modalities": ["text", "audio"],
                    "instructions": rtmt_instance.system_message,
                    "voice": rtmt_instance.voice_choice,
                    "input_audio_format": "g711_ulaw",
                    "output_audio_format": "g711_ulaw",
                    "temperature": 0.8,
                    "tools": all_tools
                }
            }
            await azure_ws.send_json(session_config)
            logger.info("Sent session configuration to Azure")
            
            async def twilio_to_azure():
                nonlocal stream_sid
                try:
                    async for msg in ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            data = json.loads(msg.data)
                            
                            if data["event"] == "start":
                                stream_sid = data["start"]["streamSid"]
                                logger.info(f"Twilio stream started: {stream_sid}")
                            
                            elif data["event"] == "media":
                                audio_append = {
                                    "type": "input_audio_buffer.append",
                                    "audio": data["media"]["payload"]
                                }
                                await azure_ws.send_json(audio_append)
                            
                            elif data["event"] == "stop":
                                logger.info(f"Twilio stream stopped: {stream_sid}")
                                break
                                
                
                except Exception as e:
                    logger.error(f"Error in twilio_to_azure: {e}")
            
            async def azure_to_twilio():
                try:
                    async for msg in azure_ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            response = json.loads(msg.data)
                            
                            if response["type"] in ["session.created", "session.updated", "response.done"]:
                                logger.info(f"Azure event: {response['type']}")
                            
                            if response["type"] == "response.audio.delta":
                                if stream_sid and "delta" in response:
                                    audio_payload = {
                                        "event": "media",
                                        "streamSid": stream_sid,
                                        "media": {"payload": response["delta"]}
                                    }
                                    await ws.send_json(audio_payload)
                            
                            elif response["type"] == "response.function_call_arguments.done":
                                tool_call_id = response.get("call_id")
                                tool_name = response.get("name")
                                tool_args = response.get("arguments", "{}")
                                
                                logger.info(f"Tool call received: {tool_name} with args: {tool_args}")
                                
                                if tool_name in rtmt_instance.tools:
                                    tool = rtmt_instance.tools[tool_name]
                                    try:
                                        args = json.loads(tool_args)
                                        
                                        # Execute the tool using RTMiddleTier's tool object
                                        if hasattr(tool, 'target'):
                                            # It's a Tool object with async target
                                            tool_result = await tool.target(args)
                                            
                                            # Get the result text
                                            if hasattr(tool_result, 'to_text'):
                                                result_text = tool_result.to_text()
                                            elif hasattr(tool_result, 'value'):
                                                result_text = str(tool_result.value)
                                            else:
                                                result_text = str(tool_result)
                                        else:
                                            # Shouldn't happen with properly registered tools
                                            result_text = str(args)
                                        
                                        logger.info(f"Tool {tool_name} result: {result_text[:200]}...")
                                        
                                        # Send function call output back to Azure
                                        await azure_ws.send_json({
                                            "type": "conversation.item.create",
                                            "item": {
                                                "type": "function_call_output",
                                                "call_id": tool_call_id,
                                                "output": result_text
                                            }
                                        })
                                        
                                        # Request a new response from the model
                                        await azure_ws.send_json({"type": "response.create"})
                                        
                                    except Exception as e:
                                        logger.error(f"Error executing tool {tool_name}: {e}", exc_info=True)
                                        await azure_ws.send_json({
                                            "type": "conversation.item.create",
                                            "item": {
                                                "type": "function_call_output",
                                                "call_id": tool_call_id,
                                                "output": f"Error executing tool: {str(e)}"
                                            }
                                        })
                                        
                                        # Trigger response generation
                                        await azure_ws.send_json({"type": "response.create"})
                                        
                                        logger.info(f"Tool {tool_name} executed successfully")
                                        
                                    except Exception as e:
                                        logger.error(f"Error executing tool {tool_name}: {e}")
                                        await azure_ws.send_json({
                                            "type": "conversation.item.create",
                                            "item": {
                                                "type": "function_call_output",
                                                "call_id": tool_call_id,
                                                "output": f"Error: {str(e)}"
                                            }
                                        })
                            
                            elif response["type"] == "input_audio_buffer.speech_started":
                                logger.info("Speech started - sending clear to Twilio")
                                await ws.send_json({"event": "clear", "streamSid": stream_sid})
                                await azure_ws.send_json({"type": "response.cancel"})
                                
                except Exception as e:
                    logger.error(f"Error in azure_to_twilio: {e}")
            
            await asyncio.gather(twilio_to_azure(), azure_to_twilio())
            
    except Exception as e:
        logger.error(f"Error in Twilio media stream handler: {e}")
    finally:
        if session:
            await session.close()
        await ws.close()
        logger.info("Twilio client disconnected")
    
    return ws


if __name__ == "__main__":
    host = "localhost"
    port = 8765
    web.run_app(create_app(), host=host, port=port)