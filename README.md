# CPU Heat Sink Thermal Resistance Model

## Overview

This project implements a fully validated thermal resistance network model for analyzing heat dissipation in CPU heat sink systems. The implementation follows engineering-grade thermal analysis principles and has been validated against reference Excel calculations.

## Problem Description

The thermal model analyzes the heat transfer path from CPU junction to ambient air:

```
Junction → Case → TIM → Heat Sink Base → Fins → Ambient Air
```

### Total Thermal Resistance

```
R_total = R_jc + R_TIM + R_hs
where: R_hs = R_conduction + R_convection
```

### Junction Temperature Calculation

```
T_junction = T_ambient + Q × R_total
```

## System Specifications

### Processor Die
- **Die Size**: 52.5 mm × 45 mm × 2.2 mm
- **Die Area**: 2362.5 mm²
- **Thermal Design Power (TDP)**: 150 W

### Heat Sink Geometry
- **Dimensions**: 90 mm × 116 mm × 27 mm
- **Base Thickness**: 2.5 mm
- **Number of Fins**: 60
- **Fin Thickness**: 0.8 mm
- **Fin Height**: 24.5 mm
- **Fin Spacing**: 1.153 mm

### Material Properties
- **Heat Sink Material**: Aluminum (Al 6061-T6)
  - Thermal Conductivity: 167 W/m·K
- **TIM**: Thermal Grease
  - Thermal Conductivity: 4 W/m·K
  - Thickness: 0.1 mm

### Operating Conditions
- **Ambient Temperature**: 25°C
- **Air Velocity**: 1 m/s
- **Air Properties** (at 25°C):
  - Thermal Conductivity: 0.0262 W/m·K
  - Kinematic Viscosity: 1.57×10⁻⁵ m²/s
  - Prandtl Number: 0.71

## Implementation

### Project Structure

```
Assessment/
├── src/
│   └── thermal_model.py          # Main thermal resistance model
├── api.py                         # Flask API wrapper (optional)
├── tests.py                       # Comprehensive test suite
├── validate.py                    # Quick validation script
├── Assessment/                    # Reference documents
│   ├── 1. ET_Assessment_CSE.pdf
│   ├── 2. Thermal_Reference.pdf
│   └── 3. Heat_Sink_Design_Ref.xlsx
├── README.md                      # Complete documentation
├── IMPLEMENTATION_SUMMARY.md      # Technical details
├── QUICKSTART.md                  # Quick start guide
└── requirements.txt               # Python dependencies
```

### Key Functions

1. **`calculate_r_jc()`** - Junction-to-case thermal resistance
2. **`calculate_r_tim()`** - Thermal Interface Material resistance
3. **`calculate_r_conduction()`** - Heat sink base conduction resistance
4. **`calculate_fin_spacing()`** - Air channel width between fins
5. **`calculate_reynolds()`** - Reynolds number for flow characterization
6. **`calculate_nusselt()`** - Nusselt number (laminar/turbulent)
7. **`calculate_convection_coefficient()`** - Heat transfer coefficient
8. **`calculate_total_convection_area()`** - Total surface area for convection
9. **`calculate_r_convection()`** - Convective thermal resistance
10. **`calculate_total_resistance()`** - Total thermal resistance
11. **`calculate_junction_temperature()`** - Final CPU temperature

### Physical Principles

#### Flow Regime Determination
- **Laminar Flow (Re < 2300)**: Sieder–Tate correlation
  ```
  Nu = 1.86 × (Re × Pr × D_h/L)^(1/3)
  ```
- **Turbulent Flow (Re ≥ 2300)**: Dittus–Boelter correlation
  ```
  Nu = 0.023 × Re^0.8 × Pr^0.3
  ```

#### Convection Area Calculation
Total area includes:
- Both sides of all fins (2 × N × height × length)
- Fin tips (N × thickness × length)
- Exposed base area between fins

## Installation & Usage

### Prerequisites

```bash
Python 3.9+
```

### Setup

1. Clone or download the repository
2. Create and activate virtual environment:
   ```bash
   cd Assessment
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. Install dependencies (optional for Excel reading):
   ```bash
   pip install openpyxl
   ```

### Running the Model

```bash
python src/thermal_model.py
```

### Running Tests

Test all operating conditions (laminar, turbulent, various configurations):

```bash
python tests.py
```

### Quick Validation

```bash
python validate.py
```

### Expected Output

The program will display:
- Step-by-step calculations for each thermal resistance component
- Intermediate values (Reynolds number, Nusselt number, heat transfer coefficient)
- Validation against Excel reference data
- Final results summary

### Validation Results

```
✓ Total Thermal Resistance: 0.373106 °C/W (Expected: 0.373 °C/W)
✓ Junction Temperature: 80.97°C (Expected: 80.96°C)
```

## Results Summary

| Parameter | Value | Unit |
|-----------|-------|------|
| R_junction-to-case | 0.2000 | °C/W |
| R_TIM | 0.0106 | °C/W |
| R_conduction | 0.0063 | °C/W |
| R_convection | 0.1562 | °C/W |
| **R_heat_sink** | **0.1625** | **°C/W** |
| **R_total** | **0.3731** | **°C/W** |
| **Junction Temperature** | **80.97** | **°C** |
| Temperature Rise | 55.97 | °C |

## Flask API Conversion

The code is designed for easy conversion to a Flask API:

```python
from flask import Flask, jsonify
from thermal_model import run_thermal_analysis

app = Flask(__name__)

@app.route('/api/thermal-analysis', methods=['GET'])
def thermal_analysis():
    results = run_thermal_analysis()
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)
```

The `run_thermal_analysis()` function returns a dictionary with all calculated values, making it ideal for JSON API responses.

## Code Quality Features

- ✅ **Type Hints**: All functions use Python type annotations
- ✅ **Docstrings**: Comprehensive documentation for every function
- ✅ **Modular Design**: Each calculation step is a separate, testable function
- ✅ **Data Classes**: Structured input data using `@dataclass` decorators
- ✅ **Clear Variable Names**: Self-documenting code with physics-based naming
- ✅ **Validation**: Automatic comparison with reference results
- ✅ **Production-Ready**: Suitable for Flask API integration

## Engineering Validation

The implementation has been validated against:
1. Excel reference calculations
2. Thermal Reference PDF methodology
3. Heat Sink Design Reference data

All calculated values match the reference data within acceptable engineering tolerances (< 0.5% error).

## References

1. ET Assessment CSE Documentation
2. Thermal Reference Material (Heat Transfer Principles)
3. Heat Sink Design Reference (Excel calculations)

## Author

Thermal Analysis Implementation Team  
Date: January 18, 2026  
Version: 1.0

## License

Educational/Assessment Project
