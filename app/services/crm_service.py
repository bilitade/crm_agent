"""
CRM Service for structured data extraction and analysis
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case, desc
from typing import List, Optional, Dict, Any
from decimal import Decimal
from datetime import datetime, timedelta
import structlog

from app.models.odoo_models import ResPartner, CRMLead, CRMStage, CRMTeam, ResUsers, MailMessage
from app.models.schemas import (
    PartnerDetail, PartnerDetailTAS, PartnerSummary, OpportunityDetail,
    OpportunitySummary, CRMStats
)

logger = structlog.get_logger()


class CRMService:
    """Service for CRM data operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== Customer/Partner Methods ====================
    
    def get_customer(self, partner_id: int) -> Optional[PartnerDetail]:
        """Get basic customer information"""
        try:
            partner = self.db.query(ResPartner).filter(
                ResPartner.id == partner_id
            ).first()

            if not partner:
                return None

            return PartnerDetail.model_validate(partner)

        except Exception as e:
            logger.error("Failed to get customer", partner_id=partner_id, error=str(e))
            raise

    def get_customer_tas(self, partner_id: int) -> Optional[PartnerDetailTAS]:
        """Get comprehensive customer information with TAS custom fields"""
        try:
            partner = self.db.query(ResPartner).filter(
                ResPartner.id == partner_id
            ).first()

            if not partner:
                return None

            return PartnerDetailTAS.model_validate(partner)

        except Exception as e:
            logger.error("Failed to get customer", partner_id=partner_id, error=str(e))
            raise
    
    def list_customers(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
        search: Optional[str] = None
    ) -> List[PartnerDetail]:
        """List customers with basic information"""
        try:
            query = self.db.query(ResPartner)

            # Filter active
            if active_only:
                query = query.filter(ResPartner.active == True)

            # Filter customers (customer_rank > 0)
            query = query.filter(ResPartner.customer_rank > 0)

            # Search by name or email
            if search:
                query = query.filter(
                    or_(
                        ResPartner.name.ilike(f"%{search}%"),
                        ResPartner.email.ilike(f"%{search}%")
                    )
                )

            partners = query.offset(skip).limit(limit).all()

            return [PartnerDetail.model_validate(p) for p in partners]

        except Exception as e:
            logger.error("Failed to list customers", error=str(e))
            raise

    def list_customers_tas(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
        search: Optional[str] = None
    ) -> List[PartnerDetailTAS]:
        """List customers with TAS custom fields and enhanced fuzzy search"""
        try:
            query = self.db.query(ResPartner)

            # Filter active
            if active_only:
                query = query.filter(ResPartner.active == True)

            # Filter customers (customer_rank > 0)
            query = query.filter(ResPartner.customer_rank > 0)

            # Enhanced fuzzy search across TAS fields with intelligent matching
            if search:
                # Clean and normalize the search query
                # Remove extra spaces, normalize case
                search_clean = ' '.join(search.strip().split())
                
                # Split search into individual words for multi-word matching
                search_words = search_clean.split()
                
                # Build comprehensive search filters with fuzzy matching
                search_filters = []
                
                # Strategy 1: Full phrase matching (highest priority)
                # Match the complete search phrase in key fields
                full_phrase_filters = [
                    ResPartner.name.ilike(f"%{search_clean}%"),
                    ResPartner.business_trading_name.ilike(f"%{search_clean}%"),
                    ResPartner.employer_name.ilike(f"%{search_clean}%"),
                    ResPartner.company_name.ilike(f"%{search_clean}%"),
                    ResPartner.commercial_company_name.ilike(f"%{search_clean}%"),
                ]
                
                # Strategy 2: Individual word matching (for multi-word searches)
                # If user searches "NARDOS COFFEE", match records containing both "NARDOS" AND "COFFEE"
                if len(search_words) > 1:
                    # For each word, create OR conditions across all searchable fields
                    for word in search_words:
                        if len(word) >= 2:  # Skip very short words
                            word_filters = [
                                ResPartner.name.ilike(f"%{word}%"),
                                ResPartner.business_trading_name.ilike(f"%{word}%"),
                                ResPartner.employer_name.ilike(f"%{word}%"),
                                ResPartner.company_name.ilike(f"%{word}%"),
                                ResPartner.commercial_company_name.ilike(f"%{word}%"),
                                ResPartner.sector_of_business.ilike(f"%{word}%"),
                                ResPartner.industry_category.ilike(f"%{word}%"),
                                ResPartner.business_type_niche.ilike(f"%{word}%"),
                                ResPartner.products_services.ilike(f"%{word}%"),
                            ]
                            full_phrase_filters.append(or_(*word_filters))
                
                search_filters.extend(full_phrase_filters)
                
                # Strategy 3: Contact information search
                search_filters.extend([
                    ResPartner.email.ilike(f"%{search_clean}%"),
                    ResPartner.phone.ilike(f"%{search_clean}%"),
                    ResPartner.mobile.ilike(f"%{search_clean}%"),
                    ResPartner.mobile_number_primary.ilike(f"%{search_clean}%"),
                    ResPartner.ref.ilike(f"%{search_clean}%"),  # Internal reference
                ])
                
                # Strategy 4: Business operations and details
                search_filters.extend([
                    ResPartner.sector_of_business.ilike(f"%{search_clean}%"),
                    ResPartner.industry_category.ilike(f"%{search_clean}%"),
                    ResPartner.business_type_niche.ilike(f"%{search_clean}%"),
                    ResPartner.products_services.ilike(f"%{search_clean}%"),
                    ResPartner.main_customer_base.ilike(f"%{search_clean}%"),
                ])
                
                # Strategy 5: Decision maker and contacts
                search_filters.extend([
                    ResPartner.decision_maker_name.ilike(f"%{search_clean}%"),
                    ResPartner.decision_maker_role.ilike(f"%{search_clean}%"),
                    ResPartner.occupation_job_title.ilike(f"%{search_clean}%"),
                ])
                
                # Strategy 6: Location information
                search_filters.extend([
                    ResPartner.street.ilike(f"%{search_clean}%"),
                    ResPartner.city.ilike(f"%{search_clean}%"),
                    ResPartner.district_region.ilike(f"%{search_clean}%"),
                    ResPartner.home_address.ilike(f"%{search_clean}%"),
                    ResPartner.business_address_location.ilike(f"%{search_clean}%"),
                ])
                
                # Combine all filters with OR
                query = query.filter(or_(*search_filters))
                
                # Order results by relevance (prioritize exact matches and name matches)
                query = query.order_by(
                    case(
                        # Exact match on name (highest priority)
                        (func.lower(ResPartner.name) == search_clean.lower(), 1),
                        (func.lower(ResPartner.business_trading_name) == search_clean.lower(), 1),
                        # Starts with search
                        (ResPartner.name.ilike(f"{search_clean}%"), 2),
                        (ResPartner.business_trading_name.ilike(f"{search_clean}%"), 2),
                        # Contains search in name
                        (ResPartner.name.ilike(f"%{search_clean}%"), 3),
                        (ResPartner.business_trading_name.ilike(f"%{search_clean}%"), 3),
                        # Contains in other business fields
                        (ResPartner.company_name.ilike(f"%{search_clean}%"), 4),
                        (ResPartner.sector_of_business.ilike(f"%{search_clean}%"), 5),
                        else_=6
                    ),
                    # Secondary sort by name for consistency
                    ResPartner.name
                )

            else:
                # No search - just order by name
                query = query.order_by(ResPartner.name)

            partners = query.offset(skip).limit(limit).all()

            return [PartnerDetailTAS.model_validate(p) for p in partners]

        except Exception as e:
            logger.error("Failed to list customers TAS", error=str(e), search=search)
            raise
    
    def get_customer_summary(self, partner_id: int) -> Optional[PartnerSummary]:
        """Get comprehensive customer summary with opportunity statistics"""
        try:
            partner = self.db.query(ResPartner).filter(
                ResPartner.id == partner_id
            ).first()
            
            if not partner:
                return None
            
            # Get opportunity statistics
            opportunities = self.db.query(CRMLead).filter(
                CRMLead.partner_id == partner_id,
                CRMLead.type == 'opportunity'
            ).all()
            
            total_opps = len(opportunities)
            open_opps = len([o for o in opportunities if o.active and not self._is_won_or_lost(o)])
            won_opps = len([o for o in opportunities if self._is_won(o)])
            lost_opps = len([o for o in opportunities if self._is_lost(o)])
            
            # Calculate revenue
            total_expected = sum(o.expected_revenue or 0 for o in opportunities)
            total_won = sum(o.expected_revenue or 0 for o in opportunities if self._is_won(o))
            avg_deal = total_won / won_opps if won_opps > 0 else 0
            
            # Get timeline
            first_contact = min([o.create_date for o in opportunities]) if opportunities else None
            last_activity = max([o.write_date for o in opportunities]) if opportunities else None
            
            return PartnerSummary(
                partner_id=partner.id,
                partner_name=partner.name,
                email=partner.email,
                phone=partner.phone,
                total_opportunities=total_opps,
                open_opportunities=open_opps,
                won_opportunities=won_opps,
                lost_opportunities=lost_opps,
                total_expected_revenue=Decimal(str(total_expected)),
                total_won_revenue=Decimal(str(total_won)),
                average_deal_size=Decimal(str(avg_deal)),
                first_contact_date=first_contact,
                last_activity_date=last_activity,
                is_active=partner.active
            )
            
        except Exception as e:
            logger.error("Failed to get customer summary", partner_id=partner_id, error=str(e))
            raise
    
    # ==================== Opportunity Methods ====================
    
    def get_opportunity(self, opportunity_id: int) -> Optional[OpportunityDetail]:
        """Get detailed opportunity information"""
        try:
            opp = self.db.query(CRMLead).filter(
                CRMLead.id == opportunity_id
            ).first()
            
            if not opp:
                return None
            
            # Get related data
            stage_name = None
            if opp.stage_id:
                stage = self.db.query(CRMStage).filter(CRMStage.id == opp.stage_id).first()
                if stage and stage.name:
                    stage_name = self._extract_name(stage.name)
            
            salesperson = None
            if opp.user_id:
                user = self.db.query(ResUsers).filter(ResUsers.id == opp.user_id).first()
                if user and user.partner_id:
                    partner = self.db.query(ResPartner).filter(ResPartner.id == user.partner_id).first()
                    if partner:
                        salesperson = partner.name
            
            team_name = None
            if opp.team_id:
                team = self.db.query(CRMTeam).filter(CRMTeam.id == opp.team_id).first()
                if team and team.name:
                    team_name = self._extract_name(team.name)
            
            partner_name = None
            if opp.partner_id:
                partner = self.db.query(ResPartner).filter(ResPartner.id == opp.partner_id).first()
                if partner:
                    partner_name = partner.name
            
            return OpportunityDetail(
                id=opp.id,
                name=opp.name,
                type=opp.type,
                active=opp.active,
                partner_id=opp.partner_id,
                partner_name=partner_name,
                salesperson=salesperson,
                team_name=team_name,
                contact_name=opp.contact_name,
                email_from=opp.email_from,
                phone=opp.phone,
                mobile=opp.mobile,
                stage_name=stage_name,
                priority=opp.priority,
                expected_revenue=opp.expected_revenue,
                probability=opp.probability,
                prorated_revenue=opp.prorated_revenue,
                recurring_revenue=opp.recurring_revenue,
                date_deadline=opp.date_deadline,
                date_open=opp.date_open,
                date_closed=opp.date_closed,
                date_last_stage_update=opp.date_last_stage_update,
                create_date=opp.create_date,
                write_date=opp.write_date,
                description=opp.description
            )
            
        except Exception as e:
            logger.error("Failed to get opportunity", opportunity_id=opportunity_id, error=str(e))
            raise
    
    def list_opportunities(
        self,
        partner_id: Optional[int] = None,
        active_only: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[OpportunityDetail]:
        """List opportunities with optional filtering"""
        try:
            query = self.db.query(CRMLead).filter(CRMLead.type == 'opportunity')
            
            if partner_id:
                query = query.filter(CRMLead.partner_id == partner_id)
            
            if active_only:
                query = query.filter(CRMLead.active == True)
            
            opportunities = query.order_by(desc(CRMLead.write_date)).offset(skip).limit(limit).all()
            
            return [self.get_opportunity(opp.id) for opp in opportunities]
            
        except Exception as e:
            logger.error("Failed to list opportunities", error=str(e))
            raise
    
    def list_lost_opportunities(
        self,
        partner_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[OpportunityDetail]:
        """List lost opportunities (inactive with lost reason)"""
        try:
            query = self.db.query(CRMLead).filter(
                CRMLead.type == 'opportunity',
                CRMLead.active == False,
                CRMLead.lost_reason_id != None
            )
            
            if partner_id:
                query = query.filter(CRMLead.partner_id == partner_id)
            
            opportunities = query.order_by(desc(CRMLead.write_date)).offset(skip).limit(limit).all()
            
            return [self.get_opportunity(opp.id) for opp in opportunities]
            
        except Exception as e:
            logger.error("Failed to list lost opportunities", error=str(e))
            raise
    
    def list_opportunities_by_stage(
        self,
        stage_name: str,
        partner_id: Optional[int] = None,
        active_only: bool = True,
        skip: int = 0,
        limit: int = 100
    ) -> List[OpportunityDetail]:
        """List opportunities filtered by stage name"""
        try:
            # Join with CRMStage to filter by stage name
            query = self.db.query(CRMLead).join(
                CRMStage, CRMLead.stage_id == CRMStage.id
            ).filter(
                CRMLead.type == 'opportunity'
            )
            
            if partner_id:
                query = query.filter(CRMLead.partner_id == partner_id)
            
            if active_only:
                query = query.filter(CRMLead.active == True)
            
            # Filter by stage name (case-insensitive, partial match)
            # Handles JSON field names in stage table
            from sqlalchemy import cast, String
            query = query.filter(
                cast(CRMStage.name, String).ilike(f"%{stage_name}%")
            )
            
            opportunities = query.order_by(desc(CRMLead.write_date)).offset(skip).limit(limit).all()
            
            return [self.get_opportunity(opp.id) for opp in opportunities]
            
        except Exception as e:
            logger.error("Failed to list opportunities by stage", error=str(e), stage=stage_name)
            raise
    
    def get_opportunity_summary(self, partner_id: Optional[int] = None, active_only: bool = True) -> OpportunitySummary:
        """Get aggregated opportunity statistics"""
        try:
            query = self.db.query(CRMLead).filter(CRMLead.type == 'opportunity')
            
            if partner_id:
                query = query.filter(CRMLead.partner_id == partner_id)
            
            # Filter for active opportunities only (matching UI behavior)
            if active_only:
                query = query.filter(CRMLead.active == True)
            
            opportunities = query.all()
            
            total_count = len(opportunities)
            open_count = len([o for o in opportunities if o.active and not self._is_won_or_lost(o)])
            won_count = len([o for o in opportunities if self._is_won(o)])
            lost_count = len([o for o in opportunities if self._is_lost(o)])
            
            total_expected = sum(o.expected_revenue or 0 for o in opportunities)
            total_won = sum(o.expected_revenue or 0 for o in opportunities if self._is_won(o))
            
            win_rate = (won_count / (won_count + lost_count) * 100) if (won_count + lost_count) > 0 else 0
            avg_deal = total_won / won_count if won_count > 0 else 0
            
            # Calculate average sales cycle
            avg_cycle = self._calculate_avg_sales_cycle(opportunities)
            
            return OpportunitySummary(
                total_count=total_count,
                open_count=open_count,
                won_count=won_count,
                lost_count=lost_count,
                total_expected_revenue=Decimal(str(total_expected)),
                total_won_revenue=Decimal(str(total_won)),
                win_rate=round(win_rate, 2),
                average_deal_size=Decimal(str(avg_deal)),
                average_sales_cycle_days=avg_cycle
            )
            
        except Exception as e:
            logger.error("Failed to get opportunity summary", error=str(e))
            raise
    
    # ==================== Statistics Methods ====================
    
    def get_crm_stats(self) -> CRMStats:
        """Get overall CRM statistics"""
        try:
            # Customer stats
            total_customers = self.db.query(ResPartner).filter(
                ResPartner.customer_rank > 0
            ).count()
            
            active_customers = self.db.query(ResPartner).filter(
                ResPartner.customer_rank > 0,
                ResPartner.active == True
            ).count()
            
            # Opportunity stats
            opp_summary = self.get_opportunity_summary()
            
            return CRMStats(
                total_customers=total_customers,
                active_customers=active_customers,
                total_opportunities=opp_summary.total_count,
                open_opportunities=opp_summary.open_count,
                total_pipeline_value=opp_summary.total_expected_revenue,
                average_deal_size=opp_summary.average_deal_size,
                win_rate=opp_summary.win_rate,
                average_sales_cycle_days=opp_summary.average_sales_cycle_days
            )
            
        except Exception as e:
            logger.error("Failed to get CRM stats", error=str(e))
            raise
    
    def get_opportunity_messages(self, opportunity_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get messages/notes for an opportunity including log notes"""
        try:
            messages = self.db.query(MailMessage).filter(
                MailMessage.model == 'crm.lead',
                MailMessage.res_id == opportunity_id,
                MailMessage.message_type.in_(['comment', 'email', 'notification'])  # Include all communication types
            ).order_by(desc(MailMessage.date)).limit(limit).all()
            
            result = []
            for msg in messages:
                # Get author name
                author_name = None
                if msg.author_id:
                    author = self.db.query(ResPartner).filter(ResPartner.id == msg.author_id).first()
                    if author:
                        author_name = author.name
                
                # Clean HTML body to text (basic cleaning)
                import re
                body_text = msg.body or ""
                body_text = re.sub('<[^<]+?>', '', body_text)  # Remove HTML tags
                body_text = body_text.strip()
                
                # Include subject if available
                subject = msg.subject or ""
                full_message = f"{subject}: {body_text}" if subject and body_text else body_text or subject
                
                # Determine message type label
                type_label = msg.message_type
                if msg.message_type == 'notification':
                    type_label = "Log Note"
                elif msg.message_type == 'comment':
                    type_label = "Comment"
                elif msg.message_type == 'email':
                    type_label = "Email"
                
                if full_message.strip():  # Only include messages with content
                    result.append({
                        "id": msg.id,
                        "author": author_name or msg.email_from or "System",
                        "date": msg.date.isoformat() if msg.date else None,
                        "message": full_message[:500],  # Limit message length
                        "type": type_label
                    })
            
            return result
            
        except Exception as e:
            logger.error("Failed to get opportunity messages", opportunity_id=opportunity_id, error=str(e))
            return []
    
    # ==================== Helper Methods ====================
    
    def _is_won(self, opportunity: CRMLead) -> bool:
        """Check if opportunity is won"""
        if not opportunity.stage_id:
            return False
        
        stage = self.db.query(CRMStage).filter(CRMStage.id == opportunity.stage_id).first()
        return stage.is_won if stage else False
    
    def _is_lost(self, opportunity: CRMLead) -> bool:
        """Check if opportunity is lost"""
        return opportunity.lost_reason_id is not None and opportunity.active == False
    
    def _is_won_or_lost(self, opportunity: CRMLead) -> bool:
        """Check if opportunity is won or lost"""
        return self._is_won(opportunity) or self._is_lost(opportunity)
    
    def _calculate_avg_sales_cycle(self, opportunities: List[CRMLead]) -> Optional[float]:
        """Calculate average sales cycle in days for won opportunities"""
        cycles = []
        
        for opp in opportunities:
            if self._is_won(opp) and opp.create_date and opp.date_closed:
                delta = opp.date_closed - opp.create_date
                cycles.append(delta.days)
        
        return sum(cycles) / len(cycles) if cycles else None
    
    def _extract_name(self, name_field) -> Optional[str]:
        """Extract name from JSON field or return string"""
        if isinstance(name_field, dict):
            return name_field.get('en_US') or name_field.get(list(name_field.keys())[0])
        return str(name_field) if name_field else None

