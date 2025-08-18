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




