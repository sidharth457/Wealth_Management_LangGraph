import os
import pandas as pd
from typing import TypedDict, Annotated, List, Dict, Any
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the Gemini model
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-1.5-pro-latest"),
    temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.1")),
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

class AgentState(TypedDict):
    """State object that flows through the agent graph"""
    user_data: str  # Raw CSV data
    profile: Dict[str, Any]  # Structured profile from the Parser Agent
    analysis: str  # Output from the Financial Analyst Agent
    risks: List[str]  # List of risks from the Risk Agent
    tax_opportunities: List[str]  # List of tax opportunities
    compliance_notes: List[str]  # Compliance considerations
    synthesis: str  # Synthesis from the synthesizer agent
    final_report: str  # The final markdown report
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]  # Conversation history

def parser_agent_node(state: AgentState) -> Dict[str, Any]:
    """Parse CSV data and extract structured user profile"""
    print("---PARSING USER DATA---")
    
    try:
        # Parse CSV data
        from io import StringIO
        df = pd.read_csv(StringIO(state["user_data"]))
        
        # Initialize structured profile
        profile = {
            "personal_info": {},
            "financial_data": {},
            "employment": {},
            "accounts": {},
            "investments": {},
            "goals": {},
            "debts": {},
            "insurance": {},
            "monthly_expenses": {},
            "risk_tolerance": "moderate"
        }
        
        # Extract personal information
        if not df.empty:
            first_row = df.iloc[0]
            
            # Personal info
            profile["personal_info"] = {
                "name": first_row.get("profile__name", "Client"),
                "age": first_row.get("profile__age", 35),
                "dob": first_row.get("profile__dob", ""),
                "marital_status": first_row.get("profile__marital_status", ""),
                "dependents": first_row.get("profile__dependents__name", ""),
                "citizenship": first_row.get("profile__citizenship", ""),
                "state": first_row.get("profile__residency__state", ""),
                "city": first_row.get("profile__residency__city", "")
            }
            
            # Employment info
            profile["employment"] = {
                "status": first_row.get("employment__status", ""),
                "employer": first_row.get("employment__employer", ""),
                "title": first_row.get("employment__title", ""),
                "annual_salary": first_row.get("employment__salary_gross_annual", 0),
                "expected_bonus": first_row.get("employment__expected_bonus_annual", 0),
                "partner_salary": first_row.get("partner_employment__salary_gross_annual", 0)
            }
            
            # Tax profile
            profile["tax_info"] = {
                "filing_status": first_row.get("tax_profile__filing_status", ""),
                "state": first_row.get("tax_profile__state", ""),
                "federal_bracket": first_row.get("tax_profile__marginal_brackets_hint__federal", ""),
                "state_bracket": first_row.get("tax_profile__marginal_brackets_hint__state", "")
            }
            
            # Risk tolerance
            profile["risk_tolerance"] = first_row.get("preferences__risk_tolerance", "moderate")
        
        # Extract account information
        accounts = {}
        investments = {}
        goals = {}
        debts = {}
        monthly_expenses = {}
        
        for _, row in df.iterrows():
            # Account balances
            if pd.notna(row.get("accounts__account_id")):
                acc_id = row["accounts__account_id"]
                accounts[acc_id] = {
                    "type": row.get("accounts__type", ""),
                    "institution": row.get("accounts__institution", ""),
                    "name": row.get("accounts__name", ""),
                    "balance": row.get("accounts__balance", 0)
                }
            
            # Investment holdings
            if pd.notna(row.get("holdings__symbol")):
                symbol = row["holdings__symbol"]
                investments[symbol] = {
                    "name": row.get("holdings__name", ""),
                    "category": row.get("holdings__category", ""),
                    "shares": row.get("holdings__shares", 0),
                    "price": row.get("holdings__price", 0),
                    "value": row.get("holdings__shares", 0) * row.get("holdings__price", 0)
                }
            
            # Goals
            if pd.notna(row.get("goals__goal_id")):
                goal_id = row["goals__goal_id"]
                goals[goal_id] = {
                    "name": row.get("goals__name", ""),
                    "target_amount": row.get("goals__target_amount", 0),
                    "target_year": row.get("goals__target_year", ""),
                    "priority": row.get("goals__priority", ""),
                    "status": row.get("goals__status", "")
                }
            
            # Debts
            if pd.notna(row.get("debts__debt_id")):
                debt_id = row["debts__debt_id"]
                debts[debt_id] = {
                    "type": row.get("debts__type", ""),
                    "balance": row.get("debts__balance", 0),
                    "rate": row.get("debts__rate", 0),
                    "payment": row.get("debts__payment", 0)
                }
            
            # Monthly expenses
            if pd.notna(row.get("bills__bill_id")):
                bill_id = row["bills__bill_id"]
                monthly_expenses[bill_id] = {
                    "name": row.get("bills__name", ""),
                    "amount": row.get("bills__amount", 0),
                    "category": row.get("bills__category", ""),
                    "frequency": row.get("bills__frequency", "monthly")
                }
        
        # Update profile with extracted data
        profile["accounts"] = accounts
        profile["investments"] = investments
        profile["goals"] = goals
        profile["debts"] = debts
        profile["monthly_expenses"] = monthly_expenses
        
        # Calculate key financial metrics
        total_assets = sum(acc.get("balance", 0) for acc in accounts.values())
        total_investments = sum(inv.get("value", 0) for inv in investments.values())
        total_debts = sum(debt.get("balance", 0) for debt in debts.values())
        monthly_expense_total = sum(exp.get("amount", 0) for exp in monthly_expenses.values())
        
        profile["financial_data"] = {
            "total_assets": total_assets,
            "total_investments": total_investments,
            "total_debts": total_debts,
            "net_worth": total_assets + total_investments - total_debts,
            "monthly_expenses": monthly_expense_total,
            "annual_income": profile["employment"].get("annual_salary", 0) + profile["employment"].get("partner_salary", 0)
        }
        
        return {"profile": profile}
    
    except Exception as e:
        print(f"Error parsing data: {e}")
        return {"profile": {"error": str(e), "raw_columns": list(df.columns) if 'df' in locals() else []}}

