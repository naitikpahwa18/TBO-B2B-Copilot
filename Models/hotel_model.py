from typing import List, Optional
from pydantic.v1 import BaseModel, Field

# --- SUB-MODEL 1: PRECISE LOCATION ---
class LocationData(BaseModel):
    address: str = Field(..., description="Full physical address")
    city_code: str = Field(..., description="IATA City Code (e.g., DXB)")
    latitude: float
    longitude: float
    distance_from_center: Optional[str] = Field(None, description="e.g. '2.5 km from Downtown'")
    nearby_landmarks: List[str] = Field(default_factory=list, description="e.g. ['Burj Khalifa', 'Dubai Mall Metro']")

# --- SUB-MODEL 2: DETAILED AMENITIES (NEW) ---
class HotelFacilities(BaseModel):
    """Property-level facilities available to all guests."""
    core_facilities: List[str] = Field(default_factory=list, description="Major items: ['Swimming Pool', 'Gym', 'Spa', 'Free Parking']")
    family_friendly: bool = Field(False, description="Has kids club, kids pool, or babysitting?")
    business_facilities: bool = Field(False, description="Has conference rooms or business center?")
    accessibility: bool = Field(False, description="Wheelchair accessible common areas?")

# --- SUB-MODEL 3: ROOM & IN-ROOM AMENITIES (UPDATED) ---
class RoomDetails(BaseModel):
    room_type: str = Field(..., description="e.g., 'Deluxe King Room', 'Standard Twin'")
    room_size_sqm: Optional[float] = Field(None, description="Room size in square meters (Critical for luxury bookings)")
    bed_configuration: str = Field(..., description="e.g., '1 King Bed' or '2 Twin Beds'")
    
    # Detailed In-Room Amenities
    amenities: List[str] = Field(default_factory=list, description="['Free WiFi', 'Bathtub', 'Minibar', 'Coffee Machine']")
    view_type: Optional[str] = Field(None, description="e.g., 'Sea View', 'City View', 'Garden View'")
    smoking_allowed: bool = Field(False, description="Strictly enforced by hotels")
    
    # Meal Plan
    meal_plan_code: str = Field(..., description="e.g., 'BB', 'RO', 'HB'")
    meal_plan_description: str = Field(..., description="e.g., 'Breakfast Included'")

# --- SUB-MODEL 4: CANCELLATION POLICY ---
class CancellationPolicy(BaseModel):
    is_refundable: bool = Field(..., description="True if refundable")
    cancellation_deadline: Optional[str] = Field(None, description="ISO Date: Last chance to cancel free")
    penalty_text: str = Field(..., description="Full legal text")

# --- SUB-MODEL 5: PRICING BREAKDOWN ---
class PriceBreakdown(BaseModel):
    currency: str = Field(..., description="USD, INR, AED")
    net_base_price: float = Field(..., description="Room rate before taxes")
    tax_amount: float = Field(0.0, description="City tax / VAT")
    total_net_payable: float = Field(..., description="Final amount deducted from Agent's Wallet")

# --- THE MAIN CLASS ---
class HotelOption(BaseModel):
    """
    Enterprise-Grade Hotel Object.
    """
    # 1. IDENTIFICATION
    hotel_id: str = Field(..., description="Unique TBO Hotel ID")
    supplier_id: str = Field(..., description="Source of inventory")
    hotel_name: str = Field(..., description="Official Hotel Name")
    star_rating: int = Field(..., description="Official Star Rating (1-5)")
    
    # 2. CONTENT & IMAGES
    primary_image_url: str = Field(..., description="Hero image")
    gallery_images: List[str] = Field(default_factory=list, description="List of top 3 extra image URLs")
    location: LocationData
    
    # 3. FACILITIES & HIGHLIGHTS (NEW)
    facilities: HotelFacilities
    highlights: List[str] = Field(default_factory=list, description="Marketing tags: ['Beachfront', 'Near Metro', 'Luxury']")
    
    # 4. SELECTED INVENTORY
    room: RoomDetails
    policy: CancellationPolicy
    
    # 5. COMMERCIALS
    price: PriceBreakdown
    commission_percent: float = Field(..., description="Potential margin")
    
    # 6. TECHNICAL
    booking_token: str
    trace_id: str