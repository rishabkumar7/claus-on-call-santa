import json
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import Response, FileResponse
from config import Config
from ai_service import AzureFoundryAgentService, AzureOpenAIService
from session_manager import SessionManager

# Initialize services
config = Config()

# Try to initialize Azure Foundry Agent service first, fallback to Azure OpenAI
try:
    ai_service = AzureFoundryAgentService()
    print("✅ Using Azure Foundry Agent for AI responses")
except Exception as e:
    print(f"⚠️  Failed to initialize Azure Foundry Agent service: {e}")
    print("🔄 Falling back to Azure OpenAI service")
    try:
        ai_service = AzureOpenAIService()
        print("✅ Using Azure OpenAI for AI responses")
    except Exception as e2:
        print(f"❌ Failed to initialize any AI service: {e2}")
        raise e2

session_manager = SessionManager()

# Create FastAPI app
app = FastAPI(title="Twilio Voice Assistant", description="Real-time voice assistant with live transcription")

@app.post("/twiml")
async def twiml_endpoint():
    """Endpoint that returns TwiML for Twilio to connect to the WebSocket"""
    xml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
    <Response>
      <Connect>
        <ConversationRelay url="{config.ws_url}" welcomeGreeting="{config.WELCOME_GREETING}" />
      </Connect>
    </Response>"""
    
    return Response(content=xml_response, media_type="text/xml")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await websocket.accept()
    call_sid = None
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "setup":
                call_sid = message["callSid"]
                print(f"Setup for call: {call_sid}")
                websocket.call_sid = call_sid
                session_manager.create_session(call_sid)
                
            elif message["type"] == "prompt":
                user_prompt = message["voicePrompt"]
                print(f"Processing prompt: {user_prompt}")
                
                # Add user message to session
                session_manager.add_user_message(websocket.call_sid, user_prompt)
                
                # Get streaming AI response with call context
                conversation = session_manager.get_conversation(websocket.call_sid)
                full_response = ""
                
                async for chunk in ai_service.get_streaming_response(
                    conversation, 
                    call_sid=websocket.call_sid, 
                    session_manager=session_manager
                ):
                    full_response += chunk
                    
                    # Send each chunk to Twilio immediately
                    await websocket.send_text(
                        json.dumps({
                            "type": "text",
                            "token": chunk,
                            "last": False
                        })
                    )
                
                # Send final message indicating completion
                await websocket.send_text(
                    json.dumps({
                        "type": "text",
                        "token": "",
                        "last": True
                    })
                )
                
                # Add complete AI response to session
                session_manager.add_assistant_message(websocket.call_sid, full_response)
                print(f"Sent streaming response: {full_response}")
                
            elif message["type"] == "interrupt":
                print("Handling interruption.")
                
            else:
                print(f"Unknown message type received: {message['type']}")
                
    except WebSocketDisconnect:
        print("WebSocket connection closed")
        if call_sid:
            session_manager.end_session(call_sid)

@app.get("/transcription/{call_sid}")
async def get_transcription(call_sid: str):
    """Get transcription for a specific call"""
    transcription = session_manager.get_transcription(call_sid)
    if transcription:
        return transcription
    return {"error": "Call not found", "call_sid": call_sid}

@app.get("/active-calls")
async def get_active_calls():
    """Get all active and recent calls"""
    return session_manager.get_active_calls()

@app.get("/live")
async def live_transcription_page():
    """Live transcription monitoring page that auto-detects new calls"""
    return FileResponse("templates/live_monitor.html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=config.PORT)
    print(f"Server running at http://localhost:{config.PORT} and {config.ws_url}")
