# Quick Start Guide - Thermal Resistance Model

## 🚀 Get Started in 3 Steps

### Step 1: Run the Thermal Model

```bash
cd c:\Users\deepa\Downloads\Assessment
.venv\Scripts\activate
python src\thermal_model.py
```

**Expected Output:**
```
================================================================================
THERMAL RESISTANCE MODEL - CPU HEAT SINK SYSTEM
================================================================================
...
✓ Total Thermal Resistance: 0.373106 °C/W (Expected: 0.373 °C/W)
✓ Junction Temperature: 80.97°C (Expected: 80.96°C)
```

---

### Step 2: (Optional) Start the Flask API

```bash
# Install Flask dependencies
pip install flask flask-cors

# Start the API server
python api.py
```

**Test the API:**
```bash
# Health check
curl http://localhost:5000/api/health

# Run thermal analysis
curl http://localhost:5000/api/thermal-analysis
```

---

### Step 3: Modify Parameters (Optional)

Edit `src/thermal_model.py` to change system parameters:

```python
# In run_thermal_analysis() function:

# Change CPU power
die = ProcessorDieSpecs(
    power=180.0  # Change from 150W to 180W
)

# Change ambient temperature
conditions = OperatingConditions(
    t_ambient=30.0  # Change from 25°C to 30°C
)

# Change airflow
conditions = OperatingConditions(
    air_velocity=2.0  # Change from 1 m/s to 2 m/s
)
```

---

## 📊 Key Results Summary

| Metric | Value |
|--------|-------|
| **Total Thermal Resistance** | 0.373 °C/W |
| **Junction Temperature** | 80.97 °C |
| **Temperature Rise** | 55.97 °C |
| **CPU Power** | 150 W |
| **Cooling Method** | Forced air (1 m/s) |
| **Heat Sink Fins** | 60 fins |
| **Flow Regime** | Laminar |

---

## 🔧 Project Files

| File | Purpose |
|------|---------|
| `src/thermal_model.py` | ⭐ Main thermal model (run this!) |
| `api.py` | Flask API wrapper |
| `README.md` | Full documentation |
| `IMPLEMENTATION_SUMMARY.md` | Technical details |
| `Assessment/3. Heat_Sink_Design_Ref.xlsx` | Validation data |

---

## ✅ Validation Status

Both key metrics validated against Excel:
- ✓ Thermal resistance matches (0.03% error)
- ✓ Junction temperature matches (0.01% error)

---

## 🆘 Troubleshooting

**Problem**: Virtual environment not found  
**Solution**: 
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Problem**: Module not found  
**Solution**: Make sure you're in the Assessment directory

**Problem**: API won't start  
**Solution**: 
```bash
pip install flask flask-cors
```

---

## 📚 Next Steps

1. ✅ Run `src/thermal_model.py` to see calculations
2. ✅ Review [README.md](README.md) for detailed information
3. ✅ Check [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) for technical details
4. ✅ Start `api.py` for REST API access
5. ✅ Modify parameters and experiment!

---

**Questions?** All code is fully documented with docstrings and comments.
