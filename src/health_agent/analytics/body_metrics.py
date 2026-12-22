from enum import StrEnum
from math import log10, pi, sqrt
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Sex(StrEnum):
    MALE = "male"
    FEMALE = "female"


class BodyMeasurements(BaseModel):
    """Rohmaße aus Maßband und Waage."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sex: Sex = Field(description="Biologisches Geschlecht, bestimmt die Formelvariante")
    weight_kg: float = Field(ge=30, le=200, description="Körpergewicht in kg")
    height_cm: float = Field(ge=50, le=250, description="Körpergröße in cm")
    waist_cm: float = Field(
        ge=40, le=200, description="Taillenumfang in cm, auf Nabelhöhe"
    )
    hip_cm: float | None = Field(
        default=None, ge=50, le=200, description="Hüftumfang in cm"
    )
    neck_cm: float | None = Field(
        default=None, ge=20, le=70, description="Halsumfang in cm"
    )

    @property
    def height_m(self) -> float:
        return self.height_cm / 100

    @model_validator(mode="after")
    def _check_plausibility(self) -> Self:
        if self.neck_cm is not None and self.neck_cm >= self.waist_cm:
            raise ValueError("neck_cm muss kleiner als waist_cm sein")
        if self.waist_cm >= self.height_cm:
            raise ValueError("waist_cm muss kleiner als height_cm sein")
        return self


class BodyMetrics(BaseModel):
    """Berechnete Indizes. `None` heißt: dafür fehlte ein Maß."""

    model_config = ConfigDict(frozen=True)

    bmi: float = Field(description="Body-Mass-Index in kg/m²")
    whtr: float = Field(description="Taille-zu-Größe-Verhältnis")
    whr: float | None = Field(description="Taille-Hüft-Verhältnis, braucht hip_cm")
    absi: float = Field(
        description="A Body Shape Index (Rohwert, ohne z-Wert nicht einzuordnen)"
    )
    bri: float = Field(description="Body Roundness Index")
    rfm_percent: float = Field(description="Relative Fat Mass, Körperfett in %")
    navy_body_fat_percent: float | None = Field(
        description="Körperfett in % nach US-Navy-Formel, braucht neck_cm "
        "(Frauen zusätzlich hip_cm)"
    )


def compute_body_metrics(measurements: BodyMeasurements) -> BodyMetrics:
    m = measurements
    whr = None
    if m.hip_cm is not None:
        whr = round(compute_waist_to_hip_ratio(m.waist_cm, m.hip_cm), 2)
    navy = compute_navy_body_fat_percent(
        m.sex, m.height_cm, m.waist_cm, m.neck_cm, m.hip_cm
    )
    return BodyMetrics(
        bmi=round(compute_body_mass_index(m.weight_kg, m.height_m), 1),
        whtr=round(compute_waist_to_height_ratio(m.waist_cm, m.height_cm), 2),
        whr=whr,
        absi=round(compute_a_body_shape_index(m.waist_cm, m.weight_kg, m.height_m), 4),
        bri=round(compute_body_roundness_index(m.waist_cm, m.height_cm), 2),
        rfm_percent=round(compute_relative_fat_mass(m.sex, m.height_cm, m.waist_cm), 1),
        navy_body_fat_percent=None if navy is None else round(navy, 1),
    )


def compute_body_mass_index(weight_kg: float, height_m: float) -> float:
    return weight_kg / height_m**2


def compute_waist_to_height_ratio(waist_cm: float, height_cm: float) -> float:
    return waist_cm / height_cm


def compute_waist_to_hip_ratio(waist_cm: float, hip_cm: float) -> float:
    return waist_cm / hip_cm


def compute_a_body_shape_index(
    waist_cm: float, weight_kg: float, height_m: float
) -> float:
    """ABSI nach Krakauer: Taille und Größe in Metern."""
    bmi = compute_body_mass_index(weight_kg, height_m)
    waist_m = waist_cm / 100
    return waist_m / (bmi ** (2 / 3) * sqrt(height_m))


def compute_body_roundness_index(waist_cm: float, height_cm: float) -> float:
    """BRI nach Thomas; einheitenfrei, solange beide Längen gleich gemessen sind."""
    return 364.2 - 365.5 * sqrt(1 - (waist_cm / (pi * height_cm)) ** 2)


def compute_relative_fat_mass(sex: Sex, height_cm: float, waist_cm: float) -> float:
    rfm = 64 - 20 * height_cm / waist_cm
    return rfm + 12 if sex is Sex.FEMALE else rfm


def compute_navy_body_fat_percent(
    sex: Sex,
    height_cm: float,
    waist_cm: float,
    neck_cm: float | None,
    hip_cm: float | None,
) -> float | None:
    """US-Navy-Formel (Hodgdon/Beckett), metrische Variante mit Längen in cm."""
    if neck_cm is None:
        return None
    if sex is Sex.MALE:
        density = (
            1.0324 - 0.19077 * log10(waist_cm - neck_cm) + 0.15456 * log10(height_cm)
        )
    else:
        if hip_cm is None:
            return None
        density = (
            1.29579
            - 0.35004 * log10(waist_cm + hip_cm - neck_cm)
            + 0.22100 * log10(height_cm)
        )
    return 495 / density - 450
