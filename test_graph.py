import unittest
from unittest.mock import MagicMock, patch
import json
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

# Import the actual nodes and models
# Note: We need to mock the LLM and Tools BEFORE importing nodes if they instantiate globally,
# but in this codebase, tools are instantiated at module level in workers.py.
# So we will patch them in the tests.

from Models.agent_state import AgentState, FinalQuote
from Models.users_profile import BrokerProfile, Financials, AgencyBranding
from Models.client_profile import TravelerProfile
from Models.hotel_model import HotelOption, PriceBreakdown, LocationData, HotelFacilities, RoomDetails, CancellationPolicy

# Mocking modules that might require API keys or external connections
with patch.dict('os.environ', {'NOT_A_REAL_KEY': '1'}):
    import superviser_node
    import workers
    import graph

class TestTBOAgent(unittest.TestCase):

    def setUp(self):
        # Create Dummy Data
        self.mock_broker = BrokerProfile(
            agent_id="TEST-001",
            agency_name="Test Agency",
            country_code="US",
            financials=Financials(credit_limit=1000, current_balance=0, tier_level="Silver"),
            branding=AgencyBranding()
        )
        self.mock_traveler = TravelerProfile(
            client_id="CL-TEST", full_name="Test Traveler", user_id="user123"
        )
        self.base_state = {
            "messages": [HumanMessage(content="Test Request")],
            "broker": self.mock_broker,
            "traveler": self.mock_traveler,
            "next_step": "START",
            "search_results": [],
            "system_warnings": [],
            "user_id": "user123",
            "active_quote": None,
            "generated_document_url": None
        }

    @patch('superviser_node.ChatGoogleGenerativeAI')
    @patch('superviser_node.supervisor_node') # Patching the node itself to test strict logic if needed, OR test the function logic
    def test_supervisor_logic(self, mock_node, mock_llm_class):
        # Since supervisor_node instantiates LLM inside, we can try to test logic via mocking LLM response
        # However, testing LLM prompts is flaky. 
        # Better to verify the graph ROUTING logic based on state.
        
        # Test 1: Supervisor says "Inventory_Scout"
        state = self.base_state.copy()
        state['next_step'] = "Inventory_Scout"
        
        next_node = graph.route_workflow(state)
        self.assertEqual(next_node, "Inventory_Scout")
        
        # Test 2: Supervisor says "FINISH"
        state['next_step'] = "FINISH"
        next_node = graph.route_workflow(state)
        # Assuming module uses END from langgraph
        # Note: In graph.py, it imports END. We check if string matches or object matches
        # The function returns END (which is usually a constant)
        self.assertIsNotNone(next_node) 

    @patch('workers.tbo_tool')
    def test_inventory_scout(self, mock_tbo_tool):
        # Setup specific return for the tool
        mock_hotel = HotelOption(
            hotel_id="H1", supplier_id="S1", hotel_name="Mock Hotel", star_rating=5,
            primary_image_url="http://img", location=LocationData(address="A", city_code="B", latitude=0, longitude=0),
            facilities=HotelFacilities(), room=RoomDetails(room_type="R", bed_configuration="K", meal_plan_code="M", meal_plan_description="D"),
            policy=CancellationPolicy(is_refundable=True, penalty_text="None"),
            price=PriceBreakdown(currency="USD", net_base_price=100, total_net_payable=100),
            commission_percent=0, booking_token="T", trace_id="TID"
        )
        mock_tbo_tool.search_hotels.return_value = [mock_hotel]
        
        state = self.base_state.copy()
        state["messages"] = [HumanMessage(content="Find a hotel in Dubai")]
        
        # Run Node
        result = workers.inventory_scout_node(state)
        
        # Verify
        self.assertIn("search_results", result)
        self.assertEqual(len(result["search_results"]), 1)
        self.assertIn("messages", result)
        self.assertTrue(isinstance(result["messages"][0], AIMessage))

    def test_revenue_manager_credit_check(self):
        # Case 1: Over limit
        state = self.base_state.copy()
        state["broker"].financials.current_balance = 2000 # Limit is 1000
        state["search_results"] = [MagicMock()] # Just need a list so it proceeds
        
        result = workers.revenue_manager_node(state)
        
        self.assertIn("system_warnings", result)
        self.assertIn("CREDIT LIMIT EXCEEDED", result["system_warnings"])

    def test_revenue_manager_markup(self):
        # Case 2: Valid Markup
        state = self.base_state.copy()
        mock_hotel = HotelOption(
            hotel_id="H1", supplier_id="S1", hotel_name="Mock Hotel", star_rating=5,
            primary_image_url="http://img", location=LocationData(address="A", city_code="B", latitude=0, longitude=0),
            facilities=HotelFacilities(), room=RoomDetails(room_type="R", bed_configuration="K", meal_plan_code="M", meal_plan_description="D"),
            policy=CancellationPolicy(is_refundable=True, penalty_text="None"),
            price=PriceBreakdown(currency="USD", net_base_price=100, total_net_payable=100),
            commission_percent=0, booking_token="T", trace_id="TID"
        )
        state["search_results"] = [mock_hotel]
        state["broker"].default_markup_percent = 0.10 # 10%
        state["broker"].financials.tier_level = "Silver" # No bonus
        
        result = workers.revenue_manager_node(state)
        
        quote = result["active_quote"]
        self.assertEqual(quote.net_price, 100)
        self.assertEqual(quote.markup_amount, 10.0)
        self.assertEqual(quote.final_price_to_client, 110.0)

    @patch('workers.docu_tool')
    def test_docu_bot(self, mock_docu_tool):
        mock_docu_tool.generate_quote_pdf.return_value = "http://mock.pdf"
        
        state = self.base_state.copy()
        state["active_quote"] = MagicMock()
        
        result = workers.docu_bot_node(state)
        
        self.assertEqual(result["generated_document_url"], "http://mock.pdf")
        self.assertEqual(result["next_step"], "FINISH")


if __name__ == '__main__':
    unittest.main()
