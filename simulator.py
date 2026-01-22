import numpy as np
from scipy.spatial.transform import Rotation as R
from collections import deque
from shapes import get_shapes_registry

class DzhanibekovSimulator:
    def __init__(self):
        # Physical constants (I1 < I2 < I3)
        self.I1 = 1.0
        self.I2 = 2.5
        self.I3 = 4.0
        self.I = np.array([self.I1, self.I2, self.I3])
        self.inv_I = 1.0 / self.I
        
        # Available Shapes from Registry
        self.shapes = get_shapes_registry()
        
        self.current_shape_name = 'S-Shape'
        self.base_points = self.shapes[self.current_shape_name]
        self.force_index = 0 # Index of the selected point for force application
        
        self.reset()

    def set_shape(self, name):
        if name in self.shapes:
            self.current_shape_name = name
            self.base_points = self.shapes[name]
            self.force_index = 0 # Reset force point
            # When shape changes, clear trails to avoid jumps
            self.trail_history_start = deque(maxlen=200)
            self.trail_history_end = deque(maxlen=200)

    def reset(self):
        # Initial State
        self.w = np.array([0.05, 6.0, 0.05])
        self.q = np.array([0.0, 0.0, 0.0, 1.0]) # [x, y, z, w]
        self.time = 0.0
        
        # Trajectory history: list of tuples (time, position_array)
        self.trail_history_end = deque(maxlen=200)
        self.trail_history_start = deque(maxlen=200) 

    def derivatives(self, t, state):
        w = state[0:3]
        q = state[3:7]
        
        dw1 = (self.I2 - self.I3) * w[1] * w[2] / self.I1
        dw2 = (self.I3 - self.I1) * w[0] * w[2] / self.I2
        dw3 = (self.I1 - self.I2) * w[0] * w[1] / self.I3
        dw = np.array([dw1, dw2, dw3])
        
        qx, qy, qz, qw = q
        wx, wy, wz = w
        
        dqx = 0.5 * ( qw*wx - qz*wy + qy*wz)
        dqy = 0.5 * ( qz*wx + qw*wy - qx*wz)
        dqz = 0.5 * (-qy*wx + qx*wy + qw*wz)
        dqw = 0.5 * (-qx*wx - qy*wy - qz*wz)
        dq = np.array([dqx, dqy, dqz, dqw])
        
        return np.concatenate((dw, dq))

    def step(self, dt):
        state = np.concatenate((self.w, self.q))
        
        k1 = self.derivatives(self.time, state)
        k2 = self.derivatives(self.time + dt/2, state + dt/2 * k1)
        k3 = self.derivatives(self.time + dt/2, state + dt/2 * k2)
        k4 = self.derivatives(self.time + dt, state + dt * k3)
        
        new_state = state + (dt/6) * (k1 + 2*k2 + 2*k3 + k4)
        
        self.w = new_state[0:3]
        q_raw = new_state[3:7]
        self.q = q_raw / np.linalg.norm(q_raw)
        self.time += dt
        
        # Update trail history
        r = R.from_quat(self.q)
        
        # Calculate current positions of start and end points
        # base_points[0] is Start, base_points[-1] is End
        pos_start = r.apply(self.base_points[0])
        pos_end = r.apply(self.base_points[-1])
        
        self.trail_history_start.append((self.time, pos_start))
        self.trail_history_end.append((self.time, pos_end))

    def prune_trails(self, duration):
        threshold_time = self.time - duration
        while self.trail_history_start and self.trail_history_start[0][0] < threshold_time:
            self.trail_history_start.popleft()
        while self.trail_history_end and self.trail_history_end[0][0] < threshold_time:
            self.trail_history_end.popleft()

    def kick(self):
        perturbation = (np.random.rand(3) - 0.5) * 4.0 
        self.w += perturbation

    def boost(self):
        self.w[1] *= 1.5
        
    def apply_impulse(self, point_body, force_body):
        # Torque = r x F
        torque = np.cross(point_body, force_body)
        # Change in angular velocity: dw = I^-1 * torque (impulse-like)
        self.w += self.inv_I * torque
        
    def get_kinetic_energy(self):
        return 0.5 * np.sum(self.I * self.w**2)

    def get_angular_momentum(self):
        # L = I * w (Body frame)
        L_body = self.I * self.w
        # Transform to fixed frame: L_fixed = R * L_body
        r = R.from_quat(self.q)
        return r.apply(L_body)

    def get_rotation_axis(self):
        # w in fixed frame: w_fixed = R * w_body
        r = R.from_quat(self.q)
        return r.apply(self.w)
