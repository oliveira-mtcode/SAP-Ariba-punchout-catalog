"""
Tests for catalog service
"""
import pytest
from app.services.catalog_service import CatalogService
from app.models.cxml_models import Product


class TestCatalogService:
    """Test cases for CatalogService"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = CatalogService()
    
    def test_get_all_products(self):
        """Test getting all products"""
        products = self.service.get_all_products()
        assert len(products) > 0
        assert all(isinstance(p, Product) for p in products)
    
    def test_get_product_by_id(self):
        """Test getting product by ID"""
        product = self.service.get_product_by_id("PROD001")
        assert product is not None
        assert product.id == "PROD001"
        
        # Test non-existent product
        product = self.service.get_product_by_id("NONEXISTENT")
        assert product is None
    
    def test_search_products(self):
        """Test product search"""
        # Search by name
        results = self.service.search_products("chair")
        assert len(results) > 0
        assert any("chair" in p.name.lower() for p in results)
        
        # Search by category
        results = self.service.search_products("", "Furniture")
        assert len(results) > 0
        assert all(p.category == "Furniture" for p in results)
        
        # Search with no results
        results = self.service.search_products("nonexistent")
        assert len(results) == 0
    
    def test_get_categories(self):
        """Test getting categories"""
        categories = self.service.get_categories()
        assert len(categories) > 0
        assert "Furniture" in categories
        assert "Electronics" in categories
    
    def test_cart_operations(self):
        """Test cart operations"""
        session_id = "test-session"
        
        # Create cart
        cart = self.service.create_cart(session_id)
        assert cart.session_id == session_id
        assert len(cart.items) == 0
        
        # Add product to cart
        success = self.service.add_to_cart(session_id, "PROD001", 2)
        assert success == True
        
        cart = self.service.get_cart(session_id)
        assert len(cart.items) == 1
        assert cart.items[0].product.id == "PROD001"
        assert cart.items[0].quantity == 2
        
        # Update quantity
        success = self.service.update_cart_item_quantity(session_id, "PROD001", 3)
        assert success == True
        
        cart = self.service.get_cart(session_id)
        assert cart.items[0].quantity == 3
        
        # Remove from cart
        success = self.service.remove_from_cart(session_id, "PROD001")
        assert success == True
        
        cart = self.service.get_cart(session_id)
        assert len(cart.items) == 0
    
    def test_transform_cart_to_cxml_data(self):
        """Test cart transformation to cXML data"""
        session_id = "test-session"
        
        # Add items to cart
        self.service.add_to_cart(session_id, "PROD001", 2)
        self.service.add_to_cart(session_id, "PROD002", 1)
        
        cxml_data = self.service.transform_cart_to_cxml_data(session_id)
        
        assert "order_id" in cxml_data
        assert "items" in cxml_data
        assert "total_amount" in cxml_data
        assert "currency" in cxml_data
        assert len(cxml_data["items"]) == 2
        assert cxml_data["total_amount"] > 0
    
    def test_get_product_cxml_mapping(self):
        """Test product cXML mapping"""
        product = self.service.get_product_by_id("PROD001")
        mapping = self.service.get_product_cxml_mapping(product)
        
        assert "id" in mapping
        assert "name" in mapping
        assert "price" in mapping
        assert "supplier_part_id" in mapping
        assert mapping["id"] == product.id



