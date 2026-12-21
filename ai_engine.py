
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")

client = genai.Client(api_key=API_KEY) if API_KEY else None


def generate_investigation_insights(
    activity,
    quantity,
    emissions,
    unit,
    gas="CO2",
    emission_factor=None,
    factor_unit=None,
    source=None
):
    if client is None:
        raise RuntimeError("Gemini API key is not configured.")

    prompt = f"""
You are CarbonLens, an explainable environmental
investigation assistant.

Analyze ONLY the verified calculation data supplied below.

VERIFIED INPUT DATA:
Activity: {activity}
Quantity: {quantity} {unit}
Calculated emissions: {emissions} kg {gas}
Gas measured: {gas}
Emission factor: {emission_factor}
Factor unit: {factor_unit}
Factor source: {source}
Verification status: Verified

IMPORTANT SCIENTIFIC RULES:

1. Treat the supplied backend calculation as authoritative.
2. Never modify, recalculate, or contradict the supplied result.
3. If the measured gas is CO2, call it CO2 only.
   Never describe it as CO2e or total greenhouse gas emissions.
4. Do not assume that CO2 measurements include methane,
   nitrous oxide, or other greenhouse gases.
5. Do not invent emission factors, statistics, measurements,
   distances, appliance comparisons, or percentages.
6. Do not make unsupported comparisons with cars,
   household appliances, trees, or other activities.
7. Do not claim that solar energy or daytime electricity
   is always cleaner without supporting data.
8. Clearly separate verified calculation facts from
   general environmental explanations and suggestions.
9. Do not claim to have checked external sources or
   real-time electricity-grid conditions.
10. Explain that this result is an estimate based on
    the supplied emission factor, not a certified audit,
    carbon credit, or complete lifecycle assessment.

RESPONSE FORMAT:

### 1. Understanding Your Result
Explain the activity, quantity, emission factor and
calculated emissions in simple language.

### 2. Environmental Implications
Explain the general environmental significance.
Do not attribute unmeasured pollutants or emissions
to this particular calculation.

### 3. Practical Reduction Suggestions
Give three realistic suggestions relevant to the activity.
Explain how each suggestion may reduce consumption
or emissions.
Do not promise a specific reduction without data.

### 4. Important Limitations
Mention relevant limitations, including:
- Dependence on the supplied emission factor.
- Grid-average or activity-average assumptions, if applicable.
- Excluded gases and lifecycle stages.
- Differences between estimates and actual emissions.

STYLE:
- Use simple, professional English.
- Use clear headings and short paragraphs.
- Avoid unnecessary technical jargon.
- Be specific to the supplied activity.
- Never present assumptions as verified facts.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError(
            "Gemini returned an empty investigation response."
        )

    return response.text
