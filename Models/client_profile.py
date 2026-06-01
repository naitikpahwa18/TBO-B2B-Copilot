from typing import List, Optional, Dict
from pydantic.v1 import BaseModel, Field

# --- SUB-MODEL: PASSPORT DETAILS ---
class PassportData(BaseModel):
    passport_number: Optional[str] = Field(None, description="Encrypted passport number")
    expiry_date: Optional[str] = Field(None, description="ISO Date: YYYY-MM-DD")
    issuing_country: Optional[str] = Field(None, description="Country Code")

# --- SUB-MODEL: DEPENDENTS ---
class Dependent(BaseModel):
    full_name: str
    age: int
    relationship: str # Kept simple as string to avoid validation errors on typos

# --- THE FLEXIBLE TRAVELLER PROFILE ---
class TravelerProfile(BaseModel):
    """
    The End Customer (Passenger). 
    Most fields are Optional because we learn them over time.
    """
    # 1. IDENTITY (Minimum viable data)
    client_id: str = Field(..., description="Unique CRM ID")
    full_name: str = Field(..., description="Name is the only hard requirement")
    
    # Contact (Optional - maybe we only have them on WhatsApp)
    email: Optional[str] = None
    phone: Optional[str] = None
    
    # Citizenship (Optional until booking)
    nationality: Optional[str] = Field(None, description="Citizen of")
    passport_details: Optional[PassportData] = None 

    # 2. FAMILY CONTEXT
    dependents: List[Dependent] = Field(default_factory=list)

    # 3. FLIGHT PREFERENCES (Defaults help avoid 'None' checks later)
    preferred_seat: Optional[str] = Field("Any", description="Aisle/Window/Any")
    preferred_meal: Optional[str] = Field("Standard", description="Standard/Veg/Halal")
    flight_time_preference: Optional[str] = Field("No Preference", description="Morning/Evening")
    avoid_airlines: List[str] = Field(default_factory=list)
    frequent_flyer_numbers: Dict[str, str] = Field(default_factory=dict)

    # 4. HOTEL PREFERENCES
    hotel_budget_tier: Optional[str] = Field("Standard", description="Budget/Standard/Luxury")
    preferred_hotel_chains: List[str] = Field(default_factory=list)
    room_preferences: List[str] = Field(default_factory=list)
    bed_preference: Optional[str] = Field("Any", description="King/Twin")

    # 5. TRIP CONTEXT
    trip_type: Optional[str] = Field("Leisure", description="Business/Family/Honeymoon")
    special_occasions: List[str] = Field(default_factory=list)