import os
import math
from fractions import Fraction
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)
# Initialize the Gemini client via environment variables
client = genai.Client(api_key=os.environ.get("AQ.Ab8RN6L1_hnw8dIMpeK6EoWC1IzN5HHrcLPUu3g1foyjr6DH0A"))

def to_radians(degrees):
    return degrees * (math.pi / 180)

def to_degrees(radians):
    return radians * (180 / math.pi)

def calculate_time_of_flight_fraction(u, theta_deg, alpha_deg):
    if alpha_deg >= 90:
        return "Error: Incline cannot be 90 degrees or more."
    if theta_deg < alpha_deg:
        return "Error: Launch angle must be greater than or equal to incline angle."
        
    theta_rad = to_radians(theta_deg)
    alpha_rad = to_radians(alpha_deg)
    
    g = Fraction(49, 5)
    trig_value = (2 * u * math.sin(theta_rad - alpha_rad)) / math.cos(alpha_rad)
    approx_fraction = Fraction(trig_value).limit_denominator(100) / g
    
    return str(approx_fraction)

def calculate_optimal_angle(alpha_deg):
    if alpha_deg >= 90:
        return "Error: Incline cannot be 90 degrees or more."
    alpha_rad = to_radians(alpha_deg)
    theta_opt_rad = (math.pi / 4) + (alpha_rad / 2)
    return to_degrees(theta_opt_rad)

def calculate_max_range(u, alpha_deg):
    if alpha_deg >= 90:
        return "Error: Incline cannot be 90 degrees or more."
    theta_opt_deg = calculate_optimal_angle(alpha_deg)
    if isinstance(theta_opt_deg, str):
        return theta_opt_deg
    theta_opt_rad = to_radians(theta_opt_deg)
    alpha_rad = to_radians(alpha_deg)
    g = 9.8
    numerator = u ** 2
    denominator = g * (1 + math.sin(alpha_rad))
    return numerator / denominator

def calculate_projectile_position(u, theta_deg, alpha_deg, t):
    if alpha_deg >= 90:
        return "Error: Incline cannot be 90 degrees or more."
    if theta_deg < alpha_deg:
        return "Error: Launch angle must be greater than or equal to incline angle."

    theta_rad = to_radians(theta_deg)
    alpha_rad = to_radians(alpha_deg)
    g = 9.8
    
    x = (u * math.cos(theta_rad) * t) - (0.5 * g * math.sin(alpha_rad) * (t ** 2))
    y = (u * math.sin(theta_rad) * t) - (0.5 * g * math.cos(alpha_rad) * (t ** 2))
    return x, y

def calculate_max_height(u, theta_deg, alpha_deg):
    if theta_deg < alpha_deg:
        return "Error: Launch angle must be greater than or equal to incline angle."
    theta_rad = to_radians(theta_deg)
    alpha_rad = to_radians(alpha_deg)
    g = 9.8
    return ((u ** 2) * (math.sin(theta_rad - alpha_rad) ** 2)) / (2 * g)

def get_ai_physics_analysis(u, theta, alpha, max_range, max_height):
    prompt_text = (
        f"A projectile is launched on an inclined plane with initial velocity u = {u} m/s, "
        f"launch angle theta = {theta} degrees, and incline angle alpha = {alpha} degrees. "
        f"The resulting maximum range is {max_range} meters and max height is {max_height} meters. "
        f"Provide a brief, strict technical evaluation of this performance for a JEE aspirant."
    )
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt_text,
        )
        return response.text
    except Exception as e:
        return f"AI Analysis Error: {e}"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/calculate", methods=["POST"])
def process_calculation():
    try:
        data = request.get_json()
        u = float(data.get("u", 0))
        alpha = float(data.get("alpha", 0))
        theta = float(data.get("theta", 0))
        t_val = float(data.get("t", 0))

        flight_time = calculate_time_of_flight_fraction(u, theta, alpha)
        optimal_theta = calculate_optimal_angle(alpha)
        max_rng = calculate_max_range(u, alpha)
        position_result = calculate_projectile_position(u, theta, alpha, t_val)
        max_h_result = calculate_max_height(u, theta, alpha)

        # Run AI analysis using the calculated outputs
        ai_evaluation = get_ai_physics_analysis(u, theta, alpha, max_rng, max_h_result)

        return jsonify({
            "flight_time": flight_time,
            "optimal_theta": optimal_theta,
            "max_range": max_rng,
            "position": position_result,
            "max_height": max_h_result,
            "ai_evaluation": ai_evaluation
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True)
  
