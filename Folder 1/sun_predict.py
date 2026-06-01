from scipy.interpolate import CubicSpline
import pandas as pd

# continuous time interpretation

# day 0 = 2000-May-18 00:00

year_length = 365.2418

def init():
    global cs
    df = pd.read_csv('sun_data_2.csv')
    theta = df['theta']
    time = df['day']
    omega = df['omega']
    cs_theta = CubicSpline(time, theta)

def predict(t):
    return cs(t % year_length) % 360
    

