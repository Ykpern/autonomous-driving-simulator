"""Closed-loop tracking evaluation across initial deviations."""

from lane_controller import simulate
from math import sqrt

def analyze(data):
    rows=[]
    for scenario in data["scenarios"]:
        trace=simulate(error=scenario["initial_error"])
        errors=[abs(r["error"]) for r in trace]
        rows.append({"id":scenario["id"],"initial_error":scenario["initial_error"],
                     "rmse":sqrt(sum(x*x for x in errors)/max(1,len(errors))),
                     "max_error":max(errors,default=0),"final_error":errors[-1] if errors else None})
    return {"scenarios":rows,"controller":"synthetic lane model"}
