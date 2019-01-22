# SAP Ariba Punchout Catalog Integration

A comprehensive Python-based application for implementing B2B eProcurement catalog integration between SAP Ariba and third-party vendor eCommerce sites, with full cXML standard compliance.

## 🚀 Overview

This application provides a complete solution for SAP Ariba Punchout catalog integration, enabling seamless B2B procurement workflows. It handles the entire punchout lifecycle from initial setup requests to final order processing, with robust security, logging, and error handling.

## ✨ Key Features

- **🔐 Secure Communication**: HTTPS with mutual TLS authentication and HMAC message signing
- **📋 cXML Compliance**: Full support for PunchoutSetupRequest/Response and OrderMessage standards
- **🛒 Real-time Cart Transfer**: Seamless cart synchronization between catalog and Ariba
- **📊 Comprehensive Logging**: Detailed audit trail of all cXML message exchanges
- **🎨 Modern UI**: Responsive catalog browser with real-time cart management
- **🧪 Extensive Testing**: Complete test suite with workflow simulation
- **⚡ High Performance**: Optimized for enterprise-scale operations

## 🏗️ Architecture

```
┌─────────────────┐    cXML Messages    ┌─────────────────┐
│   SAP Ariba     │◄────────────────────►│  Punchout App   │
│                 │                      │                 │
│ • PunchoutSetup │                      │ • cXML Handler │
│ • OrderMessage  │                      │ • Catalog Svc  │
│ • Authentication│                      │ • Security Svc │
└─────────────────┘                      └─────────────────┘
                                                │
                                                ▼
                                         ┌─────────────────┐
                                         │   Web Browser   │
                                         │                 │
                                         │ • Product Browse│
                                         │ • Cart Mgmt     │
                                         │ • Order Return  │
                                         └─────────────────┘
```

## 🔄 Workflow Overview

### 1. Punchout Initiation
```
SAP Ariba → PunchoutSetupRequest → Your Application
```

### 2. User Experience
```
User → Catalog Browser → Product Selection → Cart Management
```

### 3. Order Processing
```
Cart → OrderMessage → SAP Ariba → Order Processing
```

## 📋 Prerequisites

- Python 3.8 or higher
- SSL certificates for HTTPS communication
- SAP Ariba access credentials and configuration
- Network connectivity between systems

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd SAP-Ariba-punchout-catalog
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Setup SSL Certificates
```bash
mkdir certs
# Place your SSL certificates in the certs/ directory
# - server.crt (server certificate)
# - server.key (private key)
# - ca.crt (CA certificate)
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```env
# SAP Ariba Configuration
ARIBA_BASE_URL=https://ariba.example.com
ARIBA_USERNAME=your_ariba_username
ARIBA_PASSWORD=your_ariba_password
ARIBA_SHARED_SECRET=your_shared_secret

# Application Configuration
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True
LOG_LEVEL=INFO

# SSL/TLS Configuration
SSL_CERT_PATH=./certs/server.crt
SSL_KEY_PATH=./certs/server.key
CA_CERT_PATH=./certs/ca.crt

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### SAP Ariba Configuration

1. **Punchout URL**: Configure in Ariba to point to `https://your-domain.com/cxml/punchout-setup`
2. **Return URL**: Set the return URL for order processing
3. **Authentication**: Configure mutual TLS or shared secret authentication
4. **cXML Version**: Ensure compatibility with cXML 1.2.14

## 🚀 Running the Application

### Development Mode
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode with SSL
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --ssl-keyfile ./certs/server.key --ssl-certfile ./certs/server.crt
```

### Using Docker (Optional)
```bash
docker build -t ariba-punchout .
docker run -p 8000:8000 -v $(pwd)/certs:/app/certs ariba-punchout
```

## 🧪 Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test Suites
```bash
# cXML Handler Tests
pytest tests/test_cxml_handler.py -v

# Catalog Service Tests
pytest tests/test_catalog_service.py -v

# Integration Tests
pytest tests/test_integration.py -v

# Workflow Simulation
pytest tests/test_workflow_simulation.py -v
```

### Manual Testing
```bash
# Start the application
python -m uvicorn app.main:app --reload

