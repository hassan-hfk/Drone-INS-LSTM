import pandas as pd
import time
import matplotlib.pyplot as plt
from pymavlink import mavutil
import numpy as np
file = "LOGS/Test_logs/test_log_5.BIN"
log = mavutil.mavlink_connection(file)
messages = {}
i = 0
while True:
    msg = log.recv_match(type=None, blocking=False)
    if msg:
        messages[i] = msg.to_dict()
    else:
        break
    print(i)
    i+=1
data = pd.DataFrame.from_dict(messages, orient="index")
data.to_csv("Analyze_Pixhawk_Logs.csv")