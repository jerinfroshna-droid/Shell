
"""
CarbonLens emission factor library.

Energy:
- CEA grid factor, FY 2025-26.

Transportation:
- India GHG Program / WRI 2015 published base factors.
- Verified means the numerical value was cross-checked against
  the cited publication. It is not a current vehicle measurement.

Products:
- NITI Aayog, Scenarios Towards Viksit Bharat and Net Zero:
  Sectoral Insights - Industry, Annexure II.
- These are industrial-process emission factors, NOT complete
  cradle-to-grave product lifecycle footprints.

Services:
- Software Carbon Intensity (SCI) methodology.
- No numerical service factor is assumed without energy and
  other required measurement data.
"""

WRI_SOURCE = (
    "India GHG Program / WRI, "
    "India Specific Road Transport Emission Factors (2015)"
)

WRI_URL = (
    "https://shaktifoundation.in/wp-content/uploads/2022/04/"
    "WRI-2015-India-Specific-Road-Transport-Emission-Factors.pdf"
)

WRI_VERIFICATION_NOTE = (
    "Numerical value cross-checked against the published 2015 "
    "India GHG Program / WRI table. This is a historical estimate "
    "based on assumed vehicle efficiency, not a current fleet "
    "measurement or a vehicle-specific test."
)


def transport_factor(
    factor_id,
    name,
    factor,
    vehicle_type,
    engine_category,
):
    """Create a consistently documented WRI transportation record."""
    return {
        "id": factor_id,
        "name": name,
        "category": "Transportation",
        "vehicle_type": vehicle_type,
        "engine_category": engine_category,
        "factor": factor,
        "unit": "km",
        "factor_unit": "kg CO2/km",
        "gas": "CO2",
        "source": WRI_SOURCE,
        "source_url": WRI_URL,
        "publication_date": "25 August 2015",
        "factor_basis": "Published base factor (without uplift)",
        "factor_vintage": "2015",
        "verification_note": WRI_VERIFICATION_NOTE,
        "status": "Verified",
    }


# ---------------------------------------------------------
# PRODUCT FACTORS - NITI AAYOG
# ---------------------------------------------------------

NITI_SOURCE = (
    "NITI Aayog, Scenarios Towards Viksit Bharat and Net Zero - "
    "Sectoral Insights: Industry, Annexure II, Table II.1"
)

NITI_URL = (
    "https://www.niti.gov.in/sites/default/files/2026-02/"
    "Scenarios-Towards-Viksit-Bharat-and-Net-Zero-Sectoral-Insights-Industry.pdf"
)


def product_process_factor(
    factor_id,
    name,
    factor,
    process_description,
):
    """
    NITI Aayog values are expressed in tonnes CO2 per tonne
    of product. Numerically, this is equal to kg CO2 per kg.
    """
    return {
        "id": factor_id,
        "name": name,
        "category": "Product",
        "factor": factor,
        "unit": "kg",
        "factor_unit": "kg CO2/kg",
        "gas": "CO2",
        "source": NITI_SOURCE,
        "source_url": NITI_URL,
        "reporting_year": "2026 publication",
        "factor_basis": "Industrial process emissions",
        "process_description": process_description,
        "scope_note": (
            "Process-stage estimate only. This is not a complete "
            "cradle-to-grave lifecycle footprint. It excludes "
            "other lifecycle stages unless explicitly stated."
        ),
        "verification_note": (
            "Numerical value cross-checked against NITI Aayog "
            "Annexure II, Table II.1."
        ),
        "status": "Verified",
    }


# ---------------------------------------------------------
# SERVICE FACTOR - SCI MEASUREMENT REQUIRED
# ---------------------------------------------------------

SCI_SOURCE = "Green Software Foundation, Software Carbon Intensity (SCI) Specification"

SCI_URL = "https://greensoftware.foundation/standards/sci/"


# ---------------------------------------------------------
# COMPLETE EMISSION FACTOR LIBRARY
# ---------------------------------------------------------

