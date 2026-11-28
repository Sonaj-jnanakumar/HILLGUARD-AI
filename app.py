
from flask import Flask, render_template, jsonify
from flask_cors import CORS
import random

from database import initialize_database, get_connection
from predictor import predict_risk

app = Flask(__name__)
CORS(app)

initialize_database()


def get_village_data():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM villages").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def calculate_village(village):
    result = predict_risk(
        rainfall=village["rainfall"],
        soil_moisture=village["soil_moisture"],
        water_level=village["water_level"],
        slope=village["slope"],
        historical_risk=village["historical_risk"]
    )

    # Map predictor output to dashboard's expected names
    return {
        **village,
        "risk_score": result["flood_score"],
        "risk_level": result["flood_level"],
        "landslide_score": result["landslide_score"],
        "landslide_level": result["landslide_level"],
        "message": f"{result['flood_level']} flood risk detected",
        "action": "Follow local safety guidance and monitor conditions."
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/dashboard")
def dashboard():
    villages = [calculate_village(v) for v in get_village_data()]

    critical = sum(v["risk_level"] == "CRITICAL" for v in villages)
    high = sum(v["risk_level"] == "HIGH" for v in villages)
    moderate = sum(v["risk_level"] == "MODERATE" for v in villages)
    low = sum(v["risk_level"] == "LOW" for v in villages)

    average_score = round(
        sum(v["risk_score"] for v in villages) / len(villages), 2
    ) if villages else 0

    return jsonify({
        "villages": villages,
        "total_villages": len(villages),
        "critical": critical,
        "high": high,
        "moderate": moderate,
        "low": low,
        "average_score": average_score
    })


@app.route("/api/villages")
def villages_api():
    return jsonify([calculate_village(v) for v in get_village_data()])


@app.route("/api/predict/<int:village_id>")
def predict_village(village_id):
    conn = get_connection()
    village = conn.execute(
        "SELECT * FROM villages WHERE id = ?", (village_id,)
    ).fetchone()
    conn.close()

    if village is None:
        return jsonify({"error": "Village not found"}), 404

    return jsonify(calculate_village(dict(village)))


@app.route("/api/simulate", methods=["POST"])
def simulate():
    conn = get_connection()
    villages = conn.execute("SELECT * FROM villages").fetchall()

    for row in villages:
        village = dict(row)

        rainfall = round(max(0, village["rainfall"] + random.uniform(-20, 25)), 2)
        soil = round(min(100, max(10, village["soil_moisture"] + random.uniform(-5, 6))), 2)
        water = round(max(0, village["water_level"] + random.uniform(-0.3, 0.5)), 2)
        slope = round(min(60, max(5, village["slope"] + random.uniform(-2, 2))), 2)

        conn.execute("""
            UPDATE villages
            SET rainfall=?, soil_moisture=?, water_level=?, slope=?
            WHERE id=?
        """, (rainfall, soil, water, slope, village["id"]))

        conn.execute("""
            INSERT INTO sensor_readings
            (village_id, rainfall, soil_moisture, water_level, slope)
            VALUES (?, ?, ?, ?, ?)
        """, (village["id"], rainfall, soil, water, slope))

        updated = {
            **village,
            "rainfall": rainfall,
            "soil_moisture": soil,
            "water_level": water,
            "slope": slope
        }

        result = calculate_village(updated)

        conn.execute("""
            INSERT INTO predictions
            (village_id, risk_score, risk_level,
             landslide_score, landslide_level)
            VALUES (?, ?, ?, ?, ?)
        """, (
            village["id"],
            result["risk_score"],
            result["risk_level"],
            result["landslide_score"],
            result["landslide_level"]
        ))

        if result["risk_level"] in ("HIGH", "CRITICAL"):
            conn.execute("""
                INSERT INTO alerts
                (village_id, level, message, action)
                VALUES (?, ?, ?, ?)
            """, (
                village["id"],
                result["risk_level"],
                result["message"],
                result["action"]
            ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Sensor simulation completed. Readings updated."
    })


@app.route("/api/history")
def history():
    conn = get_connection()

    rows = conn.execute("""
        SELECT predictions.id, villages.name,
               predictions.risk_score, predictions.risk_level,
               predictions.landslide_score, predictions.landslide_level,
               predictions.timestamp
        FROM predictions
        JOIN villages ON villages.id = predictions.village_id
        ORDER BY predictions.id DESC LIMIT 100
    """).fetchall()

    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/api/alerts")
def alerts():
    conn = get_connection()

    rows = conn.execute("""
        SELECT alerts.id, villages.name, alerts.level,
               alerts.message, alerts.action, alerts.timestamp
        FROM alerts
        JOIN villages ON villages.id = alerts.village_id
        ORDER BY alerts.id DESC LIMIT 100
    """).fetchall()

    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/api/health")
def health():
    return jsonify({
        "status": "online",
        "application": "HILLGUARD AI",
        "message": "Backend running successfully"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