# Test endpoints
curl http://localhost:8000/api/health
curl http://localhost:8000/catalog
```

## 📚 API Documentation

### Core Endpoints

#### cXML Endpoints
- `POST /cxml/punchout-setup` - Handle PunchoutSetupRequest from Ariba
- `POST /cxml/order-return` - Process order return from catalog

#### Catalog Endpoints
- `GET /catalog` - Catalog browser interface
- `GET /api/products` - Get products with optional filtering
- `GET /api/cart/{session_id}` - Get cart contents
- `POST /api/cart/{session_id}/add` - Add product to cart
- `DELETE /api/cart/{session_id}/remove/{product_id}` - Remove product from cart
- `PUT /api/cart/{session_id}/update` - Update cart item quantity

#### Utility Endpoints
- `GET /api/health` - Health check
- `GET /api/logs/summary` - Log summary

### cXML Message Examples

#### PunchoutSetupRequest
```xml
<?xml version="1.0" encoding="UTF-8"?>
<cXML version="1.2.14" payloadID="test-payload" timestamp="2024-01-01T12:00:00Z">
    <Header>
        <From><Credential domain="NetworkId">buyer</Credential></From>
        <To><Credential domain="NetworkId">supplier</Credential></To>
        <Sender><Credential domain="NetworkId">buyer</Credential></Sender>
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
```

#### PunchoutSetupResponse
```xml
<?xml version="1.0" encoding="UTF-8"?>
<cXML version="1.2.14" payloadID="response-payload" timestamp="2024-01-01T12:00:00Z">
    <Header>
        <From><Credential domain="NetworkId">supplier</Credential></From>
        <To><Credential domain="NetworkId">buyer</Credential></To>
        <Sender><Credential domain="NetworkId">supplier</Credential></Sender>
    </Header>
    <Response status="Success">
        <PunchOutSetupResponse operation="new" buyerCookie="test-buyer-cookie">
            <StartPage>https://catalog.example.com</StartPage>
        </PunchOutSetupResponse>
    </Response>
</cXML>
```

## 🔒 Security Features

### Authentication & Authorization
- **Mutual TLS**: Client certificate authentication
- **HMAC Signing**: Message integrity verification
- **JWT Tokens**: Session management
- **Shared Secrets**: Ariba communication security

### Data Protection
- **HTTPS Encryption**: All communications encrypted
- **Input Validation**: Comprehensive request validation
- **SQL Injection Prevention**: Parameterized queries
- **XSS Protection**: Output encoding and sanitization

### Audit & Compliance
- **Comprehensive Logging**: All cXML exchanges logged
- **Error Tracking**: Detailed error capture and reporting
- **Performance Monitoring**: Response time tracking
- **Security Events**: Authentication and authorization logging

## 📊 Monitoring & Logging

### Log Files
- `logs/punchout_catalog.log` - General application logs
- `logs/errors.log` - Error-specific logs

### Log Levels
- **INFO**: Normal operations, cXML exchanges
- **WARNING**: Security events, performance issues
- **ERROR**: Application errors, failed operations
- **DEBUG**: Detailed debugging information

### Monitoring Endpoints
- `GET /api/health` - Application health status
- `GET /api/logs/summary` - Log summary and statistics

## 🚀 Deployment

### Production Checklist

1. **SSL Certificates**
   - Valid SSL certificates installed
   - Certificate chain properly configured
   - Private key secured

2. **Environment Configuration**
   - Production environment variables set
   - Debug mode disabled
   - Log level set to INFO or WARNING

3. **Security Hardening**
   - Firewall rules configured
   - Access controls implemented
   - Regular security updates

4. **Monitoring Setup**
   - Log aggregation configured
   - Health check monitoring
   - Performance metrics collection

### Scaling Considerations

- **Load Balancing**: Multiple application instances
- **Database**: Persistent storage for sessions and logs
- **Caching**: Redis for session and catalog data
- **CDN**: Static asset delivery optimization

## 🔧 Troubleshooting

### Common Issues

#### SSL Certificate Errors
```bash
# Verify certificate validity
openssl x509 -in certs/server.crt -text -noout

# Test SSL connection
openssl s_client -connect your-domain.com:443
```

#### cXML Validation Errors
- Check XML namespace declarations
- Verify required elements are present
- Ensure proper encoding (UTF-8)

#### Authentication Failures
- Verify shared secret configuration
- Check certificate validity
- Confirm network connectivity

### Debug Mode
```bash
# Enable debug logging
export DEBUG=True
export LOG_LEVEL=DEBUG

# Run with debug output
python -m uvicorn app.main:app --reload --log-level debug
```

## 📈 Performance Optimization

### Recommended Settings
- **Connection Pooling**: Configure database connections
- **Caching**: Implement Redis for session storage
- **Compression**: Enable gzip compression
- **CDN**: Use CDN for static assets

### Monitoring Metrics
- Response time monitoring
- Error rate tracking
- Throughput measurement
- Resource utilization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation
- Examine the test cases for usage examples

## 🔄 Version History

- **v1.0.0**: Initial release with full cXML support
- Complete punchout workflow implementation
- Security and logging features
- Comprehensive testing suite

---

**Built with ❤️ for B2B eProcurement Excellence**



