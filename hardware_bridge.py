import serial
import requests
import time
import json
# We no longer need 're' (regex)

# --- CONFIGURATION ---
# IMPORTANT: Change 'COM3' to your Arduino's port.
# Find it in your Arduino IDE under "Tools" > "Port" (e.g., 'COM3' on Windows, '/dev/ttyUSB0' on Linux/Mac).
SERIAL_PORT = 'COM8' 
BAUD_RATE = 9600

# This is the backend API endpoint we want to send data to.
# We'll assume farmId=1 for the demo.
API_URL = 'http://localhost:3000/api/farms/1/sensor-data'

# --- END CONFIGURATION ---

def connect_to_arduino(port, baud):
    """Tries to connect to the serial port."""
    print(f"Attempting to connect to {port} at {baud} baud...")
    try:
        ser = serial.Serial(port, baud, timeout=2)
        time.sleep(2) # Wait for the connection to establish
        print(f"Successfully connected to {port}.")
        return ser
    except serial.SerialException as e:
        print(f"Error: Could not connect to {port}. {e}")
        print("Please check your SERIAL_PORT variable and that the Arduino is plugged in.")
        return None

def parse_data(data_line):
    """
    Parses the incoming serial data.
    This function now expects a JSON string.
    e.g., {"temperature": 25.5, "humidity": 68.2, "pressure": 1012.3, "tds": 450, "ph": 7.1}
    """
    try:
        # Attempt to parse the line as JSON
        data = json.loads(data_line)
        return data
    except json.JSONDecodeError:
        print(f"Warning: Could not parse JSON line: {data_line}")
        return None
    except Exception as e:
        print(f"Error parsing data: {e}")
        return None

def send_to_backend(data_payload):
    """Sends the parsed data payload to the Farm Guardian backend."""
    try:
        # The 'data_payload' is already a dictionary, so 'json=payload' works perfectly.
        response = requests.post(API_URL, json=data_payload, timeout=5)
        if response.status_code == 202:
            print(f"SUCCESS: Sent {data_payload} to backend. Status: {response.status_code}")
        else:
            print(f"WARN: Backend returned status {response.status_code}. Response: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to backend. Is the backend server running?")
    except Exception as e:
        print(f"Error sending data: {e}")

#
# --- THE MISTAKE WAS HERE ---
# The old function below has been removed.
#
# def send_to_backend(temp, humidity):
#     ... (old code) ...
#

def main():
    ser = connect_to_arduino(SERIAL_PORT, BAUD_RATE)
    if ser is None:
        return # Exit if connection failed

    while True:
        try:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                
                if line:
                    # Parse the JSON data
                    data_payload = parse_data(line)
                    
                    if data_payload:
                        # Send the entire payload to the backend
                        # This will now call the correct 'send_to_backend(data_payload)' function
                        send_to_backend(data_payload)
            
            time.sleep(2) 

        except KeyboardInterrupt:
            print("\nStopping script...")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            ser.close()
            time.sleep(5)
            ser = connect_to_arduino(SERIAL_PORT, BAUD_RATE) # Try to reconnect

    ser.close()
    print("Serial connection closed.")

if __name__ == "__main__":
    main()