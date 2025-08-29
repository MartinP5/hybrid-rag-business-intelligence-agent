"""
Neo4j Warm Introduction Service for Complete Client Network Mapping

Maps client network relationships (4 types) to prospect employment histories 
to find warm introduction pathways. Integrates with Supabase for data persistence.

Key Features:
- Portfolio companies (client_portfolio_companies)
- Industry network contacts (industry_network_contacts) 
- Peer validation sources (peer_validation_sources_segment)
- Past client references (past_client_references)
- Employment history analysis from prospects table  
- Graph-based relationship mapping with 4 relationship types
- Introduction opportunity scoring
- Results stored in intelligence table
"""

import logging
import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

import asyncpg
from neo4j import GraphDatabase, Transaction
from python_dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


@dataclass
class WarmIntroduction:
    """Represents a warm introduction opportunity."""
    
    prospect_email: str
    prospect_name: str
    client_name: str
    connection_company: str
    relationship_type: str  # 'portfolio', 'industry_network', 'peer_validation', 'past_client'
    introduction_type: str  # 'direct', 'current', 'colleague'
    relationship_strength: float
    pathway_description: str
    employment_overlap_start: Optional[str] = None
    employment_overlap_end: Optional[str] = None


class Neo4jWarmIntroService:
    """Neo4j service for warm introduction detection via all client network relationships."""
    
    def __init__(self):
        """Initialize Neo4j and Supabase connections."""
        self.neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD", "password")
        self.database_url = os.getenv("DATABASE_URL")
        
        # Initialize Neo4j driver
        self.driver = GraphDatabase.driver(
            self.neo4j_uri, 
            auth=(self.neo4j_user, self.neo4j_password)
        )
        
        logger.info(f"Neo4j Warm Introduction Service initialized: {self.neo4j_uri}")
    
    async def initialize_graph_schema(self) -> None:
        """Create Neo4j constraints and indexes for optimal performance."""
        
        constraints = [
            "CREATE CONSTRAINT person_email IF NOT EXISTS FOR (p:Person) REQUIRE p.email IS UNIQUE",
            "CREATE CONSTRAINT company_name IF NOT EXISTS FOR (c:Company) REQUIRE c.name IS UNIQUE",
            "CREATE CONSTRAINT client_id IF NOT EXISTS FOR (cl:Client) REQUIRE cl.client_segment_id IS UNIQUE"
        ]
        
        indexes = [
            "CREATE INDEX person_name IF NOT EXISTS FOR (p:Person) ON (p.name)",
            "CREATE INDEX company_domain IF NOT EXISTS FOR (c:Company) ON (c.domain)",
            "CREATE INDEX worked_at_dates IF NOT EXISTS FOR ()-[r:WORKED_AT]-() ON (r.start_date, r.end_date)",
            "CREATE INDEX relationship_type IF NOT EXISTS FOR ()-[r:PORTFOLIO|INDUSTRY_NETWORK|PEER_VALIDATION|PAST_CLIENT]-() ON (r.relationship_type)"
        ]
        
        with self.driver.session() as session:
            for constraint in constraints:
                try:
                    session.run(constraint)
                    logger.debug(f"Created constraint: {constraint}")
                except Exception as e:
                    logger.debug(f"Constraint may already exist: {e}")
            
            for index in indexes:
                try:
                    session.run(index)
                    logger.debug(f"Created index: {index}")
                except Exception as e:
                    logger.debug(f"Index may already exist: {e}")
    
    async def get_supabase_connection(self) -> asyncpg.Connection:
        """Get Supabase PostgreSQL connection."""
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable not set")
        
        return await asyncpg.connect(self.database_url)
    
    async def ingest_client_network_data(self) -> None:
        """Load all client network relationships from Supabase into Neo4j."""
        
        conn = await self.get_supabase_connection()
        
        try:
            # Query client segments with all network relationship fields
            query = """
            SELECT 
                id as client_segment_id,
                client_name,
                client_portfolio_companies,
                industry_network_contacts,
                peer_validation_sources_segment,
                past_client_references
            FROM client_segments 
            WHERE (client_portfolio_companies IS NOT NULL AND client_portfolio_companies != '')
               OR (industry_network_contacts IS NOT NULL AND industry_network_contacts != '')
               OR (peer_validation_sources_segment IS NOT NULL AND peer_validation_sources_segment != '')
               OR (past_client_references IS NOT NULL AND past_client_references != '')
            """
            
            rows = await conn.fetch(query)
            logger.info(f"Found {len(rows)} clients with network relationship data")
            
            with self.driver.session() as session:
                for row in rows:
                    client_data = {
                        'client_segment_id': row['client_segment_id'],
                        'client_name': row['client_name'],
                        'portfolio_companies': self._parse_company_list(row['client_portfolio_companies']),
                        'industry_network': self._parse_company_list(row['industry_network_contacts']),
                        'peer_validation': self._parse_company_list(row['peer_validation_sources_segment']),
                        'past_clients': self._parse_company_list(row['past_client_references'])
                    }
                    
                    session.execute_write(self._create_client_network_graph, client_data)
                    
        finally:
            await conn.close()
    
    def _parse_company_list(self, data: str) -> List[str]:
        """Parse company list from various input formats (JSON, comma-separated, line-separated)."""
        if not data:
            return []
        
        # Handle JSON array format
        try:
            if data.strip().startswith('['):
                return json.loads(data)
        except json.JSONDecodeError:
            pass
        
        # Handle line-separated format (one per line)
        if '\n' in data:
            companies = [company.strip() for company in data.split('\n')]
            return [c for c in companies if c and not c.startswith('#')]  # Filter empty and comments
        
        # Handle comma-separated format
        companies = [company.strip() for company in data.split(',')]
        return [c for c in companies if c]  # Filter out empty strings
    
    @staticmethod
    def _create_client_network_graph(tx: Transaction, client_data: Dict) -> None:
        """Create client and all network relationship nodes in Neo4j."""
        
        # Create client node
        client_query = """
        MERGE (cl:Client {client_segment_id: $client_segment_id})
        SET cl.name = $client_name
        RETURN cl
        """
        
        tx.run(client_query, 
               client_segment_id=client_data['client_segment_id'],
               client_name=client_data['client_name'])
        
        # Create relationship mappings for all 4 network types
        relationship_mappings = [
            ('portfolio_companies', 'PORTFOLIO', 'Portfolio Company'),
            ('industry_network', 'INDUSTRY_NETWORK', 'Industry Network Contact'),
            ('peer_validation', 'PEER_VALIDATION', 'Peer Validation Source'),
            ('past_clients', 'PAST_CLIENT', 'Past Client Reference')
        ]
        
        for field_name, rel_type, description in relationship_mappings:
            companies = client_data.get(field_name, [])
            
            for company_name in companies:
                if not company_name:
                    continue
                
                # Create company node and relationship
                company_query = f"""
                MERGE (c:Company {{name: $company_name}})
                SET c.domain = $domain
                WITH c
                MATCH (cl:Client {{client_segment_id: $client_segment_id}})
                MERGE (cl)-[r:{rel_type}]->(c)
                SET r.relationship_type = $relationship_type,
                    r.description = $description
                """
                
                # Extract domain from company name (simplified)
                domain = company_name.lower().replace(' ', '').replace('&', 'and') + '.com'
                
                tx.run(company_query,
                       company_name=company_name,
                       domain=domain,
                       client_segment_id=client_data['client_segment_id'],
                       relationship_type=rel_type.lower(),
                       description=description)
    
    async def ingest_prospect_employment_data(self) -> None:
        """Load prospect employment histories from Supabase into Neo4j."""
        
        conn = await self.get_supabase_connection()
        
        try:
            query = """
            SELECT 
                email,
                first_name,
                last_name,
                organization_name as current_company,
                employment_history
            FROM prospects 
            WHERE employment_history IS NOT NULL 
            AND employment_history != '[]'
            """
            
            rows = await conn.fetch(query)
            logger.info(f"Found {len(rows)} prospects with employment history")
            
            with self.driver.session() as session:
                for row in rows:
                    prospect_data = {
                        'email': row['email'],
                        'name': f"{row['first_name']} {row['last_name']}".strip(),
                        'current_company': row['current_company'],
                        'employment_history': self._parse_employment_history(row['employment_history'])
                    }
                    
                    session.execute_write(self._create_prospect_employment_graph, prospect_data)
                    
        finally:
            await conn.close()
    
    def _parse_employment_history(self, employment_data) -> List[Dict]:
        """Parse employment history from Supabase JSONB format."""
        if not employment_data:
            return []
        
        try:
            if isinstance(employment_data, str):
                return json.loads(employment_data)
            elif isinstance(employment_data, list):
                return employment_data
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse employment history: {employment_data}")
        
        return []
    
    @staticmethod
    def _create_prospect_employment_graph(tx: Transaction, prospect_data: Dict) -> None:
        """Create prospect and employment relationship nodes in Neo4j."""
        
        # Create person node
        person_query = """
        MERGE (p:Person {email: $email})
        SET p.name = $name, p.current_company = $current_company
        RETURN p
        """
        
        tx.run(person_query,
               email=prospect_data['email'],
               name=prospect_data['name'],
               current_company=prospect_data['current_company'])
        
        # Create current company relationship
        if prospect_data['current_company']:
            current_company_query = """
            MERGE (c:Company {name: $company_name})
            WITH c
            MATCH (p:Person {email: $email})
            MERGE (p)-[:CURRENTLY_AT]->(c)
            """
            
            tx.run(current_company_query,
                   company_name=prospect_data['current_company'],
                   email=prospect_data['email'])
        
        # Create employment history relationships
        for job in prospect_data['employment_history']:
            if not job.get('organization_name'):
                continue
            
            employment_query = """
            MERGE (c:Company {name: $company_name})
            WITH c
            MATCH (p:Person {email: $email})
            MERGE (p)-[r:WORKED_AT]->(c)
            SET r.title = $title,
                r.start_date = $start_date,
                r.end_date = $end_date
            """
            
            tx.run(employment_query,
                   company_name=job['organization_name'],
                   email=prospect_data['email'],
                   title=job.get('title', ''),
                   start_date=job.get('start_date', ''),
                   end_date=job.get('end_date', ''))
    
    def find_warm_introductions(self) -> List[WarmIntroduction]:
        """Find all warm introduction opportunities via all client network relationships."""
        
        warm_intros = []
        
        # Define all relationship types to query
        relationship_types = [
            ('PORTFOLIO', 'portfolio'),
            ('INDUSTRY_NETWORK', 'industry_network'),
            ('PEER_VALIDATION', 'peer_validation'),
            ('PAST_CLIENT', 'past_client')
        ]
        
        with self.driver.session() as session:
            for neo4j_rel, rel_name in relationship_types:
                
                # Query 1: Direct employment at client network companies
                direct_query = f"""
                MATCH (p:Person)-[r:WORKED_AT]->(c:Company)<-[:{neo4j_rel}]-(cl:Client)
                RETURN p.email as prospect_email, p.name as prospect_name,
                       cl.name as client_name, c.name as connection_company,
                       r.title as job_title, r.start_date, r.end_date,
                       'direct' as intro_type, '{rel_name}' as relationship_type
                """
                
                # Query 2: Currently employed at client network companies
                current_query = f"""
                MATCH (p:Person)-[:CURRENTLY_AT]->(c:Company)<-[:{neo4j_rel}]-(cl:Client)
                RETURN p.email as prospect_email, p.name as prospect_name,
                       cl.name as client_name, c.name as connection_company,
                       p.current_company as job_title, null as start_date, null as end_date,
                       'current' as intro_type, '{rel_name}' as relationship_type
                """
                
                # Query 3: Colleague connections (shared employment with people now at client network companies)
                colleague_query = f"""
                MATCH (p1:Person)-[:WORKED_AT]->(shared_c:Company)<-[:WORKED_AT]-(p2:Person)
                MATCH (p2)-[:CURRENTLY_AT]->(c:Company)<-[:{neo4j_rel}]-(cl:Client)
                WHERE p1 <> p2
                RETURN p1.email as prospect_email, p1.name as prospect_name,
                       cl.name as client_name, c.name as connection_company,
                       'Former colleague at ' + shared_c.name as job_title,
                       null as start_date, null as end_date,
                       'colleague' as intro_type, '{rel_name}' as relationship_type
                """
                
                for query in [direct_query, current_query, colleague_query]:
                    results = session.run(query)
                    
                    for record in results:
                        warm_intro = self._create_warm_introduction(record)
                        warm_intros.append(warm_intro)
        
        logger.info(f"Found {len(warm_intros)} warm introduction opportunities across all relationship types")
        return warm_intros
    
    def _create_warm_introduction(self, record) -> WarmIntroduction:
        """Create WarmIntroduction object from Neo4j query result."""
        
        # Calculate relationship strength based on introduction type and relationship type
        base_strength = {
            'current': 0.9,    # Currently employed
            'direct': 0.8,     # Previously employed  
            'colleague': 0.6   # Colleague connection
        }
        
        # Relationship type multipliers (portfolio companies are strongest)
        relationship_multipliers = {
            'portfolio': 1.0,        # Portfolio companies - strongest
            'past_client': 0.95,     # Past clients - very strong
            'peer_validation': 0.85, # Peer validation - strong
            'industry_network': 0.8  # Industry network - good
        }
        
        intro_type = record['intro_type']
        rel_type = record['relationship_type']
        
        strength = base_strength.get(intro_type, 0.5) * relationship_multipliers.get(rel_type, 0.8)
        
        # Generate pathway description
        pathway_map = {
            ('current', 'portfolio'): f"Currently employed at portfolio company {record['connection_company']}",
            ('direct', 'portfolio'): f"Previously worked at portfolio company {record['connection_company']}",
            ('colleague', 'portfolio'): f"Former colleague connection via portfolio company {record['connection_company']}",
            ('current', 'past_client'): f"Currently employed at past client {record['connection_company']}",
            ('direct', 'past_client'): f"Previously worked at past client {record['connection_company']}",
            ('current', 'peer_validation'): f"Currently employed at peer validation source {record['connection_company']}",
            ('direct', 'peer_validation'): f"Previously worked at peer validation source {record['connection_company']}",
            ('current', 'industry_network'): f"Currently employed at industry network contact {record['connection_company']}",
            ('direct', 'industry_network'): f"Previously worked at industry network contact {record['connection_company']}",
        }
        
        pathway_key = (intro_type, rel_type)
        pathway_description = pathway_map.get(pathway_key, 
                                            f"{intro_type.title()} connection via {rel_type.replace('_', ' ')} {record['connection_company']}")
        
        return WarmIntroduction(
            prospect_email=record['prospect_email'],
            prospect_name=record['prospect_name'],
            client_name=record['client_name'],
            connection_company=record['connection_company'],
            relationship_type=rel_type,
            introduction_type=intro_type,
            relationship_strength=min(1.0, strength),  # Cap at 1.0
            pathway_description=pathway_description,
            employment_overlap_start=record.get('start_date'),
            employment_overlap_end=record.get('end_date')
        )
    
    async def update_supabase_intelligence(self, warm_intros: List[WarmIntroduction]) -> None:
        """Update Supabase intelligence table with warm introduction results."""
        
        conn = await self.get_supabase_connection()
        
        try:
            # Group introductions by prospect email for batch updates
            prospect_intros = {}
            for intro in warm_intros:
                if intro.prospect_email not in prospect_intros:
                    prospect_intros[intro.prospect_email] = []
                prospect_intros[intro.prospect_email].append(intro)
            
            for email, intros in prospect_intros.items():
                # Find highest scoring introduction for this prospect
                best_intro = max(intros, key=lambda x: x.relationship_strength)
                
                # Create mutual connections list with relationship types
                mutual_connections = [
                    f"{intro.client_name} via {intro.relationship_type.replace('_', ' ')} {intro.connection_company}"
                    for intro in intros
                ]
                
                # Update intelligence table
                update_query = """
                UPDATE intelligence 
                SET 
                    mutual_connections_detected = $1,
                    introduction_opportunity_score = $2,
                    client_introduction_pathway = $3,
                    updated_at = $4
                WHERE prospect_email = $5
                """
                
                await conn.execute(
                    update_query,
                    json.dumps(mutual_connections),
                    best_intro.relationship_strength,
                    best_intro.pathway_description,
                    datetime.utcnow(),
                    email
                )
            
            logger.info(f"Updated intelligence for {len(prospect_intros)} prospects")
            
        finally:
            await conn.close()
    
    async def process_warm_introductions(self) -> Dict[str, int]:
        """Complete warm introduction processing pipeline."""
        
        try:
            # Initialize graph schema
            await self.initialize_graph_schema()
            
            # Clear existing data (optional - comment out for incremental updates)
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
                logger.info("Cleared existing Neo4j data")
            
            # Ingest fresh data
            await self.ingest_client_network_data()
            await self.ingest_prospect_employment_data()
            
            # Find warm introductions
            warm_intros = self.find_warm_introductions()
            
            # Update Supabase with results
            await self.update_supabase_intelligence(warm_intros)
            
            # Generate summary statistics by relationship type
            stats = {
                'total_introductions': len(warm_intros),
                'unique_prospects': len(set(i.prospect_email for i in warm_intros)),
                'unique_clients': len(set(i.client_name for i in warm_intros)),
                'portfolio_connections': len([i for i in warm_intros if i.relationship_type == 'portfolio']),
                'industry_network_connections': len([i for i in warm_intros if i.relationship_type == 'industry_network']),
                'peer_validation_connections': len([i for i in warm_intros if i.relationship_type == 'peer_validation']),
                'past_client_connections': len([i for i in warm_intros if i.relationship_type == 'past_client']),
                'direct_employment': len([i for i in warm_intros if i.introduction_type == 'direct']),
                'current_employment': len([i for i in warm_intros if i.introduction_type == 'current']),
                'colleague_connections': len([i for i in warm_intros if i.introduction_type == 'colleague']),
            }
            
            logger.info(f"Warm introduction processing complete: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Error in warm introduction processing: {e}")
            raise
    
    def close(self) -> None:
        """Close Neo4j driver connection."""
        self.driver.close()
        logger.info("Neo4j connection closed")


# Convenience function for external use
async def run_warm_introduction_analysis() -> Dict[str, int]:
    """Run complete warm introduction analysis and return statistics."""
    
    service = Neo4jWarmIntroService()
    try:
        return await service.process_warm_introductions()
    finally:
        service.close()


if __name__ == "__main__":
    import asyncio
    
    logging.basicConfig(level=logging.INFO)
    
    async def main():
        stats = await run_warm_introduction_analysis()
        print(f"Warm Introduction Analysis Results: {stats}")
    
    asyncio.run(main())