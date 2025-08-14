import os
import json
from groq import Groq
from dotenv import load_dotenv

import tools

def run_coversation():

    load_dotenv()
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    model = "llama3-70b-8192"

    available_tools = {
        "get_order_status": tools.get_order_status,
        "process_refund": tools.process_refund,
        "create_discount_coupon": tools.create_discount_coupon
    }

    messages = [
        {
            "role": "system",
            "content": "You are Project Aegis, a helpful customer support AI. You will use the available tools to answer user questions and perform tasks. When a tool provides a result, summarize it for the user in a clear and friendly way."
        }
    ]

    print("--- Project Aegis Initialized ---")
    print("Ask me about an order (e.g. ORD12345) or a refund.")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ['exit', 'quit']:
            print("--- Aegis Shutting Down ---")
            break;

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model = model,
            messages = messages,
            tools=[
                {"type": "function", "function": {"name": "get_order_status", "description": "Retrieves the status of a specific order.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "The unique identifier for the order."}}, "required": ["order_id"]}}},
                {"type": "function", "function": {"name": "process_refund", "description": "Processes a refund for a specific order.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "The order ID to be refunded."}, "amount": {"type": "number", "description": "The amount to refund."}, "reason": {"type": "string", "description": "The reason for the refund."}}, "required": ["order_id", "amount", "reason"]}}},
                {"type": "function", "function": {"name": "create_discount_coupon", "description": "Creates a discount coupon for a user.", "parameters": {"type": "object", "properties": {"discount_percentage": {"type": "number", "description": "The percentage of the discount."}, "user_id": {"type": "string", "description": "The user ID for the coupon."}}, "required": ["discount_percentage", "user_id"]}}}
            ],
            tool_choice="auto"
        )

        response_message = response.choices[0].message
        messages.append(response_message)

        #Tool Execution
        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_to_call = available_tools[function_name]
                function_args = json.loads(tool_call.function.arguments)

                function_response = function_to_call(**function_args)

                messages.append(
                    {
                        "tool_call_id":tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": function_response,
                    }
                )
            
            final_response = client.chat.completions.create(
                model = model,
                messages=messages
            )

            print("Aegis: ", final_response.choices[0].message.content)
            messages.append(final_response.choices[0].message)
        else:
            print("Aegis: ", response_message.content)
    

if __name__ == "__main__":
    run_coversation()
