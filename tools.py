import json
import time

def get_order_status(order_id : str) -> str:
    """
    Retrieves the status of a specific order.

    Args:
        order_id (str): The unique identifier for the order.

    Returns: 
        str: A JSON string describing the order status.
    """

    print(f'--- Calling Tool: get_order_status(order_id={order_id}) ---')
    time.sleep(0.5)

    #mock database
    if order_id == "ORD12345":
        response = {"order_id": order_id, "status": "Shipped", "estimated_delivery": "2025-08-10"}
    elif order_id == "ORD67890":
        response = {"order_id": order_id, "status": "Processing", "estimated_delivery": "2025-08-12"}
    else:
        response = {"order_id": order_id, "status": "Not Found", "error": "Order ID not found."}
        
    return json.dumps(response)

def process_refund(order_id: str, amount: float, reason: str) -> str:
    """
    Processes a refund for a specific order.

    Args:
        order_id (str): The order ID to be refunded.
        amount (float): The amount to refund.
        reason (str): The reason for refund.
    Returns:
        str: A JSON string confirming the refund status
    """

    print(f'--- Calling Tool: process_refund(order_id = {order_id}, amount = {amount}, reason = {reason}) ---')
    time.sleep(1)

    if amount > 500:
        response = {"refund_id":None, "status": "Failed", "reason": "Refund amount exceeds 500$ limit."}
    else:
        response = {"refund_id": "REF-ABS-123", "order_id": order_id, "status": "Success", "amount_refunded": amount}

    return json.dumps(response)

def create_discount_coupon(discount_percentage: float, user_id: str) -> str:
    """
    Creates a discount coupon for a user as a service recovery gesture.

    Args:
        discount_percentage (float): The percentage of the discount (eg. 15.0 for 15%)
        user_id (str): The user ID to associate the coupon with.
    Returns: 
        str: A JSON string containing the new coupon code.
    """

    print(f'--- Calling Tool: create_discount_coupon(discount_percentage = {discount_percentage}, user_id = {user_id}) ---')

    time.sleep(0.25)
    coupon_code = f"DISCOUNT_{int(discount_percentage)}_{user_id.upper()}"
    response = {"coupon_code":coupon_code, "discount": f"{discount_percentage}%", "status": "Created"}

    return json.dumps(response)