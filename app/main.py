"""
Main FastAPI application for SAP Ariba Punchout Catalog Integration
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, Depends, Form
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.services.cxml_handler import CXMLHandler
from app.services.catalog_service import CatalogService
from app.services.security_service import SecurityService
from app.services.logging_service import LoggingService
from app.models.cxml_models import PunchoutSetupRequest
from config import settings

# Initialize services
cxml_handler = CXMLHandler()
catalog_service = CatalogService()
security_service = SecurityService()
logging_service = LoggingService()

# Create FastAPI app
app = FastAPI(
    title="SAP Ariba Punchout Catalog",
    description="B2B eProcurement catalog integration with SAP Ariba",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Global session storage (in production, use Redis or database)
active_sessions: Dict[str, Dict[str, Any]] = {}


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Root endpoint - redirect to catalog"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/catalog", response_class=HTMLResponse)
async def catalog_browser(request: Request, session_id: Optional[str] = None):
    """Catalog browser interface"""
    if not session_id:
        session_id = f"session_{datetime.now().timestamp()}"
    
    products = catalog_service.get_all_products()
    categories = catalog_service.get_categories()
    cart = catalog_service.get_cart(session_id)
    
    return templates.TemplateResponse(
        "catalog.html", 
        {
            "request": request,
            "products": products,
            "categories": categories,
            "cart": cart,
            "session_id": session_id
        }
    )


@app.get("/api/products")
async def get_products(category: Optional[str] = None, search: Optional[str] = None):
    """Get products API endpoint"""
    try:
        if search:
            products = catalog_service.search_products(search, category)
        elif category:
            products = [p for p in catalog_service.get_all_products() if p.category == category]
        else:
            products = catalog_service.get_all_products()
        
        return {
            "products": [catalog_service.get_product_cxml_mapping(p) for p in products],
            "total": len(products)
        }
    except Exception as e:
        logging_service.log_error("get_products", str(e))
        raise HTTPException(status_code=500, detail="Error retrieving products")


@app.get("/api/cart/{session_id}")
async def get_cart(session_id: str):
    """Get cart contents"""
    try:
        cart = catalog_service.get_cart(session_id)
        if not cart:
            return {"items": [], "total_amount": 0.0, "currency": "USD"}
        
        return {
            "items": [
                {
                    "product": catalog_service.get_product_cxml_mapping(item.product),
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                    "total_price": item.total_price,
                    "line_number": item.line_number
                }
                for item in cart.items
            ],
            "total_amount": cart.total_amount,
            "currency": cart.currency
        }
    except Exception as e:
        logging_service.log_error("get_cart", str(e), session_id)
        raise HTTPException(status_code=500, detail="Error retrieving cart")


@app.post("/api/cart/{session_id}/add")
async def add_to_cart(session_id: str, product_id: str, quantity: int = 1):
    """Add product to cart"""
    try:
        success = catalog_service.add_to_cart(session_id, product_id, quantity)
        if success:
            logging_service.log_cart_operation("add", session_id, product_id, quantity)
            return {"success": True, "message": "Product added to cart"}
        else:
            return {"success": False, "message": "Product not found or unavailable"}
    except Exception as e:
        logging_service.log_error("add_to_cart", str(e), session_id)
        raise HTTPException(status_code=500, detail="Error adding product to cart")


@app.delete("/api/cart/{session_id}/remove/{product_id}")
async def remove_from_cart(session_id: str, product_id: str):
    """Remove product from cart"""
    try:
        success = catalog_service.remove_from_cart(session_id, product_id)
        if success:
            logging_service.log_cart_operation("remove", session_id, product_id)
            return {"success": True, "message": "Product removed from cart"}
        else:
            return {"success": False, "message": "Product not found in cart"}
    except Exception as e:
        logging_service.log_error("remove_from_cart", str(e), session_id)
        raise HTTPException(status_code=500, detail="Error removing product from cart")


@app.put("/api/cart/{session_id}/update")
async def update_cart_item(session_id: str, product_id: str, quantity: int):
    """Update cart item quantity"""
    try:
        success = catalog_service.update_cart_item_quantity(session_id, product_id, quantity)
        if success:
            logging_service.log_cart_operation("update", session_id, product_id, quantity)
            return {"success": True, "message": "Cart updated"}
        else:
            return {"success": False, "message": "Product not found in cart"}
    except Exception as e:
        logging_service.log_error("update_cart_item", str(e), session_id)
        raise HTTPException(status_code=500, detail="Error updating cart")


@app.post("/cxml/punchout-setup")
async def punchout_setup(request: Request):
    """Handle PunchoutSetupRequest from Ariba"""
    try:
        # Get raw XML content
        xml_content = await request.body()
        xml_str = xml_content.decode('utf-8')
        
        # Log incoming request
        logging_service.log_cxml_message("PunchoutSetupRequest", "inbound", xml_str)
        
        # Parse the request
        punchout_request = cxml_handler.parse_punchout_setup_request(xml_str)
        
        # Log request details
        logging_service.log_punchout_setup_request(
            punchout_request.dict(), 
            punchout_request.buyer_cookie
        )
        
        # Store session information
        session_id = punchout_request.buyer_cookie
        active_sessions[session_id] = {
            "buyer_cookie": punchout_request.buyer_cookie,
            "return_url": punchout_request.return_url,
            "user_identity": punchout_request.user_identity,
            "created_at": datetime.now()
        }
        
        # Create shopping cart for this session
        catalog_service.create_cart(session_id)
        
        # Generate response
        start_page_url = f"{request.base_url}catalog?session_id={session_id}"
        response_xml = cxml_handler.generate_punchout_setup_response(
            punchout_request, 
            start_page_url
        )
        
        # Log response
        logging_service.log_punchout_setup_response(
            {
                "status": "Success",
                "start_page_url": start_page_url
            },
            session_id
        )
        
        logging_service.log_cxml_message("PunchoutSetupResponse", "outbound", response_xml, session_id)
        
        return Response(
            content=response_xml,
            media_type="application/xml",
            headers={"Content-Type": "application/xml; charset=utf-8"}
        )
        
    except Exception as e:
        logging_service.log_error("punchout_setup", str(e))
        
        # Generate error response
        error_xml = cxml_handler.generate_error_response(
            "500", 
            f"Internal server error: {str(e)}"
        )
        
        return Response(
            content=error_xml,
            media_type="application/xml",
            status_code=500
        )


@app.post("/cxml/order-return")
async def order_return(request: Request, session_id: str = Form(...)):
    """Handle order return from catalog"""
    try:
        # Get cart data
        cart_data = catalog_service.transform_cart_to_cxml_data(session_id)
        if not cart_data:
            raise HTTPException(status_code=404, detail="Cart not found")
        
        # Generate OrderMessage
        order_xml = cxml_handler.generate_order_message(cart_data, session_id)
        
        # Log order message
        logging_service.log_order_message(cart_data, session_id)
        logging_service.log_cxml_message("OrderMessage", "outbound", order_xml, session_id)
        
        # In production, this would be sent to Ariba
        # For now, we'll return the XML for testing
        return Response(
            content=order_xml,
            media_type="application/xml",
            headers={"Content-Type": "application/xml; charset=utf-8"}
        )
        
    except Exception as e:
        logging_service.log_error("order_return", str(e), session_id)
        
        error_xml = cxml_handler.generate_error_response(
            "500", 
            f"Error processing order: {str(e)}"
        )
        
        return Response(
            content=error_xml,
            media_type="application/xml",
            status_code=500
        )


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/api/logs/summary")
async def get_log_summary():
    """Get log summary"""
    try:
        summary = logging_service.get_log_summary()
        return summary
    except Exception as e:
        logging_service.log_error("get_log_summary", str(e))
        raise HTTPException(status_code=500, detail="Error retrieving log summary")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        ssl_keyfile=settings.ssl_key_path,
        ssl_certfile=settings.ssl_cert_path
    )



