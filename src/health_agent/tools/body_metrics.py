"""LangChain tool for body metrics. The calculation lives in `analytics`."""

from langchain.tools import tool

from health_agent.analytics.body_metrics import BodyMeasurements, compute_body_metrics


@tool
def calculate_body_metrics(measurements: BodyMeasurements) -> dict:
    """Calculate body composition metrics for one adult from body measurements.

    Use when the user asks about BMI, body fat or fat distribution, or shares body
    measurements. Ask for missing required values; never estimate them.

    Returns numbers without a health rating:
    - bmi: body mass index in kg/m²
    - whtr: waist-to-height ratio
    - whr: waist-to-hip ratio; None without hip_cm
    - absi: A Body Shape Index, raw value
    - bri: Body Roundness Index
    - rfm_percent: body fat in %, estimated from height and waist
    - navy_body_fat_percent: body fat in %, US Navy formula; None without neck_cm
      (women: also hip_cm)
    """
    return compute_body_metrics(measurements).model_dump()
