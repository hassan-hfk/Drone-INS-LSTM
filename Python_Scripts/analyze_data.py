import os
import numpy as np
import pandas as pd
import tensorflow as tf
from pymavlink import mavutil
import keras
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler, StandardScaler

X = pd.read_csv("UnFiltered_X.csv")
y = pd.read_csv("UnFiltered_y.csv")
print(X.shape)
from statsmodels.tsa.stattools import adfuller
col_name = ["Press", "MagX", "MagY", "MagZ", "GyrX", "GyrY", "GyrZ", "AccX", "AccY", "AccZ"]
for i, col in enumerate(col_name):
    result = adfuller(X.iloc[:500000,i])
    print("-------------------------")
    print(col)
    print("ADF Statistic:", result[0])
    print("p-value:", result[1])
    print("Used lags:", result[2])
    print("Number of observations used:", result[3])
    print("Critical Values:")
    for key, value in result[4].items():
        print(f"   {key}: {value}")

