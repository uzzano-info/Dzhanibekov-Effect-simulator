import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.widgets import Button, Slider, RadioButtons
from scipy.spatial.transform import Rotation as R
import matplotlib.patches as patches
from simulator import DzhanibekovSimulator

plt.style.use('dark_background')

# --- Helper: Responsive Layout Manager ---
def get_dynamic_fontsize(fig, base_size=8):
    """Scales font size based on figure width."""
    w, h = fig.get_size_inches()
    return max(6, int(base_size * (w / 11.0)))

def update_layout(event=None):
    """Recalculates font sizes and repositions dynamic text elements on resize."""
    fsize = get_dynamic_fontsize(fig)
    small_fsize = max(5, fsize - 2)
    
    # Update Stats & Title
    stats_text.set_fontsize(fsize + 2)
    title_text.set_fontsize(fsize + 6)
    
    # Update Help Text
    help_text.set_fontsize(fsize + 1)
    
    # Update all buttons/labels
    for btn in all_btns:
        btn.label.set_fontsize(fsize)
    
    for ax_item in all_panel_axes:
        # Update panel titles
        for child in ax_item.get_children():
            if isinstance(child, plt.Text):
                child.set_fontsize(small_fsize + 1)
    
    # Update Radio Buttons
    for text in radio_point.labels:
        text.set_fontsize(small_fsize + 1)

all_btns = []
all_panel_axes = []

# --- Visualization & UI Setup ---

sim = DzhanibekovSimulator()

# Plot Setup
fig = plt.figure(figsize=(11, 8))
# Explicit 3D axis positioning to avoid subplots_adjust conflicts
# Switching to 'ortho' projection for better stability during manual rotation
ax = fig.add_axes([0.1, 0.35, 0.8, 0.6], projection='3d', proj_type='ortho')
ax.set_facecolor('#000000')

# Initial Plot Objects
# Initialize with small dummy data to ensure robust 3D line creation
line, = ax.plot([0], [0], [0], color='#00FFFF', linewidth=2.5, label='Object', zorder=5)

# Unified Colors: No alpha for trails to match markers
trail_end, = ax.plot([], [], [], color='#FF00FF', linewidth=1.5, alpha=1.0, label='End Trail')
trail_start, = ax.plot([], [], [], color='#FFFF54', linewidth=1.5, alpha=1.0, label='Start Trail')

marker_end, = ax.plot([0], [0], [0], 'o', color='#FF00FF', markersize=7, markeredgecolor='white', zorder=10) 
marker_start, = ax.plot([0], [0], [0], 'o', color='#FFFF54', markersize=7, markeredgecolor='white', zorder=10)
marker_force, = ax.plot([0], [0], [0], 'o', color='#FFFF00', markersize=10, 
                        markeredgecolor='white', label='Force Target', zorder=15)

# Vectors (L and Omega)
vec_L, = ax.plot([], [], [], color='white', linewidth=2, label='Ang. Momentum (L)')
vec_w, = ax.plot([], [], [], color='#00FFFF', linewidth=1.5, linestyle='--', label='Rotation (ω)')

ax.set_xlim([-3, 3])
ax.set_ylim([-3, 3])
ax.set_zlim([-3, 3])
# Fix for abrupt camera movement: Enforce cubic box aspect
ax.set_box_aspect([1, 1, 1])

# Title & Stats (Figure-level for absolute top-left alignment)
title_text = fig.text(0.02, 0.95, "Dzhanibekov Effect: Quantum Dynamics Viz", 
                     color='#00FFFF', fontweight='bold', fontsize=16, ha='left')
stats_text = fig.text(0.02, 0.92, "", 
                     color='#00FFFF', fontweight='bold', fontsize=12, ha='left')

