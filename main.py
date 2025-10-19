# main.py - Our first ML model and API

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from fastapi import FastAPI
from pydantic import BaseModel

# --- 1. Data Creation and Model Training ---
# This part simulates the work of a data scientist.

# Create a simple, dummy dataset of poultry health data.
# In the real world, this would come from extensive farm data.
data = {
    'temperature': [37.5, 37.8, 38.0, 39.2, 39.5, 40.0, 41.0, 41.2, 41.5, 41.8],
    'humidity':    [60, 62, 65, 75, 78, 80, 82, 85, 88, 90],
    'is_sick':     [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]  # 0 = Healthy, 1 = Sick
}
df = pd.DataFrame(data)

# Define our features (the inputs) and the target (the output we want to predict).
features = ['temperature', 'humidity']
target = 'is_sick'

X = df[features]
y = df[target]

# Split the data into training and testing sets.
# We train the model on one part and test its accuracy on another.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Initialize and train a simple Logistic Regression model.
# This model learns the relationship between the features and the target.
model = LogisticRegression()
model.fit(X_train, y_train)

print("--- ML Model Trained ---")
print(f"Model Accuracy: {model.score(X_test, y_test) * 100:.2f}%")
print("------------------------")


# --- 2. API Definition using FastAPI ---
# This part simulates the work of an ML engineer, making the model usable.

# Initialize the FastAPI app
app = FastAPI()

# Define the structure of the data we expect to receive in a request.
# This ensures the data is in the correct format.
class SensorData(BaseModel):
    temperature: float
    humidity: float

# Define our prediction endpoint.
# This is the URL our other services will call.
@app.post("/predict")
async def predict(data: SensorData):
    # Convert the incoming data into a format our model understands (a pandas DataFrame).
    input_data = pd.DataFrame([[data.temperature, data.humidity]], columns=features)
    
    # Use the trained model to make a prediction.
    prediction = model.predict(input_data)
    probability = model.predict_proba(input_data)
    
    # Get the raw prediction value (0 or 1).
    prediction_value = int(prediction[0])
    
    # Get the confidence of the prediction.
    confidence = float(probability[0][prediction_value])
    
    # Return the prediction and confidence as a JSON response.
    return {
        "prediction": "sick" if prediction_value == 1 else "healthy",
        "confidence": f"{confidence:.4f}"
    }

# Health check endpoint for the ML service
@app.get("/health")
async def health_check():
    return {"status": "ok"}

