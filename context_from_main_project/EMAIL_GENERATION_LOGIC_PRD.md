# Email Generation Logic - Product Requirements Document (PRD)

## Executive Summary

This PRD documents the core business logic and rules for the Kompass Intelligence Engine's sophisticated email generation system, extracted from three key components: Template Fusion Engine, Intelligence Campaign Integration, and Framework Selector Service.

## 1. FRAMEWORK SELECTION LOGIC

### 1.1 System Architecture Overview
**Campaign Types** determine **WHAT triggers the outreach** (intelligence-based timing)
**Sales Frameworks** determine **HOW to write the email** (communication style)

The system combines:
1. **Intelligence Analysis** → Identifies trigger (1 of 8 campaign types)
2. **Campaign Selection** → Chooses campaign type based on trigger confidence
3. **Framework Recommendation** → Selects 1 of 3 communication frameworks
4. **Email Generation** → Merges campaign context + framework style via Claude AI

### 1.2 Authority Framework Types (Communication Styles)
The system uses three specialized frameworks for different engagement strategies:

- **RESEARCH_DRIVEN_CHALLENGER**: For prospects who respond to data-driven insights and intellectual challenges
- **MEDDIC_BASED_EXECUTIVE**: For executive-level prospects requiring structured value propositions
- **CREDIBILITY_STACKING**: For prospects who need multiple proof points and authority signals

### 1.2 Framework Selection Scoring System

#### Confidence Levels
- **VERY_HIGH**: 1.0 (95%+ accuracy expected)
- **HIGH**: 0.85 (85-94% accuracy)
- **MEDIUM**: 0.70 (70-84% accuracy)
- **LOW**: 0.55 (55-69% accuracy)
- **VERY_LOW**: 0.30 (<55% accuracy)

#### Selection Confidence Calculation Formula
```
Overall Confidence = (Selection Confidence × 0.40) + 
                    (Validation Score × 0.30) + 
                    (Data Quality × 0.20) + 
                    (Selection Stability × 0.10)
```

### 1.3 Intelligence Field Weights for Framework Selection
The system weights Tier 1 intelligence fields for campaign triggering:

- **RECENT_ROLE_CHANGE**: 1.0 (Highest conversion trigger)
- **RECENT_ANNOUNCEMENTS**: 0.95 (Immediate timing opportunity)
- **PAIN_POINTS_EXPLICITLY_STATED**: 0.9 (Direct positioning relevance)
- **GROWTH_INITIATIVES**: 0.85 (Expansion opportunity)
- **LEADERSHIP_CHANGES**: 0.8 (Decision-maker access)
- **THOUGHT_LEADERSHIP_TOPICS**: 0.75 (Intellectual engagement)
- **PARTNERSHIP_MENTIONS**: 0.7 (Network connections)
- **CAREER_PROGRESSION_PATTERN**: 0.65 (Authority assessment)

## 2. CAMPAIGN CONFIGURATION MECHANICS

### 2.1 Campaign Types and Conversion Rates
Each campaign type has predefined priority, timing, and expected conversion rates:

| Campaign Type | Priority | Timing | Conversion Rate | Use Case |
|---------------|----------|---------|-----------------|-----------|
| ROLE_CHANGE_OUTREACH | CRITICAL | IMMEDIATE | 35% | New role transitions |
| PAIN_POINT_SOLUTION | HIGH | URGENT | 32% | Explicitly stated challenges |
| LEADERSHIP_TRANSITION | HIGH | URGENT | 30% | Organizational changes |
| ANNOUNCEMENT_FOLLOW_UP | HIGH | URGENT | 28% | Recent company news |
| GROWTH_INITIATIVE_POSITIONING | HIGH | SCHEDULED | 25% | Expansion/scaling |
| PARTNERSHIP_INTRODUCTION | MEDIUM | NURTURE | 22% | Network connections |
| THOUGHT_LEADERSHIP_ENGAGEMENT | MEDIUM | SCHEDULED | 18% | Intellectual collaboration |
| AUTHORITY_BUILDING | MEDIUM | NURTURE | 15% | Long-term positioning |

### 2.2 Campaign Timing Rules

#### Urgency Mapping
- **IMMEDIATE**: Within 24-48 hours (for role changes, announcements)
- **URGENT**: Within 1 week (high-priority triggers)
- **SCHEDULED**: Within 2-4 weeks (planned positioning)
- **NURTURE**: Ongoing relationship building

#### Optimal Send Times
- **Standard**: Tuesday-Thursday, 9-11 AM
- **High Priority**: Within 24-48 hours regardless of day
- **Follow-up Intervals**: [3, 7, 14] days (standard) or [2, 5, 10] days (urgent)

