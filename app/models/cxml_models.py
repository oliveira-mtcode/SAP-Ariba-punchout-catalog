"""
cXML message models for SAP Ariba Punchout integration
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class MessageType(str, Enum):
    """cXML message types"""
    PUNCHOUT_SETUP_REQUEST = "PunchOutSetupRequest"
    PUNCHOUT_SETUP_RESPONSE = "PunchOutSetupResponse"
    ORDER_MESSAGE = "OrderMessage"
    ORDER_RESPONSE = "OrderResponse"
    ERROR_RESPONSE = "ErrorResponse"


class PunchoutSetupRequest(BaseModel):
    """PunchoutSetupRequest message model"""
    message_id: str
    timestamp: datetime
    operation: str = "new"
    buyer_cookie: str
    browser_form_post: str
    supplier_setup_url: str
    return_url: str
    user_identity: Optional[str] = None
    selected_item: Optional[str] = None


class PunchoutSetupResponse(BaseModel):
    """PunchoutSetupResponse message model"""
    message_id: str
    timestamp: datetime
    status: str = "Success"
    start_page_url: str
    user_identity: Optional[str] = None


class OrderMessage(BaseModel):
    """OrderMessage for cart transfer"""
    message_id: str
    timestamp: datetime
    buyer_cookie: str
    order_request_header: Dict[str, Any]
    items: List[Dict[str, Any]]
    total_amount: float
    currency: str = "USD"


class OrderResponse(BaseModel):
    """OrderResponse from Ariba"""
    message_id: str
    timestamp: datetime
    status: str
    order_id: Optional[str] = None
    error_message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model"""
    message_id: str
    timestamp: datetime
    error_code: str
    error_message: str
    severity: str = "error"


class Product(BaseModel):
    """Product model for catalog"""
    id: str
    name: str
    description: Optional[str] = None
    price: float
    currency: str = "USD"
    category: Optional[str] = None
    supplier_part_id: str
    unit_of_measure: str = "EA"
    availability: bool = True
    image_url: Optional[str] = None
    specifications: Optional[Dict[str, Any]] = None


class CartItem(BaseModel):
    """Cart item model"""
    product: Product
    quantity: int
    unit_price: float
    total_price: float
    line_number: int


class ShoppingCart(BaseModel):
    """Shopping cart model"""
    session_id: str
    items: List[CartItem] = []
    total_amount: float = 0.0
    currency: str = "USD"
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