def financial_analyst_node(state: AgentState) -> Dict[str, Any]:
    """Analyze financial health and provide insights"""
    print("---ANALYZING FINANCIAL HEALTH---")
    
    profile = state["profile"]
    
    prompt = f"""
    As a financial analyst, analyze the following client profile and provide a comprehensive financial health assessment:
    
    Client Profile: {profile}
    
    Please analyze:
    1. Savings rate and emergency fund adequacy
    2. Debt-to-income ratio
    3. Cash flow analysis
    4. Investment portfolio health (if available)
    5. Financial goal alignment
    
    Provide specific metrics and actionable insights.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        analysis = response.content
        
        return {
            "analysis": analysis,
            "messages": [HumanMessage(content=prompt), AIMessage(content=analysis)]
        }
    except Exception as e:
        return {"analysis": f"Analysis error: {str(e)}"}

def risk_agent_node(state: AgentState) -> Dict[str, Any]:
    """Identify financial risks and vulnerabilities"""
    print("---IDENTIFYING RISKS---")
    
    profile = state["profile"]
    analysis = state["analysis"]
    
    prompt = f"""
    As a risk assessment specialist, identify potential financial risks based on:
    
    Client Profile: {profile}
    Financial Analysis: {analysis}
    
    Identify and prioritize:
    1. Immediate financial risks
    2. Long-term vulnerabilities
    3. Market exposure risks
    4. Insurance gaps
    5. Emergency preparedness issues
    
    Provide specific, actionable risk mitigation strategies.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        risks_content = response.content
        
        # Extract risks as a list
        risks = [risk.strip() for risk in risks_content.split('\n') if risk.strip() and not risk.startswith('#')]
        
        return {
            "risks": risks[:10],  # Limit to top 10 risks
            "messages": [HumanMessage(content=prompt), AIMessage(content=risks_content)]
        }
    except Exception as e:
        return {"risks": [f"Risk analysis error: {str(e)}"]}

def tax_optimization_node(state: AgentState) -> Dict[str, Any]:
    """Identify tax optimization opportunities"""
    print("---ANALYZING TAX OPPORTUNITIES---")
    
    profile = state["profile"]
    analysis = state["analysis"]
    
    prompt = f"""
    As a tax optimization specialist, identify tax-saving opportunities based on:
    
    Client Profile: {profile}
    Financial Analysis: {analysis}
    
    Focus on:
    1. Tax-advantaged account optimization (401k, IRA, HSA)
    2. Tax-loss harvesting opportunities
    3. Deduction maximization strategies
    4. Tax-efficient investment placement
    5. Estate planning tax considerations
    
    Provide specific, implementable tax strategies.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        tax_content = response.content
        
        # Extract opportunities as a list
        opportunities = [opp.strip() for opp in tax_content.split('\n') if opp.strip() and not opp.startswith('#')]
        
        return {
            "tax_opportunities": opportunities[:8],  # Limit to top 8 opportunities
            "messages": [HumanMessage(content=prompt), AIMessage(content=tax_content)]
        }
    except Exception as e:
        return {"tax_opportunities": [f"Tax analysis error: {str(e)}"]}

def compliance_agent_node(state: AgentState) -> Dict[str, Any]:
    """Ensure regulatory compliance and fiduciary considerations"""
    print("---CHECKING COMPLIANCE---")
    
    profile = state["profile"]
    
    prompt = f"""
    As a compliance officer, review the financial recommendations for regulatory compliance:
    
    Client Profile: {profile}
    
    Ensure compliance with:
    1. Fiduciary duty requirements
    2. Suitability standards
    3. Disclosure requirements
    4. Risk tolerance alignment
    5. Regulatory best practices
    
    Provide compliance notes and required disclosures.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        compliance_content = response.content
        
        # Extract compliance notes as a list
        notes = [note.strip() for note in compliance_content.split('\n') if note.strip() and not note.startswith('#')]
        
        return {
            "compliance_notes": notes[:5],  # Limit to top 5 compliance notes
            "messages": [HumanMessage(content=prompt), AIMessage(content=compliance_content)]
        }
    except Exception as e:
        return {"compliance_notes": [f"Compliance check error: {str(e)}"]}

