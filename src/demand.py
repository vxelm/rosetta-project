import json
import math
from pathlib import Path

def read_params() -> dict:
    absolute_dir = Path(__file__).resolve()
    json_path = absolute_dir.parent.parent / 'data' / 'demand_calibration.json'

    with open(json_path) as f:
        demand_json = json.load(f)

    return demand_json['params']
    
demand_params = read_params()

def gaussian(A: float, mu: float, sigma: float, t: float) -> float:
    expresion = (-(t - mu)**2) / (2 * sigma**2)
    return A * math.exp(expresion)

def demand(hour: float, demand_params: dict = demand_params) -> float:
    result = 0.0
    for n in range(1,4):
        a = demand_params[f"A{n}"]
        mu = demand_params[f"mu{n}"]
        sigma = demand_params[f"sigma{n}"]
        result = result + gaussian(A=a, mu=mu, sigma=sigma, t=hour)
    return result