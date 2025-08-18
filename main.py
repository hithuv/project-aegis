import os
import json
import redis
from groq import Groq
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis.exceptions

import tools

load_dotenv()

app = FastAPI(
    title="Project Aegis",
    description="A resilient, observable, and proactive customer support AI agent.",
    version="1.0.0",
)

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL = "llama3-70b-8192"

try:
    redis_client = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), port=6379, db=0, decode_responses=True)
    redis_client.ping()
    print("--- Successfully connected to Redis ---")
except redis.exceptions.ConnectionError as e:
    print(f"--- Could not connect to Redis: {e} ---")
    redis_client = None


AVAILABLE_TOOLS = {
    "get_order_status": tools.get_order_status,
    "process_refund": tools.process_refund,
    "create_discount_coupon": tools.create_discount_coupon,
}

TOOL_DEFINITIONS = [
    {"type": "function", "function": {"name": "get_order_status", "description": "Retrieves the status of a specific order.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "The unique identifier for the order."}}, "required": ["order_id"]}}},
    {"type": "function", "function": {"name": "process_refund", "description": "Processes a refund for a specific order.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "The order ID to be refunded."}, "amount": {"type": "number", "description": "The amount to refund."}, "reason": {"type": "string", "description": "The reason for the refund."}}, "required": ["order_id", "amount", "reason"]}}},
    {"type": "function", "function": {"name": "create_discount_coupon", "description": "Creates a discount coupon for a user.", "parameters": {"type": "object", "properties": {"discount_percentage": {"type": "number", "description": "The percentage of the discount."}, "user_id": {"type": "string", "description": "The user ID for the coupon."}}, "required": ["discount_percentage", "user_id"]}}}
]

class ChatRequest(BaseModel):
    user_id: str
    message: str

@app.post("/chat")
def chat_handler(request: ChatRequest):
    """
    Main chat endpoint for Aegis
    Manages COnversation state  and agent loop
    """
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis Service Unavilable")
        #503 is Service Unavailable
    
    user_id = request.user_id
    conversation_key = f"conversation:{user_id}"

    try:
        history_json = redis_client.get(conversation_key)
        messages = json.loads(history_json) if history_json else []
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not retrieve history: {e}")
    
    if not messages:
        messages.append({
            "role": "System",
            "content": "You are Project Aegis, a helpful customer support AI. You will use the available tools to answer user questions and perform tasks. When a tool provides a result, summarize it for the user in a clear and friendly way."
        })
    
    messages.append({"role": "user", "content": request.message})

    while True:
        response = groq_client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto"
        )
        response_message = response.choices[0].message
        messages.append(response_message)

        if not response_message.tool_calls:
            break #no more tool calls, so return reponse

        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            if function_name not in AVAILABLE_TOOLS:
                raise HTTPException(status_code=501, detail=f"Tool '{function_name}' not found.") #HTTP 501 Not Implemented
            
            function_to_call = AVAILABLE_TOOLS[function_name]
            function_args = json.loads(tool_call.function.argurments)

            function_response = function_to_call(**function_args)

            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": function_response,
            })
    

    try:
        redis_client.set(conversation_key, json.dumps(messages))
        redis_client.expire(conversation_key, 86400)
    except Exception as e:
        print(f"--- Could not save history for user {user_id}: {e} ---")
    
    final_response = messages[-1]['content']
    return {"response": final_response}


@app.get("/")
def root():
    return {"status": "Project Aegis is running." }






