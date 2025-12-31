# CRM Agent Services Architecture

This directory contains the properly organized CRM Agent services following clean architecture principles.

## 📁 Structure Overview

```
app/services/
├── crm_agent.py       # LangChain agent orchestrator
├── agent_tools.py     # All agent tools (SQL executors, Pydantic converters)
├── crm_service.py     # Data access layer (SQL queries, Pydantic models)
└── ai_service.py      # (Legacy - can be removed if not used)
```

## 🏗️ Architecture Layers

### 1. **CRM Agent** (`crm_agent.py`)
The main orchestrator that coordinates everything.

**Responsibilities:**
- Initialize OpenAI LLM
- Load and manage agent tools
- Handle conversation flow
- Manage caching
- Coordinate multi-step workflows

**Key Class:** `CRMAgent`
**Public API:** `get_crm_agent()` - Returns singleton instance

**Example Usage:**
```python
from app.services import get_crm_agent

agent = get_crm_agent()
response = await agent.chat(
    message="Tell me about customer Acme Corp",
    context=[],
    system_prompt=None  # Uses default if not provided
)
```

### 2. **Agent Tools** (`agent_tools.py`)
All tools that the agent can use to retrieve data.

**Responsibilities:**
- Define all available tools for the agent
- Handle database session management
- Execute SQL queries through CRMService
- Convert Pydantic models to JSON
- Return structured JSON responses

**Key Class:** `AgentTools`
**Public API:** `create_agent_tools()` - Returns list of LangChain tools

**Tool Categories:**
1. **Contact/Customer Tools:**
   - `search_contacts` - Search by name/email
   - `get_contact_profile` - Full customer profile with TAS fields
   - `get_customer_summary` - Customer stats with opportunities

2. **Opportunity Tools:**
   - `list_opportunities` - List deals/opportunities
   - `get_opportunity_detail` - Complete opportunity information
   - `get_opportunity_summary` - Pipeline statistics

3. **CRM Statistics Tools:**
   - `get_crm_stats` - Overall CRM metrics

**Tool Flow:**
```
User Query → Agent → Tool Selection → AgentTools
                                           ↓
                                      CRMService (SQL)
                                           ↓
                                      Pydantic Models
                                           ↓
                                      JSON Response
                                           ↓
                                      Back to Agent
```

**Example Tool Implementation:**
```python
@staticmethod
@_execute_with_db
def search_contacts(service: CRMService, search_query: str = "") -> str:
    """
    Search for contacts/customers using SQL query.
    Returns basic contact list in JSON format.
    """
    # 1. Execute SQL query through service
    contacts = service.list_customers(
        skip=0,
        limit=50,
        active_only=True,
        search=search_query if search_query else None
    )
    
    # 2. Convert Pydantic models to JSON
    result = [
        {
            "id": contact.id,
            "name": contact.name,
            "email": contact.email,
            ...
        }
        for contact in contacts
    ]
    
    # 3. Return JSON string
    return json.dumps({"data": result}, indent=2)
```

### 3. **CRM Service** (`crm_service.py`)
The data access layer that interacts with the database.

**Responsibilities:**
- Execute SQL queries using SQLAlchemy ORM
- Return data as Pydantic models
- Handle database transactions
- Provide clean data access methods

**Key Class:** `CRMService`

**Available Methods:**
- `get_customer(partner_id)` - Get basic customer info
- `get_customer_tas(partner_id)` - Get customer with TAS fields
- `list_customers(skip, limit, active_only, search)` - List customers
- `list_customers_tas(...)` - List with TAS fields
- `get_customer_summary(partner_id)` - Customer with stats
- `get_opportunity(opportunity_id)` - Get opportunity details
- `list_opportunities(partner_id, active_only, skip, limit)` - List opportunities
- `get_opportunity_summary(partner_id)` - Opportunity aggregations
- `get_crm_stats()` - Overall CRM statistics

**Example Usage:**
```python
from app.services import CRMService
from app.database import get_db_sync

db = next(get_db_sync())
service = CRMService(db)

# Execute SQL query, get Pydantic model
customer = service.get_customer_tas(partner_id=123)
print(customer.name)
print(customer.business_trading_name)
```

## 🔄 Complete Request Flow

```
1. User Request
   ↓
2. FastAPI Endpoint (/api/v1/assistant/chat)
   ↓
3. CRMAgent.chat()
   ├── Check cache
   ├── Create agent executor
   └── Invoke LangChain agent
       ↓
4. LangChain Agent
   ├── Analyze user intent
   ├── Select appropriate tool(s)
   └── Execute tool(s)
           ↓
5. AgentTools (e.g., search_contacts)
   ├── Get database session
   ├── Call CRMService method
   │   ↓
   │   6. CRMService
   │      ├── Execute SQL query (ORM)
   │      ├── Get database results
   │      └── Return Pydantic model
   │          ↓
   ├── Convert Pydantic to JSON
   └── Return JSON string
       ↓
7. LangChain Agent
   ├── Receive tool result
   ├── Process with LLM
   └── Generate natural language response
       ↓
8. CRMAgent.chat()
   ├── Extract answer
   ├── Cache result
   └── Return structured response
       ↓
9. FastAPI Endpoint
   └── Return JSON response to client
```

## 📊 Data Flow Example

**User asks:** "Tell me about customer ETHIOP Telecom"

