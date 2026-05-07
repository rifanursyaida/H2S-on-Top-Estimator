from dataclasses import dataclass
import math


@dataclass
class InputParameter:
    lean_amine_flow: float
    gas_inlet_acid_gas: float
    temp_inlet_acid_gas: float
    press_inlet_gas: float
    differential_press_column: float
    press_top: float
    temp_top: float
    flow_rate_top_tox: float
    temp_rich_amine_bottom: float
    amine_concentration: float
    h2s_feed_concentration: float


class AdvancedH2SEstimator:

    def __init__(self):

        # baseline dari HYSYS aktual
        self.base_h2s = 13.96

    def estimate_h2s(self, p: InputParameter):

        # ====================================================
        # 1. CIRCULATION RATIO
        # ====================================================

        circulation_ratio = (
            p.lean_amine_flow /
            p.gas_inlet_acid_gas
        )

        # ====================================================
        # 2. PRESSURE FACTOR
        # Pressure lebih tinggi → absorpsi lebih baik
        # ====================================================

        pressure_factor = (
            70 / max(p.press_inlet_gas, 1)
        ) ** 0.35

        # ====================================================
        # 3. TEMPERATURE FACTOR
        # Temp tinggi → absorpsi turun
        # ====================================================

        temperature_factor = math.exp(
            (p.temp_top - 46) / 35
        )

        # ====================================================
        # 4. AMINE EFFECTIVENESS
        # ====================================================

        amine_factor = (
            40 / max(p.amine_concentration, 1)
        ) ** 1.2

        # ====================================================
        # 5. H2S FEED LOADING
        # ====================================================

        feed_factor = (
            p.h2s_feed_concentration / 10.92
        ) ** 1.1

        # ====================================================
        # 6. FLOW EFFECT
        # Lean circulation semakin tinggi
        # H2S slip semakin kecil
        # ====================================================

        flow_factor = (
            0.29 / max(circulation_ratio, 0.01)
        ) ** 1.4

        # ====================================================
        # 7. DP EFFECT
        # Pressure drop tinggi indikasi maldistribution
        # ====================================================

        dp_factor = 1 + (
            (p.differential_press_column - 10.7) * 0.015
        )

        # ====================================================
        # FINAL MODEL
        # ====================================================

        estimated_h2s = (
            self.base_h2s
            * pressure_factor
            * temperature_factor
            * amine_factor
            * feed_factor
            * flow_factor
            * dp_factor
        )

        # ====================================================
        # BATAS FISIK
        # ====================================================

        estimated_h2s = max(0, estimated_h2s)

        return estimated_h2s


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    estimator = AdvancedH2SEstimator()

    data = InputParameter(
        lean_amine_flow=65,
        gas_inlet_acid_gas=228.6,
        temp_inlet_acid_gas=36,
        press_inlet_gas=68,
        differential_press_column=10.77,
        press_top=45.36,
        temp_top=46.15,
        flow_rate_top_tox=151.4,
        temp_rich_amine_bottom=60.28,
        amine_concentration=40,
        h2s_feed_concentration=11.17
    )

    result = estimator.estimate_h2s(data)

    print(f"\nEstimasi H2S on Top : {result:.4f} ppmv")