"""
cXML message handling service for SAP Ariba integration
"""
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional
from datetime import datetime
import logging
from lxml import etree

from app.models.cxml_models import (
    PunchoutSetupRequest, PunchoutSetupResponse, 
    OrderMessage, OrderResponse, ErrorResponse,
    MessageType
)

logger = logging.getLogger(__name__)


class CXMLHandler:
    """Handles cXML message parsing and generation"""
    
    def __init__(self):
        self.namespaces = {
            'cxml': 'http://xml.cxml.org/schemas/cXML/1.2.14',
            'xsi': 'http://www.w3.org/2001/XMLSchema-instance'
        }
    
    def parse_punchout_setup_request(self, xml_content: str) -> PunchoutSetupRequest:
        """Parse PunchoutSetupRequest from cXML"""
        try:
            root = etree.fromstring(xml_content.encode())
            
            # Extract message ID and timestamp
            header = root.find('.//cxml:Header', self.namespaces)
            message_id = header.find('cxml:MessageID', self.namespaces).text
            timestamp_str = header.find('cxml:Timestamp', self.namespaces).text
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            
            # Extract request details
            request = root.find('.//cxml:PunchOutSetupRequest', self.namespaces)
            operation = request.get('operation', 'new')
            buyer_cookie = request.find('cxml:BuyerCookie', self.namespaces).text
            browser_form_post = request.find('cxml:BrowserFormPost', self.namespaces).text
            supplier_setup_url = request.find('cxml:SupplierSetupURL', self.namespaces).text
            return_url = request.find('cxml:ReturnURL', self.namespaces).text
            
            # Optional fields
            user_identity = None
            user_identity_elem = request.find('cxml:UserIdentity', self.namespaces)
            if user_identity_elem is not None:
                user_identity = user_identity_elem.text
            
            selected_item = None
            selected_item_elem = request.find('cxml:SelectedItem', self.namespaces)
            if selected_item_elem is not None:
                selected_item = selected_item_elem.text
            
            return PunchoutSetupRequest(
                message_id=message_id,
                timestamp=timestamp,
                operation=operation,
                buyer_cookie=buyer_cookie,
                browser_form_post=browser_form_post,
                supplier_setup_url=supplier_setup_url,
                return_url=return_url,
                user_identity=user_identity,
                selected_item=selected_item
            )
            
        except Exception as e:
            logger.error(f"Error parsing PunchoutSetupRequest: {e}")
            raise ValueError(f"Invalid cXML PunchoutSetupRequest: {e}")
    
    def generate_punchout_setup_response(self, request: PunchoutSetupRequest, 
                                       start_page_url: str) -> str:
        """Generate PunchoutSetupResponse cXML"""
        try:
            # Create root element
            root = etree.Element("cXML", version="1.2.14")
            root.set("payloadID", f"punchout-{datetime.now().timestamp()}")
            root.set("timestamp", datetime.now().isoformat() + "Z")
            
            # Header
            header = etree.SubElement(root, "Header")
            from_elem = etree.SubElement(header, "From")
            credential = etree.SubElement(from_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            to_elem = etree.SubElement(header, "To")
            credential = etree.SubElement(to_elem, "Credential", domain="NetworkId")
            credential.text = "buyer"
            
            sender_elem = etree.SubElement(header, "Sender")
            credential = etree.SubElement(sender_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            # Response
            response = etree.SubElement(root, "Response")
            response.set("status", "Success")
            
            punchout_setup_response = etree.SubElement(response, "PunchOutSetupResponse")
            punchout_setup_response.set("operation", request.operation)
            punchout_setup_response.set("buyerCookie", request.buyer_cookie)
            
            start_page = etree.SubElement(punchout_setup_response, "StartPage")
            start_page.text = start_page_url
            
            return etree.tostring(root, encoding='unicode', pretty_print=True)
            
        except Exception as e:
            logger.error(f"Error generating PunchoutSetupResponse: {e}")
            raise ValueError(f"Error generating response: {e}")
    
    def generate_order_message(self, cart_data: Dict[str, Any], 
                             buyer_cookie: str) -> str:
        """Generate OrderMessage cXML for cart transfer"""
        try:
            root = etree.Element("cXML", version="1.2.14")
            root.set("payloadID", f"order-{datetime.now().timestamp()}")
            root.set("timestamp", datetime.now().isoformat() + "Z")
            
            # Header
            header = etree.SubElement(root, "Header")
            from_elem = etree.SubElement(header, "From")
            credential = etree.SubElement(from_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            to_elem = etree.SubElement(header, "To")
            credential = etree.SubElement(to_elem, "Credential", domain="NetworkId")
            credential.text = "buyer"
            
            sender_elem = etree.SubElement(header, "Sender")
            credential = etree.SubElement(sender_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            # Request
            request = etree.SubElement(root, "Request")
            request.set("deploymentMode", "production")
            
            order_message = etree.SubElement(request, "OrderMessage")
            order_message.set("orderID", cart_data.get('order_id', ''))
            order_message.set("orderDate", datetime.now().isoformat() + "Z")
            
            # OrderRequestHeader
            order_request_header = etree.SubElement(order_message, "OrderRequestHeader")
            order_request_header.set("orderID", cart_data.get('order_id', ''))
            order_request_header.set("orderDate", datetime.now().isoformat() + "Z")
            order_request_header.set("type", "new")
            
            # Total
            total = etree.SubElement(order_request_header, "Total")
            money = etree.SubElement(total, "Money")
            money.set("currency", cart_data.get('currency', 'USD'))
            money.text = str(cart_data.get('total_amount', 0.0))
            
            # Items
            for item in cart_data.get('items', []):
                item_out = etree.SubElement(order_message, "ItemOut")
                item_out.set("lineNumber", str(item.get('line_number', 1)))
                item_out.set("quantity", str(item.get('quantity', 1)))
                
                item_id = etree.SubElement(item_out, "ItemID")
                supplier_part_id = etree.SubElement(item_id, "SupplierPartID")
                supplier_part_id.text = item.get('product_id', '')
                
                item_detail = etree.SubElement(item_out, "ItemDetail")
                unit_price = etree.SubElement(item_detail, "UnitPrice")
                money = etree.SubElement(unit_price, "Money")
                money.set("currency", cart_data.get('currency', 'USD'))
                money.text = str(item.get('unit_price', 0.0))
                
                description = etree.SubElement(item_detail, "Description")
                description.set("xml:lang", "en")
                description.text = item.get('description', '')
            
            return etree.tostring(root, encoding='unicode', pretty_print=True)
            
        except Exception as e:
            logger.error(f"Error generating OrderMessage: {e}")
            raise ValueError(f"Error generating order message: {e}")
    
    def generate_error_response(self, error_code: str, error_message: str) -> str:
        """Generate error response cXML"""
        try:
            root = etree.Element("cXML", version="1.2.14")
            root.set("payloadID", f"error-{datetime.now().timestamp()}")
            root.set("timestamp", datetime.now().isoformat() + "Z")
            
            # Header
            header = etree.SubElement(root, "Header")
            from_elem = etree.SubElement(header, "From")
            credential = etree.SubElement(from_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            to_elem = etree.SubElement(header, "To")
            credential = etree.SubElement(to_elem, "Credential", domain="NetworkId")
            credential.text = "buyer"
            
            sender_elem = etree.SubElement(header, "Sender")
            credential = etree.SubElement(sender_elem, "Credential", domain="NetworkId")
            credential.text = "supplier"
            
            # Response
            response = etree.SubElement(root, "Response")
            response.set("status", "Error")
            
            status = etree.SubElement(response, "Status")
            status.set("code", error_code)
            status.set("text", error_message)
            
            return etree.tostring(root, encoding='unicode', pretty_print=True)
            
        except Exception as e:
            logger.error(f"Error generating error response: {e}")
            raise ValueError(f"Error generating error response: {e}")
    
    def validate_cxml(self, xml_content: str) -> bool:
        """Validate cXML structure"""
        try:
            etree.fromstring(xml_content.encode())
            return True
        except etree.XMLSyntaxError as e:
            logger.error(f"Invalid XML syntax: {e}")
            return False
        except Exception as e:
            logger.error(f"XML validation error: {e}")
            return False
