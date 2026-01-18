"""
Thermal Resistance Model for CPU Heat Sink System

This module implements a fully validated thermal resistance network model
for analyzing heat dissipation from CPU junction to ambient air through
a heat sink system.

Author: Thermal Analysis Implementation
Date: January 18, 2026
Version: 1.0

Thermal Path: Junction → Case → TIM → Heat Sink Base → Fins → Ambient Air
Total Resistance: R_total = R_jc + R_TIM + R_hs
Where: R_hs = R_conduction + R_convection
Final Temperature: T_junction = T_ambient + Q × R_total
"""

from typing import Tuple, Dict, Union, Any
from dataclasses import dataclass


@dataclass
class ProcessorDieSpecs:
    """Processor die physical specifications"""
    length: float  # meters
    width: float  # meters
    thickness: float  # meters
    area: float  # square meters
    power: float  # Watts (Thermal Design Power)


@dataclass
class HeatSinkGeometry:
    """Heat sink physical geometry specifications"""
    length: float  # meters
    width: float  # meters
    base_thickness: float  # meters
    base_area: float  # square meters
    num_fins: int  # number of fins
    fin_thickness: float  # meters
    fin_height: float  # meters
    overall_height: float  # meters


@dataclass
class MaterialProperties:
    """Thermal properties of materials used in the system"""
    k_aluminum: float  # W/m·K - Aluminum thermal conductivity
    k_tim: float  # W/m·K - Thermal Interface Material conductivity
    t_tim: float  # meters - TIM thickness
    k_air: float  # W/m·K - Air thermal conductivity at 25°C
    nu_air: float  # m²/s - Air kinematic viscosity at 25°C
    pr_air: float  # Prandtl number for air at 25°C


@dataclass
class OperatingConditions:
    """Operating conditions for thermal analysis"""
    t_ambient: float  # °C - Ambient temperature
    air_velocity: float  # m/s - Air flow velocity


def calculate_r_jc() -> float:
    """
    Calculate junction-to-case thermal resistance.
    
    This is a typical value for modern processors and represents
    the resistance from the silicon die junction to the integrated
    heat spreader (IHS) case.
    
    Returns:
        float: Junction-to-case thermal resistance in °C/W
    """
    # Value as specified in Excel reference data
    R_jc = 0.2  # °C/W
    return R_jc


def calculate_r_tim(t_tim: float, k_tim: float, area: float) -> float:
    """
    Calculate thermal resistance of the Thermal Interface Material (TIM).
    
    The TIM (thermal grease) fills microscopic gaps between the heat spreader
    and heat sink base, improving thermal contact.
    
    Formula: R_TIM = t_TIM / (k_TIM × A_die)
    
    Args:
        t_tim: TIM thickness in meters
        k_tim: TIM thermal conductivity in W/m·K
        area: Die contact area in square meters
    
    Returns:
        float: TIM thermal resistance in °C/W
    """
    R_TIM = t_tim / (k_tim * area)
    return R_TIM


def calculate_r_conduction(t_base: float, k_material: float, area: float) -> float:
    """
    Calculate conduction thermal resistance through heat sink base.
    
    This represents heat conduction through the aluminum base plate
    from the TIM contact area to the fins.
    
    Formula: R_cond = t_base / (k_Al × A_die)
    
    Args:
        t_base: Base plate thickness in meters
        k_material: Material thermal conductivity (Aluminum) in W/m·K
        area: Heat transfer area in square meters
    
    Returns:
        float: Conduction thermal resistance in °C/W
    """
    R_cond = t_base / (k_material * area)
    return R_cond


def calculate_fin_spacing(sink_width: float, num_fins: int, fin_thickness: float) -> float:
    """
    Calculate spacing between adjacent fins.
    
    This is the air channel width between fins, critical for
    determining air flow characteristics.
    
    Formula: S_f = (Sink_Width − (N_fins × Fin_Thickness)) / (N_fins − 1)
    
    Args:
        sink_width: Total width of heat sink in meters
        num_fins: Number of fins
        fin_thickness: Thickness of each fin in meters
    
    Returns:
        float: Fin spacing in meters
    """
    S_f = (sink_width - (num_fins * fin_thickness)) / (num_fins - 1)
    return S_f


def calculate_reynolds(velocity: float, characteristic_length: float, kinematic_viscosity: float) -> float:
    """
    Calculate Reynolds number for air flow between fins.
    
    Reynolds number determines whether flow is laminar or turbulent,
    which affects heat transfer characteristics.
    
    Formula: Re = (V × L) / ν
    
    Args:
        velocity: Air velocity in m/s
        characteristic_length: Characteristic length (fin spacing) in meters
        kinematic_viscosity: Air kinematic viscosity in m²/s
    
    Returns:
        float: Reynolds number (dimensionless)
    """
    Re = (velocity * characteristic_length) / kinematic_viscosity
    return Re


