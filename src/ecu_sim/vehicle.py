"""Simple longitudinal vehicle model (plant model).

Used as the "vehicle" in the simulation loop, in the same way a
real-time test system simulates the vehicle around a real ECU.
"""


class Vehicle:
    def __init__(self, speed_kph: float = 0.0,
                 rolling_resistance_mps2: float = 0.15,
                 drag_coefficient: float = 0.0004):
        self.speed_kph = speed_kph
        self.rolling = rolling_resistance_mps2
        self.drag = drag_coefficient

    def resistance_mps2(self) -> float:
        """Deceleration caused by rolling resistance and air drag."""
        if self.speed_kph <= 0.0:
            return 0.0
        v = self.speed_kph / 3.6
        return self.rolling + self.drag * v * v

    def step(self, accel_request_mps2: float, dt_s: float) -> float:
        """Advance the vehicle by one time step and return the new speed (km/h)."""
        accel = accel_request_mps2 - self.resistance_mps2()
        self.speed_kph = max(0.0, self.speed_kph + accel * dt_s * 3.6)
        return self.speed_kph