```
Step 1: Agent receives message
Step 2: Agent decides to use search_contacts tool
Step 3: search_contacts("ETHIOP Telecom")
        ↓
        CRMService.list_customers(search="ETHIOP Telecom")
        ↓
        SQL: SELECT * FROM res_partner WHERE name ILIKE '%ETHIOP Telecom%'
        ↓
        [PartnerDetail(id=6, name="ETHIOP Telecom", ...)]
        ↓
        JSON: {"data": [{"id": 6, "name": "ETHIOP Telecom", ...}]}

Step 4: Agent sees customer ID is 6
Step 5: Agent decides to use get_contact_profile tool
Step 6: get_contact_profile("6")
        ↓
        CRMService.get_customer_tas(6)
        ↓
        SQL: SELECT * FROM res_partner WHERE id = 6
        ↓
        PartnerDetailTAS(id=6, name="ETHIOP Telecom", business_trading_name=..., ...)
        ↓
        JSON: {"basic_info": {...}, "business_info": {...}, ...}

Step 7: Agent receives comprehensive profile
Step 8: Agent generates natural language summary
Step 9: Returns to user: "ETHIOP Telecom is a telecommunications company..."
```

## 🛠️ Key Design Principles

### 1. **Separation of Concerns**
- **Agent** = Orchestration & conversation flow
- **Tools** = Tool definitions & data formatting
- **Service** = Database access & business logic

### 2. **Single Responsibility**
- Each layer has one clear responsibility
- Easy to test and maintain
- Changes in one layer don't affect others

### 3. **Dependency Flow**
```
CRMAgent → AgentTools → CRMService → Database
(High level) ←←←←←←←←←←←←←←←← (Low level)
```

### 4. **Data Transformation Pipeline**
```
Database Rows → Pydantic Models → JSON → Natural Language
```

### 5. **Reusability**
- CRMService can be used by other services
- AgentTools can be extended easily
- Agent can use different LLM providers

## 🔧 Adding a New Tool

**Example: Add a tool to search opportunities by stage**

### Step 1: Add method to CRMService (`crm_service.py`)
```python
def list_opportunities_by_stage(
    self, 
    stage_name: str,
    skip: int = 0, 
    limit: int = 100
) -> List[OpportunityDetail]:
    """List opportunities filtered by stage"""
    # SQL query logic here
    pass
```

### Step 2: Add tool to AgentTools (`agent_tools.py`)
```python
@staticmethod
@_execute_with_db
def search_opportunities_by_stage(
    service: CRMService, 
    stage_name: str
) -> str:
    """Search opportunities by stage name"""
    logger.info("🔍 Tool: search_opportunities_by_stage", stage=stage_name)
    
    # Execute SQL through service
    opportunities = service.list_opportunities_by_stage(stage_name)
    
    # Convert to JSON
    result = [
        {
            "id": opp.id,
            "name": opp.name,
            "stage": opp.stage_name,
            ...
        }
        for opp in opportunities
    ]
    
    return json.dumps({"data": result}, indent=2)
```

### Step 3: Register tool in create_agent_tools() (`agent_tools.py`)
```python
def create_agent_tools() -> List[Tool]:
    tools = [
        # ... existing tools ...
        
        Tool(
            name="search_opportunities_by_stage",
            func=lambda stage_name: AgentTools.search_opportunities_by_stage(
                stage_name=stage_name
            ),
            description="""Search opportunities by stage name (e.g., 'Negotiation', 'Proposal').
Args: stage_name (required string) - the stage name to filter by"""
        ),
    ]
    return tools
```

### Step 4: Update agent system prompt if needed
Add examples in `crm_agent.py` → `_get_default_system_prompt()`

**Done!** The agent will automatically discover and use the new tool.

## 🧪 Testing the Architecture

### Test Tool Directly
```python
from app.services.agent_tools import AgentTools

result = AgentTools.search_contacts(search_query="Acme")
print(result)  # JSON string
```

### Test Service Directly
```python
from app.services import CRMService
from app.database import get_db_sync

db = next(get_db_sync())
service = CRMService(db)
customers = service.list_customers(search="Acme")
print([c.name for c in customers])
```

### Test Full Agent
```python
from app.services import get_crm_agent

agent = get_crm_agent()
response = await agent.chat("Show me all customers")
print(response["answer"])
```

## 📝 Notes

### Why This Architecture?

1. **Maintainability**: Each file has a clear purpose
2. **Testability**: Can test each layer independently
3. **Scalability**: Easy to add new tools or services
4. **Flexibility**: Can swap LLM providers or databases
5. **Clarity**: New developers understand the flow quickly

### Migration from Old Structure

**Before:**
- Everything in `crm_agent.py` (~556 lines)
- Tools embedded in agent class
- Hard to test tools independently

**After:**
- `crm_agent.py`: Agent orchestration (~300 lines)
- `agent_tools.py`: All tools (~450 lines)
- `crm_service.py`: Data access (unchanged)
- Clean separation, easy to maintain

### Best Practices

1. **Always return JSON from tools** - Structured data for agent
2. **Use Pydantic models in service layer** - Type safety
3. **Handle errors gracefully** - Return JSON with error messages
4. **Log tool usage** - Helps with debugging
5. **Keep tools focused** - One tool = one specific task
6. **Use descriptive names** - Clear intent for the agent

## 🚀 Quick Start

```python
# Get the agent
from app.services import get_crm_agent

agent = get_crm_agent()

# Ask a question
response = await agent.chat("Tell me about customer Acme Corp")

print(response["answer"])      # Natural language response
print(response["tools_used"])  # ["search_contacts", "get_contact_profile"]
print(response["success"])     # True
```

---

**Remember:** 
- **Agent** = Orchestrator
- **Tools** = Data retrieval & formatting  
- **Service** = Database access

This architecture keeps everything clean, testable, and maintainable! 🎉