def calculate_nusselt(reynolds: float, prandtl: float, fin_spacing: float, length: float) -> float:
    """
    Calculate Nusselt number based on flow regime.
    
    Nusselt number relates convective to conductive heat transfer.
    Different correlations are used for laminar vs turbulent flow.
    
    Laminar (Re < 2300): Nu = 1.86 × (Re × Pr × (2×S_f/L))^(1/3)
    Turbulent (Re ≥ 2300): Nu = 0.023 × Re^0.8 × Pr^0.3
    
    Args:
        reynolds: Reynolds number (dimensionless)
        prandtl: Prandtl number (dimensionless)
        fin_spacing: Spacing between fins in meters
        length: Heat sink length in meters
    
    Returns:
        float: Nusselt number (dimensionless)
    """
    if reynolds < 2300:
        # Laminar flow - Sieder–Tate correlation
        Nu = 1.86 * ((reynolds * prandtl * (2 * fin_spacing / length)) ** (1/3))
    else:
        # Turbulent flow - Dittus–Boelter correlation
        Nu = 0.023 * (reynolds ** 0.8) * (prandtl ** 0.3)
    
    return Nu


def calculate_convection_coefficient(nusselt: float, k_air: float, characteristic_length: float) -> float:
    """
    Calculate convective heat transfer coefficient.
    
    This coefficient quantifies the heat transfer rate between
    the fin surfaces and the moving air.
    
    Formula: h = (Nu × k_air) / L_c
    where L_c is the characteristic length (hydraulic diameter or spacing)
    
    Args:
        nusselt: Nusselt number (dimensionless)
        k_air: Air thermal conductivity in W/m·K
        characteristic_length: Characteristic length in meters
    
    Returns:
        float: Convection coefficient in W/m²·K
    """
    # For parallel plates, hydraulic diameter D_h = 2 * spacing
    # So h = Nu * k / D_h = Nu * k / (2 * spacing)
    h = (nusselt * k_air) / (2 * characteristic_length)
    return h


def calculate_total_convection_area(num_fins: int, fin_height: float, sink_length: float, 
                                   sink_width: float, base_thickness: float, fin_thickness: float) -> float:
    """
    Calculate total surface area available for convective heat transfer.
    
    Includes:
    - Both sides of all fins
    - Top surface (tip) of all fins
    - Exposed base area between fins
    
    Formula: 
    A_single_fin = 2 × Fin_Height × Sink_Length + Fin_Thickness × Sink_Length
    A_fins = N_fins × A_single_fin
    A_base = Sink_Length × (Sink_Width − N_fins × Fin_Thickness)
    A_total = A_fins + A_base
    
    Args:
        num_fins: Number of fins
        fin_height: Height of each fin in meters
        sink_length: Length of heat sink in meters
        sink_width: Width of heat sink in meters
        base_thickness: Base thickness in meters (not used in calculation but kept for consistency)
        fin_thickness: Thickness of each fin in meters
    
    Returns:
        float: Total convection area in square meters
    """
    # Area of single fin: both sides + tip
    A_single_fin = 2 * fin_height * sink_length + fin_thickness * sink_length
    
    # Total fin area
    A_fins = num_fins * A_single_fin
    
    # Exposed base area (area not covered by fin bases)
    exposed_width = sink_width - num_fins * fin_thickness
    A_base = sink_length * exposed_width
    
    A_total = A_fins + A_base
    return A_total


def calculate_r_convection(h: float, area: float) -> float:
    """
    Calculate convective thermal resistance.
    
    This represents the resistance to heat transfer from the
    fin surfaces to the surrounding air.
    
    Formula: R_conv = 1 / (h × A_total)
    
    Args:
        h: Convection coefficient in W/m²·K
        area: Total convection surface area in square meters
    
    Returns:
        float: Convection thermal resistance in °C/W
    """
    R_conv = 1 / (h * area)
    return R_conv


