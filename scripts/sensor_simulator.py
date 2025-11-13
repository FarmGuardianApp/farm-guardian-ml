import requests
import time
import random
import json

# --- CONFIGURATION ---

# The backend API endpoint we want to send data to.
# We'll assume farmId=1 for the demo.
API_URL = 'http://localhost:3000/api/farms/1/sensor-data'

# How many seconds to wait between sending readings
SIMULATION_DELAY_SECONDS = 5 

# --- END CONFIGURATION ---

def generate_fake_sensor_data():
    """
    Generates a realistic, fake data payload for all 5 sensors.
    """
    data = {
        # Simulate data inside the "adult_5_plus" ideal range (21-27°C)
        "temperature": round(random.uniform(22.0, 26.0), 2), 
        
        # Simulate data in the "warning_high" range (70-75%)
        "humidity": round(random.uniform(71.0, 74.0), 2), 
        
        "pressure": round(random.uniform(1010.0, 1015.0), 2),
        
        # Simulate data in the "critical_low" range (<300 ppm)
        "tds": random.randint(150, 250), 
        
        "ph": round(random.uniform(6.8, 7.2), 2)
    }
    return data

def send_to_backend(data_payload):
    """Sends the data payload to the Farm Guardian backend."""
    try:
        response = requests.post(API_URL, json=data_payload, timeout=5)
        if response.status_code == 202:
            print(f"SUCCESS: Sent {data_payload} to backend.")
        else:
            print(f"WARN: Backend returned status {response.status_code}. Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to backend. Is the backend server running?")
    except Exception as e:
        print(f"Error sending data: {e}")

def main():
    print("Starting Sensor Simulator...")
    print(f"Sending data to {API_URL} every {SIMULATION_DELAY_SECONDS} seconds.")
    print("Press CTRL+C to stop.")
    
    while True:
        try:
            # 1. Generate a fake reading
            fake_data = generate_fake_sensor_data()
            
            # 2. Send it to the backend
            send_to_backend(fake_data)
            
            # 3. Wait for the next loop
            time.sleep(SIMULATION_DELAY_SECONDS)

        except KeyboardInterrupt:
            print("\nStopping simulator...")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            time.sleep(5) # Wait before retrying

if __name__ == "__main__":
    main()