### 2.3 Multi-Trigger Campaign Logic
High-impact trigger combinations with enhanced conversion rates:

1. **RECENT_ROLE_CHANGE + GROWTH_INITIATIVES**: 40% conversion rate
2. **PAIN_POINTS_EXPLICITLY_STATED + RECENT_ANNOUNCEMENTS**: 38% conversion rate
3. **THOUGHT_LEADERSHIP_TOPICS + PARTNERSHIP_MENTIONS**: 25% conversion rate

**Requirements for Multi-Trigger Campaigns**:
- Combined confidence score > 0.6
- All trigger fields must be present with high confidence
- Automatic priority elevation to HIGH

## 3. PERSONALIZATION ENGINE

### 3.1 Personalization Levels Implementation
The system uses 3 distinct personalization levels that control email customization depth:

- **BASIC** (Standard): Company name, role, industry basics
  - Data Fields: company_name, first_name, industry, role
  - Claude Prompt Instruction: "Use standard personalization with company name and role details"
  - Variable Count: 4-6 basic variables per email

- **ADVANCED** (Intelligence-Driven): Trigger-based context with pain points and growth initiatives
  - Data Fields: All BASIC + trigger_event, business_focus, pain_points, growth_initiatives
  - Claude Prompt Instruction: "Incorporate intelligence triggers and business context"
  - Variable Count: 8-12 contextual variables per email

- **EXPERT** (Multi-Layered): Competitive positioning with authority building
  - Data Fields: All ADVANCED + competitive_context, authority_indicators, value_propositions
  - Claude Prompt Instruction: "Apply multi-layered competitive positioning with authority building"
  - Variable Count: 15-20 sophisticated variables per email

### 3.2 Variable Substitution Rules

#### Subject Line Intelligence-Based Selection Logic
```
IF intelligence_trigger == "role_change":
    RETURN "Congratulations on your new role at {company_name}"
ELIF intelligence_trigger == "announcement":  
    RETURN "Following up on {company_name}'s recent news"
ELIF intelligence_trigger == "growth_initiative":
    RETURN "Supporting {company_name}'s growth initiatives" 
ELIF intelligence_trigger == "thought_leadership":
    RETURN "Your insights on {topic} caught our attention"
ELSE:
    RETURN "Strategic partnership opportunity - {company_name}"
```

#### Opening Context Generation Rules by Personalization Level
```
SWITCH personalization_level:
  CASE BASIC:
    RETURN "Hi {first_name}, I've been following {company_name}..."
    
  CASE ADVANCED:  
    IF recent_role_change:
      RETURN "I noticed your recent move to {company_name}..."
    ELIF recent_announcements:
      RETURN "I saw the recent announcement about {company_name}..."
    ELIF pain_points_explicitly_stated:
      RETURN "I understand {company_name} is facing challenges with..."
    ELSE:
      RETURN "I've been following {company_name}'s progress and..."
      
  CASE EXPERT:
    COMBINE multiple intelligence layers:
    - Role transition context + competitive positioning
    - Industry expertise + specific pain points  
    - Authority indicators + value proposition angles
```

### 3.3 Value Proposition Angle Selection Logic

#### Intelligence-Based Value Proposition Algorithm
```
def select_value_proposition_angle(intelligence_data, personalization_level):
    if personalization_level == EXPERT:
        # Multi-factor competitive positioning
        if (intelligence_data.growth_initiatives AND 
            client_config.specialization_areas):
            return f"Accelerating growth through specialized {specialization}"
        elif (intelligence_data.pain_points_explicitly_stated AND
              competitive_context.differentiators):
            return f"Proven solutions for {specific_challenge} with {differentiator}"
            
    elif personalization_level == ADVANCED:
        # Single-factor intelligence matching  
        if intelligence_data.pain_points_explicitly_stated:
            return "Proven solutions for your specific challenges"
        elif intelligence_data.recent_role_change:
            return "Supporting leadership success in new roles"
        elif intelligence_data.growth_initiatives:
            return "Strategic support for your expansion goals"
            
    else: # BASIC level
        # Generic value proposition
        return f"Strategic {specialization} expertise"
```

#### Intelligence Trigger Weighting for Personalization
- **RECENT_ROLE_CHANGE** (1.0 weight): Highest personalization priority
- **PAIN_POINTS_EXPLICITLY_STATED** (0.9 weight): Direct solution positioning  
- **GROWTH_INITIATIVES** (0.85 weight): Expansion opportunity messaging
- **THOUGHT_LEADERSHIP_TOPICS** (0.75 weight): Intellectual engagement approach

