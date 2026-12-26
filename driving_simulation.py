"""Compare several synthetic lane-following scenarios, measure maximum error, root-mean-squared error, control saturation and simulated convergence."""
from lane_controller import simulate
import math

def base_run(data):
    reports = []
    for s in data['scenarios']:
        states = simulate(s['initial_error'], s.get('heading', 0), s.get('ticks', 40), s.get('dt', 0.1), s.get('speed', 5))
        if not states:
            raise ValueError('Need simulation ticks')
        errors = [r['error'] for r in states]
        saturated = sum((abs(r['steering']) >= 0.499 for r in states))
        reports.append({'id': s['id'], 'final_error': round(errors[-1], 4), 'rmse': round(math.sqrt(sum((e * e for e in errors)) / len(errors)), 4), 'peak_error': round(max(map(abs, errors)), 4), 'saturated_steps': saturated, 'trace': states})
    return {'scenarios': reports, 'model': 'synthetic lane following'}


from controller_metrics import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
