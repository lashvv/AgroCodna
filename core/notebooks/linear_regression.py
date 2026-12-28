from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

# core/data/cow_data.csv, found relative to this file so it works on any machine
CSV_FILE = Path(__file__).resolve().parent.parent / 'data' / 'cow_data.csv'

df = pd.read_csv(CSV_FILE)
df.fillna(-1, inplace=True)

X = df.drop(['price'], axis = 1)
y = df['price']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(X_train, y_train)
# y_pred = model.predict(X_test)

# # Evaluation
# print("MSE:", mean_squared_error(y_test, y_pred))
# print("R2:", r2_score(y_test, y_pred))

# # Coefficients
# print("Intercept:", model.intercept_)
# print("Coefficients:", model.coef_)

def predict_price(cow_data):
    input_df = pd.DataFrame([cow_data], columns=X.columns)
    input_df = input_df.fillna(-1)
    prediction = model.predict(input_df)
    return round(float(prediction[0]), 2)