### 3.4 Claude AI Integration Rules
The personalization level directly controls Claude AI prompt sophistication:

- **Template Generation Prompt**: Includes `personalization_level.value` instruction
- **Variable Requirements**: Level determines required vs optional personalization fields  
- **Content Depth**: Controls complexity of competitive positioning elements
- **Authority Building**: EXPERT level enables multi-layered authority progression

## 4. SEQUENCE GENERATION FLOW

### 4.1 Email Sequence Patterns Implementation
The system uses 3 distinct sequence patterns based on campaign psychology:

#### **PROGRESSIVE Pattern** (Building Authority)
- **Word Count Flow**: 100→150→200→250→300 words  
- **Logic**: Start with quick engagement, build complexity and authority over time
- **Best For**: Cold prospects, thought leadership campaigns, authority building
- **Conversion Timing**: Peak response typically in emails 3-4

#### **FRONT_LOADED Pattern** (Immediate Impact)
- **Word Count Flow**: 300→250→200→150→100 words
- **Logic**: Lead with comprehensive value proposition, then reinforce concisely
- **Best For**: High-priority prospects, pain point solutions, urgent opportunities  
- **Conversion Timing**: Peak response typically in emails 1-2

#### **CONSISTENT Pattern** (Steady Engagement)
- **Word Count Flow**: 200→200→200→200→200 words
- **Logic**: Maintain steady professional engagement without overwhelming
- **Best For**: Enterprise prospects, relationship building, nurture campaigns
- **Conversion Timing**: Steady response rate across all emails

### 4.2 Word Count Optimization Rules
- **SHORT Range** (100-150 words): Quick engagement, mobile-optimized, high open rates
- **MEDIUM Range** (200-250 words): Balanced approach, professional standard  
- **LONG Range** (300-350 words): Comprehensive positioning, authority demonstration

#### Word Count Selection Logic
```
IF campaign_urgency == "IMMEDIATE" AND personalization_level == "EXPERT":
    RETURN "FRONT_LOADED" pattern (300→250→200→150→100)
ELIF campaign_type == "THOUGHT_LEADERSHIP_ENGAGEMENT":
    RETURN "PROGRESSIVE" pattern (100→150→200→250→300)
ELIF prospect_seniority == "C_LEVEL":
    RETURN "CONSISTENT" pattern (200→200→200→200→200)
ELSE:
    RETURN pattern based on framework_selection.confidence_score
```

### 4.3 Sequence Timing Preferences Implementation

#### **AGGRESSIVE Timing** (High-Urgency Campaigns)
- **Intervals**: 2-day spacing between emails
- **Use Cases**: Role changes, immediate announcements, competitive opportunities
- **Total Duration**: 8-10 days for 5-email sequence
- **Expected Response**: 60% of responses within first 3 emails

#### **MODERATE Timing** (Standard Follow-Up)  
- **Intervals**: 4-day spacing between emails
- **Use Cases**: Growth initiatives, standard pain point solutions
- **Total Duration**: 16-20 days for 5-email sequence
- **Expected Response**: Steady distribution across all emails

#### **CONSERVATIVE Timing** (Relationship Building)
- **Intervals**: 7-day spacing between emails  
- **Use Cases**: Enterprise prospects, long-term positioning, authority building
- **Total Duration**: 28-35 days for 5-email sequence  
- **Expected Response**: 40% of responses in final 2 emails

### 4.4 Follow-Up Sequence Templates

#### Role Change Campaign
1. "Initial congratulations and value positioning"
2. "Case study sharing (similar role transitions)"
3. "Resource sharing (transition best practices)"
4. "Direct meeting request with specific agenda"

#### Pain Point Solution Campaign
1. "Pain point acknowledgment and empathy"
2. "Solution framework introduction"
3. "Case study with similar challenges"
4. "Consultation offer with specific outcomes"

### 4.5 AI Generation Parameters
- **Temperature**: 0.7 (balanced creativity and consistency)
- **Max Tokens**: 500 per email generation
- **Model**: Claude-3.5-Sonnet for sophisticated content
- **Fallback**: Mock generation for development/testing

## 5. CORE BUSINESS RULES

### 5.1 Intelligence Gap Identification Rules

