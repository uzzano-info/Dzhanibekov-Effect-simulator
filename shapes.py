import numpy as np

def create_s_shape():
    t = np.linspace(-1.5 * np.pi, 1.5 * np.pi, 100)
    x = 0.5 * t 
    y = 1.0 * np.sin(t)
    z = np.zeros_like(t)
    return np.vstack([x, y, z]).T

def create_t_shape():
    # Main shaft along X
    shaft_x = np.linspace(-1.5, 1.5, 50)
    shaft = np.vstack([shaft_x, np.zeros(50), np.zeros(50)]).T
    # Handle along Y at one end
    handle_y = np.linspace(-1.0, 1.0, 30)
    handle = np.vstack([np.ones(30)*1.5, handle_y, np.zeros(30)]).T
    return np.vstack([shaft, handle])

def create_wing_nut():
    # Central bolt
    bolt_z = np.linspace(-0.5, 0.5, 20)
    bolt = np.vstack([np.zeros(20), np.zeros(20), bolt_z]).T
    # Wings along Y
    wing_y = np.linspace(-1.5, 1.5, 40)
    wings = np.vstack([np.zeros(40), wing_y, np.zeros(40)]).T
    return np.vstack([bolt, wings])

def create_cross():
    # Horizontal arm
    h_x = np.linspace(-1.5, 1.5, 40)
    h_arm = np.vstack([h_x, np.zeros(40), np.zeros(40)]).T
    # Vertical arm
    v_y = np.linspace(-1.5, 1.5, 40)
    v_arm = np.vstack([np.zeros(40), v_y, np.zeros(40)]).T
    return np.vstack([h_arm, v_arm])

def create_hammer():
    # Handle (X-axis)
    handle_x = np.linspace(-1.5, 1.0, 40)
    handle = np.vstack([handle_x, np.zeros(40), np.zeros(40)]).T
    # Head (Y-axis block at X=1.0)
    head_y = np.linspace(-0.8, 0.8, 30)
    head = np.vstack([np.ones(30)*1.0, head_y, np.zeros(30)]).T
    # Add some thickness to head (Z-axis lines)
    head_z = np.linspace(-0.4, 0.4, 20)
    head_thick = np.vstack([np.ones(20)*1.0, np.zeros(20), head_z]).T
    return np.vstack([handle, head, head_thick])

def create_l_shape():
    # Long arm (X)
    long_x = np.linspace(-1.5, 1.5, 50)
    long_arm = np.vstack([long_x, np.zeros(50), np.zeros(50)]).T
    # Short arm (Y) at X=1.5
    short_y = np.linspace(0, 1.5, 30)
    short_arm = np.vstack([np.ones(30)*1.5, short_y, np.zeros(30)]).T
    return np.vstack([long_arm, short_arm])

def create_rack():
    # Handle
    handle_x = np.linspace(-2.0, -0.5, 30)
    handle = np.vstack([handle_x, np.zeros(30), np.zeros(30)]).T
    # Racket Head (Rectangular Frame)
    t = np.linspace(0, 2*np.pi, 60)
    head_x = 0.5 + 1.0 * np.cos(t) # Centered at X=0.5
    head_y = 1.2 * np.sin(t)
    head = np.vstack([head_x, head_y, np.zeros(60)]).T
    return np.vstack([handle, head])

def get_shapes_registry():
    return {
        'S-Shape': create_s_shape(),
        'T-Handle': create_t_shape(),
        'Wing-Nut': create_wing_nut(),
        'Cross': create_cross(),
        'Hammer': create_hammer(),
        'L-Shape': create_l_shape(),
        'Rack': create_rack()
    }
