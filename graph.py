import os
import logging
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

# Import Modules
from Models.agent_state import AgentState
from Models.users_profile import BrokerProfile, Financials, AgencyBranding
from Models.client_profile import TravelerProfile

# Import Nodes
from superviser_node import supervisor_node
from workers import (
    inventory_scout_node,
    revenue_manager_node,
    policy_guardian_node,
    docu_bot_node
)

from dotenv import load_dotenv
load_dotenv()   

# --- CONFIGURATION ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TBO_Graph")

# --- ROUTING LOGIC ---
def route_workflow(state: AgentState) -> str:
    """
    Determines the next node based on the Supervisor's decision.
    """
    decision = state.get("next_step")
    
    if decision == "FINISH":
        return END
    
    # Safety: If supervisor outputs garbage, default to END or Error Handler
    valid_nodes = ["Inventory_Scout", "Revenue_Manager", "Policy_Guardian", "Docu_Bot"]
    if decision in valid_nodes:
        return decision
        
    logger.warning(f"Unknown routing decision: {decision}. Terminating.")
    return END

# --- GRAPH BUILDER ---
def build_tbo_agent():
    """
    Constructs the StateGraph with all nodes and edges.
    """
    workflow = StateGraph(AgentState)

    # 1. Add Nodes
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("Inventory_Scout", inventory_scout_node)
    workflow.add_node("Revenue_Manager", revenue_manager_node)
    workflow.add_node("Policy_Guardian", policy_guardian_node)
    workflow.add_node("Docu_Bot", docu_bot_node)

    # 2. Define Entry
    workflow.set_entry_point("supervisor")

    # 3. Add Edges
    # The Supervisor decides where to go next
    workflow.add_conditional_edges(
        "supervisor",
        route_workflow
    )

    # All workers report back to Supervisor for next instructions
    workflow.add_edge("Inventory_Scout", "supervisor")
    workflow.add_edge("Revenue_Manager", "supervisor")
    workflow.add_edge("Policy_Guardian", "supervisor")
    workflow.add_edge("Docu_Bot", "supervisor")

    # 4. Compile
    return workflow.compile()

# --- EXECUTION ---
if __name__ == "__main__":
    # PRODUCTION MOCK CONTEXT
    # In a real app, these are loaded from your Postgres DB based on the User ID in the API Request.
    
    real_broker = BrokerProfile(
        agent_id="AG-7788",
        agency_name="Luxe Getaways Ltd",
        country_code="UK",
        financials=Financials(
            credit_limit=50000.0,
            current_balance=1200.0,
            tier_level="Platinum", # This should trigger the better markup logic
            currency="GBP"
        ),
        branding=AgencyBranding(
            brand_color="#D4AF37",
            footer_text="Luxe Getaways - Travel Beyond Expectations"
        ),
        focus_markets=["Luxury", "Honeymoon"]
    )
    
    real_traveler = TravelerProfile(
        client_id="CL-55",
        full_name="Sarah Connor",
        nationality="UK",
        hotel_budget_tier="Luxury", # Matches the Agent's focus
        trip_type="Business"
    )

    # INITIALIZE GRAPH
    app = build_tbo_agent()
    
    print("--- 🚀 SYSTEM ONLINE: TBO B2B COPILOT ---")
    
    initial_state = {
        "messages": [HumanMessage(content="I need a suite in Dubai for Sarah. High end, near the Burj.")],
        "broker": real_broker,
        "traveler": real_traveler,
        "next_step": "START",
        "search_results": [], # Initialize empty
        "system_warnings": []
    }

    # RUN
    try:
        for event in app.stream(initial_state):
            for key, value in event.items():
                # Pretty print the step
                if "messages" in value:
                    last_msg = value["messages"][-1].content
                    print(f"\n📍 {key.upper()}: {last_msg}")
                    
                if "active_quote" in value:
                    q = value["active_quote"]
                    print(f"   💵 LIVE QUOTE: {q.final_price_to_client} {q.currency} (Profit: {q.markup_amount})")
                    
    except Exception as e:
        logger.critical(f"System Crash: {e}")