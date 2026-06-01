from typing import List, Optional, Literal
from pydantic.v1 import BaseModel, Field

# --- SUB-MODEL: AGENCY BRANDING (For White-Label PDFs) ---
class AgencyBranding(BaseModel):
    logo_url: Optional[str] = Field(None, description="URL to Agent's logo for PDF generation")
    brand_color: str = Field("#000000", description="Hex code for PDF accents (e.g. #FF5733)")
    footer_text: str = Field("Thank you for booking with us!", description="Default disclaimer on quotes")
    whatsapp_number: Optional[str] = Field(None, description="Number to display on 'Contact Us'")

# --- SUB-MODEL: FINANCIAL STANDING ---
class Financials(BaseModel):
    credit_limit: float = Field(..., description="Max allowed debt")
    current_balance: float = Field(..., description="Used amount")
    currency: str = Field("USD", description="Billing currency")
    tier_level: Literal["Silver", "Gold", "Platinum"] = Field("Silver", description="Determines commission rates")
    
# --- THE ROBUST BROKER PROFILE ---
class BrokerProfile(BaseModel):
    """
    The B2B Travel Agent (User).
    Contains Commercial, Legal, and Branding data.
    """
    # 1. IDENTITY & LICENSING
    agent_id: str = Field(..., description="TBO Agent ID")
    agency_name: str = Field(..., description="Registered Business Name")
    iata_number: Optional[str] = Field(None, description="IATA Code (if accredited for ticketing)")
    country_code: str = Field(..., description="ISO Country Code (taxes depend on this)")

    # 2. COMMERCIALS (The Money)
    financials: Financials
    default_markup_percent: float = Field(0.10, description="Standard profit margin (e.g., 0.10 = 10%)")
    
    # 3. WHITE-LABEL SETTINGS (For Docu_Bot)
    branding: AgencyBranding = Field(default_factory=AgencyBranding)

    # 4. OPERATIONAL PREFERENCES
    # Helps the AI assume defaults. 
    # e.g., If 'Luxury' focus, don't show 3-star hotels unless asked.
    focus_markets: List[str] = Field(default_factory=list, description="['Luxury', 'Corporate', 'Budget', 'Honeymoon']")
    
    # Preferred Suppliers (Whitelisting)
    # e.g., "I only want to sell Hotelbeds and Expedia inventory"
    supplier_whitelist: List[str] = Field(default_factory=list)
