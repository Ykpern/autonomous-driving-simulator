from lane_controller import simulate
r = simulate()
assert abs(r[-1]['error']) < 2
assert all((abs(x['steering']) <= 0.5 for x in r))
print('Simulation tests passed')
