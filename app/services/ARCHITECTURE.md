# CRM Agent Architecture Diagram

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER REQUEST                              │
│                   "Tell me about Acme Corp"                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI ENDPOINT                              │
│                  /api/v1/assistant/chat                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
╔═════════════════════════════════════════════════════════════════╗
║                      CRM AGENT                                   ║
║                    (crm_agent.py)                                ║
║                                                                  ║
║  ┌─────────────────────────────────────────────────────────┐   ║
║  │ 1. Initialize OpenAI LLM                                │   ║
║  │ 2. Load Agent Tools                                     │   ║
║  │ 3. Create Agent Executor (LangChain)                    │   ║
║  │ 4. Process User Message                                 │   ║
║  │ 5. Manage Conversation Flow                             │   ║
║  │ 6. Cache Results                                        │   ║
║  └─────────────────────────────────────────────────────────┘   ║
╚══════════════════════════════════┬══════════════════════════════╝
                                   │
                                   ▼
╔═════════════════════════════════════════════════════════════════╗
║                    LANGCHAIN AGENT                               ║
║             (Analyze Intent & Select Tools)                      ║
╚══════════════════════════════════┬══════════════════════════════╝
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
                    ▼                             ▼
          ┌─────────────────┐         ┌─────────────────┐
          │ Tool Selection  │         │  No Tool Needed │
          │  (Data Request) │         │ (Conversation)  │
          └────────┬────────┘         └────────┬────────┘
                   │                           │
                   ▼                           ▼
╔═════════════════════════════════════════════════════════════════╗
║                      AGENT TOOLS                                 ║
║                   (agent_tools.py)                               ║
║                                                                  ║
║  ┌──────────────────────────────────────────────────────────┐  ║
║  │  Contact Tools:                                           │  ║
║  │  • search_contacts(query)                                 │  ║
║  │  • get_contact_profile(partner_id)                        │  ║
║  │  • get_customer_summary(partner_id)                       │  ║
║  │                                                            │  ║
║  │  Opportunity Tools:                                        │  ║
║  │  • list_opportunities(partner_id)                          │  ║
║  │  • get_opportunity_detail(opportunity_id)                  │  ║
║  │  • get_opportunity_summary(partner_id)                     │  ║
║  │                                                            │  ║
║  │  Statistics Tools:                                         │  ║
║  │  • get_crm_stats()                                         │  ║
║  └────────────────────────┬─────────────────────────────────┘  ║
╚═════════════════════════════════════════════════════════════════╝
                             │
                             ▼
╔═════════════════════════════════════════════════════════════════╗
║                      CRM SERVICE                                 ║
║                   (crm_service.py)                               ║
║                                                                  ║
║  ┌──────────────────────────────────────────────────────────┐  ║
║  │  Database Operations:                                     │  ║
║  │  • Execute SQL queries (SQLAlchemy ORM)                   │  ║
║  │  • Apply filters and joins                                │  ║
║  │  • Aggregate data                                         │  ║
║  │  • Return Pydantic models                                 │  ║
║  └────────────────────────┬─────────────────────────────────┘  ║
╚═════════════════════════════════════════════════════════════════╝
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATABASE (PostgreSQL)                       │
│                         Odoo Schema                              │
│                                                                  │
│  • res_partner (Customers)                                       │
│  • crm_lead (Opportunities)                                      │
│  • crm_stage (Stages)                                            │
│  • crm_team (Sales Teams)                                        │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Example

### Scenario: "Tell me about customer Acme Corp"

```
Step 1: USER REQUEST
├─ Message: "Tell me about customer Acme Corp"
└─ Context: Previous conversation (optional)

Step 2: CRM AGENT receives request
├─ Check cache (miss)
├─ Create agent executor with system prompt
└─ Invoke LangChain agent

Step 3: LANGCHAIN AGENT analyzes intent
├─ Recognizes: Data request (not conversational)
├─ Strategy: Multi-step workflow
│   ├─ First: Search for customer
│   └─ Then: Get detailed profile
└─ Selects tools to execute

Step 4: Execute TOOL #1 - search_contacts("Acme Corp")
├─ AgentTools.search_contacts() called
├─ Gets database session
├─ Calls CRMService.list_customers(search="Acme Corp")
│   ├─ Executes SQL: SELECT * FROM res_partner WHERE name ILIKE '%Acme Corp%'
│   ├─ Gets results from database
│   └─ Returns: [PartnerDetail(id=42, name="Acme Corp", ...)]
├─ Converts Pydantic model to JSON
└─ Returns: {"data": [{"id": 42, "name": "Acme Corp", ...}]}

Step 5: LANGCHAIN AGENT processes tool result
├─ Receives: List of customers with IDs
├─ Identifies: Customer ID is 42
└─ Decides: Need detailed profile

Step 6: Execute TOOL #2 - get_contact_profile("42")
├─ AgentTools.get_contact_profile() called
├─ Gets database session
├─ Calls CRMService.get_customer_tas(42)
│   ├─ Executes SQL: SELECT * FROM res_partner WHERE id = 42
│   ├─ Gets comprehensive customer data
│   └─ Returns: PartnerDetailTAS(id=42, name="Acme Corp", ...)
├─ Converts Pydantic model to structured JSON
└─ Returns: {"basic_info": {...}, "business_info": {...}, ...}

Step 7: LANGCHAIN AGENT generates response
├─ Receives: Complete customer profile
├─ Sends to LLM with profile data
└─ LLM generates natural language summary

Step 8: CRM AGENT finalizes response
├─ Extracts answer from agent
├─ Identifies tools used: ["search_contacts", "get_contact_profile"]
├─ Calculates tokens
├─ Caches result
└─ Returns structured response

Step 9: FASTAPI ENDPOINT returns to user
└─ JSON: {
      "answer": "Acme Corp is a manufacturing company...",
      "tools_used": ["search_contacts", "get_contact_profile"],
      "success": true,
      ...
    }
```

