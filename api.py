"""
Flask API Wrapper for Thermal Resistance Model

This module provides a RESTful API interface for the CPU heat sink
thermal resistance model, making it accessible via HTTP requests.

Prerequisites:
    pip install flask flask-cors

Endpoints:
    GET  /api/thermal-analysis - Run thermal analysis with default parameters
    POST /api/thermal-analysis - Run thermal analysis with custom parameters
    GET  /api/parameters - Get default system specifications
    GET  /api/health - Health check endpoint

Example Usage:
    # Install dependencies
    pip install flask flask-cors
    
    # Start the server
    python api.py
    
    # Make a request
    curl http://localhost:5000/api/thermal-analysis
    
    # Or with custom parameters
    curl -X POST http://localhost:5000/api/thermal-analysis \
         -H "Content-Type: application/json" \
         -d '{"power": 180, "ambient_temp": 30}'
"""

try:
    from flask import Flask, jsonify, request
    from flask_cors import CORS
except ImportError:
    print("Error: Flask dependencies not installed")
    print("Please install: pip install flask flask-cors")
    exit(1)
import sys
import os

# Add src directory to path to import thermal_model
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from thermal_model import (
    run_thermal_analysis,
    ProcessorDieSpecs,
    HeatSinkGeometry,
    MaterialProperties,
    OperatingConditions,
    calculate_r_jc,
    calculate_r_tim,
    calculate_r_conduction,
    calculate_fin_spacing,
    calculate_reynolds,
    calculate_nusselt,
    calculate_convection_coefficient,
    calculate_total_convection_area,
    calculate_r_convection,
    calculate_total_resistance,
    calculate_junction_temperature
)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify API is running."""
    return jsonify({
        'status': 'healthy',
        'service': 'Thermal Resistance Model API',
        'version': '1.0'
    })


@app.route('/api/thermal-analysis', methods=['GET'])
def get_thermal_analysis():
    """
    Run thermal analysis with default parameters.
    
    Returns:
        JSON object containing all calculated thermal values
    """
    try:
        results = run_thermal_analysis()
        return jsonify({
            'success': True,
            'data': results
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/thermal-analysis', methods=['POST'])
def post_thermal_analysis():
    """
    Run thermal analysis with custom parameters.
    
    Request Body (all optional):
        {
            "power": float,              # Watts (default: 150)
            "ambient_temp": float,       # Celsius (default: 25)
            "air_velocity": float,       # m/s (default: 1.0)
            "num_fins": int,             # number (default: 60)
            "fin_height": float,         # meters (default: 0.0245)
            "fin_thickness": float       # meters (default: 0.0008)
        }
    
    Returns:
        JSON object containing calculated thermal values
    """
    try:
        data = request.get_json() or {}
        
        # Extract custom parameters with defaults
        power = data.get('power', 150.0)
        ambient_temp = data.get('ambient_temp', 25.0)
        air_velocity = data.get('air_velocity', 1.0)
        num_fins = data.get('num_fins', 60)
        fin_height = data.get('fin_height', 0.0245)
        fin_thickness = data.get('fin_thickness', 0.0008)
        
        # Validate parameters
        if power <= 0 or power > 500:
            return jsonify({
                'success': False,
                'error': 'Power must be between 0 and 500 W'
            }), 400
        
        if ambient_temp < 0 or ambient_temp > 50:
            return jsonify({
                'success': False,
                'error': 'Ambient temperature must be between 0 and 50°C'
            }), 400
        
        # Create custom specifications
        die = ProcessorDieSpecs(
            length=0.0525,
            width=0.045,
            thickness=0.0022,
            area=0.002363,
            power=power
        )
        
        heat_sink = HeatSinkGeometry(
            length=0.09,
            width=0.116,
            base_thickness=0.0025,
            base_area=0.01044,
            num_fins=num_fins,
            fin_thickness=fin_thickness,
            fin_height=fin_height,
            overall_height=0.027
        )
        
        materials = MaterialProperties(
            k_aluminum=167.0,
            k_tim=4.0,
            t_tim=0.0001,
            k_air=0.0262,
            nu_air=1.57e-5,
            pr_air=0.71
        )
        
        conditions = OperatingConditions(
            t_ambient=ambient_temp,
            air_velocity=air_velocity
        )
        
        # Perform calculations
        R_jc = calculate_r_jc()
        R_TIM = calculate_r_tim(materials.t_tim, materials.k_tim, die.area)
        R_cond = calculate_r_conduction(heat_sink.base_thickness, materials.k_aluminum, die.area)
        
        S_f = calculate_fin_spacing(heat_sink.width, heat_sink.num_fins, heat_sink.fin_thickness)
        Re = calculate_reynolds(conditions.air_velocity, S_f, materials.nu_air)
        Nu = calculate_nusselt(Re, materials.pr_air, S_f, heat_sink.length)
        h = calculate_convection_coefficient(Nu, materials.k_air, S_f)
        
        A_conv = calculate_total_convection_area(
            heat_sink.num_fins, heat_sink.fin_height, heat_sink.length,
            heat_sink.width, heat_sink.base_thickness, heat_sink.fin_thickness
        )
        
        R_conv = calculate_r_convection(h, A_conv)
        R_hs, R_total, R_electrical = calculate_total_resistance(R_jc, R_TIM, R_cond, R_conv)
        T_junction = calculate_junction_temperature(conditions.t_ambient, die.power, R_total)
        
        # Prepare response
        results = {
            'input_parameters': {
                'die_power_W': power,
                'ambient_temp_C': ambient_temp,
                'air_velocity_m_s': air_velocity,
                'num_fins': num_fins,
                'fin_height_mm': fin_height * 1000,
                'fin_thickness_mm': fin_thickness * 1000
            },
            'thermal_resistances': {
                'R_jc_C_W': R_jc,
                'R_TIM_C_W': R_TIM,
                'R_conduction_C_W': R_cond,
                'R_convection_C_W': R_conv,
                'R_heat_sink_C_W': R_hs,
                'R_total_C_W': R_total
            },
            'flow_characteristics': {
                'reynolds_number': Re,
                'flow_regime': 'LAMINAR' if Re < 2300 else 'TURBULENT',
                'nusselt_number': Nu,
                'convection_coefficient_W_m2K': h
            },
            'temperatures': {
                'junction_temp_C': T_junction,
                'ambient_temp_C': conditions.t_ambient,
                'temp_rise_C': T_junction - conditions.t_ambient
            }
        }
        
        return jsonify({
            'success': True,
            'data': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/parameters', methods=['GET'])
def get_parameters():
    """
    Get default system parameters and specifications.
    
    Returns:
        JSON object with default specifications
    """
    return jsonify({
        'success': True,
        'data': {
            'processor_die': {
                'length_mm': 52.5,
                'width_mm': 45.0,
                'thickness_mm': 2.2,
                'area_mm2': 2362.5,
                'power_W': 150.0
            },
            'heat_sink': {
                'length_mm': 90.0,
                'width_mm': 116.0,
                'base_thickness_mm': 2.5,
                'num_fins': 60,
                'fin_thickness_mm': 0.8,
                'fin_height_mm': 24.5
            },
            'materials': {
                'aluminum_conductivity_W_mK': 167.0,
                'tim_conductivity_W_mK': 4.0,
                'tim_thickness_mm': 0.1,
                'air_conductivity_W_mK': 0.0262
            },
            'operating_conditions': {
                'ambient_temp_C': 25.0,
                'air_velocity_m_s': 1.0
            }
        }
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("=" * 80)
    print("THERMAL RESISTANCE MODEL - FLASK API SERVER")
    print("=" * 80)
    print()
    print("API Endpoints:")
    print("  GET  http://localhost:5000/api/health")
    print("  GET  http://localhost:5000/api/thermal-analysis")
    print("  POST http://localhost:5000/api/thermal-analysis")
    print("  GET  http://localhost:5000/api/parameters")
    print()
    print("Starting server on http://localhost:5000")
    print("=" * 80)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
