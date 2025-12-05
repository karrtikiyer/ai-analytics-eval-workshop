#!/usr/bin/env python3
"""
Minimal Text2SQL Demo using Claude API

This demonstrates a simple Text2SQL system for workshop purposes.
It intentionally uses direct API calls (no frameworks) for transparency.

Usage:
    # Test the setup
    uv run python demo/text2sql_simple.py --test
    
    # Run interactive mode
    uv run python demo/text2sql_simple.py
    
    # Run a specific query
    uv run python demo/text2sql_simple.py --query "Show me total sales by country"
"""

import os
import sys
import sqlite3
import argparse
from pathlib import Path

# Load environment variables from .env file (override system env vars)
try:
    from dotenv import load_dotenv
    # Look for .env in the workshop root directory
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path, override=True)
except ImportError:
    pass  # dotenv not installed, rely on environment variables

try:
    from anthropic import Anthropic, APIError
except ImportError:
    print("Error: anthropic package not installed. Run: uv add anthropic")
    sys.exit(1)


# Database path (relative to this script)
DB_PATH = Path(__file__).parent / "chinook.db"


def get_schema(conn: sqlite3.Connection) -> str:
    """Extract database schema for the prompt."""
    cursor = conn.cursor()
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    schema_parts = []
    for name, sql in tables:
        if sql:  # Skip system tables
            schema_parts.append(f"-- Table: {name}\n{sql}\n")
    
    return "\n".join(schema_parts)


# Available models for testing
MODELS = {
    "sonnet4": "claude-sonnet-4-20250514",      # Latest, most capable
    "sonnet35": "claude-3-5-sonnet-20241022",   # Previous Sonnet
    "haiku35": "claude-3-5-haiku-20241022",     # Faster, less capable
    "haiku3": "claude-3-haiku-20240307",        # Older Haiku, even simpler
}

DEFAULT_MODEL = "sonnet4"


def generate_sql(client: Anthropic, schema: str, question: str, model: str = DEFAULT_MODEL) -> str:
    """
    Generate SQL from natural language using Claude.
    
    This is intentionally simple - no RAG, no fine-tuning, just direct prompting.
    This helps demonstrate where simple approaches fail.
    """
    model_id = MODELS.get(model, MODELS[DEFAULT_MODEL])
    
    prompt = f"""You are a SQL expert. Given the following SQLite database schema, generate a SQL query to answer the user's question.

DATABASE SCHEMA:
{schema}

USER QUESTION: {question}

IMPORTANT RULES:
1. Return ONLY the SQL query, no explanations
2. Use SQLite syntax
3. Be precise with column and table names

SQL QUERY:"""

    response = client.messages.create(
        model=model_id,
        max_tokens=1024,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    # Extract SQL from response
    sql = response.content[0].text.strip()
    
    # Clean up common formatting issues
    if sql.startswith("```sql"):
        sql = sql[6:]
    if sql.startswith("```"):
        sql = sql[3:]
    if sql.endswith("```"):
        sql = sql[:-3]
    
    return sql.strip()


def execute_sql(conn: sqlite3.Connection, sql: str) -> tuple[list, list]:
    """Execute SQL and return results with column names."""
    cursor = conn.cursor()
    cursor.execute(sql)
    columns = [description[0] for description in cursor.description] if cursor.description else []
    rows = cursor.fetchall()
    return columns, rows


def format_results(columns: list, rows: list, max_rows: int = 20) -> str:
    """Format query results as a readable table."""
    if not columns:
        return "Query executed successfully (no results returned)"
    
    if not rows:
        return "No results found"
    
    # Calculate column widths
    widths = [len(str(col)) for col in columns]
    for row in rows[:max_rows]:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(str(val)))
    
    # Build table
    lines = []
    
    # Header
    header = " | ".join(str(col).ljust(widths[i]) for i, col in enumerate(columns))
    lines.append(header)
    lines.append("-" * len(header))
    
    # Rows
    for row in rows[:max_rows]:
        line = " | ".join(str(val).ljust(widths[i]) for i, val in enumerate(row))
        lines.append(line)
    
    if len(rows) > max_rows:
        lines.append(f"... ({len(rows) - max_rows} more rows)")
    
    return "\n".join(lines)