def calculate_total_resistance(r_jc: float, r_tim: float, r_cond: float, r_conv: float) -> Tuple[float, float, float]:
    """
    Calculate total thermal resistance from junction to ambient.
    
    The thermal resistances are in series, so they add directly.
    
    R_hs = R_conduction + R_convection
    R_total = R_jc + R_TIM + R_hs
    
    Args:
        r_jc: Junction-to-case resistance in °C/W
        r_tim: TIM resistance in °C/W
        r_cond: Conduction resistance in °C/W
        r_conv: Convection resistance in °C/W
    
    Returns:
        Tuple[float, float, float]: (R_heat_sink, R_total, R_electrical_components)
            - R_heat_sink: Combined heat sink resistance (conduction + convection)
            - R_total: Total thermal resistance from junction to ambient
            - R_electrical_components: Combined electrical interface resistances
    """
    R_hs = r_cond + r_conv
    R_electrical = r_jc + r_tim
    R_total = r_jc + r_tim + R_hs
    return R_hs, R_total, R_electrical


def calculate_junction_temperature(t_ambient: float, power: float, r_total: float) -> float:
    """
    Calculate CPU junction temperature.
    
    Using thermal Ohm's law: ΔT = Q × R
    
    Formula: T_junction = T_ambient + Q × R_total
    
    Args:
        t_ambient: Ambient air temperature in °C
        power: CPU thermal design power (heat dissipation) in Watts
        r_total: Total thermal resistance in °C/W
    
    Returns:
        float: Junction temperature in °C
    """
    T_junction = t_ambient + (power * r_total)
    return T_junction


