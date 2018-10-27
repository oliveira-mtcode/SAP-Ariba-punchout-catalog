"""
Security service for HTTPS communication and authentication
"""
import ssl
import logging
import hashlib
import hmac
import base64
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import requests
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from jose import JWTError, jwt
from config import settings

logger = logging.getLogger(__name__)


class SecurityService:
    """Service for handling security, authentication, and secure communication"""
    
    def __init__(self):
        self.shared_secret = settings.ariba_shared_secret
        self.secret_key = settings.secret_key
        self.algorithm = settings.algorithm
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    def generate_hmac_signature(self, message: str, secret: str) -> str:
        """Generate HMAC signature for message authentication"""
        signature = hmac.new(
            secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(signature).decode('utf-8')
    
    def verify_hmac_signature(self, message: str, signature: str, secret: str) -> bool:
        """Verify HMAC signature"""
        expected_signature = self.generate_hmac_signature(message, secret)
        return hmac.compare_digest(signature, expected_signature)
    
    def create_ssl_context(self) -> ssl.SSLContext:
        """Create SSL context for secure communication"""
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        
        # Load custom CA certificate if provided
        if settings.ca_cert_path:
            try:
                context.load_verify_locations(settings.ca_cert_path)
            except Exception as e:
                logger.warning(f"Could not load CA certificate: {e}")
        
        # Set minimum TLS version
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        
        # Disable weak ciphers
        context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
        
        return context
    
    def create_server_ssl_context(self) -> ssl.SSLContext:
        """Create SSL context for server"""
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        
        if settings.ssl_cert_path and settings.ssl_key_path:
            try:
                context.load_cert_chain(settings.ssl_cert_path, settings.ssl_key_path)
            except Exception as e:
                logger.error(f"Could not load SSL certificate: {e}")
                raise
        
        return context
    
    def validate_ariba_credentials(self, username: str, password: str) -> bool:
        """Validate Ariba credentials"""
        # In production, this would validate against Ariba's authentication system
        return (username == settings.ariba_username and 
                password == settings.ariba_password)
    
    def create_secure_session(self, session_data: Dict[str, Any]) -> str:
        """Create secure session token"""
        session_token = self.create_access_token(session_data)
        return session_token
    
    def validate_session(self, session_token: str) -> Optional[Dict[str, Any]]:
        """Validate session token"""
        return self.verify_token(session_token)
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data (placeholder implementation)"""
        # In production, use proper encryption like AES
        return base64.b64encode(data.encode()).decode()
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data (placeholder implementation)"""
        # In production, use proper decryption
        return base64.b64decode(encrypted_data.encode()).decode()
    
    def create_mutual_tls_context(self) -> ssl.SSLContext:
        """Create mutual TLS context for client authentication"""
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        
        # Load client certificate and key
        if settings.ssl_cert_path and settings.ssl_key_path:
            try:
                context.load_cert_chain(settings.ssl_cert_path, settings.ssl_key_path)
            except Exception as e:
                logger.error(f"Could not load client certificate: {e}")
                raise
        
        # Load CA certificate for server verification
        if settings.ca_cert_path:
            try:
                context.load_verify_locations(settings.ca_cert_path)
            except Exception as e:
                logger.warning(f"Could not load CA certificate: {e}")
        
        return context
    
    def send_secure_request(self, url: str, data: str, headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """Send secure HTTPS request with proper SSL context"""
        ssl_context = self.create_ssl_context()
        
        default_headers = {
            'Content-Type': 'application/xml',
            'User-Agent': 'SAP-Ariba-Punchout/1.0'
        }
        
        if headers:
            default_headers.update(headers)
        
        try:
            response = requests.post(
                url,
                data=data,
                headers=default_headers,
                verify=True,
                timeout=30
            )
            return response
        except requests.exceptions.SSLError as e:
            logger.error(f"SSL error in secure request: {e}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            raise
    
    def validate_cxml_signature(self, xml_content: str, signature: str) -> bool:
        """Validate cXML message signature"""
        return self.verify_hmac_signature(xml_content, signature, self.shared_secret)
    
    def sign_cxml_message(self, xml_content: str) -> str:
        """Sign cXML message with HMAC"""
        return self.generate_hmac_signature(xml_content, self.shared_secret)
