# API Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
Currently no authentication in development mode. Implement JWT or API keys for production.

---

## Customer Endpoints

### List Customers
```http
GET /api/v1/customers
```

**Query Parameters:**
- `skip` (integer, default: 0): Pagination offset
- `limit` (integer, default: 100, max: 1000): Number of results
- `active_only` (boolean, default: true): Filter active customers
- `search` (string, optional): Search by name or email

**Response:**
```json
[
  {
    "id": 123,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "city": "San Francisco",
    "country": "United States",
    "is_company": false,
    "active": true,
    "customer_rank": 5
  }
]
```

---

### Get Customer Details
```http
GET /api/v1/customers/{partner_id}
```

**Path Parameters:**
- `partner_id` (integer, required): Customer ID

**Response:**
```json
{
  "id": 123,
  "name": "John Doe",
  "complete_name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "mobile": "+1987654321",
  "street": "123 Main St",
  "city": "San Francisco",
  "zip": "94105",
  "state": "California",
  "country": "United States",
  "website": "https://example.com",
  "vat": "US123456789",
  "is_company": false,
  "active": true,
  "customer_rank": 5,
  "create_date": "2024-01-15T10:30:00",
  "write_date": "2024-12-20T15:45:00"
}
```

---

### Get Customer Summary
```http
GET /api/v1/customers/{partner_id}/summary
```

**Response:**
```json
{
  "partner_id": 123,
  "partner_name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "total_opportunities": 15,
  "open_opportunities": 5,
  "won_opportunities": 8,
  "lost_opportunities": 2,
  "total_expected_revenue": 450000.00,
  "total_won_revenue": 320000.00,
  "average_deal_size": 40000.00,
  "first_contact_date": "2024-01-15T10:30:00",
  "last_activity_date": "2024-12-20T15:45:00",
  "is_active": true
}
```

---

### Get AI Customer Summary
```http
POST /api/v1/customers/{partner_id}/ai-summary
```

**Request Body:**
```json
{
  "partner_id": 123,
  "include_opportunities": true,
  "style": "professional"
}
```

**Style Options:**
- `professional`: Balanced business summary
- `detailed`: Comprehensive analysis
- `brief`: Quick 2-3 sentence summary

**Response:**
```json
{
  "partner_id": 123,
  "partner_name": "John Doe",
  "summary": "John Doe is a highly engaged customer with a strong track record...",
  "key_insights": [
    "High win rate of 80% indicates strong customer relationship",
    "$250,000 in active pipeline across 5 opportunities",
    "Recently active - good engagement level"
  ],
  "recommendations": [
    "Customer has history of successful deals - explore upsell opportunities"
  ],
  "generated_at": "2024-12-30T10:00:00"
}
```

---

## Opportunity Endpoints

### List Opportunities
```http
GET /api/v1/opportunities
```

**Query Parameters:**
- `partner_id` (integer, optional): Filter by customer
- `active_only` (boolean, default: true): Show active only
- `skip` (integer, default: 0): Pagination offset
- `limit` (integer, default: 100): Number of results

**Response:**
```json
[
  {
    "id": 456,
    "name": "Enterprise Software Deal",
    "type": "opportunity",
    "active": true,
    "partner_id": 123,
    "partner_name": "John Doe",
    "salesperson": "Jane Smith",
    "team_name": "Sales Team West",
    "stage_name": "Proposal",
    "priority": "2",
    "expected_revenue": 50000.00,
    "probability": 75.0,
    "date_deadline": "2025-01-31",
    "create_date": "2024-11-01T09:00:00",
    "write_date": "2024-12-20T14:30:00"
  }
]
```

---

### Get Opportunity Details
```http
GET /api/v1/opportunities/{opportunity_id}
```

---

### Get Opportunity Summary
```http
GET /api/v1/opportunities/summary
```

**Query Parameters:**
- `partner_id` (integer, optional): Get stats for specific customer

**Response:**
```json
{
  "total_count": 150,
  "open_count": 45,
  "won_count": 80,
  "lost_count": 25,
  "total_expected_revenue": 5000000.00,
  "total_won_revenue": 3200000.00,
  "win_rate": 76.19,
  "average_deal_size": 40000.00,
  "average_sales_cycle_days": 45.5
}
```

---

## AI Query Endpoints

### Natural Language Query
```http
POST /api/v1/query
```

**Request Body:**
```json
{
  "query": "Show me all customers from California with opportunities over $50,000",
  "max_results": 100
}
```

**Example Queries:**
- "Show me customers with more than 5 won opportunities"
- "List all open opportunities sorted by expected revenue"
- "Find customers who haven't had activity in 90 days"
- "What's the average deal size by sales team?"
- "Show me the top 10 customers by total won revenue"

**Response:**
```json
{
  "query": "Show me all customers from California",
  "sql_query": "SELECT * FROM res_partner WHERE state = 'California'",
  "results": [...],
  "result_count": 25,
  "explanation": "Found 25 customers located in California..."
}
```

---

### Get Database Schema
```http
GET /api/v1/query/schema
```

Returns information about available tables and columns for building queries.

---

## Statistics Endpoints

### Get CRM Statistics
```http
GET /api/v1/stats
```

**Response:**
```json
{
  "total_customers": 500,
  "active_customers": 475,
  "total_opportunities": 150,
  "open_opportunities": 45,
  "total_pipeline_value": 5000000.00,
  "average_deal_size": 40000.00,
  "win_rate": 76.19,
  "average_sales_cycle_days": 45.5
}
```

---

## Error Responses

All endpoints return standard error responses:

```json
{
  "detail": "Error message here"
}
```

**HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

---

## Rate Limiting

Configure in `.env` file:
```
RATE_LIMIT_ENABLED=True
RATE_LIMIT_PER_MINUTE=60
```

---

## Interactive Documentation

Visit these URLs when the server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