# Help Text Overlay (Initially Hidden)
help_content = (
    "--- DZHANIBEKOV SIMULATOR GUIDE ---\n\n"
    "1. SHAPES: Choose different geometries to see how inertia affects stability.\n"
    "2. KICK/BOOST: Disturb the spin or increase its magnitude.\n"
    "3. FORCE POINT (+/-): Move the yellow target point ALONG the object's vertices.\n"
    "4. DIRECTION (X,Y,Z): Apply a body-frame impulse at the target point.\n"
    "   * Torque (τ) = r × F is calculated automatically.\n"
    "5. CAMERA PRESETS: Instantly snap to Front, Side, or Top views.\n"
    "6. PHYSICS VECTORS: White arrow is Angular Momentum (L - conserved).\n"
    "   Cyan dashed line is the Instantaneous Rotation Axis (ω - precesses).\n"
    "7. TRAILS: Colors match object ends. Adjust persistence with slider."
)
help_text = ax.text2D(0.5, 0.5, help_content, transform=ax.transAxes, 
                     bbox=dict(facecolor='black', alpha=0.9, edgecolor='#00FFFF', boxstyle='round,pad=1'),
                     verticalalignment='center', horizontalalignment='center',
                     color='white', fontsize=10, zorder=100)
help_text.set_visible(False)

# --- 3. UI Controls Layout ---

# UI Panel Group Backgrounds (Helper Axes)
def add_bg_panel(rect, title):
    panel_ax = fig.add_axes(rect)
    panel_ax.set_xticks([])
    panel_ax.set_yticks([])
    panel_ax.set_facecolor('#1A1A1A')
    panel_ax.text(0.5, 0.96, title, transform=panel_ax.transAxes, 
                 ha='center', va='top', color='#AAAAAA', fontsize=8, fontweight='bold')
    all_panel_axes.append(panel_ax)
    return panel_ax

# Left: Shape Selection
add_bg_panel([0.02, 0.02, 0.38, 0.16], "GEOMETRY LIBRARY")

# Middle: Force Control
add_bg_panel([0.41, 0.02, 0.33, 0.16], "BODY-FRAME IMPULSE CONTROL")

# Right: Global Tools
add_bg_panel([0.76, 0.02, 0.22, 0.16], "SIMULATION KERNEL")

# Top: Sliders
add_bg_panel([0.02, 0.20, 0.48, 0.08], "TIMELINE & TRAJECTORY PARAMETERS")

# Top Right: Camera Presets
add_bg_panel([0.52, 0.20, 0.46, 0.08], "CAMERA VIEW PRESETS")

# Speed & Trail Sliders
ax_speed = plt.axes([0.10, 0.21, 0.13, 0.02], facecolor='#333333')
slider_speed = Slider(ax_speed, 'Speed', 0.1, 3.0, valinit=1.0, color='#00FFFF')
ax_trail = plt.axes([0.33, 0.21, 0.13, 0.02], facecolor='#333333')
slider_trail = Slider(ax_trail, 'Trail(s)', 0.1, 10.0, valinit=2.0, color='#FF00FF')

# Camera Preset Buttons
def set_view(elev, azim):
    ax.view_init(elev=elev, azim=azim)
    fig.canvas.draw_idle()

cam_btns = []
cam_labels = ['FRONT', 'SIDE', 'TOP']
cam_views = [(0, -90), (0, 0), (90, -90)]
for i, label in enumerate(cam_labels):
    ax_cam = plt.axes([0.53 + i*0.15, 0.215, 0.13, 0.035])
    btn = Button(ax_cam, label, color='#283747', hovercolor='#5499C7')
    btn.label.set_color('white')
    btn.on_clicked(lambda e, v=cam_views[i]: set_view(*v))
    cam_btns.append(btn)
    all_btns.append(btn)

# Shape Selection Buttons
shape_names = list(sim.shapes.keys())
shape_btns = []
for i, name in enumerate(shape_names):
    row = i // 4
    col = i % 4
    ax_shape = plt.axes([0.03 + col*0.09, 0.095 - row*0.045, 0.085, 0.035])
    btn = Button(ax_shape, name, color='#282828', hovercolor='#3A3A3A')
    btn.label.set_color('white')
    btn.on_clicked(lambda event, n=name: sim.set_shape(n))
    shape_btns.append(btn)
    all_btns.append(btn)

# Force Control
ax_point = plt.axes([0.425, 0.04, 0.08, 0.08], facecolor='#1A1A1A')
radio_point = RadioButtons(ax_point, ('Start', 'Center', 'End'), active=0,
                           activecolor='#00FFFF')
