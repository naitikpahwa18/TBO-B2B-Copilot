import os
from typing import Literal

# --- EXTERNAL LIBRARIES ---
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage
from pydantic.v1 import BaseModel, Field
from langgraph.graph import END

# --- INTERNAL MODULES ---
from Models.agent_state import AgentState
from prompts import SUPERVISOR_SYSTEM_PROMPT

# --- 1. ROUTER SCHEMA (Output Structure) ---
class RouteDecision(BaseModel):
    """
    The strict routing decision output by the Supervisor Agent.
    """
    next_worker: Literal[
        "Inventory_Scout", 
        "Revenue_Manager", 
        "Policy_Guardian", 
        "Docu_Bot", 
        "FINISH"
    ] = Field(
        ..., 
        description="The specific worker agent best suited to handle the immediate next step."
    )
    
    instructions: str = Field(
        ..., 
        description="Precise, technical instructions for the worker."
    )
    
    reasoning: str = Field(
        ..., 
        description="Brief explanation of why this worker was chosen."
    )

# --- 2. THE SUPERVISOR NODE (The Logic) ---
def supervisor_node(state: AgentState):
    # A. Setup the Brain
    llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0)
    structured_llm = llm.with_structured_output(RouteDecision)
    
    # B. Extract Context (Safely)
    broker_context = "Unknown Broker"
    if state.get("broker"):
        b = state["broker"]
        broker_context = f"Agency: {b.agency_name} | Focus: {b.focus_markets} | Markup: {b.default_markup_percent*100}%"

    traveler_context = "Unknown Traveler"
    if state.get("traveler"):
        t = state["traveler"]
        traveler_context = f"Passenger: {t.full_name} | Loyalty: {t.frequent_flyer_numbers} | Budget: {t.hotel_budget_tier}"

    # C. Build the Dynamic Prompt
    final_system_prompt = f"""
    {SUPERVISOR_SYSTEM_PROMPT}

    ---
    ### 🔴 LIVE CONTEXT (READ CAREFULLY)
    **Who is the Agent?** {broker_context}
    **Who is the Traveler?** {traveler_context}
    
    **Current Status:** The last actor was '{state.get('next_step', 'Start')}'.
    ---
    """

    # D. Execute
    # Prepend the system message to the conversation history
    messages = [SystemMessage(content=final_system_prompt)] + state["messages"]
    decision = structured_llm.invoke(messages)
    
    # E. Return Update
    # This updates the 'next_step' field in the global state
    return {
        "next_step": decision.next_worker,
        "messages": [
            SystemMessage(content=f"SUPERVISOR INSTRUCTION: {decision.instructions}")
        ]
    }
