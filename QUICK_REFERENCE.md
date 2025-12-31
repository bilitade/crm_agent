# Quick Reference: Agentic Behavior

## Before vs After

### ❌ BEFORE (Always queries database)
```
User: "Hello"
  ↓
System: Creates SQL agent connection
  ↓
System: Queries database schema
  ↓
System: Attempts to generate SQL
  ↓
Response: "Hello! Here are your customers..." (UNWANTED)
```

### ✅ AFTER (Queries on-demand only)
```
User: "Hello"
  ↓
Agent: Analyzes intent → "This is a greeting"
  ↓
Decision: No tools needed
  ↓
Response: "Hi there! How can I help you?" (PERFECT)
```

## Tool Usage Decision Matrix

| User Input | Tool Used | Database Query? |
|------------|-----------|-----------------|
| "Hello" | None | ❌ NO |
| "Hi, how are you?" | None | ❌ NO |
| "What can you do?" | None | ❌ NO |
| "Help me with sales" | None | ❌ NO |
| "Show customers" | query_customers | ✅ YES |
| "List opportunities" | query_opportunities | ✅ YES |
| "Analyze Acme Corp" | analyze_customer | ✅ YES |
| "Pipeline summary" | get_pipeline_summary | ✅ YES |

## Response Flags

Every response now includes:
- `is_conversational`: True if no tools used
- `tools_used`: List of tools called (null if none)

### Example Response (Greeting)
```json
{
  "question": "Hello",
  "answer": "Hi there! How can I assist you?",
  "is_conversational": true,
  "tools_used": null,
  "tokens_used": 17
}
```

### Example Response (Data Query)
```json
{
  "question": "Show me customers",
  "answer": "Here are all customers: ...",
  "is_conversational": false,
  "tools_used": ["query_customers"],
  "tokens_used": 304
}
```

## Testing

Run the test suite to verify behavior:
```bash
API_KEY="your-key" python3 test_agentic_behavior.py
```

Expected output:
- ✨ 4 conversational responses (no DB queries)
- 📊 3 data responses (with DB queries)

## Adding New Tools

To add a new tool (e.g., send email):

1. Define the tool function in `_create_tools()`:
```python
def send_email(recipient: str, subject: str, body: str) -> str:
    """Send email to customer"""
    # Implementation
    return "Email sent successfully"
```

2. Add to tools list:
```python
Tool(
    name="send_email",
    func=send_email,
    description="Send email to a customer. Use when user wants to email someone."
)
```

3. Update system prompt to mention the new capability

The agent will automatically decide when to use it!