def run_text2sql(question: str, model: str = DEFAULT_MODEL, verbose: bool = True) -> dict:
    """
    Run the full Text2SQL pipeline.
    
    Returns a dict with:
    - question: Original question
    - sql: Generated SQL
    - results: Query results
    - error: Any error that occurred
    """
    result = {
        "question": question,
        "model": model,
        "sql": None,
        "columns": None,
        "rows": None,
        "formatted_results": None,
        "error": None
    }
    
    # Check for API key
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        result["error"] = "ANTHROPIC_API_KEY environment variable not set"
        return result
    
    # Check database exists
    if not DB_PATH.exists():
        result["error"] = f"Database not found at {DB_PATH}"
        return result
    
    try:
        # Initialize
        client = Anthropic(api_key=api_key)
        conn = sqlite3.connect(DB_PATH)
        
        # Get schema
        schema = get_schema(conn)
        
        model_id = MODELS.get(model, MODELS[DEFAULT_MODEL])
        if verbose:
            print(f"\n{'='*60}")
            print(f"MODEL: {model} ({model_id})")
            print(f"QUESTION: {question}")
            print(f"{'='*60}")
        
        # Generate SQL
        sql = generate_sql(client, schema, question, model)
        result["sql"] = sql
        
        if verbose:
            print(f"\nGENERATED SQL:\n{sql}")
            print(f"\n{'-'*60}")
        
        # Execute SQL
        columns, rows = execute_sql(conn, sql)
        result["columns"] = columns
        result["rows"] = rows
        result["formatted_results"] = format_results(columns, rows)
        
        if verbose:
            print(f"\nRESULTS:\n{result['formatted_results']}")
            print(f"{'='*60}\n")
        
        conn.close()
        
    except sqlite3.Error as e:
        result["error"] = f"SQL Error: {e}"
        if verbose:
            print(f"\n❌ SQL ERROR: {e}")
    except APIError as e:
        error_msg = str(e)
        if "credit balance" in error_msg.lower():
            result["error"] = "Anthropic API billing issue: Please add credits at console.anthropic.com"
            if verbose:
                print(f"\n❌ BILLING ERROR: Your Anthropic account needs credits.")
                print("   Go to: https://console.anthropic.com/settings/billing")
        else:
            result["error"] = f"API Error: {e}"
            if verbose:
                print(f"\n❌ API ERROR: {e}")
    except Exception as e:
        result["error"] = f"Error: {e}"
        if verbose:
            print(f"\n❌ ERROR: {e}")
    
    return result


def test_setup():
    """Test that the setup is working correctly."""
    print("Testing setup...")
    print()
    
    # Test 1: Database
    print("1. Database check:", end=" ")
    if DB_PATH.exists():
        print("✅ Found")
    else:
        print(f"❌ Not found at {DB_PATH}")
        return False
    
    # Test 2: Database connection
    print("2. Database connection:", end=" ")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Invoice")
        count = cursor.fetchone()[0]
        print(f"✅ Connected ({count} invoices)")
        conn.close()
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False
    
    # Test 3: API key
    print("3. API key:", end=" ")
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        print(f"✅ Set ({api_key[:8]}...)")
    else:
        print("⚠️  Not set (set ANTHROPIC_API_KEY to run queries)")
    
    # Test 4: Anthropic client
    print("4. Anthropic client:", end=" ")
    if api_key:
        try:
            client = Anthropic(api_key=api_key)
            # Quick test - just check we can create the client
            print("✅ Initialized")
        except Exception as e:
            print(f"❌ Failed: {e}")
    else:
        print("⏭️  Skipped (no API key)")
    
    print()
    print("Setup complete! Run with --query to test Text2SQL.")
    return True


def interactive_mode(model: str = DEFAULT_MODEL):
    """Run in interactive mode."""
    print("\n" + "="*60)
    print(f"Text2SQL Interactive Demo (Model: {model})")
    print("Type your questions in natural language. Type 'quit' to exit.")
    print("="*60)
    
    while True:
        try:
            question = input("\n> ").strip()
            if question.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            if not question:
                continue
            
            run_text2sql(question, model=model)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


def main():
    parser = argparse.ArgumentParser(description="Minimal Text2SQL Demo")
    parser.add_argument("--test", action="store_true", help="Test the setup")
    parser.add_argument("--query", "-q", type=str, help="Run a specific query")
    parser.add_argument("--model", "-m", type=str, default=DEFAULT_MODEL,
                        choices=list(MODELS.keys()),
                        help=f"Model to use: {', '.join(MODELS.keys())} (default: {DEFAULT_MODEL})")
    parser.add_argument("--list-models", action="store_true", help="List available models")
    
    args = parser.parse_args()
    
    if args.list_models:
        print("Available models:")
        for name, model_id in MODELS.items():
            default = " (default)" if name == DEFAULT_MODEL else ""
            print(f"  {name}: {model_id}{default}")
        return
    
    if args.test:
        test_setup()
    elif args.query:
        run_text2sql(args.query, model=args.model)
    else:
        interactive_mode(model=args.model)


if __name__ == "__main__":
    main()

