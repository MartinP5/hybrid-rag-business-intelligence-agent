"""
Intelligence Analysis Module - MVP Production Version

Analyzes available data to select framework and identify enrichment gaps.
Works with actual Kompass data fields, no fantasy scoring.
"""

from typing import Dict, Any, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class FrameworkType(Enum):
    """Available email frameworks"""
    RESEARCH_DRIVEN_CHALLENGER = "research_driven_challenger"
    MEDDIC_EXECUTIVE = "meddic_executive"
    CREDIBILITY_STACKING = "credibility_stacking"


class IntelligenceAnalyzer:
    """Analyzes prospect intelligence for framework selection and gap identification."""
    
    def analyze_prospect(self, prospect_data: Dict[str, Any], 
                         enrichment_data: Dict[str, Any],
                         intelligence_data: Dict[str, Any],
                         client_segment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main analysis function that returns actionable intelligence.
        
        Args:
            prospect_data: From prospects table
            enrichment_data: From enrichments table (C4AI fields)
            intelligence_data: From intelligence table (Neo4j results)
            client_segment: From client_segments table
            
        Returns:
            Dictionary with framework selection and intelligence analysis
        """
        
        # Combine all data sources
        combined_data = {
            **prospect_data,
            **enrichment_data,
            **intelligence_data,
            **client_segment
        }
        
        # Analyze data completeness
        gaps = self._analyze_data_gaps(combined_data)
        
        # Select framework based on available data
        framework = self._select_framework(combined_data)
        
        # Generate insights from available data
        insights = self._generate_insights(combined_data)
        
        return {
            "framework_type": framework["type"],
            "framework_selected": framework["name"],
            "quantified_gap_analysis": gaps,
            "gap_urgency_score": self._calculate_urgency(gaps),
            "business_impact_quantification": self._quantify_impact(gaps),
            "compound_insights_generated": insights
        }
    
    def _analyze_data_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Identify missing data that affects outreach quality.
        
        Simple binary: either we have useful data or we don't.
        """
        
        gaps = {
            "missing_fields": [],
            "completeness_score": 0.0,
            "ready_to_send": False
        }
        
        # Must-have fields for any outreach
        required = ["email", "first_name", "organization_name"]
        
        # Nice-to-have fields that improve personalisation
        valuable = [
            "competitive_positioning_statements",
            "industry_specialization_profile", 
            "technology_adoption_profile",
            "company_heritage",
            "mutual_connections_detected",
            "client_introduction_pathway"
        ]
        
        # Check required fields
        missing_required = [f for f in required if not data.get(f)]
        if missing_required:
            gaps["missing_fields"].extend(missing_required)
            gaps["ready_to_send"] = False
        else:
            gaps["ready_to_send"] = True
        
        # Check valuable fields (don't distinguish quality - either useful or not)
        missing_valuable = [f for f in valuable if not data.get(f) 
                          or (isinstance(data.get(f), str) and len(data.get(f).strip()) < 20)]
        gaps["missing_fields"].extend(missing_valuable)
        
        # Simple completeness score
        total_fields = len(required) + len(valuable)
        missing_count = len(gaps["missing_fields"])
        gaps["completeness_score"] = round(1 - (missing_count / total_fields), 2)
        
        return gaps
    
    def _calculate_urgency(self, gaps: Dict[str, Any]) -> int:
        """
        Calculate urgency score (1-100) based on data gaps.
        
        Higher score = Less ready for outreach.
        Lower score = Good to go.
        """
        
        # Can't send at all
        if not gaps["ready_to_send"]:
            return 100
        
        # Score based on completeness
        completeness = gaps["completeness_score"]
        
        if completeness > 0.8:
            return 10  # Excellent data, proceed
        elif completeness > 0.6:
            return 25  # Good data, could be better
        elif completeness > 0.4:
            return 50  # Minimal data, consider enriching
        else:
            return 75  # Very sparse, should enrich first
    
    def _quantify_impact(self, gaps: Dict[str, Any]) -> Dict[str, Any]:
        """
        Quantify business impact of data gaps.
        
        Returns practical metrics about outreach effectiveness.
        """
        
        impact = {
            "can_send_email": len(gaps["missing_critical"]) == 0,
            "personalisation_level": "high",
            "expected_response_rate": "3-5%",
            "positioning_strength": "strong"
        }
        
        # Adjust based on gaps
        if gaps["missing_critical"]:
            impact["can_send_email"] = False
            impact["expected_response_rate"] = "0%"
            return impact
        
        missing_count = len(gaps["missing_valuable"])
        
        if missing_count == 0:
            # Full intelligence available
            impact["personalisation_level"] = "high"
            impact["expected_response_rate"] = "3-5%"
            impact["positioning_strength"] = "strong"
        elif missing_count <= 2:
            # Good intelligence
            impact["personalisation_level"] = "moderate"
            impact["expected_response_rate"] = "2-3%"
            impact["positioning_strength"] = "moderate"
        else:
            # Limited intelligence
            impact["personalisation_level"] = "basic"
            impact["expected_response_rate"] = "0.5-1%"
            impact["positioning_strength"] = "generic"
        
        # Check for warm intro opportunity
        if gaps.get("mutual_connections_detected") or gaps.get("client_introduction_pathway"):
            impact["warm_intro_available"] = True
            impact["expected_response_rate"] = "5-8%"  # Warm intros perform better
        
        return impact
    
    def _select_framework(self, data: Dict[str, Any]) -> Dict[str, str]:
        """
        Select email framework based on available data and prospect profile.
        
        Currently returns Research-Driven Challenger as the single active framework.
        Structure preserved for future framework additions.
        """
        
        # Extract key indicators for future framework selection
        title = str(data.get("title", "")).lower()
        seniority = str(data.get("seniority", "")).lower()
        company_size = data.get("estimated_num_employees", 0)
        positioning_data = data.get("competitive_positioning_statements", "")
        heritage_data = data.get("company_heritage", "")
        warm_intro = data.get("client_introduction_pathway")
        
        # Future framework selection logic (ready for activation)
        # Preserved for when MEDDIC_EXECUTIVE and CREDIBILITY_STACKING are ready
        
        framework_indicators = {
            "has_warm_intro": bool(warm_intro),
            "is_executive": any(term in title for term in ["chief", "vp", "president", "director", "head"]),
            "is_senior": seniority in ["senior", "executive", "director"],
            "is_enterprise": company_size > 100,
            "has_positioning": bool(positioning_data and len(positioning_data) > 50),
            "has_heritage": bool(heritage_data and len(heritage_data) > 30)
        }
        
        # Log indicators for future framework tuning
        logger.debug(f"Framework indicators: {framework_indicators}")
        
        # MVP: Always return Research-Driven Challenger
        # This structure makes it trivial to add framework selection later
        return {
            "type": FrameworkType.RESEARCH_DRIVEN_CHALLENGER.value,
            "name": "Research-Driven Challenger",
            "indicators": framework_indicators  # Preserved for analysis
        }
    
    def _generate_insights(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate actionable insights from available data.
        
        Optimised for Research-Driven Challenger framework but structured
        for future framework-specific insights.
        """
        
        insights = {
            "primary_angle": None,
            "supporting_points": [],
            "avoid_topics": [],
            "timing_factors": [],
            "challenger_hooks": []  # Specific to Research-Driven Challenger
        }
        
        # Warm introduction is always primary if available
        if data.get("client_introduction_pathway"):
            insights["primary_angle"] = f"Warm introduction: {data['client_introduction_pathway']}"
            insights["challenger_hooks"].append("Leverage referral credibility before challenging")
            
        elif data.get("mutual_connections_detected"):
            connections = data["mutual_connections_detected"]
            if isinstance(connections, list) and connections:
                insights["primary_angle"] = f"Mutual connection: {connections[0]}"
                insights["challenger_hooks"].append("Use shared context to establish peer-level dialogue")
                
        # Research-Driven Challenger specific angles
        elif data.get("competitive_positioning_statements"):
            positioning = data["competitive_positioning_statements"]
            insights["primary_angle"] = "Challenge current approach"
            insights["challenger_hooks"].append(f"Challenge assumption in: {positioning[:100]}...")
            
        elif data.get("recent_company_milestones"):
            insights["primary_angle"] = "Post-milestone complexity"
            insights["supporting_points"].append(data["recent_company_milestones"])
            insights["challenger_hooks"].append("Success creates complexity - challenge their readiness")
            
        else:
            insights["primary_angle"] = "Industry pattern disruption"
            insights["challenger_hooks"].append("Challenge industry conventional wisdom")
        
        # Add challenger-specific supporting points
        if data.get("industry_challenges_current"):
            insights["supporting_points"].append("Industry challenge awareness")
            insights["challenger_hooks"].append("Reframe their understanding of the challenge")
            
        if data.get("technology_adoption_profile"):
            tech_profile = data["technology_adoption_profile"]
            if "advanced" in tech_profile.lower():
                insights["supporting_points"].append("Sophisticated technology user")
                insights["challenger_hooks"].append("Challenge: Is technology solving the right problem?")
            else:
                insights["supporting_points"].append("Technology transformation opportunity")
                insights["challenger_hooks"].append("Challenge: Falling behind digital leaders")
        
        # Timing factors crucial for challenger approach
        months_since_promotion = data.get("months_since_promotion")
        if months_since_promotion and months_since_promotion < 6:
            insights["timing_factors"].append(f"New in role ({months_since_promotion} months)")
            insights["challenger_hooks"].append("New leader = window for challenging status quo")
            
        if data.get("promotion_adaptation_window"):
            insights["timing_factors"].append("In adaptation period")
            insights["challenger_hooks"].append("Perfect timing to introduce new perspectives")
            
        if data.get("recent_role_change") == "new_company":
            insights["timing_factors"].append("Recently joined company")
            insights["challenger_hooks"].append("Fresh eyes - challenge inherited assumptions")
        
        # What to avoid in challenger messaging
        competitors = data.get("main_direct_competitors", "")
        if competitors:
            insights["avoid_topics"].append(f"Direct comparison to: {competitors}")
            
        if data.get("key_advantage_vs_competitors"):
            # Don't challenge what they're already good at
            insights["avoid_topics"].append("Challenging their stated strengths")
            
        if not data.get("email_status") == "valid":
            insights["avoid_topics"].append("Email validation needed before sending")
        
        return insights


# Convenience functions for external use

def analyze_prospect_intelligence(
    prospect_email: str,
    database_connection
) -> Dict[str, Any]:
    """
    Analyze intelligence for a specific prospect.
    
    Args:
        prospect_email: Email address of prospect
        database_connection: Database connection object
        
    Returns:
        Complete intelligence analysis
    """
    
    analyzer = IntelligenceAnalyzer()
    
    # Fetch data from database
    prospect_data = database_connection.fetch_one(
        "SELECT * FROM prospects WHERE email = %s", 
        (prospect_email,)
    )
    
    enrichment_data = database_connection.fetch_one(
        "SELECT * FROM enrichments WHERE prospect_id = %s",
        (prospect_data["id"],)
    ) or {}
    
    intelligence_data = database_connection.fetch_one(
        "SELECT * FROM intelligence WHERE prospect_email = %s",
        (prospect_email,)
    ) or {}
    
    client_segment = database_connection.fetch_one(
        "SELECT * FROM client_segments WHERE id = %s",
        (prospect_data["client_segment_id"],)
    ) or {}
    
    # Run analysis
    return analyzer.analyze_prospect(
        prospect_data,
        enrichment_data,
        intelligence_data,
        client_segment
    )


def bulk_analyze_prospects(
    client_segment_id: str,
    database_connection,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Analyze multiple prospects for a client segment.
    
    Args:
        client_segment_id: Client segment to analyze
        database_connection: Database connection
        limit: Maximum prospects to analyze
        
    Returns:
        List of intelligence analyses
    """
    
    analyzer = IntelligenceAnalyzer()
    results = []
    
    # Fetch prospects
    prospects = database_connection.fetch_all(
        """
        SELECT p.*, e.*, i.*
        FROM prospects p
        LEFT JOIN enrichments e ON p.id = e.prospect_id
        LEFT JOIN intelligence i ON p.email = i.prospect_email
        WHERE p.client_segment_id = %s
        LIMIT %s
        """,
        (client_segment_id, limit)
    )
    
    # Get client segment data once
    client_segment = database_connection.fetch_one(
        "SELECT * FROM client_segments WHERE id = %s",
        (client_segment_id,)
    )
    
    # Analyze each prospect
    for prospect in prospects:
        try:
            analysis = analyzer.analyze_prospect(
                prospect,
                prospect,  # Already joined
                prospect,  # Already joined
                client_segment
            )
            analysis["prospect_email"] = prospect["email"]
            results.append(analysis)
            
        except Exception as e:
            logger.error(f"Failed to analyze {prospect.get('email')}: {e}")
            continue
    
    return results


if __name__ == "__main__":
    # Example usage
    analyzer = IntelligenceAnalyzer()
    
    # Test data
    test_data = {
        "email": "john@example.com",
        "first_name": "John",
        "title": "VP of Sales",
        "seniority": "senior",
        "organization_name": "TechCorp",
        "estimated_num_employees": 500,
        "competitive_positioning_statements": "Leader in AI-driven sales automation with 10 years experience",
        "client_introduction_pathway": "Sarah Johnson suggested I reach out"
    }
    
    result = analyzer.analyze_prospect(test_data, {}, {}, {})
    print(f"Framework: {result['framework_selected']}")
    print(f"Urgency: {result['gap_urgency_score']}")
    print(f"Insights: {result['compound_insights_generated']}")
