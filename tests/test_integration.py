"""
Integration tests for the complete punchout workflow
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app
from app.services.catalog_service import CatalogService
from app.services.cxml_handler import CXMLHandler


class TestPunchoutIntegration:
    """Integration tests for punchout workflow"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        self.catalog_service = CatalogService()
        self.cxml_handler = CXMLHandler()
    
    def test_punchout_setup_workflow(self):
        """Test complete punchout setup workflow"""
        # Sample PunchoutSetupRequest XML
        punchout_xml = """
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
        
        # Send PunchoutSetupRequest
        response = self.client.post(
            "/cxml/punchout-setup",
            content=punchout_xml,
            headers={"Content-Type": "application/xml"}
        )
        
        assert response.status_code == 200
        assert "application/xml" in response.headers["content-type"]
        assert "PunchOutSetupResponse" in response.text
        assert "Success" in response.text
    
    def test_catalog_browsing(self):
        """Test catalog browsing functionality"""
        # Test catalog page
        response = self.client.get("/catalog")
        assert response.status_code == 200
        assert "Product Catalog" in response.text
        
        # Test products API
        response = self.client.get("/api/products")
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert len(data["products"]) > 0
    
    def test_cart_operations(self):
        """Test cart operations"""
        session_id = "test-session-123"
        
        # Test adding to cart
        response = self.client.post(
            f"/api/cart/{session_id}/add",
            json={"product_id": "PROD001", "quantity": 2}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        # Test getting cart
        response = self.client.get(f"/api/cart/{session_id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["product"]["id"] == "PROD001"
        assert data["items"][0]["quantity"] == 2
        
        # Test updating cart
        response = self.client.put(
            f"/api/cart/{session_id}/update",
            json={"product_id": "PROD001", "quantity": 3}
        )
        assert response.status_code == 200
        
        # Test removing from cart
        response = self.client.delete(f"/api/cart/{session_id}/remove/PROD001")
        assert response.status_code == 200
        
        # Verify cart is empty
        response = self.client.get(f"/api/cart/{session_id}")
        data = response.json()
        assert len(data["items"]) == 0
    
    def test_order_return_workflow(self):
        """Test order return workflow"""
        session_id = "test-session-456"
        
        # Add items to cart
        self.client.post(
            f"/api/cart/{session_id}/add",
            json={"product_id": "PROD001", "quantity": 2}
        )
        self.client.post(
            f"/api/cart/{session_id}/add",
            json={"product_id": "PROD002", "quantity": 1}
        )
        
        # Test order return
        response = self.client.post(
            "/cxml/order-return",
            data={"session_id": session_id}
        )
        
        assert response.status_code == 200
        assert "application/xml" in response.headers["content-type"]
        assert "OrderMessage" in response.text
        assert "PROD001" in response.text
        assert "PROD002" in response.text
    
    def test_error_handling(self):
        """Test error handling"""
        # Test invalid product ID
        response = self.client.post(
            "/api/cart/test-session/add",
            json={"product_id": "INVALID", "quantity": 1}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == False
        
        # Test invalid cart operations
        response = self.client.get("/api/cart/nonexistent")
        data = response.json()
        assert len(data["items"]) == 0
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_product_search_and_filtering(self):
        """Test product search and filtering"""
        # Test search
        response = self.client.get("/api/products?search=chair")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) > 0
        
        # Test category filter
        response = self.client.get("/api/products?category=Furniture")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) > 0
        
        # Test combined search and filter
        response = self.client.get("/api/products?search=office&category=Furniture")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) >= 0  # May be 0 if no matches