#### Gap Detection Criteria Implementation
```
def identify_intelligence_gaps(prospect_data, tier_1_fields):
    gaps = []
    for field_name, field_data in tier_1_fields.items():
        field_value = prospect_data.get(field_name)
        field_confidence = field_data.get('confidence', 0.0)
        field_weight = field_data.get('weight', 0.0)
        
        if field_value IS EMPTY OR field_confidence < 0.6:
            gap = {
                'field_name': field_name,
                'priority_score': field_weight,
                'confidence_boost_potential': calculate_boost_potential(field_weight, field_confidence),
                'research_suggestions': generate_research_suggestions(field_name)
            }
            gaps.append(gap)
    
    return sorted(gaps, key=lambda x: x['priority_score'], reverse=True)
```

#### Confidence Boost Potential Calculation
```
def calculate_boost_potential(field_weight, current_confidence):
    # Maximum possible improvement based on field importance
    max_boost = field_weight × (1.0 - current_confidence)
    
    # Cap boost potential at 30% to prevent over-optimization
    confidence_boost_potential = MIN(max_boost, 0.3)
    
    # Apply diminishing returns for high-confidence fields
    if current_confidence > 0.8:
        confidence_boost_potential *= 0.5
        
    return confidence_boost_potential
```

### 5.2 Auto-Approval Threshold Logic Implementation

#### Threshold Calculation System
```
def calculate_approval_decision(confidence_scores, client_config):
    # Base threshold from client configuration (0.75-0.85 typical range)
    base_threshold = client_config.auto_approve_threshold
    
    # Calculate overall confidence using weighted formula
    overall_confidence = (
        confidence_scores.selection_confidence * 0.40 +
        confidence_scores.validation_score * 0.30 + 
        confidence_scores.data_quality * 0.20 +
        confidence_scores.selection_stability * 0.10
    )
    
    # Apply campaign urgency modifiers
    if campaign_urgency == "IMMEDIATE":
        effective_threshold = base_threshold - 0.05  # Lower bar for urgent campaigns
    elif campaign_urgency == "NURTURE": 
        effective_threshold = base_threshold + 0.05  # Higher bar for nurture campaigns
    else:
        effective_threshold = base_threshold
        
    # Make approval decision
    if overall_confidence >= effective_threshold:
        return "AUTO_APPROVE"
    elif overall_confidence >= (effective_threshold - 0.10):
        return "MANUAL_REVIEW"  
    else:
        return "ESCALATION"
```

#### Validation Failure Escalation Rules  
- **Single Validation Failure**: Continue with manual review
- **2+ Validation Failures**: Automatic escalation regardless of confidence
- **Data Quality < 0.5**: Immediate escalation with research recommendations
- **Framework Selection Confidence < 0.6**: Manual review required

### 5.3 Meeting Booking Rate Optimization System

#### Dynamic Call-to-Action Selection Logic
```
def select_call_to_action(campaign_type, personalization_level, confidence_score):
    base_cta = {
        "ROLE_CHANGE_OUTREACH": "Schedule a transition strategy discussion",
        "PAIN_POINT_SOLUTION": "Schedule a solution consultation", 
        "GROWTH_INITIATIVE_POSITIONING": "Discuss growth acceleration strategies",
        "THOUGHT_LEADERSHIP_ENGAGEMENT": "Exchange insights on industry trends",
        "LEADERSHIP_TRANSITION": "Schedule a leadership alignment conversation",
        "ANNOUNCEMENT_FOLLOW_UP": "Schedule a brief conversation about recent developments"
    }
    
    cta = base_cta.get(campaign_type, "Schedule a brief conversation")
    
    # Enhance CTA based on personalization level and confidence
    if personalization_level == "EXPERT" AND confidence_score > 0.8:
        cta += f" tailored to your specific {intelligence_context}"
    elif confidence_score > 0.75:
        cta += " about your current priorities"
        
    return cta
```

#### Meeting Booking Rate Targets and Optimization  
- **Role Change + High Confidence (>0.85)**: 12-15% booking rate target
- **Pain Point Solution + Multi-trigger**: 10-13% booking rate target  
- **Growth Initiative + EXPERT personalization**: 8-11% booking rate target
- **Standard Outreach + ADVANCED**: 5-8% booking rate target
- **Authority Building + BASIC**: 3-5% booking rate target

#### Booking Rate Optimization Rules
```
IF booking_rate < target_rate - 2%:
    RECOMMEND higher_personalization_level OR different_framework
    TRIGGER A/B_test_new_approach
    
IF booking_rate > target_rate + 3%:
    SCALE campaign_volume  
    DOCUMENT successful_pattern_for_reuse
    
IF booking_rate declining_trend > 7_days:
    ANALYZE campaign_fatigue
    SUGGEST sequence_pattern_variation
```

### 5.4 Campaign Performance Validation System

#### Success Metrics and Tracking
- **Response Rate Targets**:
  - High-confidence campaigns (>0.8): >15% target
  - Medium-confidence campaigns (0.6-0.8): >10% target  
  - Low-confidence campaigns (<0.6): >5% target
  
