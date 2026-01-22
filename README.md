# Interactive Dzhanibekov Effect Simulator

An advanced 3D visualization of the **Intermediate Axis Theorem** (Dzhanibekov Effect) featuring a modular physics engine, real-time interactive controls, and responsive UI.

![Simulation Preview](https://drive.google.com/uc?export=view&id=1BHk0jKFTdn7pOy9S-sA21OvYLbgilOrZ)


## Key Features

- **Real-time Physics**: High-precision Runge-Kutta 4 (RK4) integration with quaternion-based rotation logic.
- **Interactive Controls**: 
  - **Body-Frame Impulse**: Apply precise forces along body axes at any vertex.
  - **Shape Selection**: 7+ geometries including T-Handle, Wing-Nut, Hammer, and L-Shape.
  - **Dynamics**: Speed control, Spin Boost, and Random Kick buttons.
- **Advanced Visualization**:
  - **Physics Vectors**: Real-time display of Angular Momentum ($L$) and Instantaneous Rotation Axis ($\omega$).
  - **Dual Persistence Trails**: Visualizing the complex flipping loops.
  - **Camera Presets**: Front, Side, and Top views for instant stabilization.
- **Responsive Theme**: A modern Neon-Dark UI that scales dynamically with window size.

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/dzhanibekov-simulator.git
   cd dzhanibekov-simulator
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

Launch the main interactive interface:
```bash
python "Dzhanibekov Effect_Interactive.py"
```

## Project Structure

- `Dzhanibekov Effect_Interactive.py`: Main entry point handling the UI and real-time visualization.
- `simulator.py`: Clean physics kernel containing the state integration logic.
- `shapes.py`: Procedural geometry library for various mass distributions.

## Mathematical Modeling & Implementation

### 1. Rigid Body Dynamics (Euler Equations)
The simulation solves the **Euler equations** for a rigid body in the body-fixed frame. For a body with principal moments of inertia $I_1, I_2, I_3$ (where $I_1 < I_2 < I_3$), the angular velocity $\boldsymbol{\omega}$ evolves as:
$$I_1 \dot{\omega}_1 = (I_2 - I_3) \omega_2 \omega_3$$
$$I_2 \dot{\omega}_2 = (I_3 - I_1) \omega_3 \omega_1$$
$$I_3 \dot{\omega}_3 = (I_1 - I_2) \omega_1 \omega_2$$

The **Intermediate Axis Theorem** states that rotation around the second axis ($I_2$) is unstable, leading to the characteristic periodic flips observed in the simulation.

### 2. Orientation & Kinematics (Quaternions)
To prevent gimbal lock and maintain numerical efficiency, the orientation is tracked using a unit quaternion $\mathbf{q} = [x, y, z, w]$. The rate of change of the orientation is given by the quaternion derivative:
$$\dot{\mathbf{q}} = \frac{1}{2} \mathbf{q} \otimes \begin{bmatrix} \omega_1 \\ \omega_2 \\ \omega_3 \\ 0 \end{bmatrix}$$
The state vector $[\boldsymbol{\omega}, \mathbf{q}]$ is integrated simultaneously to ensure synchronization between the physics and the visual orientation.

### 3. Numerical Integration (Runge-Kutta 4)
Because the Dzhanibekov effect is highly sensitive to initial conditions (chaotic nature), simple Euler integration is insufficient. This project implements a full **Runge-Kutta 4th Order (RK4)** stepper:
$$k_n = \Delta t \cdot f(t_n, y_n)$$
This provides a balance between real-time responsiveness and the energy conservation required to keep the angular momentum vector $\mathbf{L}$ truly stable over time.

### 4. Conservation Laws
The simulator exposes $L$ (Angular Momentum) in the fixed frame to verify physical accuracy:
$$\mathbf{L}_{fixed} = \mathbf{R}(\mathbf{q}) \cdot (\mathbf{I} \boldsymbol{\omega})$$
In the absence of external impulses, the white vector $\mathbf{L}$ remains fixed in space, while $\boldsymbol{\omega}$ (the Cyan dashed line) precesses.

## Physics Background
The Dzhanibekov effect, or intermediate axis theorem, is a counter-intuitive phenomenon in rigid body dynamics where rotation around the intermediate principal axis of inertia is unstable. This simulator allows you to observe how angular momentum remains conserved while the rotation axis precesses wildly during the flip.

### 🌌 Real-world Demonstration (Space)
To see how this phenomenon occurs in zero-gravity, watch this footage from the International Space Station (ISS):

[![Dzhanibekov Effect in Space](https://img.youtube.com/vi/wzxacgLG4o8/0.jpg)](https://youtube.com/shorts/wzxacgLG4o8)

*Video: The Dzhanibekov Effect demonstrated by astronauts in space.*

## License
This project is open-source and available under the MIT License.
