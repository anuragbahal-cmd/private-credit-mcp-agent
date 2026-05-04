from fastmcp import FastMCP
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

FRED_API_KEY = os.getenv("FRED_API_KEY")

mcp = FastMCP("Private Credit Risk Agent")

@mcp.tool()
async def get_macro_context() -> dict:
    """Get current macro environment: Fed funds rate and credit spreads from FRED"""
    async with httpx.AsyncClient() as client:
        
        # Get Fed Funds Rate
        fed_response = await client.get(
            "https://api.stlouisfed.org/fred/series/observations",
            params={
                "series_id": "FEDFUNDS",
                "api_key": FRED_API_KEY,
                "file_type": "json",
                "limit": 1,
                "sort_order": "desc"
            }
        )
        fed_data = fed_response.json()
        fed_rate = fed_data["observations"][0]["value"]

        # Get Investment Grade Credit Spread (BAMLC0A0CM)
        spread_response = await client.get(
            "https://api.stlouisfed.org/fred/series/observations",
            params={
                "series_id": "BAMLC0A0CM",
                "api_key": FRED_API_KEY,
                "file_type": "json",
                "limit": 1,
                "sort_order": "desc"
            }
        )
        spread_data = spread_response.json()
        credit_spread = spread_data["observations"][0]["value"]

        return {
            "fed_funds_rate": f"{fed_rate}%",
            "ig_credit_spread": f"{credit_spread}%",
            "interpretation": f"Current Fed Funds Rate is {fed_rate}% with IG credit spreads at {credit_spread}%"
        }


@mcp.tool()
async def get_company_financials(company_cik: str, company_name: str) -> dict:
    """Get key financial metrics from SEC EDGAR for a given company CIK number"""
    async with httpx.AsyncClient() as client:
        
        headers = {"User-Agent": "private-credit-demo anurag@example.com"}
        
        response = await client.get(
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company_cik.zfill(10)}.json",
            headers=headers
        )
        
        if response.status_code != 200:
            return {"error": f"Could not retrieve data for {company_name}"}
        
        data = response.json()
        facts = data.get("facts", {}).get("us-gaap", {})

        def get_latest(metric):
            try:
                units = facts[metric]["units"]
                key = list(units.keys())[0]
                entries = units[key]
                annual = [e for e in entries if e.get("form") == "10-K"]
                if annual:
                    return annual[-1]["val"]
            except:
                return None
            return None

        revenue = get_latest("Revenues") or get_latest("RevenueFromContractWithCustomerExcludingAssessedTax")
        net_income = get_latest("NetIncomeLoss")
        total_debt = get_latest("LongTermDebt")
        total_assets = get_latest("Assets")
        ebitda = get_latest("OperatingIncomeLoss")

        # Calculate key credit ratios
        leverage = round(total_debt / ebitda, 2) if total_debt and ebitda else "N/A"
        interest_coverage = round(ebitda / (total_debt * 0.05), 2) if ebitda and total_debt else "N/A"

        return {
            "company": company_name,
            "revenue_usd": revenue,
            "net_income_usd": net_income,
            "total_debt_usd": total_debt,
            "total_assets_usd": total_assets,
            "ebitda_proxy_usd": ebitda,
            "leverage_ratio": leverage,
            "interest_coverage_ratio": interest_coverage
        }


@mcp.tool()
async def assess_credit_risk(company_name: str, leverage_ratio: float, 
                              interest_coverage: float, fed_rate: str, 
                              credit_spread: str) -> dict:
    """Synthesize all data into a private credit risk assessment memo"""
    
    # Simple rules-based scoring
    score = 0
    flags = []

    if leverage_ratio != "N/A":
        if leverage_ratio < 3:
            score += 2
        elif leverage_ratio < 5:
            score += 1
        else:
            flags.append("High leverage — above 5x")

    if interest_coverage != "N/A":
        if interest_coverage > 3:
            score += 2
        elif interest_coverage > 1.5:
            score += 1
        else:
            flags.append("Weak interest coverage — below 1.5x")

    fed_rate_val = float(fed_rate.replace("%", ""))
    if fed_rate_val > 4:
        flags.append("Elevated rate environment increases refinancing risk")

    if score >= 4:
        rating = "LOW RISK"
    elif score >= 2:
        rating = "MEDIUM RISK"
    else:
        rating = "HIGH RISK"

    return {
        "company": company_name,
        "synthetic_risk_rating": rating,
        "risk_score": f"{score}/4",
        "risk_flags": flags if flags else ["No major flags identified"],
        "recommendation": (
            "Suitable for private credit consideration" if rating == "LOW RISK"
            else "Proceed with caution — additional diligence required" if rating == "MEDIUM RISK"
            else "Not recommended without significant structural protections"
        )
    }


if __name__ == "__main__":
    mcp.run()
    