- **Meeting Booking Rate Targets**:
  - Optimal campaigns (multi-trigger + EXPERT): >8% target
  - Standard campaigns (single-trigger + ADVANCED): >5% target
  - Basic campaigns: >3% target

- **Confidence Accuracy Tracking**:
  - Track predicted vs actual performance weekly
  - Maintain >85% accuracy in confidence predictions
  - Flag campaigns with >20% prediction variance for analysis

- **Framework Selection Accuracy**:
  - Monitor A/B test results across all frameworks
  - Target >80% framework selection accuracy  
  - Continuous learning from campaign performance data

#### Performance Validation Checkpoints
1. **Pre-Send Validation** (Template Fusion Engine):
   - Template structure validation
   - Variable substitution completeness
   - Framework alignment verification
   
2. **Post-Send Validation** (Campaign Analytics):
   - 24-hour engagement metrics
   - 7-day response rate tracking
   - 30-day booking rate analysis

3. **Performance Trend Analysis**:
   - Weekly framework performance comparison
   - Monthly personalization level effectiveness review
   - Quarterly campaign type optimization assessment

#### Fallback Rules and Error Handling

##### System Failure Fallbacks
```
def handle_system_failures(failure_type, context):
    fallback_actions = {
        "FRAMEWORK_SELECTION_FAILURE": {
            "action": "DEFAULT_TO_RESEARCH_DRIVEN_CHALLENGER",
            "confidence_score": 0.6,
            "require_review": True
        },
        "CLAUDE_API_FAILURE": {
            "action": "USE_TEMPLATE_BASED_FALLBACK", 
            "template_source": "framework_specific_templates",
            "notify_admin": True
        },
        "CONFIDENCE_TOO_LOW": {
            "threshold": 0.5,
            "action": "REQUIRE_MANUAL_REVIEW",
            "trigger_research": True
        },
        "MISSING_CRITICAL_INTELLIGENCE": {
            "action": "TRIGGER_RESEARCH_WORKFLOW",
            "delay_campaign": True,
            "research_priority": "HIGH"
        }
    }
    
    return fallback_actions.get(failure_type, "ESCALATE_TO_ADMIN")
```

##### Quality Assurance Fallbacks
- **Template Generation Failure**: Revert to framework-specific templates with manual review required
- **Variable Substitution Errors**: Use fallback generic content with admin notification  
- **Personalization Data Missing**: Drop to lower personalization level automatically
- **Competitive Context Unavailable**: Generate without competitive positioning elements

##### Performance-Based Adjustments
- **Response Rate < 5% for 3+ campaigns**: Automatic framework reassessment
- **Booking Rate Declining >50% over 14 days**: Trigger campaign strategy review
- **Confidence Accuracy < 70%**: Pause auto-approval until system recalibration

### 5.5 Data Quality Requirements

#### Minimum Data Thresholds
- **Company Name**: Required (100% confidence)
- **Industry**: Recommended (>70% confidence)
- **Decision Maker Level**: Recommended (>60% confidence)
- **At Least One Tier 1 Field**: Required (>70% confidence)

#### Validation Checkpoints
1. **Input Validation**: Structure and required fields
2. **Intelligence Validation**: Confidence thresholds
3. **Framework Selection Validation**: Systematic scoring
4. **Output Validation**: Content quality and personalization

## 6. INTEGRATION REQUIREMENTS

### 6.1 Pipeline Dependencies
- **Prospect Intelligence Extractor**: Must complete successfully
- **Client Config Analyzer**: Must provide 30-field configuration
- **Framework Selector Service**: Must achieve >0.6 confidence
- **Competitive Positioning**: Enhanced personalization (optional)

### 6.2 Performance Requirements
- **Processing Time**: <2 seconds average per email generation
- **Throughput**: 100+ emails per minute capacity
- **Accuracy**: >85% framework selection accuracy
- **Availability**: 99.9% uptime for generation service

### 6.3 Monitoring and Analytics
- **Real-time Confidence Tracking**: Track selection accuracy trends  
- **Campaign Performance Analytics**: Monitor conversion rates by framework
- **Intelligence Gap Analysis**: Identify missing data patterns
- **A/B Testing Framework**: Continuous optimization of approaches

## Conclusion

This email generation system implements a sophisticated, intelligence-driven approach to B2B outreach that maintains the 95% delegation accuracy requirement through systematic framework selection, multi-layered personalization, and rigorous validation processes. The system balances automation with quality control to achieve high conversion rates while minimizing manual intervention.