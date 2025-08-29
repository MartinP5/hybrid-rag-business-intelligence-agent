"""
Relationship Scorer Module

Provides relationship scoring and intelligence algorithms for prospect evaluation.
Maps to intelligence table fields in Airtable schema.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class RelationshipType(Enum):
    """Client relationship classification types."""
    EXISTING_CLIENT = "existing_client"
    PAST_CLIENT = "past_client" 
    WARM_PROSPECT = "warm_prospect"
    COLD_PROSPECT = "cold_prospect"
    REFERRAL_SOURCE = "referral_source"
    INDUSTRY_PEER = "industry_peer"


@dataclass
class ConnectionWeight:
    """Connection strength weighting factors."""
    direct_connection: float = 1.0
    mutual_first_degree: float = 0.8
    mutual_second_degree: float = 0.5
    shared_company: float = 0.9
    shared_industry: float = 0.3
    shared_location: float = 0.2


class RelationshipScorer:
    """Core relationship scoring and intelligence engine."""
    
    def __init__(self):
        self.connection_weights = ConnectionWeight()
    
    def calculate_relationship_warmth(self, prospect: dict, client: dict) -> float:
        """
        Calculate relationship warmth score between prospect and client.
        Maps to: relationship_warmth_score (fldL4FTD27gwsKNn3)
        
        Args:
            prospect (dict): Prospect profile data
            client (dict): Client profile data
            
        Returns:
            float: Warmth score 0.0-1.0
        """
        if not prospect or not client:
            return 0.0
            
        warmth_score = 0.0
        
        # Direct connection check
        if self._has_direct_connection(prospect, client):
            warmth_score += 0.4
        
        # Mutual connections weight
        mutual_connections = self.detect_mutual_connections(prospect, client)
        if mutual_connections:
            warmth_score += min(0.3, len(mutual_connections) * 0.1)
        
        # Company/industry overlap
        if self._has_company_overlap(prospect, client):
            warmth_score += 0.2
        elif self._has_industry_overlap(prospect, client):
            warmth_score += 0.1
        
        # Geographic proximity
        if self._has_location_proximity(prospect, client):
            warmth_score += 0.1
        
        # Seniority level alignment (senior people tend to know each other)
        if self._has_seniority_alignment(prospect, client):
            warmth_score += 0.1
        
        return min(1.0, warmth_score)
    
    def detect_mutual_connections(self, prospect: dict, client: dict) -> list:
        """
        Detect mutual connections based on employment history overlap.
        Maps to: mutual_connections_detected (fld2DV74McSlBpVLA)
        
        Args:
            prospect (dict): Prospect profile data
            client (dict): Client profile data
            
        Returns:
            list: List of mutual connection profiles based on shared employment
        """
        if not prospect or not client:
            return []
        
        prospect_companies = self._extract_companies(prospect)
        client_companies = self._extract_companies(client)
        
        mutual_connections = []
        
        # Find shared companies as proxy for mutual connections
        shared_companies = set(p_comp.lower() for p_comp in prospect_companies) & \
                          set(c_comp.lower() for c_comp in client_companies)
        
        for company in shared_companies:
            # Create a mutual connection entry based on shared employment
            mutual_connection = {
                'name': f"Colleagues at {company.title()}",
                'company': company.title(),
                'title': 'Former/Current Colleagues',
                'connection_strength': 0.7,  # High strength for shared employment
                'linkedin_url': '',
                'relationship_context': 'colleague'
            }
            mutual_connections.append(mutual_connection)
        
        # Sort by connection strength
        mutual_connections.sort(key=lambda x: x['connection_strength'], reverse=True)
        
        return mutual_connections
    
    def classify_client_relationship(self, prospect: dict, client_portfolio: list) -> str:
        """
        Classify prospect's relationship type with client portfolio.
        Maps to: client_relationship_type (flddV3bKloSgQPLAG)
        
        Args:
            prospect (dict): Prospect profile data
            client_portfolio (list): List of existing client profiles
            
        Returns:
            str: Relationship classification
        """
        if not prospect:
            return RelationshipType.COLD_PROSPECT.value
        
        prospect_email = prospect.get('email', '').lower()
        prospect_company = prospect.get('organization_name', '').lower()
        prospect_name = f"{prospect.get('first_name', '')} {prospect.get('last_name', '')}".strip().lower()
        
        for client in client_portfolio:
            client_email = client.get('email', '').lower()
            client_company = client.get('organization_name', '').lower()
            client_name = f"{client.get('first_name', '')} {client.get('last_name', '')}".strip().lower()
            
            # Exact match on email or name
            if prospect_email == client_email or prospect_name == client_name:
                if client.get('status') == 'active':
                    return RelationshipType.EXISTING_CLIENT.value
                else:
                    return RelationshipType.PAST_CLIENT.value
            
            # Same company as existing client
            if prospect_company and client_company and prospect_company == client_company:
                return RelationshipType.WARM_PROSPECT.value
        
        # Check for referral indicators
        if self._is_referral_source(prospect, client_portfolio):
            return RelationshipType.REFERRAL_SOURCE.value
        
        # Check for industry peer indicators
        if self._is_industry_peer(prospect, client_portfolio):
            return RelationshipType.INDUSTRY_PEER.value
        
        # Check for warm prospect indicators
        warmth_indicators = self._calculate_warmth_indicators(prospect, client_portfolio)
        if warmth_indicators > 0.3:
            return RelationshipType.WARM_PROSPECT.value
        
        return RelationshipType.COLD_PROSPECT.value
    
    def calculate_professional_influence(self, prospect: dict) -> float:
        """
        Calculate professional influence score for prospect.
        Maps to: professional_influence_score (fldPzugPYUbpC369U)
        
        Args:
            prospect (dict): Prospect profile data
            
        Returns:
            float: Influence score 0.0-1.0
        """
        if not prospect:
            return 0.0
        
        influence_score = 0.0
        
        # Company size and position
        company_influence = self._calculate_company_influence(prospect)
        influence_score += company_influence * 0.3
        
        # Network size not available - use company size as proxy
        # Larger companies suggest larger professional networks
        org_name = prospect.get('organization_name', '')
        if org_name:
            # Known large companies suggest network influence
            large_companies = ['microsoft', 'google', 'amazon', 'apple', 'meta', 'netflix', 'tesla', 'salesforce']
            if any(company in org_name.lower() for company in large_companies):
                influence_score += 0.25
            else:
                influence_score += 0.1  # Assume some network for any organization
        
        # Industry recognition
        industry_recognition = self._calculate_industry_recognition(prospect)
        influence_score += industry_recognition * 0.2
        
        # Content engagement
        content_influence = self._calculate_content_influence(prospect)
        influence_score += content_influence * 0.15
        
        # Educational prestige
        education_influence = self._calculate_education_influence(prospect)
        influence_score += education_influence * 0.1
        
        return min(1.0, influence_score)
    
    def score_introduction_opportunity(self, connections: dict) -> float:
        """
        Score introduction opportunity based on connection analysis.
        Maps to: introduction_opportunity_score (fldtjqxHj9v8pHMIv)
        
        Args:
            connections (dict): Connection analysis data
            
        Returns:
            float: Introduction opportunity score 0.0-1.0
        """
        if not connections:
            return 0.0
        
        opportunity_score = 0.0
        
        # Mutual connection quality
        mutual_connections = connections.get('mutual_connections', [])
        if mutual_connections:
            # Weight by strongest mutual connection
            strongest_connection = max(mutual_connections, key=lambda x: x.get('connection_strength', 0))
            opportunity_score += strongest_connection.get('connection_strength', 0) * 0.4
            
            # Additional mutual connections bonus
            opportunity_score += min(0.2, (len(mutual_connections) - 1) * 0.05)
        
        # Connection recency
        recency_score = self._calculate_connection_recency(connections)
        opportunity_score += recency_score * 0.2
        
        # Connection context relevance
        context_relevance = self._calculate_context_relevance(connections)
        opportunity_score += context_relevance * 0.2
        
        return min(1.0, opportunity_score)
    
    # Helper methods
    
    def _has_direct_connection(self, prospect: dict, client: dict) -> bool:
        """Check if prospect and client are directly connected via LinkedIn or employment."""
        # Use LinkedIn URLs for direct connection detection
        prospect_linkedin = prospect.get('linkedin_url', '')
        client_linkedin = client.get('linkedin_url', '')
        
        if prospect_linkedin and client_linkedin:
            return prospect_linkedin.lower() == client_linkedin.lower()
        
        # Check employment history for company overlap as proxy for connection
        return self._has_company_overlap(prospect, client)
    
    def _has_company_overlap(self, prospect: dict, client: dict) -> bool:
        """Check for current or past company overlap."""
        prospect_companies = self._extract_companies(prospect)
        client_companies = self._extract_companies(client)
        
        for p_company in prospect_companies:
            for c_company in client_companies:
                if p_company.lower() == c_company.lower():
                    return True
        return False
    
    def _has_industry_overlap(self, prospect: dict, client: dict) -> bool:
        """Check for industry overlap."""
        prospect_industry = prospect.get('industry', '').lower()
        client_industry = client.get('industry', '').lower()
        
        if prospect_industry and client_industry:
            return prospect_industry == client_industry
        return False
    
    def _has_location_proximity(self, prospect: dict, client: dict) -> bool:
        """Check for geographic proximity using available location fields."""
        # Check city match
        prospect_city = prospect.get('city', '').lower().strip()
        client_city = client.get('city', '').lower().strip()
        
        if prospect_city and client_city and prospect_city == client_city:
            return True
        
        # Check state match
        prospect_state = prospect.get('state', '').lower().strip()
        client_state = client.get('state', '').lower().strip()
        
        if prospect_state and client_state and prospect_state == client_state:
            return True
            
        # Check country match (less proximity but still relevant)
        prospect_country = prospect.get('country', '').lower().strip()
        client_country = client.get('country', '').lower().strip()
        
        return prospect_country and client_country and prospect_country == client_country
    
    def _has_seniority_alignment(self, prospect: dict, client: dict) -> bool:
        """Check if prospect and client have similar seniority levels."""
        prospect_seniority = prospect.get('seniority', '').lower()
        client_seniority = client.get('seniority', '').lower()
        
        prospect_title = prospect.get('title', '').lower()
        client_title = client.get('title', '').lower()
        
        # Direct seniority match
        if prospect_seniority and client_seniority:
            return prospect_seniority == client_seniority
        
        # Title-based seniority matching
        senior_indicators = ['senior', 'principal', 'lead', 'director', 'vp', 'president', 'ceo']
        prospect_is_senior = any(indicator in prospect_title for indicator in senior_indicators)
        client_is_senior = any(indicator in client_title for indicator in senior_indicators)
        
        return prospect_is_senior == client_is_senior
    
    def _has_educational_overlap(self, prospect: dict, client: dict) -> bool:
        """Educational overlap not available - removed functionality."""
        # No education data available in current schema
        return False
    
    def _calculate_communication_history(self, prospect: dict, client: dict) -> float:
        """Communication history not available - removed functionality."""
        # No interaction tracking available in current schema
        return 0.0
    
    def _extract_connections(self, profile: dict) -> list:
        """Extract connections from employment history."""
        # Use employment history as proxy for connections
        employment_history = profile.get('employment_history', [])
        connections = []
        
        if isinstance(employment_history, list):
            for job in employment_history:
                if isinstance(job, dict) and job.get('organization_name'):
                    connections.append({
                        'company': job.get('organization_name', ''),
                        'title': job.get('title', ''),
                        'start_date': job.get('start_date'),
                        'end_date': job.get('end_date')
                    })
        
        return connections
    
    def _extract_companies(self, profile: dict) -> list:
        """Extract company list from profile using available fields."""
        companies = []
        
        # Current organization
        if profile.get('organization_name'):
            companies.append(profile['organization_name'])
        
        # Past companies from employment history
        employment_history = profile.get('employment_history', [])
        if isinstance(employment_history, list):
            for job in employment_history:
                if isinstance(job, dict) and job.get('organization_name'):
                    companies.append(job['organization_name'])
        
        return companies
    
    def _are_same_person(self, conn1: dict, conn2: dict) -> bool:
        """Check if two connection profiles represent the same person."""
        if conn1.get('linkedin_id') and conn2.get('linkedin_id'):
            return conn1['linkedin_id'] == conn2['linkedin_id']
        
        if conn1.get('email') and conn2.get('email'):
            return conn1['email'].lower() == conn2['email'].lower()
        
        # Name-based matching as fallback
        name1 = f"{conn1.get('first_name', '')} {conn1.get('last_name', '')}".strip().lower()
        name2 = f"{conn2.get('first_name', '')} {conn2.get('last_name', '')}".strip().lower()
        
        return name1 == name2 and len(name1) > 0
    
    def _calculate_connection_strength(self, conn1: dict, conn2: dict) -> float:
        """Calculate connection strength based on employment overlap."""
        strength = 0.3  # Base connection strength
        
        # Same company bonus
        if conn1.get('company', '').lower() == conn2.get('company', '').lower():
            strength += 0.4
        
        # Overlapping time periods bonus (if we have dates)
        if conn1.get('start_date') and conn2.get('start_date'):
            strength += 0.3
        
        return min(1.0, strength)
    
    def _determine_relationship_context(self, conn1: dict, conn2: dict) -> str:
        """Determine the context of the mutual connection relationship."""
        if conn1.get('company', '').lower() == conn2.get('company', '').lower():
            return "colleague"
        
        if conn1.get('industry', '').lower() == conn2.get('industry', '').lower():
            return "industry_peer"
        
        return "professional_network"
    
    def _is_referral_source(self, prospect: dict, client_portfolio: list) -> bool:
        """Check if prospect could be a referral source."""
        prospect_industry = prospect.get('industry', '').lower()
        prospect_title = prospect.get('title', '').lower()
        
        # Check for service provider indicators
        referral_industries = ['consulting', 'legal', 'accounting', 'marketing', 'recruiting']
        referral_titles = ['partner', 'principal', 'director', 'vp', 'president', 'ceo']
        
        return any(industry in prospect_industry for industry in referral_industries) or \
               any(title in prospect_title for title in referral_titles)
    
    def _is_industry_peer(self, prospect: dict, client_portfolio: list) -> bool:
        """Check if prospect is an industry peer."""
        prospect_industry = prospect.get('industry', '').lower()
        
        for client in client_portfolio:
            if client.get('industry', '').lower() == prospect_industry:
                return True
        return False
    
    def _calculate_warmth_indicators(self, prospect: dict, client_portfolio: list) -> float:
        """Calculate overall warmth indicators score."""
        warmth = 0.0
        
        for client in client_portfolio:
            connection_warmth = self.calculate_relationship_warmth(prospect, client)
            warmth = max(warmth, connection_warmth)
        
        return warmth
    
    def _calculate_company_influence(self, prospect: dict) -> float:
        """Calculate influence based on company reputation and position."""
        org_name = prospect.get('organization_name', '').lower()
        title = prospect.get('title', '').lower()
        seniority = prospect.get('seniority', '').lower()
        
        # Company reputation score based on well-known companies
        company_score = 0.0
        if org_name:
            # Fortune 500 / well-known companies
            prestigious_companies = [
                'microsoft', 'google', 'amazon', 'apple', 'meta', 'netflix', 'tesla', 'salesforce',
                'mckinsey', 'bain', 'bcg', 'goldman sachs', 'morgan stanley', 'jpmorgan',
                'deloitte', 'pwc', 'ey', 'kpmg', 'accenture', 'ibm', 'oracle'
            ]
            if any(company in org_name for company in prestigious_companies):
                company_score = 0.8
            else:
                company_score = 0.3  # Any named organization has some influence
        
        # Title/seniority score
        title_score = 0.0
        executive_titles = ['ceo', 'cto', 'cfo', 'president', 'vp', 'director', 'founder', 'owner']
        for exec_title in executive_titles:
            if exec_title in title or exec_title in seniority:
                title_score = 1.0
                break
        
        if title_score == 0.0:
            manager_titles = ['manager', 'lead', 'head', 'principal', 'senior']
            for mgr_title in manager_titles:
                if mgr_title in title or mgr_title in seniority:
                    title_score = 0.6
                    break
        
        return (company_score + title_score) / 2
    
    def _calculate_industry_recognition(self, prospect: dict) -> float:
        """Calculate industry recognition based on seniority and title."""
        # Use seniority and title as proxy for industry recognition
        seniority = prospect.get('seniority', '').lower()
        title = prospect.get('title', '').lower()
        
        recognition_score = 0.0
        
        # Senior positions indicate recognition
        senior_indicators = ['senior', 'principal', 'lead', 'director', 'vp', 'president', 'ceo', 'cto', 'cfo']
        for indicator in senior_indicators:
            if indicator in seniority or indicator in title:
                recognition_score += 0.3
                break
        
        # Industry-specific leadership roles
        leadership_titles = ['head of', 'chief', 'founder', 'owner', 'partner']
        for leadership in leadership_titles:
            if leadership in title:
                recognition_score += 0.4
                break
                
        return min(1.0, recognition_score)
    
    def _calculate_content_influence(self, prospect: dict) -> float:
        """Content influence not available - use seniority as proxy."""
        # Use seniority and title as proxy for influence since social metrics unavailable
        seniority = prospect.get('seniority', '').lower()
        title = prospect.get('title', '').lower()
        
        influence_score = 0.0
        
        # Executive titles suggest influence
        executive_titles = ['ceo', 'president', 'founder', 'owner', 'managing director']
        for exec_title in executive_titles:
            if exec_title in title:
                influence_score = 0.8
                break
        
        # VP and Director level
        if influence_score == 0.0:
            vp_director_titles = ['vp', 'vice president', 'director', 'head of']
            for vp_title in vp_director_titles:
                if vp_title in title:
                    influence_score = 0.6
                    break
        
        # Senior individual contributors
        if influence_score == 0.0:
            senior_titles = ['senior', 'principal', 'lead', 'chief']
            for senior_title in senior_titles:
                if senior_title in seniority or senior_title in title:
                    influence_score = 0.4
                    break
                    
        return influence_score
    
    def _calculate_education_influence(self, prospect: dict) -> float:
        """Educational influence not available - removed functionality."""
        # No education data available in current schema
        return 0.0
    
    def _calculate_connection_recency(self, connections: dict) -> float:
        """Calculate connection recency based on employment dates."""
        mutual_connections = connections.get('mutual_connections', [])
        if not mutual_connections:
            return 0.0
        
        # Since we don't have interaction data, assume all connections are reasonably recent
        # if they have employment history data (proxy for active LinkedIn presence)
        recent_connections = [c for c in mutual_connections if c.get('company')]
        
        if not recent_connections:
            return 0.3  # Default moderate recency
        
        return min(1.0, len(recent_connections) / len(mutual_connections))
    
    def _calculate_context_relevance(self, connections: dict) -> float:
        """Calculate connection context relevance."""
        mutual_connections = connections.get('mutual_connections', [])
        if not mutual_connections:
            return 0.0
        
        relevant_contexts = ['colleague', 'industry_peer']
        relevant_count = sum(1 for c in mutual_connections 
                           if c.get('relationship_context') in relevant_contexts)
        
        return relevant_count / len(mutual_connections)