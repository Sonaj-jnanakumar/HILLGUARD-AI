
def predict_risk(rainfall, soil_moisture, water_level, slope, historical_risk):
    # Flood risk component scores
    rainfall_score = min((rainfall / 150) * 100, 100)
    soil_score = min(max(soil_moisture, 0), 100)
    water_score = min((water_level / 5) * 100, 100)
    slope_score = min((slope / 60) * 100, 100)
    history_score = min(max(historical_risk, 0), 100)

    # Weighted flood risk score
    flood_score = (
        rainfall_score * 0.35 +
        soil_score * 0.20 +
        water_score * 0.20 +
        slope_score * 0.15 +
        history_score * 0.10
    )

    flood_score = round(flood_score, 2)

    # Flood risk classification
    if flood_score < 25:
        flood_level = "LOW"
    elif flood_score < 50:
        flood_level = "MODERATE"
    elif flood_score < 75:
        flood_level = "HIGH"
    else:
        flood_level = "CRITICAL"

    # Landslide risk calculation
    landslide_score = (
        soil_score * 0.40 +
        rainfall_score * 0.30 +
        slope_score * 0.20 +
        history_score * 0.10
    )

    landslide_score = round(landslide_score, 2)

    if landslide_score < 25:
        landslide_level = "LOW"
    elif landslide_score < 50:
        landslide_level = "MODERATE"
    elif landslide_score < 75:
        landslide_level = "HIGH"
    else:
        landslide_level = "CRITICAL"

    return {
        "flood_score": flood_score,
        "flood_level": flood_level,
        "landslide_score": landslide_score,
        "landslide_level": landslide_level
    }
