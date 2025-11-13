import yaml
from typing import Dict, Any

# --- 1. Load Thresholds from YAML Config ---
# We load the rules from our config file, not hard-code them.
try:
    with open("src/analytics_config.yml", 'r') as f:
        CONFIG = yaml.safe_load(f)
    POULTRY_THRESHOLDS = CONFIG["POULTRY_THRESHOLDS"]
except FileNotFoundError:
    print("ERROR: analytics_config.yml not found. Please check the file path.")
    POULTRY_THRESHOLDS = {}


def get_poultry_stage(age_weeks: int) -> str:
    """Determines the flock's stage based on age."""
    if age_weeks <= 1:
        return "chick_0_1"
    if age_weeks <= 4:
        return "grower_2_4"
    return "adult_5_plus"

def _calculate_score(value: float, params: dict) -> Dict[str, Any]:
    """Internal helper to calculate a score and status for a single sensor."""
    min_ideal = params["min_ideal"]
    max_ideal = params["max_ideal"]
    min_critical = params["min_critical"]
    max_critical = params["max_critical"]

    if value >= min_ideal and value <= max_ideal:
        return {"score": 100.0, "status": "ideal"}
    
    if value > max_ideal:
        if value >= max_critical:
            return {"score": 0.0, "status": "critical_high"}
        score = 100.0 * (1.0 - (value - max_ideal) / (max_critical - max_ideal))
        return {"score": round(score, 2), "status": "warning_high"}
    
    if value < min_ideal:
        if value <= min_critical:
            return {"score": 0.0, "status": "critical_low"}
        score = 100.0 * (1.0 - (min_ideal - value) / (min_ideal - min_critical))
        return {"score": round(score, 2), "status": "warning_low"}
    
    return {"score": 0.0, "status": "error"}

def get_poultry_score(data: dict) -> Dict[str, Any]:
    """
    Runs the sensor data against the poultry thresholds.
    Accepts a dictionary (from the API) and returns a results dictionary.
    """
    age_weeks = data.get("age_weeks", 6) # Default to 6 weeks if not provided
    stage = get_poultry_stage(age_weeks)
    
    if not POULTRY_THRESHOLDS:
        return {"error": "Threshold configuration is missing."}
        
    stage_rules = POULTRY_THRESHOLDS.get(stage, {})
    all_stage_rules = POULTRY_THRESHOLDS.get("all_stages", {})

    rules = {
        "temperature": stage_rules.get("temperature"),
        "humidity": stage_rules.get("humidity"),
        "pressure": all_stage_rules.get("pressure"),
        "tds": all_stage_rules.get("tds"),
        "ph": all_stage_rules.get("ph"),
    }

    results = {}
    alerts = []
    total_score = 0.0
    valid_sensors = 0

    for key, params in rules.items():
        if key not in data or params is None:
            continue
            
        valid_sensors += 1
        value = data[key]
        result = _calculate_score(value, params)
        results[key] = {**result, "value": value}
        
        total_score += result["score"]
        if "critical" in result["status"]:
            alerts.append(f"CRITICAL: {key.capitalize()} is {result['status'].split('_')[1]} (Value: {value})")
        elif "warning" in result["status"]:
            alerts.append(f"WARNING: {key.capitalize()} is {result['status'].split('_')[1]} (Value: {value})")

    if valid_sensors == 0:
        return {"error": "No valid sensor data provided for calculation."}

    overall_score = round(total_score / valid_sensors, 2)

    return {
        "model_name": f"environmental_v1_{stage}",
        "overall_score": overall_score,
        "results": results,
        "alerts": alerts
    }