EMISSION_FACTORS = [

    # -----------------------------------------------------
    # ENERGY
    # -----------------------------------------------------

    {
        "id": "india-grid-electricity",
        "name": "Indian grid electricity",
        "category": "Energy",
        "factor": 0.675,
        "unit": "kWh",
        "factor_unit": "kg CO2/kWh",
        "gas": "CO2",
        "source": "Central Electricity Authority (CEA), CO2 Baseline Database Version 22.0",
        "source_url": "https://cea.nic.in/cdm-co2-baseline-view?lang=en&mappingId=234",
        "reporting_year": "FY 2025-26",
        "publication_date": "August 2026",
        "factor_basis": "National grid average",
        "methodology": (
            "Weighted-average Indian grid emission factor, including "
            "renewable and captive power injection, adjusted for "
            "cross-border electricity transfers."
        ),
        "verification_note": (
            "Use as a national grid-average estimate. It is not a "
            "supplier-specific or time-specific electricity factor."
        ),
        "status": "Verified",
    },

    # -----------------------------------------------------
    # TRANSPORTATION PLACEHOLDERS
    # -----------------------------------------------------

    {
        "id": "india-motorcycle",
        "name": "Motorcycle travel - select vehicle category",
        "category": "Transportation",
        "vehicle_type": "Motorcycle",
        "factor": None,
        "unit": "km",
        "factor_unit": "kg CO2/km",
        "gas": "CO2",
        "source": WRI_SOURCE,
        "source_url": WRI_URL,
        "factor_basis": None,
        "verification_note": (
            "Category placeholder only. Select a specific motorcycle "
            "category with a numerical factor."
        ),
        "status": "Needs verification",
    },

    {
        "id": "india-petrol-car",
        "name": "Petrol car travel - select vehicle category",
        "category": "Transportation",
        "vehicle_type": "Petrol car",
        "factor": None,
        "unit": "km",
        "factor_unit": "kg CO2/km",
        "gas": "CO2",
        "source": WRI_SOURCE,
        "source_url": WRI_URL,
        "factor_basis": None,
        "verification_note": (
            "Category placeholder only. Select a specific petrol "
            "car category with a numerical factor."
        ),
        "status": "Needs verification",
    },

    # -----------------------------------------------------
    # TWO-WHEELERS - PUBLISHED BASE FACTORS
    # -----------------------------------------------------

    transport_factor(
        "india-motorcycle-under-100cc",
        "Motorcycle below 100 cc",
        0.0325,
        "Motorcycle",
        "Below 100 cc",
    ),

    transport_factor(
        "india-motorcycle-under-125cc",
        "Motorcycle below 125 cc",
        0.029,
        "Motorcycle",
        "Below 125 cc",
    ),

    transport_factor(
        "india-motorcycle-under-135cc",
        "Motorcycle below 135 cc",
        0.0324,
        "Motorcycle",
        "Below 135 cc",
    ),

    transport_factor(
        "india-motorcycle-under-200cc",
        "Motorcycle below 200 cc",
        0.0417,
        "Motorcycle",
        "Below 200 cc",
    ),

    transport_factor(
        "india-motorcycle-under-300cc",
        "Motorcycle below 300 cc",
        0.054,
        "Motorcycle",
        "Below 300 cc",
    ),

    transport_factor(
        "india-motorcycle-under-500cc",
        "Motorcycle below 500 cc",
        0.0542,
        "Motorcycle",
        "Below 500 cc",
    ),

    transport_factor(
        "india-scooter-under-110cc",
        "Scooter below 110 cc",
        0.0334,
        "Scooter",
        "Below 110 cc",
    ),

    transport_factor(
        "india-scooter-under-150cc",
        "Scooter below 150 cc",
        0.0351,
        "Scooter",
        "Below 150 cc",
    ),

    # -----------------------------------------------------
    # PETROL CARS - PUBLISHED BASE FACTORS
    # -----------------------------------------------------

    transport_factor(
        "india-petrol-small-car",
        "Petrol small car below 800 cc",
        0.103,
        "Petrol car",
        "Small car below 800 cc",
    ),

    transport_factor(
        "india-petrol-hatchback-1000cc",
        "Petrol hatchback below 1000 cc",
        0.117,
        "Petrol car",
        "Hatchback below 1000 cc",
    ),

    transport_factor(
        "india-petrol-hatchback-1400cc",
        "Petrol hatchback below 1400 cc",
        0.13,
        "Petrol car",
        "Hatchback below 1400 cc",
    ),

    transport_factor(
        "india-petrol-premium-hatchback",
        "Petrol premium hatchback below 1600 cc",
        0.15,
        "Petrol car",
        "Premium hatchback below 1600 cc",
    ),

    transport_factor(
        "india-petrol-compact-suv",
        "Petrol compact SUV below 1600 cc",
        0.153,
        "Petrol car",
        "Compact SUV below 1600 cc",
    ),

    transport_factor(
        "india-petrol-gypsy",
        "Petrol Gypsy 1298 cc",
        0.189,
        "Petrol car",
        "Gypsy 1298 cc",
    ),

    transport_factor(
        "india-petrol-sedan-1400cc",
        "Petrol sedan below 1400 cc",
        0.142,
        "Petrol car",
        "Sedan below 1400 cc",
    ),

    transport_factor(
        "india-petrol-sedan-1600cc",
        "Petrol sedan below 1600 cc",
        0.142,
        "Petrol car",
        "Sedan below 1600 cc",
    ),

    transport_factor(
        "india-petrol-sedan-2000cc",
        "Petrol sedan below 2000 cc",
        0.149,
        "Petrol car",
        "Sedan below 2000 cc",
    ),

    transport_factor(
        "india-petrol-sedan-2500cc",
        "Petrol sedan below 2500 cc",
        0.163,
        "Petrol car",
        "Sedan below 2500 cc",
    ),

    transport_factor(
        "india-petrol-suv-3000cc",
        "Petrol SUV below 3000 cc",
        0.197,
        "Petrol car",
        "SUV below 3000 cc",
    ),

    transport_factor(
        "india-petrol-muv-2000cc",
        "Petrol MUV below 2000 cc",
        0.213,
        "Petrol car",
        "MUV below 2000 cc",
    ),

    transport_factor(
        "india-petrol-premium-suv-2000cc",
        "Petrol premium SUV below 2000 cc",
        0.193,
        "Petrol car",
        "Premium SUV below 2000 cc",
    ),

    transport_factor(
        "india-petrol-premium-suv-3000cc",
        "Petrol premium SUV below 3000 cc",
        0.258,
        "Petrol car",
        "Premium SUV below 3000 cc",
    ),

    transport_factor(
        "india-petrol-premium-suv-above-3000cc",
        "Petrol premium SUV above 3000 cc",
        0.267,
        "Petrol car",
        "Premium SUV above 3000 cc",
    ),

    transport_factor(
        "india-petrol-premium-sedan-2000cc",
        "Petrol premium sedan below 2000 cc",
        0.191,
        "Petrol car",
        "Premium sedan below 2000 cc",
    ),

    transport_factor(
        "india-petrol-premium-sedan-3000cc",
        "Petrol premium sedan below 3000 cc",
        0.194,
        "Petrol car",
        "Premium sedan below 3000 cc",
    ),

    transport_factor(
        "india-petrol-premium-sedan-above-3000cc",
        "Petrol premium sedan above 3000 cc",
        0.25,
        "Petrol car",
        "Premium sedan above 3000 cc",
    ),

    transport_factor(
        "india-petrol-hybrid-under-2000cc",
        "Petrol hybrid car below 2000 cc",
        0.095,
        "Petrol hybrid",
        "Hybrid below 2000 cc",
    ),

    # -----------------------------------------------------
    # PRODUCTS - INDUSTRIAL PROCESS FACTORS
    # -----------------------------------------------------

    product_process_factor(
        "india-product-cement-clinker",
        "Cement clinker production",
        0.5292,
        "Cement clinker production process",
    ),

    product_process_factor(
        "india-product-soda-ash",
        "Soda ash production",
        0.323,
        "Soda ash production process",
    ),

    product_process_factor(
        "india-product-ethylene-naphtha",
        "Ethylene production - naphtha route",
        1.73,
        "Ethylene produced using the naphtha route",
    ),

    product_process_factor(
        "india-product-ethylene-ethane",
        "Ethylene production - ethane route",
        0.76,
        "Ethylene produced using the ethane route",
    ),

    product_process_factor(
        "india-product-aluminium-prebaked",
        "Aluminium production - prebaked technology",
        1.6,
        "CO2 process emissions for prebaked aluminium technology. "
        "The separately reported PFC emissions are not included.",
    ),

    # -----------------------------------------------------
    # SERVICES - SCI PLACEHOLDER
    # -----------------------------------------------------

    {
        "id": "india-service-software-sci",
        "name": "Software or cloud service - SCI measurement required",
        "category": "Service",
        "factor": None,
        "unit": "functional unit",
        "factor_unit": "kg CO2e / functional unit",
        "gas": "CO2e",
        "source": SCI_SOURCE,
        "source_url": SCI_URL,
        "factor_basis": "Software Carbon Intensity methodology",
        "methodology": (
            "SCI = ((E x I) + M) / R. E is software energy "
            "consumption, I is location-based carbon intensity, "
            "M is allocated embodied hardware emissions, and R "
            "is the selected functional unit."
        ),
        "verification_note": (
            "Methodology reference only. A numerical result requires "
            "service energy measurements, an appropriate grid "
            "intensity, a defined functional unit, and embodied "
            "emissions data or an explicitly disclosed exclusion."
        ),
        "status": "Needs measurement",
    },
]
