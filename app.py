from flask import Flask, request, jsonify, render_template_string, send_from_directory
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)

# -----------------------
# DB Setup
# -----------------------
def init_db():
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event TEXT,
        timestamp TEXT,
        image TEXT
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# -----------------------
# ROUTES
# -----------------------

@app.route("/")
def home():
    return "Guardian Vision Backend Running"

# -----------------------
# SERVE IMAGES
# -----------------------
@app.route('/screenshots/<path:filename>')
def serve_image(filename):
    return send_from_directory('screenshots', filename)

# -----------------------
# ALERT RECEIVER
# -----------------------
@app.route("/alert", methods=["POST"])
def receive_alert():
    data = request.json
    
    event = data.get("event", "unknown")
    image = data.get("image", "none")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO alerts (event, timestamp, image) VALUES (?, ?, ?)",
        (event, timestamp, image)
    )

    conn.commit()
    conn.close()

    print("🚨 ALERT STORED 🚨", event, timestamp, image)

    return jsonify({"status": "stored"}), 200

# -----------------------
# RAW LOGS API
# -----------------------
@app.route("/logs", methods=["GET"])
def get_logs():
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()
    
    conn.close()

    return jsonify(rows)

# -----------------------
# DASHBOARD (FINAL UI)
# -----------------------
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("alerts.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()

    conn.close()

    
    html = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');

        body {
            font-family: 'Poppins', sans-serif;
            background: #0f172a;
            margin: 0;
            padding: 30px;
            color: #e2e8f0;
        }

        h1 {
            text-align: center;
            font-weight: 600;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }

        .subtitle {
            text-align: center;
            color: #94a3b8;
            margin-bottom: 25px;
        }

        .latest {
            text-align: center;
            margin-bottom: 30px;
            font-size: 18px;
            font-weight: 500;
            color: #f87171;
        }

        .container {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 20px;
        }

        .card {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(12px);
            border-radius: 14px;
            width: 280px;
            padding: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }

        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 30px rgba(0,0,0,0.4);
        }

        .event {
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 6px;
        }

        .timestamp {
            font-size: 12px;
            color: #94a3b8;
            margin-bottom: 10px;
        }

        .priority {
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 11px;
            display: inline-block;
            margin-bottom: 10px;
            font-weight: 500;
        }

        .high {
            background: rgba(248, 113, 113, 0.15);
            color: #f87171;
        }

        .medium {
            background: rgba(251, 191, 36, 0.15);
            color: #fbbf24;
        }

        .low {
            background: rgba(34, 197, 94, 0.15);
            color: #22c55e;
        }

        img {
            width: 100%;
            border-radius: 10px;
            margin-top: 8px;
        }
    </style>

    <h1>Guardian Vision</h1>
    <div class="subtitle">Real-Time Safety Monitoring System</div>

    <div class="latest">
        🚨 Latest Alert: {{ rows[0][1] if rows else "None" }}
    </div>

    <div class="container">

    {% for row in rows %}

    <div class="card">

        <div class="event">{{ row[1] }}</div>

        {% if row[1] == "SOS_SEQUENCE" %}
            <div class="priority high">HIGH PRIORITY</div>
        {% elif row[1] == "FIST_HOLD" %}
            <div class="priority medium">MEDIUM PRIORITY</div>
        {% else %}
            <div class="priority low">LOW PRIORITY</div>
        {% endif %}

        <div class="timestamp">{{ row[2] }}</div>

        {% if row[3] != "none" %}
            <img src="/{{ row[3] }}">
        {% else %}
            <p style="font-size:12px; color:#94a3b8;">No image available</p>
        {% endif %}

    </div>

    {% endfor %}

    </div>
    """
    

    return render_template_string(html, rows=rows)

# -----------------------

if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(debug=True)