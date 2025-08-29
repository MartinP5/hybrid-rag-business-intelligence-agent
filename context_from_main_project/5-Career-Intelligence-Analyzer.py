"""
Career Analyzer for Kompass Intelligence Engine

Simplified extraction of career intelligence logic from career_enrichment_fields_calculators.py
Maps to enrichments table career fields using simple dictionary input/output.

Business logic preserved exactly as implemented in original calculators.
"""

import logging
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class CareerAnalyzer:
    """
    Simplified career intelligence analyzer for Kompass pipeline.
    Takes Apollo prospect dictionary, returns career enrichment fields.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.CareerAnalyzer")
    
    def analyze_career_intelligence(self, prospect: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze career intelligence from Apollo prospect data.
        
        Args:
            prospect: Dictionary from apollo_importer.py with employment_history
            
        Returns:
            Dictionary with career enrichment fields for enrichments table
        """
        try:
            self.logger.debug(f"Analyzing career for {prospect.get('first_name')} {prospect.get('last_name')}")
            
            # Extract employment history
            employment_history = self._parse_employment_history(prospect.get('employment_history', {}))
            
            if not employment_history:
                return self._default_career_intelligence()
            
            # Find current role
            current_role = self._find_current_role(employment_history)
            if not current_role:
                return self._default_career_intelligence()
            
            # Calculate core career metrics
            career_intel = {}
            
            # Months since promotion (current role start)
            career_intel['months_since_promotion'] = self._calculate_months_in_current_role(current_role)
            
            # Promotion analysis
            promotion_info = self._analyze_promotion_pattern(current_role, employment_history)
            career_intel['promotion_type'] = promotion_info['type']
            career_intel['previous_job_title'] = promotion_info['previous_title']
            
            # Career stability and progression
            stability_info = self._analyze_career_stability(employment_history)
            career_intel['role_stability_score'] = stability_info['stability_score']
            career_intel['career_progression_speed'] = stability_info['progression_speed']
            
            # Tenure flags
            career_intel['new_company_tenure'] = self._is_new_company_tenure(career_intel['months_since_promotion'])
            career_intel['promotion_adaptation_window'] = self._is_in_adaptation_window(
                career_intel['months_since_promotion'], 
                career_intel['promotion_type']
            )
            
            # Job market activity
            career_intel['job_market_activity_level'] = self._analyze_job_market_activity(
                employment_history, 
                career_intel['months_since_promotion']
            )
            
            # Industry experience
            career_intel['industry_experience_years'] = self._calculate_industry_experience(
                employment_history, 
                prospect.get('industry')
            )
            
            # Recent role change description
            career_intel['recent_role_change'] = self._extract_recent_role_change(
                employment_history, 
                current_role, 
                career_intel['months_since_promotion']
            )
            
            # Career progression pattern
            career_intel['career_progression_pattern'] = self._analyze_career_progression_pattern(
                employment_history, 
                prospect.get('industry')
            )
            
            # Company growth stage
            career_intel['company_growth_stage'] = self._classify_company_growth_stage(
                prospect.get('organization_founded_year'),
                prospect.get('estimated_num_employees')
            )
            
            self.logger.debug("Career intelligence analysis completed successfully")
            return career_intel
            
        except Exception as e:
            self.logger.error(f"Career intelligence analysis failed: {str(e)}")
            return self._default_career_intelligence()
    
    def _parse_employment_history(self, employment_data: Any) -> List[Dict]:
        """Parse employment history from Apollo format."""
        if not employment_data:
            return []
        
        try:
            # Handle different formats from apollo_importer.py
            if isinstance(employment_data, dict) and 'jobs' in employment_data:
                return employment_data['jobs']
            elif isinstance(employment_data, list):
                return employment_data
            elif isinstance(employment_data, str):
                import json
                parsed = json.loads(employment_data)
                return parsed.get('jobs', []) if isinstance(parsed, dict) else parsed
        except Exception as e:
            self.logger.warning(f"Failed to parse employment history: {e}")
        
        return []
    
    def _find_current_role(self, employment_history: List[Dict]) -> Optional[Dict]:
        """Find current role in employment history."""
        for role in employment_history:
            if role.get('current', False):
                return role
        
        # Fallback: most recent role
        if employment_history:
            return employment_history[0]
        
        return None
    
    def _calculate_months_in_current_role(self, current_role: Dict) -> Optional[int]:
        """Calculate months since current role started."""
        start_date = current_role.get('start_date')
        if not start_date:
            return None
        
        try:
            # Parse start date (handle various formats)
            if isinstance(start_date, str):
                # Try common formats
                for fmt in ['%Y-%m-%d', '%Y-%m', '%Y']:
                    try:
                        start_dt = datetime.strptime(start_date, fmt)
                        break
                    except ValueError:
                        continue
                else:
                    return None
            else:
                return None
            
            # Calculate months difference
            now = datetime.now()
            months = (now.year - start_dt.year) * 12 + (now.month - start_dt.month)
            return max(0, months)
            
        except Exception as e:
            self.logger.warning(f"Failed to calculate months in role: {e}")
            return None
    
    def _analyze_promotion_pattern(self, current_role: Dict, employment_history: List[Dict]) -> Dict:
        """Analyze promotion pattern - exact logic from original."""
        current_org = current_role.get('organization_name', '')
        
        # Look for previous role at same company (internal promotion)
        for role in employment_history:
            if (not role.get('current', False) and 
                role.get('organization_name') and
                self._is_same_company(current_org, role['organization_name'])):
                return {
                    'type': 'internal',
                    'previous_title': role.get('title')
                }
        
        # Look for previous role at different company (external hire)
        previous_roles = [role for role in employment_history if not role.get('current', False)]
        if previous_roles:
            # Sort by start date
            try:
                previous_roles.sort(
                    key=lambda x: x.get('start_date', '1900-01-01'), 
                    reverse=True
                )
                return {
                    'type': 'external',
                    'previous_title': previous_roles[0].get('title')
                }
            except Exception:
                return {
                    'type': 'external',
                    'previous_title': previous_roles[0].get('title')
                }
        
        return {'type': 'new_hire', 'previous_title': None}
    
    def _is_same_company(self, company1: str, company2: str) -> bool:
        """Check if two company names are the same - exact logic from original."""
        if not company1 or not company2:
            return False
        
        # Normalize company names
        name1 = self._normalize_company_name(company1)
        name2 = self._normalize_company_name(company2)
        
        if name1 == name2:
            return True
        
        # Check substring match
        shorter, longer = (name1, name2) if len(name1) < len(name2) else (name2, name1)
        if len(shorter) >= 3 and shorter in longer:
            return True
        
        # Calculate similarity
        similarity = self._calculate_string_similarity(name1, name2)
        return similarity >= 0.85
    
    def _normalize_company_name(self, company_name: str) -> str:
        """Normalize company name - exact logic from original."""
        normalized = company_name.lower().strip()
        
        # Remove common suffixes
        suffixes = [
            r'\bcorporation\b', r'\bcorp\.?\b', r'\bincorporated\b', r'\binc\.?\b',
            r'\blimited\b', r'\bltd\.?\b', r'\bllc\b', r'\bplc\b', r'\bco\.?\b',
            r'\bcompany\b', r'\bgroup\b', r'\bholdings?\b'
        ]
        
        for suffix in suffixes:
            normalized = re.sub(suffix, '', normalized)
        
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def _calculate_string_similarity(self, str1: str, str2: str) -> float:
        """Calculate Levenshtein similarity - exact logic from original."""
        if not str1 or not str2:
            return 0.0
        
        len1, len2 = len(str1), len(str2)
        distance = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        
        for i in range(len1 + 1):
            distance[i][0] = i
        for j in range(len2 + 1):
            distance[0][j] = j
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if str1[i-1] == str2[j-1] else 1
                distance[i][j] = min(
                    distance[i-1][j] + 1,      # deletion
                    distance[i][j-1] + 1,      # insertion
                    distance[i-1][j-1] + cost  # substitution
                )
        
        max_len = max(len1, len2)
        return 1.0 - (distance[len1][len2] / max_len) if max_len > 0 else 1.0
    
    def _analyze_career_stability(self, employment_history: List[Dict]) -> Dict:
        """Analyze career stability - exact logic from original."""
        if len(employment_history) < 2:
            return {
                'stability_score': 5,
                'progression_speed': 'normal'
            }
        
        total_duration = 0
        role_count = 0
        
        for role in employment_history:
            duration = self._calculate_role_duration(role)
            if duration > 0:
                total_duration += duration
                role_count += 1
        
        if role_count == 0:
            return {
                'stability_score': 5,
                'progression_speed': 'normal'
            }
        
        avg_duration_months = total_duration / role_count
        
        # Determine stability and progression
        if avg_duration_months >= 48:  # 4+ years
            stability_score = 9
            progression_speed = 'slow'
        elif avg_duration_months >= 24:  # 2+ years
            stability_score = 7
            progression_speed = 'normal'
        elif avg_duration_months >= 12:  # 1+ year
            stability_score = 5
            progression_speed = 'normal'
        else:
            stability_score = 3
            progression_speed = 'fast'
        
        # Adjust for number of roles
        if role_count > 5:
            stability_score = max(1, stability_score - 1)
        
        return {
            'stability_score': stability_score,
            'progression_speed': progression_speed
        }
    
    def _calculate_role_duration(self, role: Dict) -> int:
        """Calculate role duration in months."""
        start_date = role.get('start_date')
        end_date = role.get('end_date')
        
        if not start_date:
            return 0
        
        try:
            # Parse dates
            start_dt = self._parse_date(start_date)
            if not start_dt:
                return 0
            
            if end_date:
                end_dt = self._parse_date(end_date)
                if end_dt:
                    months = (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month)
                    return max(0, months)
            
            # No end date - calculate to now
            now = datetime.now()
            months = (now.year - start_dt.year) * 12 + (now.month - start_dt.month)
            return max(0, months)
            
        except Exception:
            return 0
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse Apollo's standard ISO date format."""
        if not date_str:
            return None
        
        try:
            return datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            self.logger.warning(f"Invalid date format: {date_str}")
            return None
    
    def _is_new_company_tenure(self, months_in_role: Optional[int]) -> bool:
        """Check if new company tenure (< 12 months)."""
        return months_in_role is not None and months_in_role <= 12
    
    def _is_in_adaptation_window(self, months_in_role: Optional[int], promotion_type: str) -> bool:
        """Check if in promotion adaptation window."""
        return (promotion_type == 'internal' and 
                months_in_role is not None and 
                months_in_role <= 6)
    
    def _analyze_job_market_activity(self, employment_history: List[Dict], months_in_current_role: Optional[int]) -> str:
        """Analyze job market activity level - exact logic from original."""
        # Recent role change indicates activity
        if months_in_current_role is not None and months_in_current_role <= 6:
            return 'active'
        
        # Check for employment gaps
        has_gaps = self._has_employment_gaps(employment_history)
        if has_gaps:
            return 'passive'
        
        # Long tenure suggests stability
        if months_in_current_role is not None and months_in_current_role >= 24:
            return 'stable'
        
        return 'unknown'
    
    def _has_employment_gaps(self, employment_history: List[Dict]) -> bool:
        """Check for employment gaps."""
        if len(employment_history) < 2:
            return False
        
        # Sort by start date
        try:
            sorted_history = sorted(employment_history, key=lambda x: x.get('start_date', '1900-01-01'))
        except Exception:
            return False
        
        for i in range(len(sorted_history) - 1):
            role1 = sorted_history[i]
            role2 = sorted_history[i + 1]
            
            end_date1 = self._parse_date(role1.get('end_date', ''))
            start_date2 = self._parse_date(role2.get('start_date', ''))
            
            if end_date1 and start_date2:
                gap_months = (start_date2.year - end_date1.year) * 12 + (start_date2.month - end_date1.month)
                if gap_months > 3:  # 3+ month gap
                    return True
        
        return False
    
    def _calculate_industry_experience(self, employment_history: List[Dict], current_industry: Optional[str]) -> int:
        """Calculate years of industry experience."""
        if not current_industry or not employment_history:
            return 0
        
        industry_keywords = [current_industry.lower()]
        total_months = 0
        
        for role in employment_history:
            if self._is_same_industry(role.get('organization_name', ''), industry_keywords):
                duration = self._calculate_role_duration(role)
                total_months += duration
        
        return min(50, max(0, total_months // 12))
    
    def _is_same_industry(self, company_name: str, industry_keywords: List[str]) -> bool:
        """Check if company is in same industry - simplified."""
        if not company_name:
            return False
        
        company_lower = company_name.lower()
        return any(keyword in company_lower for keyword in industry_keywords)
    
    def _extract_recent_role_change(self, employment_history: List[Dict], current_role: Dict, months_in_current_role: Optional[int]) -> Optional[str]:
        """Extract recent role change description - exact logic from original."""
        if not employment_history or not current_role or not months_in_current_role or months_in_current_role > 24:
            return None
        
        try:
            current_title = current_role.get('title', 'Unknown Role')
            current_company = current_role.get('organization_name', 'Unknown Company')
            
            # Find previous role
            previous_role = None
            for role in employment_history:
                if not role.get('current', False) and role.get('title') and role.get('organization_name'):
                    if not previous_role or (role.get('start_date', '') > previous_role.get('start_date', '')):
                        previous_role = role
            
            if not previous_role:
                return f"New position as {current_title} at {current_company} ({months_in_current_role} months ago)"
            
            prev_title = previous_role.get('title', 'Previous Role')
            prev_company = previous_role.get('organization_name', 'Previous Company')
            
            # Internal vs external move
            if self._is_same_company(current_company, prev_company):
                if self._is_promotion(prev_title, current_title):
                    return f"Recently promoted from {prev_title} to {current_title} at {current_company} ({months_in_current_role} months ago)"
                else:
                    return f"Internal role change from {prev_title} to {current_title} at {current_company} ({months_in_current_role} months ago)"
            else:
                if self._is_promotion(prev_title, current_title):
                    return f"Hired as {current_title} at {current_company} from {prev_title} at {prev_company} ({months_in_current_role} months ago)"
                else:
                    return f"Career move to {current_title} at {current_company} from {prev_company} ({months_in_current_role} months ago)"
        
        except Exception as e:
            self.logger.warning(f"Failed to extract recent role change: {e}")
            return f"Recent role change to {current_title} at {current_company} ({months_in_current_role} months ago)"
    
    def _is_promotion(self, previous_title: str, current_title: str) -> bool:
        """Check if role change is a promotion."""
        if not previous_title or not current_title:
            return False
        
        prev_lower = previous_title.lower()
        curr_lower = current_title.lower()
        
        senior_indicators = ['senior', 'lead', 'principal', 'head of', 'director', 'vp', 'vice president', 'chief', 'manager']
        
        prev_count = sum(1 for indicator in senior_indicators if indicator in prev_lower)
        curr_count = sum(1 for indicator in senior_indicators if indicator in curr_lower)
        
        return curr_count > prev_count
    
    def _analyze_career_progression_pattern(self, employment_history: List[Dict], industry: Optional[str]) -> Optional[str]:
        """Analyze career progression pattern - simplified from original."""
        if not employment_history or len(employment_history) < 2:
            return None
        
        try:
            total_roles = len(employment_history)
            
            # Industry consistency
            if industry:
                same_industry_count = sum(1 for role in employment_history 
                                        if self._is_same_industry(role.get('organization_name', ''), [industry.lower()]))
                industry_consistency = same_industry_count / total_roles
                
                if industry_consistency >= 0.8:
                    return f"Deep {industry} industry expertise across {same_industry_count}/{total_roles} roles"
                elif industry_consistency >= 0.5:
                    return f"Strong {industry} industry experience with {same_industry_count}/{total_roles} relevant roles"
            
            # Mobility pattern
            stability_info = self._analyze_career_stability(employment_history)
            avg_tenure = stability_info.get('stability_score', 5)
            
            if avg_tenure >= 7:
                return "Career characterized by long-term tenure and deep organizational impact"
            elif avg_tenure >= 5:
                return "Balanced approach between role mastery and career advancement"
            else:
                return "Dynamic career with frequent role transitions and diverse experience"
        
        except Exception:
            return f"{total_roles} roles of professional experience"
    
    def _classify_company_growth_stage(self, founded_year: Optional[int], num_employees: Optional[str]) -> str:
        """Classify company growth stage."""
        try:
            current_year = datetime.now().year
            
            # Parse employee count
            employees = 0
            if num_employees:
                # Extract number from strings like "1-10", "11-50", "501-1000"
                numbers = re.findall(r'\d+', str(num_employees))
                if numbers:
                    employees = int(numbers[-1])  # Take the upper bound
            
            # Classify by age and size
            if founded_year:
                age = current_year - founded_year
                
                if age <= 3 and employees <= 50:
                    return 'startup'
                elif age <= 10 and employees <= 500:
                    return 'growth'
                elif age <= 20 or employees <= 5000:
                    return 'established'
                else:
                    return 'legacy'
            
            # Classify by size only
            if employees <= 50:
                return 'startup'
            elif employees <= 500:
                return 'growth'
            elif employees <= 5000:
                return 'established'
            else:
                return 'legacy'
        
        except Exception:
            return 'unknown'
    
    def _default_career_intelligence(self) -> Dict[str, Any]:
        """Return default career intelligence when analysis fails."""
        return {
            'months_since_promotion': None,
            'promotion_type': 'unknown',
            'previous_job_title': None,
            'career_progression_speed': 'unknown',
            'career_progression_pattern': None,
            'industry_experience_years': 0,
            'role_stability_score': 5,
            'new_company_tenure': False,
            'promotion_adaptation_window': False,
            'job_market_activity_level': 'unknown',
            'recent_role_change': None,
            'company_growth_stage': 'unknown'
        }


# Main function for pipeline integration
def analyze_prospect_career(prospect: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze career intelligence for a single prospect.
    
    Args:
        prospect: Dictionary from apollo_importer.py
        
    Returns:
        Dictionary with career fields for enrichments table
    """
    analyzer = CareerAnalyzer()
    return analyzer.analyze_career_intelligence(prospect)


# Example usage
if __name__ == "__main__":
    # Test with sample prospect data
    sample_prospect = {
        'first_name': 'John',
        'last_name': 'Smith',
        'industry': 'Technology',
        'organization_founded_year': 2015,
        'estimated_num_employees': '51-200',
        'employment_history': {
            'jobs': [
                {
                    'title': 'Senior Software Engineer',
                    'organization_name': 'TechCorp Inc',
                    'start_date': '2022-03-01',
                    'current': True
                },
                {
                    'title': 'Software Engineer',
                    'organization_name': 'StartupXYZ',
                    'start_date': '2020-01-01',
                    'end_date': '2022-02-28',
                    'current': False
                }
            ]
        }
    }
    
    result = analyze_prospect_career(sample_prospect)
    print("Career Intelligence Analysis:")
    for key, value in result.items():
        print(f"  {key}: {value}")