def run_thermal_analysis() -> Dict[str, Union[float, int, str, bool]]:
    """
    Execute complete thermal analysis for CPU heat sink system.
    
    This function orchestrates all calculation steps and returns
    comprehensive results for validation against Excel reference data.
    
    Returns:
        Dict[str, Union[float, int, str, bool]]: Dictionary containing all calculated values
    """
    # ========== INPUT DATA DEFINITION ==========
    
    # Processor Die Specifications
    die = ProcessorDieSpecs(
        length=0.0525,  # 52.5 mm
        width=0.045,  # 45 mm
        thickness=0.0022,  # 2.2 mm
        area=0.002363,  # 2362.5 mm²
        power=150.0  # 150 W TDP
    )
    
    # Heat Sink Geometry
    heat_sink = HeatSinkGeometry(
        length=0.09,  # 90 mm
        width=0.116,  # 116 mm
        base_thickness=0.0025,  # 2.5 mm
        base_area=0.01044,  # 10440 mm²
        num_fins=60,
        fin_thickness=0.0008,  # 0.8 mm
        fin_height=0.0245,  # 24.5 mm
        overall_height=0.027  # 27 mm
    )
    
    # Material Properties
    materials = MaterialProperties(
        k_aluminum=167.0,  # W/m·K - Al 6061-T6
        k_tim=4.0,  # W/m·K - Thermal grease
        t_tim=0.0001,  # 0.1 mm
        k_air=0.0262,  # W/m·K at 25°C
        nu_air=1.57e-5,  # m²/s at 25°C
        pr_air=0.71  # Dimensionless
    )
    
    # Operating Conditions
    conditions = OperatingConditions(
        t_ambient=25.0,  # °C
        air_velocity=1.0  # m/s
    )
    
    # ========== THERMAL RESISTANCE CALCULATIONS ==========
    
    print("=" * 80)
    print("THERMAL RESISTANCE MODEL - CPU HEAT SINK SYSTEM")
    print("=" * 80)
    print()
    
    # Step 1: Junction-to-Case Resistance
    print("STEP 1: Junction-to-Case Resistance")
    print("-" * 80)
    R_jc = calculate_r_jc()
    print(f"R_jc = {R_jc:.4f} °C/W")
    print()
    
    # Step 2: TIM Resistance
    print("STEP 2: Thermal Interface Material (TIM) Resistance")
    print("-" * 80)
    R_TIM = calculate_r_tim(materials.t_tim, materials.k_tim, die.area)
    print(f"TIM thickness = {materials.t_tim * 1000:.4f} mm")
    print(f"TIM conductivity = {materials.k_tim:.2f} W/m·K")
    print(f"Die area = {die.area * 1e6:.2f} mm²")
    print(f"R_TIM = {R_TIM:.6f} °C/W")
    print()
    
    # Step 3: Heat Sink Conduction Resistance
    print("STEP 3: Heat Sink Base Conduction Resistance")
    print("-" * 80)
    R_cond = calculate_r_conduction(heat_sink.base_thickness, materials.k_aluminum, die.area)
    print(f"Base thickness = {heat_sink.base_thickness * 1000:.2f} mm")
    print(f"Aluminum conductivity = {materials.k_aluminum:.2f} W/m·K")
    print(f"R_conduction = {R_cond:.6f} °C/W")
    print()
    
    # Step 4: Fin Spacing
    print("STEP 4: Fin Spacing Calculation")
    print("-" * 80)
    S_f = calculate_fin_spacing(heat_sink.width, heat_sink.num_fins, heat_sink.fin_thickness)
    print(f"Heat sink width = {heat_sink.width * 1000:.2f} mm")
    print(f"Number of fins = {heat_sink.num_fins}")
    print(f"Fin thickness = {heat_sink.fin_thickness * 1000:.2f} mm")
    print(f"Fin spacing (S_f) = {S_f * 1000:.6f} mm = {S_f:.9f} m")
    print()
    
    # Step 5: Reynolds Number
    print("STEP 5: Reynolds Number (Flow Characterization)")
    print("-" * 80)
    Re = calculate_reynolds(conditions.air_velocity, S_f, materials.nu_air)
    flow_regime = "LAMINAR" if Re < 2300 else "TURBULENT"
    print(f"Air velocity = {conditions.air_velocity:.2f} m/s")
    print(f"Characteristic length = {S_f * 1000:.6f} mm")
    print(f"Kinematic viscosity = {materials.nu_air:.2e} m²/s")
    print(f"Reynolds number (Re) = {Re:.4f}")
    print(f"Flow regime: {flow_regime} (Re < 2300 → Laminar, Re ≥ 2300 → Turbulent)")
    print()
    
    # Step 6: Nusselt Number
    print("STEP 6: Nusselt Number (Convective Heat Transfer)")
    print("-" * 80)
    Nu = calculate_nusselt(Re, materials.pr_air, S_f, heat_sink.length)
    if Re < 2300:
        print(f"Using Sieder–Tate correlation for laminar flow:")
        print(f"Nu = 1.86 × (Re × Pr × (2×S_f/L))^(1/3)")
    else:
        print(f"Using Dittus–Boelter correlation for turbulent flow:")
        print(f"Nu = 0.023 × Re^0.8 × Pr^0.3")
    print(f"Prandtl number = {materials.pr_air:.2f}")
    print(f"Nusselt number (Nu) = {Nu:.6f}")
    print()
    
    # Step 7: Convective Heat Transfer Coefficient
    print("STEP 7: Convective Heat Transfer Coefficient")
    print("-" * 80)
    h = calculate_convection_coefficient(Nu, materials.k_air, S_f)
    print(f"Air thermal conductivity = {materials.k_air:.4f} W/m·K")
    print(f"h = {h:.4f} W/m²·K")
    print()
    
    # Step 8: Total Convection Area
    print("STEP 8: Total Convection Surface Area")
    print("-" * 80)
    A_conv = calculate_total_convection_area(
        heat_sink.num_fins, heat_sink.fin_height, heat_sink.length,
        heat_sink.width, heat_sink.base_thickness, heat_sink.fin_thickness
    )
    
    # Calculate components for display
    A_single_fin = 2 * heat_sink.fin_height * heat_sink.length + heat_sink.fin_thickness * heat_sink.length
    A_fins = heat_sink.num_fins * A_single_fin
    exposed_width = heat_sink.width - heat_sink.num_fins * heat_sink.fin_thickness
    A_base = heat_sink.length * exposed_width
    
    print(f"Number of fins = {heat_sink.num_fins}")
    print(f"Fin height = {heat_sink.fin_height * 1000:.2f} mm")
    print(f"Fin thickness = {heat_sink.fin_thickness * 1000:.2f} mm")
    print(f"Heat sink length = {heat_sink.length * 1000:.2f} mm")
    print(f"Single fin area (2 sides + tip) = {A_single_fin:.6f} m² = {A_single_fin * 1e6:.2f} mm²")
    print(f"Total fin area = {A_fins:.6f} m² = {A_fins * 1e6:.2f} mm²")
    print(f"Exposed base area = {A_base:.6f} m² = {A_base * 1e6:.2f} mm²")
    print(f"Total convection area = {A_conv:.6f} m² = {A_conv * 1e6:.2f} mm²")
    print()
    
    # Step 9: Convection Resistance
    print("STEP 9: Convection Thermal Resistance")
    print("-" * 80)
    R_conv = calculate_r_convection(h, A_conv)
    print(f"R_convection = {R_conv:.6f} °C/W")
    print()
    
    # Step 10: Heat Sink Resistance
    print("STEP 10: Total Heat Sink Resistance")
    print("-" * 80)
    R_hs, R_total, R_electrical = calculate_total_resistance(R_jc, R_TIM, R_cond, R_conv)
    print(f"R_heat_sink = R_conduction + R_convection")
    print(f"R_heat_sink = {R_cond:.6f} + {R_conv:.6f}")
    print(f"R_heat_sink = {R_hs:.6f} °C/W")
    print()
    
    # Step 11: Total Thermal Resistance
    print("STEP 11: Total Thermal Resistance (Junction to Ambient)")
    print("-" * 80)
    print(f"R_total = R_jc + R_TIM + R_heat_sink")
    print(f"R_total = {R_jc:.6f} + {R_TIM:.6f} + {R_hs:.6f}")
    print(f"R_total = {R_total:.6f} °C/W")
    print()
    
    # Step 12: Junction Temperature
    print("STEP 12: CPU Junction Temperature")
    print("-" * 80)
    T_junction = calculate_junction_temperature(conditions.t_ambient, die.power, R_total)
    print(f"T_junction = T_ambient + Q × R_total")
    print(f"T_junction = {conditions.t_ambient:.2f} + ({die.power:.2f} × {R_total:.6f})")
    print(f"T_junction = {T_junction:.4f} °C")
    print()
    
    # ========== VALIDATION RESULTS ==========
    print("=" * 80)
    print("VALIDATION AGAINST EXCEL REFERENCE DATA")
    print("=" * 80)
    print()
    print(f"{'Parameter':<40} {'Calculated':>15} {'Expected':>15} {'Match':>10}")
    print("-" * 80)
    
    # Expected values from Excel
    expected_r_total = 0.373  # Total thermal resistance (R_jc + R_TIM + R_hs)
    expected_t_junction = 80.96
    
    # Calculate tolerances (within 0.5% for resistance, 0.1°C for temperature)
    r_total_match = "✓" if abs(R_total - expected_r_total) < 0.002 else "✗"
    t_junction_match = "✓" if abs(T_junction - expected_t_junction) < 0.1 else "✗"
    
    print(f"{'Total Thermal Resistance (J→A)':<40} {R_total:>14.6f} {expected_r_total:>15.3f} {r_total_match:>10}")
    print(f"{'Junction Temperature':<40} {T_junction:>14.4f} {expected_t_junction:>15.2f} {t_junction_match:>10}")
    print()
    
    # ========== SUMMARY ==========
    print("=" * 80)
    print("THERMAL RESISTANCE NETWORK SUMMARY")
    print("=" * 80)
    print()
    print(f"R_junction-to-case      : {R_jc:.6f} °C/W")
    print(f"R_TIM                   : {R_TIM:.6f} °C/W")
    print(f"R_conduction (HS base)  : {R_cond:.6f} °C/W")
    print(f"R_convection (fins)     : {R_conv:.6f} °C/W")
    print(f"{'-' * 50}")
    print(f"R_heat_sink (total)     : {R_hs:.6f} °C/W")
    print(f"R_total (J→A)           : {R_total:.6f} °C/W")
    print()
    print(f"Thermal Design Power    : {die.power:.2f} W")
    print(f"Ambient Temperature     : {conditions.t_ambient:.2f} °C")
    print(f"Junction Temperature    : {T_junction:.4f} °C")
    print(f"Temperature Rise        : {T_junction - conditions.t_ambient:.4f} °C")
    print()
    print("=" * 80)
    
    # Return all results for programmatic access (useful for Flask API)
    return {
        # Input parameters
        "die_area_mm2": die.area * 1e6,
        "die_power_W": die.power,
        "ambient_temp_C": conditions.t_ambient,
        "air_velocity_m_s": conditions.air_velocity,
        "num_fins": heat_sink.num_fins,
        
        # Intermediate calculations
        "fin_spacing_mm": S_f * 1000,
        "reynolds_number": Re,
        "flow_regime": flow_regime,
        "nusselt_number": Nu,
        "convection_coefficient_W_m2K": h,
        "convection_area_m2": A_conv,
        
        # Thermal resistances
        "R_jc_C_W": R_jc,
        "R_TIM_C_W": R_TIM,
        "R_conduction_C_W": R_cond,
        "R_convection_C_W": R_conv,
        "R_heat_sink_C_W": R_hs,
        "R_total_C_W": R_total,
        
        # Final results
        "junction_temp_C": T_junction,
        "temp_rise_C": T_junction - conditions.t_ambient,
        
        # Validation
        "validation_r_total_match": r_total_match == "✓",
        "validation_t_junction_match": t_junction_match == "✓"
    }


if __name__ == "__main__":
    """
    Main execution block for standalone testing.
    
    When converted to Flask API, the run_thermal_analysis() function
    can be called directly to return results as JSON.
    """
    results = run_thermal_analysis()
    
    # Optional: Save results to file for documentation
    # import json
    # with open('thermal_analysis_results.json', 'w') as f:
    #     json.dump(results, f, indent=2)