# for circle in radio_point.circles: # Style radio circles
#     circle.set_edgecolor('#555555')
for text in radio_point.labels:
    text.set_color('white')
    text.set_fontsize(8)

def update_offset_from_radio(label):
    if label == 'Start': 
        sim.force_index = 0
    elif label == 'Center': 
        sim.force_index = len(sim.base_points) // 2
    else: 
        sim.force_index = len(sim.base_points) - 1
radio_point.on_clicked(update_offset_from_radio)

def adjust_offset(delta):
    sim.force_index += int(delta)
    # Clamp to valid indices
    sim.force_index = max(0, min(len(sim.base_points) - 1, sim.force_index))

ax_plus = plt.axes([0.525, 0.085, 0.025, 0.035])
btn_plus = Button(ax_plus, '+', color='#333333', hovercolor='#00FFFF')
btn_plus.label.set_color('white')
btn_plus.on_clicked(lambda e: adjust_offset(1))
all_btns.append(btn_plus)

ax_minus = plt.axes([0.525, 0.04, 0.025, 0.035])
btn_minus = Button(ax_minus, '-', color='#333333', hovercolor='#00FFFF')
btn_minus.label.set_color('white')
btn_minus.on_clicked(lambda e: adjust_offset(-1))
all_btns.append(btn_minus)

