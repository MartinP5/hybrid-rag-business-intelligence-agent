#!/bin/bash
export DATABASE_URL="postgresql://postgres.xnlchxxhqbyuuxspuptz:1Ca53PiVJBKxq4Tt@aws-1-eu-west-2.pooler.supabase.com:5432/postgres"
export MCP_TIMEOUT=30000
export MAX_MCP_OUTPUT_TOKENS=50000
npx mcp-postgres-full-access "$DATABASE_URL"