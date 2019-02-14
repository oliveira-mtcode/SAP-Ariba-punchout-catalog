"""
Catalog service for product data mapping and transformation
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

from app.models.cxml_models import Product, CartItem, ShoppingCart

logger = logging.getLogger(__name__)


class CatalogService:
    """Service for catalog data mapping and transformation"""
    
    def __init__(self):
        # Sample product catalog - in production, this would come from a database
        self.products = self._initialize_sample_products()
        self.carts: Dict[str, ShoppingCart] = {}
    
    def _initialize_sample_products(self) -> List[Product]:
        """Initialize sample product catalog"""
        return [
            Product(
                id="PROD001",
                name="Office Chair - Ergonomic",
                description="High-quality ergonomic office chair with lumbar support",
                price=299.99,
                currency="USD",
                category="Furniture",
                supplier_part_id="CHAIR-ERG-001",
                unit_of_measure="EA",
                availability=True,
                image_url="https://example.com/images/chair.jpg",
                specifications={
                    "material": "Mesh and Steel",
                    "weight_capacity": "300 lbs",
                    "warranty": "5 years"
                }
            ),
            Product(
                id="PROD002",
                name="Wireless Mouse",
                description="Bluetooth wireless mouse with precision tracking",
                price=49.99,
                currency="USD",
                category="Electronics",
                supplier_part_id="MOUSE-WL-002",
                unit_of_measure="EA",
                availability=True,
                image_url="https://example.com/images/mouse.jpg",
                specifications={
                    "connectivity": "Bluetooth 5.0",
                    "battery_life": "12 months",
                    "dpi": "1600"
                }
            ),
            Product(
                id="PROD003",
                name="Desk Lamp - LED",
                description="Adjustable LED desk lamp with USB charging port",
                price=79.99,
                currency="USD",
                category="Lighting",
                supplier_part_id="LAMP-LED-003",
                unit_of_measure="EA",
                availability=True,
                image_url="https://example.com/images/lamp.jpg",
                specifications={
                    "brightness": "3000K",
                    "usb_port": True,
                    "adjustable": True
                }
            ),
            Product(
                id="PROD004",
                name="Notebook Set",
                description="Set of 5 professional notebooks",
                price=24.99,
                currency="USD",
                category="Office Supplies",
                supplier_part_id="NOTEBOOK-SET-004",
                unit_of_measure="SET",
                availability=True,
                image_url="https://example.com/images/notebooks.jpg",
                specifications={
                    "pages": "200 per notebook",
                    "paper_type": "College ruled",
                    "binding": "Spiral"
                }
            ),
            Product(
                id="PROD005",
                name="Monitor Stand - Adjustable",
                description="Height-adjustable monitor stand with cable management",
                price=129.99,
                currency="USD",
                category="Furniture",
                supplier_part_id="STAND-MON-005",
                unit_of_measure="EA",
                availability=True,
                image_url="https://example.com/images/stand.jpg",
                specifications={
                    "max_weight": "25 lbs",
                    "height_range": "4-12 inches",
                    "material": "Aluminum"
                }
            )
        ]
    
    def get_all_products(self) -> List[Product]:
        """Get all available products"""
        return [p for p in self.products if p.availability]
    
    def get_product_by_id(self, product_id: str) -> Optional[Product]:
        """Get product by ID"""
        for product in self.products:
            if product.id == product_id and product.availability:
                return product
        return None
    
    def search_products(self, query: str, category: Optional[str] = None) -> List[Product]:
        """Search products by name, description, or category"""
        results = []
        query_lower = query.lower()
        
        for product in self.products:
            if not product.availability:
                continue
                
            if category and product.category != category:
                continue
                
            if (query_lower in product.name.lower() or 
                query_lower in (product.description or "").lower()):
                results.append(product)
        
        return results
    
    def get_categories(self) -> List[str]:
        """Get all product categories"""
        categories = set()
        for product in self.products:
            if product.category:
                categories.add(product.category)
        return sorted(list(categories))
    
    def create_cart(self, session_id: str) -> ShoppingCart:
        """Create a new shopping cart"""
        cart = ShoppingCart(session_id=session_id)
        self.carts[session_id] = cart
        return cart
    
    def get_cart(self, session_id: str) -> Optional[ShoppingCart]:
        """Get shopping cart by session ID"""
        return self.carts.get(session_id)
    
    def add_to_cart(self, session_id: str, product_id: str, quantity: int = 1) -> bool:
        """Add product to cart"""
        cart = self.get_cart(session_id)
        if not cart:
            cart = self.create_cart(session_id)
        
        product = self.get_product_by_id(product_id)
        if not product:
            return False
        
        # Check if item already exists in cart
        for item in cart.items:
            if item.product.id == product_id:
                item.quantity += quantity
                item.total_price = item.quantity * item.unit_price
                self._update_cart_totals(cart)
                return True
        
        # Add new item to cart
        line_number = len(cart.items) + 1
        cart_item = CartItem(
            product=product,
            quantity=quantity,
            unit_price=product.price,
            total_price=product.price * quantity,
            line_number=line_number
        )
        
        cart.items.append(cart_item)
        self._update_cart_totals(cart)
        return True
    
    def remove_from_cart(self, session_id: str, product_id: str) -> bool:
        """Remove product from cart"""
        cart = self.get_cart(session_id)
        if not cart:
            return False
        
        cart.items = [item for item in cart.items if item.product.id != product_id]
        self._update_cart_totals(cart)
        return True
    
    def update_cart_item_quantity(self, session_id: str, product_id: str, quantity: int) -> bool:
        """Update cart item quantity"""
        cart = self.get_cart(session_id)
        if not cart:
            return False
        
        for item in cart.items:
            if item.product.id == product_id:
                if quantity <= 0:
                    return self.remove_from_cart(session_id, product_id)
                else:
                    item.quantity = quantity
                    item.total_price = item.quantity * item.unit_price
                    self._update_cart_totals(cart)
                    return True
        
        return False
    
    def clear_cart(self, session_id: str) -> bool:
        """Clear all items from cart"""
        cart = self.get_cart(session_id)
        if not cart:
            return False
        
        cart.items = []
        self._update_cart_totals(cart)
        return True
    
    def _update_cart_totals(self, cart: ShoppingCart):
        """Update cart totals"""
        cart.total_amount = sum(item.total_price for item in cart.items)
        cart.updated_at = datetime.now()
    
    def transform_cart_to_cxml_data(self, session_id: str) -> Dict[str, Any]:
        """Transform cart data to cXML-compatible format"""
        cart = self.get_cart(session_id)
        if not cart:
            return {}
        
        items = []
        for item in cart.items:
            items.append({
                'product_id': item.product.id,
                'supplier_part_id': item.product.supplier_part_id,
                'description': item.product.name,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'line_number': item.line_number
            })
        
        return {
            'order_id': f"ORDER-{session_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'items': items,
            'total_amount': cart.total_amount,
            'currency': cart.currency,
            'session_id': session_id
        }
    
    def get_product_cxml_mapping(self, product: Product) -> Dict[str, Any]:
        """Get cXML-compatible product mapping"""
        return {
            'id': product.id,
            'name': product.name,
            'description': product.description or product.name,
            'price': product.price,
            'currency': product.currency,
            'category': product.category,
            'supplier_part_id': product.supplier_part_id,
            'unit_of_measure': product.unit_of_measure,
            'availability': product.availability,
            'image_url': product.image_url,
            'specifications': product.specifications or {}
        }



