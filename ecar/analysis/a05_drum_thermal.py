# First-order (lumped) thermal model of one front friction element during the
# R13-H Type-I fade sequence and a single emergency stop.
import math
g, m_car, front_share = 9.81, 2600, 0.65
v1, v2 = 120 / 3.6, 60 / 3.6
n_stops, cycle_s, decel = 15, 45.0, 3.0
E_stop = 0.5 * m_car * (v1**2 - v2**2)
E_front = E_stop * front_share / 2
t_brake = (v1 - v2) / decel
sigma = 5.67e-8

def run(mass, c, area, h, eps, frac_to_element, T_sink=340.0, cooled=None):
    """cooled: (h_cool, A_cool) for a static element bonded to the coolant loop."""
    T, Tmax, dt, t = T_sink, T_sink, 0.05, 0.0
    for k in range(n_stops):
        t0 = k * cycle_s
        while t < t0 + cycle_s:
            q_in = frac_to_element * E_front / t_brake if t - t0 < t_brake else 0.0
            q_out = h * area * (T - T_sink) + eps * sigma * area * (T**4 - T_sink**4)
            if cooled:
                q_out += cooled[0] * cooled[1] * (T - T_sink)
            T += (q_in - q_out) * dt / (mass * c)
            Tmax = max(Tmax, T); t += dt
    return Tmax - 273.15

print(f"Energy per stop {E_stop/1e6:.2f} MJ, per front element {E_front/1e6:.3f} MJ, braking time {t_brake:.1f} s")
print(f"Average heat rejection needed per front element: {E_front/cycle_s/1e3:.1f} kW")
# A: internal drum, 4 kg cast iron, enclosed (rotating air gap to stator bore), 90 % of heat into drum
for m in (4, 8):
    print(f"Internal drum {m} kg, enclosed:        peak {run(m, 500, 0.06, 60, 0.8, 0.9):6.0f} °C")
# B: static, water-cooled friction face (lined rotating element), heat into steel face bonded to coolant
print(f"Static water-cooled face 3 kg:     peak {run(3, 480, 0.06, 0, 0.0, 0.9, cooled=(3000, 0.06)):6.0f} °C")
# Single emergency stop 0.8 g from 130 km/h, motors carry 0.37 g
v = 130 / 3.6
E_em = 0.5 * m_car * v**2 * 0.6 / 2 * (0.8 - 0.37) / 0.8
print(f"Emergency stop, friction energy per front element {E_em/1e6:.2f} MJ -> 4 kg drum dT {E_em*0.9/(4*500):.0f} K")
