"""
Services package initialization
"""

# Lazy imports to avoid circular dependencies and missing dependencies
def __getattr__(name):
    """Lazy import for service modules"""
    if name == "CRMAgent":
        from app.services.crm_agent import CRMAgent
        return CRMAgent
    elif name == "get_crm_agent":
        from app.services.crm_agent import get_crm_agent
        return get_crm_agent
    elif name == "CRMService":
        from app.services.crm_service import CRMService
        return CRMService
    elif name == "AgentTools":
        from app.services.agent_tools import AgentTools
        return AgentTools
    elif name == "create_agent_tools":
        from app.services.agent_tools import create_agent_tools
        return create_agent_tools
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "CRMAgent",
    "get_crm_agent",
    "CRMService",
    "AgentTools",
    "create_agent_tools"
]
