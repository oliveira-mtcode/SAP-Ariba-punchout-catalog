"""
Tests for cXML message handling
"""
import pytest
from datetime import datetime
from app.services.cxml_handler import CXMLHandler
from app.models.cxml_models import PunchoutSetupRequest


class TestCXMLHandler:
    """Test cases for CXMLHandler"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.handler = CXMLHandler()
    
    def test_parse_punchout_setup_request(self):
        """Test parsing PunchoutSetupRequest"""
        xml_content = """
        <?xml version="1.0" encoding="UTF-8"?>
        <cXML version="1.2.14" payloadID="test-payload" timestamp="2024-01-01T12:00:00Z">
            <Header>
                <From>
                    <Credential domain="NetworkId">buyer</Credential>
                </From>
                <To>
                    <Credential domain="NetworkId">supplier</Credential>
                </To>
                <Sender>
                    <Credential domain="NetworkId">buyer</Credential>
                </Sender>
                <MessageID>test-message-123</MessageID>
                <Timestamp>2024-01-01T12:00:00Z</Timestamp>
            </Header>
            <Request>
                <PunchOutSetupRequest operation="new">
                    <BuyerCookie>test-buyer-cookie</BuyerCookie>
                    <BrowserFormPost>https://ariba.example.com/form</BrowserFormPost>
                    <SupplierSetupURL>https://supplier.example.com/setup</SupplierSetupURL>
                    <ReturnURL>https://ariba.example.com/return</ReturnURL>
                    <UserIdentity>test-user</UserIdentity>
                </PunchOutSetupRequest>
            </Request>
        </cXML>
        """
        
        request = self.handler.parse_punchout_setup_request(xml_content)
        
        assert request.message_id == "test-message-123"
        assert request.operation == "new"
        assert request.buyer_cookie == "test-buyer-cookie"
        assert request.browser_form_post == "https://ariba.example.com/form"
        assert request.supplier_setup_url == "https://supplier.example.com/setup"
        assert request.return_url == "https://ariba.example.com/return"
        assert request.user_identity == "test-user"
    
    def test_generate_punchout_setup_response(self):
        """Test generating PunchoutSetupResponse"""
        request = PunchoutSetupRequest(
            message_id="test-123",
            timestamp=datetime.now(),
            operation="new",
            buyer_cookie="test-cookie",
            browser_form_post="https://ariba.example.com/form",
            supplier_setup_url="https://supplier.example.com/setup",
            return_url="https://ariba.example.com/return"
        )
        
        start_page_url = "https://catalog.example.com"
        response_xml = self.handler.generate_punchout_setup_response(request, start_page_url)
        
        assert "cXML" in response_xml
        assert "PunchOutSetupResponse" in response_xml
        assert start_page_url in response_xml
        assert request.buyer_cookie in response_xml
    
    def test_generate_order_message(self):
        """Test generating OrderMessage"""
        cart_data = {
            "order_id": "ORDER-123",
            "items": [
                {
                    "product_id": "PROD001",
                    "supplier_part_id": "PART-001",
                    "description": "Test Product",
                    "quantity": 2,
                    "unit_price": 100.0,
                    "line_number": 1
                }
            ],
            "total_amount": 200.0,
            "currency": "USD"
        }
        
        buyer_cookie = "test-cookie"
        order_xml = self.handler.generate_order_message(cart_data, buyer_cookie)
        
        assert "cXML" in order_xml
        assert "OrderMessage" in order_xml
        assert "ORDER-123" in order_xml
        assert "PROD001" in order_xml
    
    def test_generate_error_response(self):
        """Test generating error response"""
        error_code = "500"
        error_message = "Internal server error"
        
        error_xml = self.handler.generate_error_response(error_code, error_message)
        
        assert "cXML" in error_xml
        assert "Response" in error_xml
        assert error_code in error_xml
        assert error_message in error_xml
    
    def test_validate_cxml(self):
        """Test cXML validation"""
        valid_xml = """
        <?xml version="1.0" encoding="UTF-8"?>
        <cXML version="1.2.14">
            <Header></Header>
            <Request></Request>
        </cXML>
        """
        
        invalid_xml = "<invalid>xml</invalid>"
        
        assert self.handler.validate_cxml(valid_xml) == True
        assert self.handler.validate_cxml(invalid_xml) == False