def synthesizer_node(state: AgentState) -> Dict[str, Any]:
    """Synthesize all agent outputs into coherent recommendations"""
    print("---SYNTHESIZING RECOMMENDATIONS---")
    
    profile = state["profile"]
    analysis = state["analysis"]
    risks = state["risks"]
    tax_opportunities = state["tax_opportunities"]
    compliance_notes = state["compliance_notes"]
    
    prompt = f"""
    As a senior wealth management strategist, create a comprehensive action plan with DETAILED EXPLANATIONS for each recommendation:
    
    Client Profile: {profile}
    Financial Analysis: {analysis}
    Identified Risks: {risks}
    Tax Opportunities: {tax_opportunities}
    Compliance Notes: {compliance_notes}
    
    Create a STRUCTURED RECOMMENDATIONS TABLE with detailed explanations:
    
    | Priority | Action | Rationale & Impact | Proposed Parameters | Implementation Steps | Timeline |
    |----------|--------|-------------------|-------------------|---------------------|----------|
    | HIGH | [Specific action] | [Why this matters + expected impact + consequences of not acting] | [Exact amounts/percentages with reasoning] | [Step 1: X, Step 2: Y, Step 3: Z] | [Specific dates/timeframes] |
    
    For each recommendation, provide:
    
    ### 1. Emergency Fund Optimization
    **Action:** [Specific steps to build/optimize emergency fund]
    **Why This Matters:** [Explain the psychological and financial security this provides]
    **Expected Impact:** [Quantify the protection this offers]
    **How to Implement:** [Step-by-step process with specific account types, automation setup]
    **Success Metrics:** [How to measure progress]
    
    ### 2. Retirement Account Maximization
    **Action:** [Specific contribution strategies]
    **Why This Matters:** [Explain tax advantages and compound growth impact]
    **Expected Impact:** [Calculate long-term value of maximizing contributions]
    **How to Implement:** [Payroll deduction setup, catch-up contributions, timing]
    **Success Metrics:** [Monthly/annual targets]
    
    ### 3. Tax-Advantaged Account Strategies
    **Action:** [HSA, Roth IRA, 529 strategies]
    **Why This Matters:** [Explain triple tax advantages and flexibility]
    **Expected Impact:** [Quantify tax savings over time]
    **How to Implement:** [Account opening, contribution automation, investment selection]
    **Success Metrics:** [Contribution targets and growth expectations]
    
    ### 4. Investment Portfolio Optimization
    **Action:** [Asset allocation and diversification changes]
    **Why This Matters:** [Explain risk reduction and return optimization]
    **Expected Impact:** [Projected return improvement and risk reduction]
    **How to Implement:** [Rebalancing process, fund selection, ongoing maintenance]
    **Success Metrics:** [Target allocations and rebalancing triggers]
    
    ### 5. Debt Management Strategy
    **Action:** [Prioritization and payoff strategy]
    **Why This Matters:** [Explain interest cost savings and cash flow improvement]
    **Expected Impact:** [Calculate total interest savings and timeline]
    **How to Implement:** [Payment automation, extra payment allocation, refinancing options]
    **Success Metrics:** [Monthly payment targets and balance reduction goals]
    
    ### 6. Insurance Coverage Analysis
    **Action:** [Coverage gaps and optimization]
    **Why This Matters:** [Explain protection against catastrophic risks]
    **Expected Impact:** [Quantify potential financial protection]
    **How to Implement:** [Policy review process, coverage adjustments, cost optimization]
    **Success Metrics:** [Coverage adequacy ratios]
    
    ### 7. Tax Optimization Implementation
    **Action:** [Specific tax-saving strategies]
    **Why This Matters:** [Explain annual and cumulative tax savings]
    **Expected Impact:** [Calculate potential tax savings]
    **How to Implement:** [Timing of contributions, tax-loss harvesting, deduction maximization]
    **Success Metrics:** [Annual tax savings targets]
    
    For each recommendation, explain:
    - **The "Why":** Deep explanation of the financial principle
    - **The "What":** Specific actions with exact parameters
    - **The "How":** Step-by-step implementation process
    - **The "When":** Specific timing and deadlines
    - **The "Measure":** How to track success and adjust
    
    Make every recommendation actionable with specific next steps the client can take immediately.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        synthesis = response.content
        
        return {
            "synthesis": synthesis,
            "messages": [HumanMessage(content=prompt), AIMessage(content=synthesis)]
        }
    except Exception as e:
        return {
            "synthesis": f"Synthesis error: {str(e)}",
            "messages": []
        }

def reporting_agent_node(state: AgentState) -> Dict[str, Any]:
    """Generate the final personalized wealth management report"""
    print("---GENERATING FINAL REPORT---")
    
    profile = state["profile"]
    analysis = state["analysis"]
    risks = state["risks"]
    tax_opportunities = state["tax_opportunities"]
    compliance_notes = state["compliance_notes"]
    synthesis = state.get("synthesis", "")
    
    # Extract key financial data for projections
    current_age = profile.get("personal_info", {}).get("age", 35)
    annual_income = profile.get("financial_data", {}).get("annual_income", 0)
    current_net_worth = profile.get("financial_data", {}).get("net_worth", 0)
    monthly_expenses = profile.get("financial_data", {}).get("monthly_expenses", 0)
    
    prompt = f"""
    Create a comprehensive wealth management report matching this EXACT professional format:
    
    Client: Age {current_age}, Income ${annual_income:,}, Net Worth ${current_net_worth:,}
    
    Analysis: {analysis}
    Recommendations: {synthesis}
    Risks: {risks}
    Tax Opportunities: {tax_opportunities}
    
    # Personalized Wealth Management Report
    
    ## Executive Summary
    [Compelling overview of transformation potential]
    
    ## Part 1: Current Financial Analysis
    [Detailed current position breakdown]
    
    ## Part 2: Strategic Recommendations
    {synthesis}
    
    ## Part 3: Your Future Outlook (The Result in Numbers)
    
    By implementing these recommendations, you will build wealth systematically. Projections assume 8% investment returns and 4% emergency fund returns.
    
    ### End of Year 1 (Age {current_age + 1}): Foundation Set
    **Emergency Fund:** Calculate specific target amount
    **401k Balance:** Project with contributions and growth  
    **HSA Balance:** Project tax-advantaged growth
    **Taxable Brokerage:** Project diversified portfolio value
    **Projected Net Worth:** Calculate total transformation
    
    ### End of Year 5 (Age {current_age + 5}): Wealth Acceleration
    **Emergency Fund:** 5-year projection with compound growth
    **401k Balance:** Substantial retirement account growth
    **HSA Balance:** Significant tax-free accumulation
    **Taxable Brokerage:** Major investment portfolio value
    **Projected Net Worth:** Crossing major wealth thresholds
    
    ### End of Year 10 (Age {current_age + 10}): Financial Independence
    **Emergency Fund:** Mature emergency reserve
    **401k Balance:** Substantial retirement wealth
    **HSA Balance:** Significant healthcare wealth fund
    **Taxable Brokerage:** Investment portfolio for independence
    **Projected Net Worth:** Financial independence achieved
    
    ## Next Steps
    [30/60/90 day action items]
    
    Use specific dollar amounts and make projections compelling yet realistic.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        final_report = response.content
        
        return {
            "final_report": final_report,
            "messages": [HumanMessage(content=prompt), AIMessage(content=final_report)]
        }
    except Exception as e:
        return {"final_report": f"Report generation error: {str(e)}"}

# Build the workflow graph
def create_wealth_management_graph():
    """Create and compile the wealth management agent graph"""
    
    workflow = StateGraph(AgentState)
    
    # Add all agent nodes
    workflow.add_node("parser", parser_agent_node)
    workflow.add_node("financial_analyst", financial_analyst_node)
    workflow.add_node("risk_agent", risk_agent_node)
    workflow.add_node("tax_optimizer", tax_optimization_node)
    workflow.add_node("compliance_agent", compliance_agent_node)
    workflow.add_node("synthesizer", synthesizer_node)
    workflow.add_node("reporting_agent", reporting_agent_node)
    
    # Define the workflow edges
    workflow.set_entry_point("parser")
    workflow.add_edge("parser", "financial_analyst")
    workflow.add_edge("financial_analyst", "risk_agent")
    workflow.add_edge("risk_agent", "tax_optimizer")
    workflow.add_edge("tax_optimizer", "compliance_agent")
    workflow.add_edge("compliance_agent", "synthesizer")
    workflow.add_edge("synthesizer", "reporting_agent")
    workflow.add_edge("reporting_agent", END)
    
    # Compile the graph
    app = workflow.compile()
    return app

# Create the compiled graph
wealth_management_app = create_wealth_management_graph()