## 📊 Component Responsibilities

```
┌──────────────────────────────────────────────────────────────────┐
│                     CRM AGENT                                     │
├──────────────────────────────────────────────────────────────────┤
│ • LLM initialization and management                              │
│ • Conversation orchestration                                     │
│ • Cache management                                               │
│ • Context handling                                               │
│ • Response formatting                                            │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                    AGENT TOOLS                                    │
├──────────────────────────────────────────────────────────────────┤
│ • Tool definitions and registration                              │
│ • Database session management                                    │
│ • Service layer invocation                                       │
│ • Pydantic → JSON conversion                                     │
│ • Error handling and logging                                     │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                    CRM SERVICE                                    │
├──────────────────────────────────────────────────────────────────┤
│ • SQL query execution                                            │
│ • ORM operations                                                 │
│ • Data filtering and aggregation                                 │
│ • Database row → Pydantic model conversion                       │
│ • Business logic                                                 │
└──────────────────────────────────────────────────────────────────┘
```

## 🔗 Dependency Graph

```
┌─────────────┐
│  FastAPI    │
│  Endpoint   │
└──────┬──────┘
       │ depends on
       ▼
┌─────────────┐
│  CRM Agent  │
└──────┬──────┘
       │ depends on
       ▼
┌─────────────┐
│ Agent Tools │
└──────┬──────┘
       │ depends on
       ▼
┌─────────────┐
│ CRM Service │
└──────┬──────┘
       │ depends on
       ▼
┌─────────────┐
│  Database   │
│   Models    │
└─────────────┘
```

## 🎯 Tool Execution Flow

```
┌──────────────────────────────────────────────────────────────────┐
│                    TOOL EXECUTION                                 │
└──────────────────────────────────────────────────────────────────┘

1. Agent selects tool based on user intent
   ↓
2. LangChain calls tool function with parameters
   ↓
3. @_execute_with_db decorator:
   ├─ Creates database session
   ├─ Instantiates CRMService
   └─ Handles exceptions and cleanup
   ↓
4. Tool function body:
   ├─ Logs execution
   ├─ Calls CRMService method
   ├─ Receives Pydantic model(s)
   └─ Converts to JSON
   ↓
5. Returns JSON string to agent
   ↓
6. Agent uses result to:
   ├─ Make next tool call (multi-step), OR
   └─ Generate final answer
```

## 🧩 Adding New Components

### Adding a New Tool

```
1. Add database method in CRMService
   ↓
2. Add tool method in AgentTools
   ↓
3. Register tool in create_agent_tools()
   ↓
4. Update system prompt (optional)
   ↓
5. Done! Agent automatically uses new tool
```

### Adding a New Service

```
1. Create new service class (e.g., ReportService)
   ↓
2. Add methods that return Pydantic models
   ↓
3. Create tools in agent_tools.py that use new service
   ↓
4. Register tools in create_agent_tools()
   ↓
5. Done! Agent can use new service
```

## 🎨 Design Patterns Used

```
┌──────────────────────────────────────────────────────────────────┐
│ SINGLETON PATTERN                                                 │
│ ├─ CRMAgent (get_crm_agent())                                    │
│ └─ Ensures single agent instance across application              │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ FACADE PATTERN                                                    │
│ ├─ AgentTools provides simple interface                          │
│ └─ Hides complexity of service layer and database                │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ DECORATOR PATTERN                                                 │
│ ├─ @_execute_with_db for session management                      │
│ └─ Adds database handling transparently                          │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ FACTORY PATTERN                                                   │
│ ├─ create_agent_tools() creates tool instances                   │
│ └─ Centralizes tool creation and configuration                   │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ REPOSITORY PATTERN                                                │
│ ├─ CRMService abstracts data access                              │
│ └─ Separates business logic from database operations             │
└──────────────────────────────────────────────────────────────────┘
```

## 📈 Benefits of This Architecture

```
✅ MAINTAINABILITY
   ├─ Clear separation of concerns
   ├─ Each file has single responsibility
   └─ Easy to find and fix bugs

✅ TESTABILITY
   ├─ Can test each layer independently
   ├─ Mock dependencies easily
   └─ Unit and integration tests

✅ SCALABILITY
   ├─ Add new tools without changing agent
   ├─ Add new services without changing tools
   └─ Swap LLM providers without changing business logic

✅ FLEXIBILITY
   ├─ Multiple LLM providers supported
   ├─ Easy to extend with new capabilities
   └─ Tools can be reused in different contexts

✅ CLARITY
   ├─ New developers understand quickly
   ├─ Clear data flow
   └─ Explicit dependencies
```

---

This architecture follows **SOLID principles** and makes the codebase professional, maintainable, and scalable! 🚀

