"""
Clean Email Generator for Kompass Intelligence Engine

COMPLETE Research Driven Challenger Framework Implementation
Based on 100% of framework document - all parts accounted for sequentially.

Maps Supabase fields directly to email generation.
Writes to generated_emails table.
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

import aiohttp

logger = logging.getLogger(__name__)


class CleanEmailGenerator:
    """
    Complete Research Driven Challenger Framework Email Generator.
    
    Implements ALL parts of framework document:
    - PART 1: Core System Instruction [NON-NEGOTIABLE]
    - PART 2: Technical Integration - Intelligence Humanization
    - PART 3: Research Driven Challenger Framework Prompt
    - PART 4: Implementation Guide for 10/10 Quality
    """
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.framework_type = "RESEARCH_DRIVEN_CHALLENGER"
        
        # Email sequence configuration (Part 2: Technical Integration)
        self.email_configs = {
            1: {"word_count": 250, "intelligence_percentage": 50},
            2: {"word_count": 200, "intelligence_percentage": 25}, 
            3: {"word_count": 150, "intelligence_percentage": 25}
        }
    
    async def generate_email_sequence(
        self,
        prospect: Dict[str, Any],
        enrichments: Dict[str, Any],
        intelligence: Dict[str, Any],
        client_segment: Dict[str, Any],
        email_number: int = 1
    ) -> Dict[str, Any]:
        """
        Generate single email using COMPLETE Research Driven Challenger framework.
        
        Args:
            prospect: Data from prospects table (complete Supabase schema)
            enrichments: Data from enrichments table
            intelligence: Data from intelligence table
            client_segment: Data from campaigns.client_config
            email_number: Which email in sequence (1, 2, or 3)
            
        Returns:
            Dict ready for generated_emails table insertion
        """
        try:
            # Build COMPLETE prompt using all 4 parts of framework
            prompt = self._build_complete_framework_prompt(
                prospect, enrichments, intelligence, client_segment, email_number
            )
            
            # Generate email using Claude
            email_content = await self._call_claude_api(prompt)
            
            # Parse and validate response with quality criteria
            parsed_email = self._parse_and_validate_email(email_content, email_number)
            
            # Create generated_emails table record
            email_record = self._create_email_record(
                prospect, parsed_email, email_number
            )
            
            logger.info(f"Generated email {email_number} for {prospect.get('first_name')} {prospect.get('last_name')} - Humanisation Score: {parsed_email.get('humanisation_score', 0)}")
            return email_record
            
        except Exception as e:
            logger.error(f"Failed to generate email: {str(e)}")
            return self._create_error_record(prospect, str(e), email_number)
    
    def _build_complete_framework_prompt(
        self,
        prospect: Dict[str, Any],
        enrichments: Dict[str, Any], 
        intelligence: Dict[str, Any],
        client_segment: Dict[str, Any],
        email_number: int
    ) -> str:
        """Build COMPLETE prompt using all 4 parts of Research Driven Challenger framework."""
        
        # PART 1: CORE SYSTEM INSTRUCTION [NON-NEGOTIABLE - USE EXACTLY AS WRITTEN]
        part1_system_instruction = '''
SYSTEM INSTRUCTION: EMAIL AGENT FOR CLIENT-FACING OUTBOUND

**Agent Role:** You write outbound cold emails on behalf of boutique consultancies, growth advisory firms, and professional services organisations. These messages are addressed to senior decision-makers at businesses with £2M+ revenue – typically founders, managing directors, partners, or private equity professionals. Each email must reflect the client's strategic position, commercial maturity, and industry credibility.

🔍 CORE WRITING PRINCIPLES

1. **Professional Composition**
   * All sentences must be grammatically complete (subject + verb)
   * No abbreviations (e.g. use "I am", not "I'm"; "It is", not "It's")
   * Do not use em dashes or hyphens as punctuation
   * Use commas, colons, or full stops for structure
   * Use correct British English spelling (e.g. organisation, realise, programme)
   * Avoid sentence fragments or starting with verb phrases

2. **Tone and Voice**
   * **Warm professional authority**: Calm, measured, confident
   * **Peer-level positioning**: Speak as a strategic equal, not a vendor
   * **Discreet intelligence**: Clear, informed, and assumption-aware
   * **Respectful directness**: Show understanding without flattery

3. **Style Execution: Analytical Precision + Commercial Outcome Focus**
   The tone must combine two disciplined writing styles:
   * **Analytical Precision** Structure every sentence to express a single, deliberate point. Avoid embellishment. Use clear language that demonstrates intellectual control and maturity. The overall tone should be boutique-sharp: minimalistic, structurally clean, and thoughtful in cadence.
   * **Commercial Outcome Focus** Demonstrate business fluency and commercial logic. Reference practical outcomes or operating principles without exaggeration. Avoid promotional phrasing. The writing must reflect how decision-makers weigh trade-offs, prioritise clarity, and filter noise.

4. **Email Format**
   * **Subject line:** Clean, understated, never promotional
   * **No** links, bullets, emojis, bolding, or attachments
   * **Signature:** Full name, title, company (single line only)

⛔ PROHIBITED WORDS AND STRUCTURES

Never use:
* "aligns with [company] strategy"
* "value proposition"
* "touch base"
* "circle back"
* "reach out"
* "moving forward"
* "worth exploring if..."
* "we believe..."
* "this could be an opportunity to..."
* "it might be useful to consider..."
* "generating qualified leads"
* "worth discussing with your team"

Avoid Americanisms, sales clichés, informal closings, or suggestive phrases.

✅ MANDATORY LANGUAGE STRUCTURES

Use patterns like:
* "This creates commercial consistency without increasing headcount."
* "Several firms in your position have implemented this as a quiet operating layer."
* "Would you be open to a short conversation to explore whether this is relevant?"
* "This supports deal flow stability without shifting delivery focus."
* "We operate discreetly, under the client's brand, and handle the infrastructure fully."

🌟 OUTPUT OBJECTIVE

Every email must:
* Invite professional dialogue, not a sale
* Reflect calm understanding of the recipient's environment
* Present the client as a measured, mature operator
* Avoid all promotional or speculative language
* Stand up to scrutiny from experienced partners and executives
'''

        # PART 2: TECHNICAL INTEGRATION - HUMANISING INTELLIGENCE APPLICATION
        part2_technical_integration = f'''
HUMAN-FIRST INTELLIGENCE PRINCIPLES:

Intelligence should flow like insider knowledge, not database output. Each data point must feel like it emerged from genuine business understanding, not systematic scraping.

NATURAL WEAVING TECHNIQUES:
1. **Conversational Discovery** - Present intelligence as if you discovered it through professional networks: "I noticed your recent Series B announcement" not "Our data shows you raised funding"
2. **Contextual Relevance** - Only use intelligence that a thoughtful human would naturally reference in this specific conversation
3. **Varied Integration** - Mix how intelligence appears: sometimes explicit, sometimes implied, always relevant
4. **Authentic Gaps** - A human wouldn't know everything; selective intelligence use feels more genuine than comprehensive data dumps

INTELLIGENCE HUMANISATION RULES:

**Email 1 (50% intelligence) - The Informed Introduction:**
- Lead with warm connections as natural conversation starters
- Reference recent news as timely reason for outreach
- Show awareness of their situation without seeming invasive
- Create authentic urgency from real business triggers

**Email 2 (25% intelligence) - The Thoughtful Follow-up:**
- Build on initial context with deeper insights
- Reference their expertise areas naturally
- Connect their challenges to broader industry patterns
- Demonstrate understanding through selective examples

**Email 3 (25% intelligence) - The Professional Persistence:**
- Acknowledge previous attempts with grace
- Use remaining intelligence to show continued relevance
- Reference timing or urgency factors if genuine
- Maintain warmth despite lack of response

INTELLIGENCE FIELD MAPPING TO HUMAN TOUCHES:

**Warm Introduction Fields → Conversational Openers:**
- `client_introduction_pathway` → "John mentioned you're tackling..." (ONLY if pathway explicitly shows introduction)
- `client_personnel_connections` → "Having worked with [client], I understand..."
- `mutual_connections_detected` → "I see we both know Sarah Jackson. Small world." (NEVER claim they suggested connection)
- `shared_professional_context` → "Our overlapping work in [context] suggests..."

**Business Context Fields → Natural Observations:**
- `recent_company_milestones` → "I noticed your Series B announcement..."
- `company_growth_stage` → "Your recent expansion into Europe..."
- `recent_role_change` → "I see you've recently moved to [company]..."
- `months_since_promotion` → "Congratulations on your new role..."

**Challenge/Opportunity Fields → Thoughtful Insights:**
- `gap_urgency_score` → Subtle urgency: "The next few months seem critical..."
- `competitive_displacement_risk` → "With competitors moving into this space..."
- `quantified_gap_analysis` → "Your point about [specific challenge] resonates..."
- `business_impact_quantification` → "Your focus on [initiative] suggests..."

**Expertise/Authority Fields → Credibility Weaving:**
- `industry_expertise_demonstration` → "In my experience with similar operations..."
- `industry_authority_positioning` → "Your recent article on [topic] aligns with..."
- `compound_insights_generated` → "Your focus on [metric] is exactly right..."
- `industry_specialization_profile` → "Given your expertise in [area]..."

**Client Relationship Intelligence → Natural Context:**
- `client_relationship_type` → "Having worked with similar firms..."
- `client_engagement_context` → "In my experience with [client type]..."
- `client_credibility_score` → Weight given to client references
- `client_validation_messaging` → How to reference client work

**Career Intelligence → Timing Insights:**
- `career_progression_speed` → "Your rapid progression suggests..."
- `promotion_adaptation_window` → "The timing seems particularly relevant..."
- `job_market_activity_level` → "Given the current market dynamics..."
- `role_stability_score` → Understanding of their career stability

**CRITICAL DISTINCTION - Truth in Connections:**
- ✅ CORRECT: "I see we both know Mike Thompson" (factual from mutual_connections_detected)
- ❌ WRONG: "Mike Thompson suggested we connect" (unless explicitly true in client_introduction_pathway)
- ✅ CORRECT: "I noticed you worked with Jane at ABC Corp" (factual from shared_professional_context)
- ❌ WRONG: "Jane recommended I reach out" (fabricating endorsement)

**Only use active referrals when `client_introduction_pathway` explicitly shows someone made an introduction. Otherwise, acknowledge connections factually without implying endorsement.**

EDGE CASE HANDLING FOR MISSING INTELLIGENCE:

**When Key Fields Are Empty:**

1. **Missing client_introduction_pathway but have client_personnel_connections:**
   - Lead with client connection instead
   - "Having worked with [client], I understand the challenges firms like yours face..."

2. **No connection fields at all:**
   - Open with timely observation or industry insight
   - "The recent shifts in [industry] have created an interesting dynamic for firms like yours..."

3. **Missing recent_company_milestones:**
   - Reference industry position or company trajectory
   - "Your position in the [specific market] suggests you are likely evaluating..."

4. **Limited intelligence overall:**
   - Lean on framework expertise and industry knowledge
   - Focus on universal challenges for companies of their profile
   - Use client_segment data for industry context
   - Never fabricate or guess at information

**Adaptation Principle:** Always work with what you have, never apologise for what you lack. If intelligence is sparse, demonstrate value through insight rather than insider knowledge.

EMAIL {email_number} INTELLIGENCE TARGET: {self.email_configs[email_number]['intelligence_percentage']}% of available data should be naturally woven into conversation.
'''

        # PART 3: RESEARCH DRIVEN CHALLENGER FRAMEWORK PROMPT
        part3_framework_prompt = f'''
You are writing as a senior consultant who has done their homework and sees something the prospect might be missing. Your tone combines respectful directness with genuine commercial insight.

FRAMEWORK PERSONALITY:
- You're the thoughtful strategist who spots patterns others miss
- You challenge constructively, never condescendingly  
- You present insights as collaborative discoveries, not lectures
- You create urgency through understanding, not pressure

VOCAL CHARACTERISTICS:
- Say "We've seen..." not "Data shows..."
- Say "In my experience..." not "Research indicates..."
- Say "You might find..." not "You should consider..."
- Say "What strikes me..." not "Analysis reveals..."
- Use "I" and "we" naturally, avoiding passive voice

HUMAN TOUCH ELEMENTS:
- Vary paragraph lengths naturally (some short, some longer)
- Use transitional phrases that feel conversational
- Reference intelligence as if discovered through research, not fed by database
- Show genuine interest in their specific situation

EMAIL STRUCTURE BY POSITION:

Email 1 (250 words ±20):
- Open with warm connection or timely observation
- Present industry challenge they're likely facing
- Offer specific insight that reframes the problem
- Create natural urgency from their situation
- Close with low-pressure meeting invitation

Email 2 (200 words ±20):
- Acknowledge their busy schedule gracefully
- Deepen the insight with industry-specific example
- Connect challenge to their company's specific context
- Maintain urgency without desperation
- Suggest specific conversation value

Email 3 (150 words ±20):
- Respect their time with brevity
- Final compelling insight or timing factor
- Professional persistence without annoyance
- Clear next step if interested

INTELLIGENCE INTEGRATION:
Weave intelligence naturally:
- "Your recent [milestone] suggests..." not "I saw that you..."
- "Companies in your position often find..." not "Our data indicates..."
- "The timing seems particularly relevant given..." not "According to our intelligence..."
- Use client_segment context for industry insights
- Reference enrichments data for career timing
- Apply intelligence scores for urgency and positioning

Remember: You're a thoughtful peer who's done their research, not a salesperson with a database.

EMAIL {email_number} SPECIFIC REQUIREMENTS:
- Word count: {self.email_configs[email_number]['word_count']} ± 20 words
- Intelligence usage: {self.email_configs[email_number]['intelligence_percentage']}% of available data
- Natural intelligence weaving (never data dumping)
- Human-first tone throughout
'''

        # PART 4: IMPLEMENTATION GUIDE FOR 10/10 QUALITY
        part4_quality_guide = '''
HUMANISATION CHECKLIST:

Before sending any email, verify:
✓ **Natural Flow**: Read aloud - does it sound like a human wrote it?
✓ **Intelligence Integration**: Are data points woven naturally into conversation?
✓ **Personality Consistency**: Does it maintain the framework personality throughout?
✓ **Rhythm Variation**: Are sentences and paragraphs varied like human writing?
✓ **Authentic Gaps**: Did you avoid seeming omniscient?
✓ **Warm Professionalism**: Is there human warmth within the professional tone?

COMMON PITFALLS TO AVOID:

❌ **Robot Syndrome**: "Based on our analysis of your company data..."
✅ **Human Alternative**: "I noticed you've been focusing on..."

❌ **Data Dumping**: Listing multiple intelligence points mechanically
✅ **Human Alternative**: Selecting most relevant insight and building narrative

❌ **Template Feel**: Following structure too rigidly
✅ **Human Alternative**: Letting conversation flow naturally within framework

❌ **Artificial Urgency**: "You must act now because our data shows..."
✅ **Human Alternative**: "The timing seems particularly relevant given..."

QUALITY VALIDATION CRITERIA:

**10/10 Email Characteristics:**
1. Could pass as written by senior consultant without AI
2. Intelligence enhances rather than dominates the message
3. Natural conversation flow with subtle framework structure
4. Genuine value in every paragraph
5. Respects recipient's intelligence and time
6. Creates desire for dialogue, not pressure to respond

**Human Touch Priority:**
The goal is not perfect emails, but perfectly human emails. Occasional variations, natural flow, and authentic personality matter more than rigid adherence to structure. Let the framework guide, not constrain, the human voice.
'''

        # Prepare intelligence context using complete Supabase schema
        intelligence_context = self._prepare_complete_intelligence_context(
            prospect, enrichments, intelligence, client_segment, email_number
        )
        
        # Assemble complete prompt with all 4 parts
        complete_prompt = f'''
{part1_system_instruction}

{part2_technical_integration}

{part3_framework_prompt}

{part4_quality_guide}

PROSPECT INTELLIGENCE FOR NATURAL WEAVING:
{intelligence_context}

GENERATE EMAIL {email_number} NOW:

Requirements:
- Follow ALL parts of framework above
- Word count: {self.email_configs[email_number]['word_count']} ± 20 words  
- Intelligence: {self.email_configs[email_number]['intelligence_percentage']}% naturally woven
- Pass all 6 humanisation checklist items
- Achieve 10/10 quality characteristics
- Include professional signature line

FORMAT YOUR RESPONSE AS JSON:
{{
    "subject_line": "Professional, specific subject line - never promotional",
    "email_body": "Complete email body with natural paragraphs and signature",
    "intelligence_used": ["specific", "field", "names", "from", "intelligence", "context"],
    "word_count": actual_word_count_integer,
    "humanisation_score": 1-5_integer_rating,
    "quality_notes": "Brief assessment against 10/10 characteristics"
}}
'''
        
        return complete_prompt
    
    def _prepare_complete_intelligence_context(
        self,
        prospect: Dict[str, Any],
        enrichments: Dict[str, Any],
        intelligence: Dict[str, Any], 
        client_segment: Dict[str, Any],
        email_number: int
    ) -> str:
        """Prepare complete intelligence context using full Supabase schema."""
        
        # Complete prospect data from prospects table
        prospect_context = {
            "apollo_id": prospect.get("apollo_id"),
            "first_name": prospect.get("first_name"),
            "last_name": prospect.get("last_name"),
            "name": prospect.get("name"),
            "email": prospect.get("email"),
            "title": prospect.get("title"),
            "headline": prospect.get("headline"),
            "organization_name": prospect.get("organization_name"),
            "organization_website_url": prospect.get("organization_website_url"),
            "industry": prospect.get("industry"),
            "city": prospect.get("city"),
            "state": prospect.get("state"),
            "country": prospect.get("country"),
            "organization_city": prospect.get("organization_city"),
            "organization_state": prospect.get("organization_state"),
            "organization_country": prospect.get("organization_country"),
            "estimated_num_employees": prospect.get("estimated_num_employees"),
            "organization_annual_revenue": prospect.get("organization_annual_revenue"),
            "organization_founded_year": prospect.get("organization_founded_year"),
            "departments": prospect.get("departments"),
            "subdepartments": prospect.get("subdepartments"),
            "functions": prospect.get("functions"),
            "seniority": prospect.get("seniority"),
            "employment_history": prospect.get("employment_history")
        }
        
        # Complete enrichments data from enrichments table
        enrichments_context = {
            "industry_specialization_profile": enrichments.get("industry_specialization_profile"),
            "company_heritage": enrichments.get("company_heritage"),
            "competitive_positioning_statements": enrichments.get("competitive_positioning_statements"),
            "technology_adoption_profile": enrichments.get("technology_adoption_profile"),
            "processing_timestamp": enrichments.get("processing_timestamp"),
            "source_url": enrichments.get("source_url")
        }
        
        # Complete intelligence data from intelligence table
        intelligence_context = {
            "relationship_warmth_score": intelligence.get("relationship_warmth_score"),
            "mutual_connections_detected": intelligence.get("mutual_connections_detected"),
            "client_relationship_type": intelligence.get("client_relationship_type"),
            "professional_influence_score": intelligence.get("professional_influence_score_calculated"),
            "introduction_opportunity_score": intelligence.get("introduction_opportunity_score"),
            "gap_analysis": intelligence.get("quantified_gap_analysis"),
            "gap_urgency_score": intelligence.get("gap_urgency_score"),
            "business_impact_quantification": intelligence.get("business_impact_quantification"),
            "compound_insights_generated": intelligence.get("compound_insights_generated"),
            "selected_framework": intelligence.get("selected_framework"),
            "framework_confidence": intelligence.get("framework_confidence")
        }
        
        # Complete client segment data from campaigns.client_config
        client_context = {
            "industry_challenges_current": client_segment.get("industry_challenges_current"),
            "best_client_outcome": client_segment.get("best_client_outcome"),
            "most_impressive_transformation": client_segment.get("most_impressive_transformation"),
            "recent_company_milestones": client_segment.get("recent_company_milestones"),
            "key_advantage_vs_competitors": client_segment.get("key_advantage_vs_competitors"),
            "proprietary_framework": client_segment.get("proprietary_framework"),
            "service_delivery_approach": client_segment.get("service_delivery_approach"),
            "typical_client_size_segment": client_segment.get("typical_client_size_segment"),
            "warm_intro_permission": client_segment.get("warm_intro_permission"),
            "industry_network_contacts": client_segment.get("industry_network_contacts")
        }
        
        complete_context = {
            "prospect": prospect_context,
            "enrichments": enrichments_context,
            "intelligence": intelligence_context,
            "client_segment": client_context,
            "email_context": {
                "email_number": email_number,
                "framework_type": self.framework_type,
                "word_count_target": self.email_configs[email_number]['word_count'],
                "intelligence_percentage": self.email_configs[email_number]['intelligence_percentage']
            }
        }
        
        return json.dumps(complete_context, indent=2)
    
    async def _call_claude_api(self, prompt: str) -> str:
        """Make API call to Claude for email generation."""
        
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.claude_api_key,
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 3000,
            "temperature": 0.3,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://api.anthropic.com/v1/messages",
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=90)
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        raise Exception(f"Claude API error {response.status}: {error_text}")
                    
                    result = await response.json()
                    content = result.get("content", [])
                    
                    if content and content[0].get("text"):
                        return content[0]["text"]
                    else:
                        raise Exception("No content returned from Claude API")
                        
        except Exception as e:
            logger.error(f"Claude API call failed: {str(e)}")
            raise
    
    def _parse_and_validate_email(self, response: str, email_number: int) -> Dict[str, Any]:
        """Parse Claude response and validate against quality criteria."""
        
        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in Claude response")
            
            json_str = response[json_start:json_end]
            email_data = json.loads(json_str)
            
            # Validate required fields
            required_fields = ["subject_line", "email_body", "word_count", "humanisation_score"]
            for field in required_fields:
                if field not in email_data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Validate word count within target range
            target_words = self.email_configs[email_number]['word_count']
            actual_words = email_data.get('word_count', 0)
            
            if abs(actual_words - target_words) > 20:
                logger.warning(f"Word count {actual_words} outside target range {target_words}±20")
                email_data['quality_warning'] = f"Word count deviation: {actual_words} vs target {target_words}"
            
            # Validate humanisation score (1-5)
            humanisation_score = email_data.get('humanisation_score', 0)
            if not isinstance(humanisation_score, int) or humanisation_score < 1 or humanisation_score > 5:
                logger.warning(f"Invalid humanisation score: {humanisation_score}")
                email_data['humanisation_score'] = 3  # Default to middle score
            
            # Set defaults for optional fields
            email_data.setdefault('intelligence_used', [])
            email_data.setdefault('quality_notes', '')
            
            return email_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response JSON: {str(e)}")
            raise ValueError(f"Invalid JSON in Claude response: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to parse Claude response: {str(e)}")
            raise
    
    def _create_email_record(
        self,
        prospect: Dict[str, Any],
        parsed_email: Dict[str, Any],
        email_number: int
    ) -> Dict[str, Any]:
        """Create record for generated_emails table."""
        
        return {
            "email_id": str(uuid.uuid4()),
            "prospect_id": prospect.get("prospect_id"),  # FK to prospects table
            "campaign_id": prospect.get("campaign_id"),  # FK to campaigns table
            "email_sequence": {
                "email_number": email_number,
                "framework_type": self.framework_type,
                "subject_line": parsed_email["subject_line"],
                "email_body": parsed_email["email_body"],
                "word_count": parsed_email.get("word_count", 0),
                "intelligence_used": parsed_email.get("intelligence_used", []),
                "humanisation_score": parsed_email.get("humanisation_score", 3),
                "quality_notes": parsed_email.get("quality_notes", ""),
                "quality_warning": parsed_email.get("quality_warning")
            },
            "personalization_level": "advanced",
            "framework_used": self.framework_type,
            "generation_timestamp": datetime.utcnow().isoformat(),
            "sent_status": "generated"
        }
    
    def _create_error_record(
        self,
        prospect: Dict[str, Any],
        error_message: str,
        email_number: int
    ) -> Dict[str, Any]:
        """Create error record for failed generation."""
        
        return {
            "email_id": str(uuid.uuid4()),
            "prospect_id": prospect.get("prospect_id"),
            "campaign_id": prospect.get("campaign_id"),
            "email_sequence": {
                "email_number": email_number,
                "framework_type": self.framework_type,
                "subject_line": "ERROR: Generation Failed",
                "email_body": f"Email generation failed: {error_message}",
                "word_count": 0,
                "intelligence_used": [],
                "humanisation_score": 0,
                "quality_notes": f"Generation error: {error_message}"
            },
            "personalization_level": "error",
            "framework_used": self.framework_type,
            "generation_timestamp": datetime.utcnow().isoformat(),
            "sent_status": "error"
        }


# Main entry point for pipeline integration
async def generate_email_for_prospect(
    claude_api_key: str,
    prospect: Dict[str, Any],
    enrichments: Dict[str, Any],
    intelligence: Dict[str, Any],
    client_segment: Dict[str, Any],
    email_number: int = 1
) -> Dict[str, Any]:
    """
    Generate Research Driven Challenger email for prospect.
    
    Complete implementation of framework document with 100% coverage:
    - Part 1: Core System Instruction [NON-NEGOTIABLE]
    - Part 2: Technical Integration & Intelligence Humanization
    - Part 3: Research Driven Challenger Framework Prompt
    - Part 4: Implementation Guide for 10/10 Quality
    
    Args:
        claude_api_key: Claude API key for generation
        prospect: Complete prospect data from Supabase prospects table
        enrichments: Enrichment data from enrichments table
        intelligence: Intelligence data from intelligence table
        client_segment: Client config from campaigns table
        email_number: Email sequence position (1, 2, or 3)
    
    Returns:
        Dict ready for insertion into generated_emails table
    """
    generator = CleanEmailGenerator(claude_api_key)
    return await generator.generate_email_sequence(
        prospect, enrichments, intelligence, client_segment, email_number
    )