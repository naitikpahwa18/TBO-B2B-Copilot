from typing import TypedDict, Annotated, List, Optional
import operator
from langchain_core.messages import BaseMessage
from pydantic.v1 import BaseModel, Field
from Models.users_profile import BrokerProfile
from Models.client_profile import TravelerProfile
from Models.hotel_model import HotelOption

# --- THE FINAL PARENT STATE (The "Blackboard") ---
class AgentState(TypedDict):
    """
    The central state object passed between all nodes in the Graph.
    It holds the Conversation, the Players, and the Emerging Deal.
    """
    
    # 1. CONVERSATION MEMORY (The Chat)
    # 'operator.add' ensures new messages are appended, not overwritten.
    messages: Annotated[List[BaseMessage], operator.add]
    
    # 2. THE PLAYERS (The Context)
    # These are loaded at the start.
    # broker: The Agent using the tool (e.g., SkyHigh Travels).
    # traveler: The End-Customer (e.g., John Doe).
    broker: Optional[BrokerProfile]
    traveler: Optional[TravelerProfile]
    
    # 3. WORKFLOW CONTROL (The Traffic Lights)
    # next_step: The string name of the node to run next (e.g., "Revenue_Manager").
    # user_id: Used for DB lookups.
    next_step: str
    user_id: str
    
    # 4. INVENTORY DATA (The Search Results)
    # The 'Scout' node fills this. It's a list because we usually find 3-5 options.
    search_results: Optional[List[HotelOption]]
    
    # 5. COMMERCIAL DATA (The Active Deal)
    # The 'Revenue' node fills this. It represents the ONE option being finalized.
    # We use a separate 'FinalQuote' model here (defined below).
    active_quote: Optional['FinalQuote']
    
    # 6. DOCUMENTATION (The Output)
    # The 'Docu_Bot' fills this with the URL of the generated PDF.
    generated_document_url: Optional[str]
    
    # 7. SAFETY & LOGS
    # System warnings (e.g., "Visa Required", "Credit Limit Exceeded").
    # Useful for the Supervisor to see "Red Flags".
    system_warnings: Annotated[List[str], operator.add]

# --- HELPER CLASS FOR THE QUOTE (Required for 'active_quote' above) ---
class FinalQuote(BaseModel):
    """
    Represents the calculated commercial offer for a specific hotel.
    """
    selected_hotel_id: str = Field(..., description="Matches the hotel_id in search_results")
    currency: str = Field(..., description="Broker's preferred currency")
    
    # The Math
    net_price: float = Field(..., description="Cost to Agent (TBO Price)")
    markup_percent: float = Field(..., description="e.g. 0.12 for 12%")
    markup_amount: float = Field(..., description="Actual profit value")
    final_price_to_client: float = Field(..., description="Net + Markup")
    
    # Status
    is_frozen: bool = Field(False, description="True if inventory is temporarily held")
    quote_id: str = Field(..., description="Unique reference for this calculation")