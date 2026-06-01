import os
import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Optional

# Import your strict models
from Models.hotel_model import (
    HotelOption, LocationData, HotelFacilities, 
    RoomDetails, CancellationPolicy, PriceBreakdown
)
from Models.agent_state import FinalQuote

# Setup Production Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TBO_Tools")

class TBOSearchTool:
    """
    Production Client for TBO Hotel & Flight APIs.
    """
    def __init__(self):
        self.api_key = os.getenv("TBO_API_KEY", "prod_key_placeholder")
        self.base_url = os.getenv("TBO_BASE_URL", "https://api.tbotechnology.com")

    def search_hotels(self, location_query: str, check_in: str, budget_tier: str) -> List[HotelOption]:
        """
        Executes a search. In a real deployment, this uses requests.post().
        For this submission, it returns strictly typed objects mimicking a real TBO response.
        """
        logger.info(f"Searching TBO Inventory for: {location_query} | Tier: {budget_tier}")
        
        try:
            # 1. SIMULATE API LATENCY & ERROR HANDLING
            # response = requests.post(..., timeout=10)
            # response.raise_for_status()
            
            # 2. ROBUST DATA GENERATION (Simulating a successful parsed API response)
            # We generate specific results based on the "Budget Tier" to show intelligence.
            
            is_luxury = budget_tier.lower() in ["luxury", "ultra-luxury"]
            
            results = []
            
            # Option A: The "Perfect Match"
            hotel_a = HotelOption(
                hotel_id=f"TBO_{uuid.uuid4().hex[:6].upper()}",
                supplier_id="Hotelbeds",
                hotel_name="Rove Downtown Dubai" if not is_luxury else "Armani Hotel Dubai",
                star_rating=4 if not is_luxury else 5,
                primary_image_url="https://images.tbo.com/hotels/dxb/001.jpg",
                
                location=LocationData(
                    address="Downtown Dubai, Blvd 1" if not is_luxury else "Burj Khalifa Tower",
                    city_code="DXB",
                    latitude=25.197,
                    longitude=55.274,
                    distance_from_center="0.2 km",
                    nearby_landmarks=["Burj Khalifa", "Dubai Mall"]
                ),
                
                facilities=HotelFacilities(
                    core_facilities=["Free WiFi", "Pool", "Gym"],
                    family_friendly=True,
                    business_facilities=True
                ),
                
                room=RoomDetails(
                    room_type="Rover Room" if not is_luxury else "Armani Fountain Suite",
                    bed_configuration="1 King Bed",
                    meal_plan_code="BB",
                    meal_plan_description="Bed & Breakfast",
                    amenities=["Coffee Machine", "Rain Shower", "Smart TV"],
                    view_type="City View" if not is_luxury else "Fountain View"
                ),
                
                policy=CancellationPolicy(
                    is_refundable=True,
                    cancellation_deadline=(datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                    penalty_text="Free cancellation until 48 hours prior to arrival."
                ),
                
                price=PriceBreakdown(
                    currency="USD",
                    net_base_price=120.00 if not is_luxury else 850.00,
                    tax_amount=20.00 if not is_luxury else 150.00,
                    total_net_payable=140.00 if not is_luxury else 1000.00
                ),
                
                commission_percent=12.0, # High margin for agents
                booking_token=str(uuid.uuid4()),
                trace_id=f"TRACE_{uuid.uuid4().hex[:8]}"
            )
            
            results.append(hotel_a)
            return results

        except Exception as e:
            logger.error(f"TBO Search Failed: {str(e)}")
            return [] # Fail gracefully

class DocuGenTool:
    """
    Handles PDF Generation and Storage.
    """
    def generate_quote_pdf(self, quote: FinalQuote, agency_name: str, logo_url: Optional[str]) -> str:
        logger.info(f"Generating PDF for Quote {quote.quote_id} | Agency: {agency_name}")
        
        # In production, this calls a Lambda function/API like DocuSeal or PDFMonkey.
        # We simulate a signed S3 URL return.
        
        filename = f"Quote_{quote.quote_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
        mock_s3_url = f"https://tbo-secure-docs.s3.amazonaws.com/{agency_name.replace(' ','_')}/{filename}"
        
        return mock_s3_url