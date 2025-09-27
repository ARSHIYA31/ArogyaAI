from fastapi import FastAPI
import pandas as pd

app = FastAPI()

# Load data
vaccine_data = pd.read_csv("vaccine_schedule.csv")
outbreak_data = pd.read_csv("outbreak_data.csv")

@app.get("/")
def home():
    return {"message": "Arogya AI API running"}

@app.get("/vaccine-reminder")
def vaccine_reminder(age_group: str):
    results = vaccine_data[vaccine_data['age_group'] == age_group]
    if results.empty:
        return {"reminder": "No vaccines due for this age group"}
    return {"reminder": results.to_dict(orient="records")}

@app.get("/outbreak-alert")
def outbreak_alert(pincode: str):
    # Ensure both are compared as string
    results = outbreak_data[outbreak_data['pincode'].astype(str) == str(pincode)]
    if results.empty:
        return {"alert": "No current outbreak alerts for this PIN"}
    return {"alert": results.to_dict(orient="records")}

