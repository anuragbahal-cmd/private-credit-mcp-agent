import asyncio
import anthropic
import json
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

# We define the tools manually here matching our MCP server tools
tools = [
    {
        "name": "get_macro_context",
        "description": "Get current macro environment: Fed funds rate and credit spreads from FRED",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_company_financials",
        "description": "Get key financial metrics from SEC EDGAR for a given company CIK number",
        "input_schema": {
            "type": "object",
            "properties": {
                "company_cik": {
                    "type": "string",
                    "description": "The SEC CIK number for the company"
                },
                "company_name": {
                    "type": "string",
                    "description": "The name of the company"
                }
            },
            "required": ["company_cik", "company_name"]
        }
    },
    {
        "name": "assess_credit_risk",
        "description": "Synthesize all data into a private credit risk assessment memo",
        "input_schema": {
            "type": "object",
            "properties": {
                "company_name": {"type": "string"},
                "leverage_ratio": {"type": "number"},
                "interest_coverage": {"type": "number"},
                "fed_rate": {"type": "string"},
                "credit_spread": {"type": "string"}
            },
            "required": ["company_name", "leverage_ratio", 
                        "interest_coverage", "fed_rate", "credit_spread"]
        }
    }
]


async def run_tool(tool_name: str, tool_input: dict) -> str:
    """Route tool calls to our MCP server functions"""
    import sys
    sys.path.append("..")
    from mcp_server.server import get_macro_context, get_company_financials, assess_credit_risk

    if tool_name == "get_macro_context":
        result = await get_macro_context()
    elif tool_name == "get_company_financials":
        result = await get_company_financials(**tool_input)
    elif tool_name == "assess_credit_risk":
        result = await assess_credit_risk(**tool_input)
    else:
        result = {"error": f"Unknown tool: {tool_name}"}

    return json.dumps(result)


async def run_credit_agent(company_name: str, company_cik: str):
    """Run the full credit risk assessment agent"""
    
    print(f"\n{'='*60}")
    print(f"PRIVATE CREDIT RISK ASSESSMENT")
    print(f"Company: {company_name} | CIK: {company_cik}")
    print(f"{'='*60}\n")

    messages = [
        {
            "role": "user",
            "content": f"""You are a private credit analyst. 
            Please conduct a full credit risk assessment for {company_name} (SEC CIK: {company_cik}).
            
            Follow these steps in order:
            1. Get the current macro context
            2. Get the company financials from SEC EDGAR
            3. Assess the credit risk using the data gathered
            4. Provide a final credit memo summary with your recommendation
            
            Be concise and use numbers wherever possible."""
        }
    ]

    # Agentic loop
    while True:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            tools=tools,
            messages=messages
        )

        # Add assistant response to messages
        messages.append({"role": "assistant", "content": response.content})

        # Check if we're done
        if response.stop_reason == "end_turn":
            # Print final response
            for block in response.content:
                if hasattr(block, "text"):
                    print("\nFINAL CREDIT MEMO:")
                    print("-" * 40)
                    print(block.text)
            break

        # Process tool calls
        if response.stop_reason == "tool_use":
            tool_results = []
            
            for block in response.content:
                if block.type == "tool_use":
                    print(f">> Calling tool: {block.name}")
                    print(f"   Input: {json.dumps(block.input, indent=2)}")
                    
                    result = await run_tool(block.name, block.input)
                    print(f"   Result: {result[:200]}...")  # Preview first 200 chars
                    
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            # Add tool results to messages
            messages.append({"role": "user", "content": tool_results})


if __name__ == "__main__":
    # Demo: Pfizer (CIK 0000078003)
    # Good example — large public company with full SEC filings
    asyncio.run(run_credit_agent(
        company_name="Pfizer Inc",
        company_cik="0000078003"
    ))