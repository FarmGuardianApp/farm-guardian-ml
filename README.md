Farm Guardian ML Service

This project contains all AI/ML models and analytics engines for the Farm Guardian application.

Services

Analytics API: A FastAPI server that provides predictions and analysis.

Hardware Bridge: A standalone script for demoing live data from an Arduino.

How to Run the API

Create a virtual environment:
python -m venv venv

Activate it:
.\venv\Scripts\activate

Install dependencies:
pip install -r requirements.txt

Run the server:
uvicorn src.api:app --reload

How to Run the Hardware Bridge

Ensure the main backend (farm-guardian-backend) is running.

Activate the virtual environment.

Connect your Arduino and close the IDE.

Update the SERIAL_PORT in scripts/hardware_bridge.py.

Run the script:
python scripts/hardware_bridge.py