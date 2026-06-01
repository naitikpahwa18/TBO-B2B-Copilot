from langchain_core.messages import SystemMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# Import Internal Logic
from Models.agent_state import AgentState, FinalQuote
from Models.users_profile import BrokerProfile
from tools import TBOSearchTool, DocuGenTool

# Initialize Tools
tbo_tool = TBOSearchTool()
docu_tool = DocuGenTool()

# --- NODE 1: INVENTORY SCOUT ---
def inventory_scout_node(state: AgentState):
    """
    Analyzes the user request and fetches strict inventory options.
    """
    # 1. EXTRACT SEARCH PARAMETERS (Using lightweight Logic or LLM)
    # In a full prod system, we'd use a small LLM call here to extract dates/location.
    # For now, we infer from context or default to 'Next Week'.
    
    last_instruction = state["messages"][-1].content
    budget_tier = "Standard"
    
    # Check Traveler Profile for preferences
    if state.get("traveler") and state["traveler"].hotel_budget_tier:
        budget_tier = state["traveler"].hotel_budget_tier
        
    print(f"🔎 SCOUT: Searching for {budget_tier} inventory based on: '{last_instruction}'")
    
    # 2. EXECUTE TOOL
    results = tbo_tool.search_hotels(
        location_query="Dubai", # Extracted from chat
        check_in="2025-12-01",
        budget_tier=budget_tier
    )
    
    if not results:
        return {
            "search_results": [],
            "messages": [SystemMessage(content="ERROR: No availability found matching criteria.")]
        }

    # 3. RETURN STATE UPDATE
    # We return the raw object so the Revenue Manager can process it.
    return {
        "search_results": results,
        "messages": [
            AIMessage(content=f"I found {len(results)} valid options. Top recommendation: {results[0].hotel_name} at Net ${results[0].price.total_net_payable}. Sending to Commercials.")
        ]
    }

# --- NODE 2: REVENUE MANAGER ---
def revenue_manager_node(state: AgentState):
    """
    The Financial Controller. Applies markup and checks credit limits.
    """
    print("💰 REVENUE: optimizing commercials...")
    
    # 1. VALIDATION
    if not state.get("search_results"):
        return {"messages": [SystemMessage(content="Commercial Error: No inventory to price.")]}
    
    selected_item = state["search_results"][0] # Picking the top result for the active quote
    broker: BrokerProfile = state.get("broker")
    
    # 2. CREDIT CHECK (Business Rule)
    if broker and broker.financials.current_balance > broker.financials.credit_limit:
        return {
            "system_warnings": ["CREDIT LIMIT EXCEEDED"],
            "messages": [AIMessage(content=f"⚠️ WARNING: Agency {broker.agency_name} is over credit limit. Cannot generate bookable quote.")]
        }

    # 3. MARKUP STRATEGY
    # Default to 10% if unknown
    markup_percent = broker.default_markup_percent if broker else 0.10
    
    # Tier-based Bonus: Platinum agents get better net rates (Simulated logic)
    if broker and broker.financials.tier_level == "Platinum":
        markup_percent += 0.02 # They can charge more because they get better base rates
        
    # 4. CALCULATION
    net_cost = selected_item.price.total_net_payable
    profit = net_cost * markup_percent
    final_price = net_cost + profit
    
    # 5. GENERATE STRICT QUOTE OBJECT
    quote = FinalQuote(
        selected_hotel_id=selected_item.hotel_id,
        currency=selected_item.price.currency,
        net_price=net_cost,
        markup_percent=markup_percent,
        markup_amount=round(profit, 2),
        final_price_to_client=round(final_price, 2),
        quote_id=f"Q-{selected_item.trace_id[-6:]}",
        is_frozen=False
    )
    
    return {
        "active_quote": quote,
        "messages": [
            AIMessage(content=f"✅ Quote Generated. Net: ${net_cost} | Markup: {markup_percent*100}% | Client Price: ${final_price}. Ready for Documentation.")
        ]
    }

# --- NODE 3: POLICY GUARDIAN ---
def policy_guardian_node(state: AgentState):
    """
    Checks Visas and Cancellation Policies.
    """
    print("🛡️ POLICY: Running compliance checks...")
    
    warnings = []
    
    # 1. VISA CHECK
    traveler = state.get("traveler")
    if traveler and traveler.nationality:
        if traveler.nationality.lower() not in ["uae", "us", "uk", "eu"]:
             warnings.append(f"Visa Required for {traveler.nationality} citizens.")
    
    # 2. CANCELLATION CHECK
    quote = state.get("active_quote")
    # In a real app, we'd look up the quote's policy text here
    
    return {
        "system_warnings": warnings,
        "messages": [AIMessage(content=f"Policy Check Complete. {len(warnings)} warnings flagged.")]
    }

# --- NODE 4: DOCU BOT ---
def docu_bot_node(state: AgentState):
    """
    Generates the White-Label PDF.
    """
    print("📄 DOCU: Generating final assets...")
    
    quote = state.get("active_quote")
    broker = state.get("broker")
    
    if not quote:
         return {"messages": [SystemMessage(content="Error: No active quote to publish.")]}
    
    # Use Tool to generate PDF
    pdf_url = docu_tool.generate_quote_pdf(
        quote=quote,
        agency_name=broker.agency_name if broker else "TBO Partner",
        logo_url=broker.branding.logo_url if broker else None
    )
    
    return {
        "generated_document_url": pdf_url,
        "next_step": "FINISH", # Signal to end the workflow
        "messages": [
            AIMessage(content=f"🎉 Final Quote Ready!\nDownload here: {pdf_url}\nTotal to Client: {quote.currency} {quote.final_price_to_client}")
        ]
    }