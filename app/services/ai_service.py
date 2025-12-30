"""
AI Service for generating intelligent summaries
"""
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import ChatPromptTemplate
from typing import List, Dict, Any
import structlog

from app.config import get_settings
from app.models.schemas import PartnerSummary, OpportunityDetail, AISummaryResponse

logger = structlog.get_logger()
settings = get_settings()


class AIService:
    """Service for AI-powered analysis and summarization"""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = self._init_llm()
    
    def _init_llm(self):
        """Initialize LLM for summarization"""
        provider = self.settings.LLM_PROVIDER.lower()
        
        if provider == "openai":
            return ChatOpenAI(
                api_key=self.settings.OPENAI_API_KEY,
                model=self.settings.OPENAI_MODEL,
                temperature=0.7,  # More creative for summaries
            )
        elif provider == "anthropic":
            return ChatAnthropic(
                api_key=self.settings.ANTHROPIC_API_KEY,
                model=self.settings.ANTHROPIC_MODEL,
                temperature=0.7,
            )
        elif provider == "ollama":
            from langchain_community.llms import Ollama
            return Ollama(
                base_url=self.settings.OLLAMA_BASE_URL,
                model=self.settings.OLLAMA_MODEL,
                temperature=0.7,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    async def generate_customer_summary(
        self,
        partner_summary: PartnerSummary,
        opportunities: List[OpportunityDetail],
        style: str = "professional"
    ) -> AISummaryResponse:
        """
        Generate AI-powered customer summary
        
        Args:
            partner_summary: Customer summary statistics
            opportunities: List of customer opportunities
            style: Summary style (professional, detailed, brief)
        """
        try:
            # Prepare the data context
            context = self._prepare_customer_context(partner_summary, opportunities)
            
            # Create prompt based on style
            prompt = self._create_summary_prompt(style)
            
            # Generate summary
            chain = prompt | self.llm
            response = chain.invoke({"context": context, "style": style})
            
            # Extract content
            summary_text = response.content if hasattr(response, 'content') else str(response)
            
            # Extract insights and recommendations
            insights = self._extract_insights(partner_summary, opportunities)
            recommendations = self._generate_recommendations(partner_summary, opportunities)
            
            return AISummaryResponse(
                partner_id=partner_summary.partner_id,
                partner_name=partner_summary.partner_name,
                summary=summary_text,
                key_insights=insights,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.error("Failed to generate customer summary", error=str(e))
            raise
    
    def _prepare_customer_context(
        self,
        partner_summary: PartnerSummary,
        opportunities: List[OpportunityDetail]
    ) -> str:
        """Prepare structured context for LLM"""
        
        # Basic customer info
        context = f"""
Customer: {partner_summary.partner_name}
Email: {partner_summary.email or 'N/A'}
Phone: {partner_summary.phone or 'N/A'}
Status: {'Active' if partner_summary.is_active else 'Inactive'}

OPPORTUNITY STATISTICS:
- Total Opportunities: {partner_summary.total_opportunities}
- Open Opportunities: {partner_summary.open_opportunities}
- Won Opportunities: {partner_summary.won_opportunities}
- Lost Opportunities: {partner_summary.lost_opportunities}

FINANCIAL SUMMARY:
- Total Expected Revenue: ${partner_summary.total_expected_revenue:,.2f}
- Total Won Revenue: ${partner_summary.total_won_revenue:,.2f}
- Average Deal Size: ${partner_summary.average_deal_size:,.2f}
- Win Rate: {(partner_summary.won_opportunities / (partner_summary.won_opportunities + partner_summary.lost_opportunities) * 100) if (partner_summary.won_opportunities + partner_summary.lost_opportunities) > 0 else 0:.1f}%

TIMELINE:
- First Contact: {partner_summary.first_contact_date.strftime('%Y-%m-%d') if partner_summary.first_contact_date else 'N/A'}
- Last Activity: {partner_summary.last_activity_date.strftime('%Y-%m-%d') if partner_summary.last_activity_date else 'N/A'}
"""
        
        # Add opportunity details
        if opportunities:
            context += "\n\nRECENT OPPORTUNITIES:\n"
            for i, opp in enumerate(opportunities[:5], 1):  # Top 5 opportunities
                context += f"""
{i}. {opp.name}
   - Stage: {opp.stage_name or 'N/A'}
   - Expected Revenue: ${opp.expected_revenue or 0:,.2f}
   - Probability: {opp.probability or 0}%
   - Status: {'Active' if opp.active else 'Closed'}
   - Last Update: {opp.write_date.strftime('%Y-%m-%d') if opp.write_date else 'N/A'}
"""
        
        return context
    
    def _create_summary_prompt(self, style: str) -> ChatPromptTemplate:
        """Create prompt template based on style"""
        
        if style == "brief":
            system_message = """You are a CRM analyst. Create a brief, concise summary of this customer 
            in 2-3 sentences focusing on the most important facts."""
        elif style == "detailed":
            system_message = """You are a senior CRM analyst. Create a comprehensive, detailed summary 
            of this customer including their engagement history, sales performance, opportunity pipeline, 
            and any notable patterns or trends. Be thorough and analytical."""
        else:  # professional (default)
            system_message = """You are a professional CRM analyst. Create a clear, professional summary 
            of this customer that highlights key facts, opportunity status, financial performance, and 
            relationship health. Write in a business-friendly tone."""
        
        template = ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", "Analyze this customer data and provide a {style} summary:\n\n{context}")
        ])
        
        return template
    
    def _extract_insights(
        self,
        partner_summary: PartnerSummary,
        opportunities: List[OpportunityDetail]
    ) -> List[str]:
        """Extract key insights from customer data"""
        insights = []
        
        # Win rate insight
        total_closed = partner_summary.won_opportunities + partner_summary.lost_opportunities
        if total_closed > 0:
            win_rate = (partner_summary.won_opportunities / total_closed) * 100
            if win_rate > 70:
                insights.append(f"High win rate of {win_rate:.1f}% indicates strong customer relationship")
            elif win_rate < 30:
                insights.append(f"Low win rate of {win_rate:.1f}% suggests challenges in closing deals")
        
        # Pipeline value insight
        if partner_summary.open_opportunities > 0:
            open_value = sum(o.expected_revenue or 0 for o in opportunities if o.active)
            insights.append(f"${open_value:,.0f} in active pipeline across {partner_summary.open_opportunities} opportunities")
        
        # Activity insight
        if partner_summary.last_activity_date:
            from datetime import datetime, timedelta
            days_since_activity = (datetime.now() - partner_summary.last_activity_date.replace(tzinfo=None)).days
            if days_since_activity > 90:
                insights.append(f"No activity in {days_since_activity} days - may need re-engagement")
            elif days_since_activity < 7:
                insights.append("Recently active - good engagement level")
        
        # Deal size insight
        if partner_summary.average_deal_size > 0:
            insights.append(f"Average deal size: ${partner_summary.average_deal_size:,.0f}")
        
        return insights
    
    def _generate_recommendations(
        self,
        partner_summary: PartnerSummary,
        opportunities: List[OpportunityDetail]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Follow-up recommendations
        if partner_summary.last_activity_date:
            from datetime import datetime, timedelta
            days_since_activity = (datetime.now() - partner_summary.last_activity_date.replace(tzinfo=None)).days
            if days_since_activity > 60:
                recommendations.append("Schedule follow-up call to re-engage customer")
        
        # Upsell opportunities
        if partner_summary.won_opportunities > 2 and partner_summary.open_opportunities == 0:
            recommendations.append("Customer has history of successful deals - explore upsell opportunities")
        
        # Risk management
        if partner_summary.lost_opportunities > partner_summary.won_opportunities:
            recommendations.append("Analyze lost opportunities to identify and address common objections")
        
        # Pipeline management
        stale_opps = [o for o in opportunities if o.active and o.write_date and 
                     (datetime.now() - o.write_date.replace(tzinfo=None)).days > 30]
        if stale_opps:
            recommendations.append(f"{len(stale_opps)} opportunities haven't been updated in 30+ days")
        
        return recommendations


# Singleton instance
_ai_service: AIService = None


def get_ai_service() -> AIService:
    """Get or create singleton AI service instance"""
    global _ai_service
    
    if _ai_service is None:
        _ai_service = AIService()
    
    return _ai_service

