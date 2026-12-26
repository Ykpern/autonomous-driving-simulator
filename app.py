import math

def simulate(error=2, heading=0, ticks=40, dt=0.1, speed=5):
    trace = []
    for t in range(ticks):
        steer = max(-0.5, min(0.5, -0.2 * error - 0.8 * heading))
        heading += speed / 2.5 * math.tan(steer) * dt
        error += speed * math.sin(heading) * dt
        trace.append({'tick': t, 'error': error, 'heading': heading, 'steering': steer})
    return trace
if __name__ == '__main__':
    print(simulate()[-1])