force_labels = ['X+', 'X-', 'Y+', 'Y-', 'Z+', 'Z-']
force_vecs = [[1,0,0], [-1,0,0], [0,1,0], [0,-1,0], [0,0,1], [0,0,-1]]
force_btns = []
for i, label in enumerate(force_labels):
    ax_f = plt.axes([0.565 + (i%2)*0.08, 0.095 - (i//2)*0.035, 0.07, 0.03])
    btn = Button(ax_f, label, color='#2E4053', hovercolor='#5DADE2')
    btn.label.set_color('white')
    
    def make_force_callback(idx):
        return lambda e: sim.apply_impulse(sim.base_points[min(sim.force_index, len(sim.base_points)-1)], 
                                           np.array(force_vecs[idx]) * 3.0)
    btn.on_clicked(make_force_callback(i))
    force_btns.append(btn)
    all_btns.append(btn)

# Global Controls
ax_kick = plt.axes([0.775, 0.08, 0.085, 0.035])
btn_kick = Button(ax_kick, 'RAND KICK', color='#7D3C98', hovercolor='#9B59B6')
btn_kick.label.set_color('white')
btn_kick.on_clicked(lambda e: sim.kick())
all_btns.append(btn_kick)

ax_boost = plt.axes([0.875, 0.08, 0.08, 0.035])
btn_boost = Button(ax_boost, 'BOOST', color='#2471A3', hovercolor='#2E86C1')
btn_boost.label.set_color('white')
btn_boost.on_clicked(lambda e: sim.boost())
all_btns.append(btn_boost)

ax_reset = plt.axes([0.875, 0.035, 0.08, 0.035])
btn_reset = Button(ax_reset, 'RESET', color='#515A5A', hovercolor='#707B7C')
btn_reset.label.set_color('white')
btn_reset.on_clicked(lambda e: sim.reset())
all_btns.append(btn_reset)

# Global Controls & Pause logic
is_paused = False
def toggle_pause(event):
    global is_paused
    is_paused = not is_paused
    btn_pause.label.set_text('RESUME' if is_paused else 'PAUSE')

ax_pause = plt.axes([0.775, 0.035, 0.085, 0.035])
btn_pause = Button(ax_pause, 'PAUSE', color='#9A7D0A', hovercolor='#D4AC0D')
btn_pause.label.set_color('white')
btn_pause.on_clicked(toggle_pause)
all_btns.append(btn_pause)

# Vector Visibility Toggle
show_vectors = True
def toggle_vectors(event):
    global show_vectors
    show_vectors = not show_vectors
    btn_vec_toggle.label.set_text('SHOW VECTORS' if not show_vectors else 'HIDE VECTORS')
    if not show_vectors:
        vec_L.set_data([], [])
        vec_L.set_3d_properties([])
        vec_w.set_data([], [])
        vec_w.set_3d_properties([])

ax_vec_toggle = plt.axes([0.775, 0.115, 0.18, 0.035])
btn_vec_toggle = Button(ax_vec_toggle, 'HIDE VECTORS', color='#1B4F72', hovercolor='#21618C')
btn_vec_toggle.label.set_color('white')
btn_vec_toggle.on_clicked(toggle_vectors)
all_btns.append(btn_vec_toggle)

# Help Toggle
def toggle_help_visibility(event):
    help_text.set_visible(not help_text.get_visible())
    fig.canvas.draw_idle()

ax_help = plt.axes([0.88, 0.93, 0.08, 0.04])
btn_help = Button(ax_help, 'HELP (?)', color='#1A1A1A', hovercolor='#333333')
btn_help.label.set_color('#00FFFF')
btn_help.on_clicked(toggle_help_visibility)
all_btns.append(btn_help)

# --- 4. Animation Loop ---

def update(frame):
    if is_paused:
        return line, trail_end, trail_start, marker_end, marker_start, marker_force, stats_text, vec_L, vec_w

    speed_factor = slider_speed.val
    trail_duration = slider_trail.val
    
    adjusted_dt = (1/60.0) * speed_factor
    
    # Step Physics
    sim.step(adjusted_dt)
    sim.prune_trails(trail_duration)
    
    # Rotate Object
    r = R.from_quat(sim.q)
    rotated_points = r.apply(sim.base_points)
    
    # Update Object
    line.set_data(rotated_points[:, 0], rotated_points[:, 1])
    line.set_3d_properties(rotated_points[:, 2])
    
    # Update Markers
    marker_end.set_data([rotated_points[-1, 0]], [rotated_points[-1, 1]])
    marker_end.set_3d_properties([rotated_points[-1, 2]])
    
    marker_start.set_data([rotated_points[0, 0]], [rotated_points[0, 1]])
    marker_start.set_3d_properties([rotated_points[0, 2]])
    
    # Update Force Target Marker
    if sim.force_index >= len(sim.base_points):
        sim.force_index = len(sim.base_points) - 1
    pt_base = sim.base_points[sim.force_index]
    pt_vis = r.apply([pt_base])[0] 
    marker_force.set_data([pt_vis[0]], [pt_vis[1]])
    marker_force.set_3d_properties([pt_vis[2]])
    
    # Update Trails
    # Extract positions from history tuples (hist is list of (t, pos))
    if len(sim.trail_history_end) > 1:
        pts = np.array([p for t, p in sim.trail_history_end])
        trail_end.set_data(pts[:, 0], pts[:, 1])
        trail_end.set_3d_properties(pts[:, 2])
    else:
        trail_end.set_data([], [])
        trail_end.set_3d_properties([])

    if len(sim.trail_history_start) > 1:
        pts = np.array([p for t, p in sim.trail_history_start])
        trail_start.set_data(pts[:, 0], pts[:, 1])
        trail_start.set_3d_properties(pts[:, 2])
    else:
        trail_start.set_data([], [])
        trail_start.set_3d_properties([])
    
    # Update Stats
    ke = sim.get_kinetic_energy()
    w_mag = np.linalg.norm(sim.w)
    stats_text.set_text(f'KE: {ke:.2f} | w: {w_mag:.2f} | Speed: {speed_factor:.1f}x')
    
    # Update Vectors
    if show_vectors:
        L_vec = sim.get_angular_momentum() * 0.5 # Scale for visualization
        w_vec = sim.get_rotation_axis() * 0.5
        
        vec_L.set_data([0, L_vec[0]], [0, L_vec[1]])
        vec_L.set_3d_properties([0, L_vec[2]])
        
        vec_w.set_data([0, w_vec[0]], [0, w_vec[1]])
        vec_w.set_3d_properties([0, w_vec[2]])
    
    return line, trail_end, trail_start, marker_end, marker_start, marker_force, stats_text, vec_L, vec_w

ani = animation.FuncAnimation(fig, update, frames=200, interval=16, blit=False)

# Connect resize event for responsiveness
fig.canvas.mpl_connect('resize_event', update_layout)
# Initial layout sync
update_layout()

plt.show()
