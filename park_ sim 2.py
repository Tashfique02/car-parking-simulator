from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time

# ============================================================================
# MEMBER 1 — Car Control & Physics (Core Logic)
# ============================================================================

class CarPhysics:
    def __init__(self):
        self.x = 0
        self.y = -500
        self.z = 10
        self.angle = 90  # Car facing direction in degrees
        self.speed = 0

        # --- FEATURE: LIMIT MAXIMUM SPEED ---
        self.max_speed = 8
        self.max_reverse_speed = 4

        # --- FEATURE: ACCELERATION & DECELERATION ---
        self.acceleration = 0.3
        self.deceleration = 0.15
        self.brake_deceleration = 0.5

        # --- FEATURE: ROTATION LOGIC ---
        self.rotation_speed = 2.5
        self.turning_radius_factor = 0.8

        # --- FEATURE: REVERSE GEAR LOGIC ---
        self.gear = "NEUTRAL"
        self.is_braking = False

    def update(self, forward, backward, left, right, brake):
        # 1. Acceleration & Gear Logic
        if forward and not backward:
            self.gear = "FORWARD"
            if self.speed < self.max_speed: self.speed += self.acceleration
        elif backward and not forward:
            self.gear = "REVERSE"
            if self.speed > -self.max_reverse_speed: self.speed -= self.acceleration
        else:
            self.gear = "NEUTRAL"

        # 2. Braking Logic
        if brake:
            self.is_braking = True
            if self.speed > 0:
                self.speed -= self.brake_deceleration
                if self.speed < 0: self.speed = 0
            elif self.speed < 0:
                self.speed += self.brake_deceleration
                if self.speed > 0: self.speed = 0
        else:
            self.is_braking = False
            # Natural Deceleration
            if self.speed > 0:
                self.speed -= self.deceleration
                if self.speed < 0: self.speed = 0
            elif self.speed < 0:
                self.speed += self.deceleration
                if self.speed > 0: self.speed = 0

        # 3. Rotation Logic
        if abs(self.speed) > 0.1:
            turn_factor = self.turning_radius_factor * (1 - abs(self.speed) / self.max_speed * 0.5)
            if left: self.angle += self.rotation_speed * turn_factor
            if right: self.angle -= self.rotation_speed * turn_factor

        # 4. Update Position
        rad = math.radians(self.angle)
        self.x += self.speed * math.cos(rad)
        self.y += self.speed * math.sin(rad)

    def stop(self):
        self.speed = 0
        self.gear = "NEUTRAL"

    def reset_position(self, x, y):
        self.x = x
        self.y = y
        self.z = 10
        self.angle = 90
        self.speed = 0
        self.gear = "NEUTRAL"

# ============================================================================
# MEMBER 2 — Environment & Collision
# ============================================================================

class ParkingEnvironment:
    def __init__(self):
        self.current_level = 1
        self.collision_detected = False
        self.parked_successfully = False
        self.collision_count = 0

    def get_level_config(self):
        configs = {
            1: {
                'parking_spot': (0, 200, 0),
                'parking_size': (80, 120),
                'start_pos': (0, -500),
                'obstacles': [
                    {'type': 'cone', 'pos': (-100, 0, 0)}, {'type': 'cone', 'pos': (100, 0, 0)},
                    {'type': 'tree', 'pos': (-200, -100, 0)}, {'type': 'tree', 'pos': (200, -100, 0)},
                    {'type': 'lamp', 'pos': (-50, -250, 0)}, {'type': 'lamp', 'pos': (50, -250, 0)}
                ],
                'walls': [{'start': (-300, -300), 'end': (-300, 300)}, {'start': (300, -300), 'end': (300, 300)}, {'start': (-300, 300), 'end': (300, 300)}, {'start': (-300, -600), 'end': (300, -600)}]
            },
            2: {
                'parking_spot': (200, 200, 0),
                'parking_size': (80, 120),
                'start_pos': (-200, -500),
                'obstacles': [
                    {'type': 'cone', 'pos': (-50, -100, 0)}, {'type': 'cone', 'pos': (50, -100, 0)}, 
                    {'type': 'car', 'pos': (-200, 200, 0), 'angle': 0}, {'type': 'car', 'pos': (0, 200, 0), 'angle': 0},
                    {'type': 'tree', 'pos': (300, 0, 0)}, {'type': 'tree', 'pos': (-300, 0, 0)}
                ],
                'walls': [{'start': (-400, -300), 'end': (-400, 300)}, {'start': (400, -300), 'end': (400, 300)}, {'start': (-400, 300), 'end': (400, 300)}, {'start': (-400, -600), 'end': (400, -600)}]
            },
            3: {
                'parking_spot': (-250, 250, 0),
                'parking_size': (80, 120),
                'start_pos': (250, -500),
                'obstacles': [
                    {'type': 'cone', 'pos': (100, -200, 0)}, {'type': 'car', 'pos': (-50, 250, 0), 'angle': 0}, 
                    {'type': 'car', 'pos': (150, 200, 0), 'angle': 45}, {'type': 'building', 'pos': (200, -200, 0)},
                    {'type': 'lamp', 'pos': (0, 0, 0)}, {'type': 'tree', 'pos': (-200, -100, 0)}
                ],
                'walls': [{'start': (-500, -400), 'end': (-500, 400)}, {'start': (500, -400), 'end': (500, 400)}, {'start': (-500, 400), 'end': (500, 400)}, {'start': (-500, -700), 'end': (500, -700)}]
            },
            4: {
                'parking_spot': (0, 350, 0),
                'parking_size': (80, 120),
                'start_pos': (0, -600),
                'obstacles': [
                    {'type': 'cone', 'pos': (-150, -300, 0)}, {'type': 'cone', 'pos': (150, -300, 0)}, 
                    {'type': 'car', 'pos': (-200, 350, 0), 'angle': 0}, {'type': 'car', 'pos': (200, 350, 0), 'angle': 0}, 
                    {'type': 'car', 'pos': (-250, 0, 0), 'angle': 90}, {'type': 'building', 'pos': (300, 0, 0)}, 
                    {'type': 'building', 'pos': (-300, 0, 0)},
                    {'type': 'tree', 'pos': (0, 100, 0)}, {'type': 'tree', 'pos': (0, -100, 0)}
                ],
                'walls': [{'start': (-600, -500), 'end': (-600, 500)}, {'start': (600, -500), 'end': (600, 500)}, {'start': (-600, 500), 'end': (600, 500)}, {'start': (-600, -800), 'end': (600, -800)}]
            }
        }
        return configs.get(self.current_level, configs[1])

    def check_collision(self, car):
        config = self.get_level_config()
        # Define collision points: Center, Front, Rear
        rad = math.radians(car.angle)
        offset = 20 # Distance from center to front/rear
        points = [
            (car.x, car.y), # Center
            (car.x + offset * math.cos(rad), car.y + offset * math.sin(rad)), # Front
            (car.x - offset * math.cos(rad), car.y - offset * math.sin(rad))  # Rear
        ]
        
        car_radius = 20 # Slightly smaller individual radius for each point

        for px, py in points:
            for wall in config['walls']:
                if self.check_wall_collision(px, py, car_radius, wall):
                    self.collision_detected = True
                    self.collision_count += 1
                    return True
            for obs in config['obstacles']:
                if obs['type'] in ['cone', 'tree', 'lamp']:
                    dx, dy = px - obs['pos'][0], py - obs['pos'][1]
                    obs_radius = 15 if obs['type'] == 'cone' else 20
                    if math.sqrt(dx*dx + dy*dy) < car_radius + obs_radius:
                        self.collision_detected = True
                        self.collision_count += 1
                        return True
                elif obs['type'] in ['car', 'building']:
                    dx, dy = abs(px - obs['pos'][0]), abs(py - obs['pos'][1])
                    if dx < car_radius + 50 and dy < car_radius + 50:
                        self.collision_detected = True
                        self.collision_count += 1
                        return True
        return False

    def check_wall_collision(self, x, y, radius, wall):
        x1, y1 = wall['start']
        x2, y2 = wall['end']
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0: return math.sqrt((x - x1)**2 + (y - y1)**2) < radius
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        closest_x, closest_y = x1 + t * dx, y1 + t * dy
        return math.sqrt((x - closest_x)**2 + (y - closest_y)**2) < radius

    def check_parking_success(self, car):
        config = self.get_level_config()
        spot = config['parking_spot']
        size = config['parking_size']
        if abs(car.x - spot[0]) < size[0]/2 and abs(car.y - spot[1]) < size[1]/2:
            angle_diff = abs(((car.angle - 90) % 360))
            if (angle_diff < 15 or angle_diff > 345) and abs(car.speed) < 0.1:
                self.parked_successfully = True
                return True
        return False


# ############################################################################
# ############################################################################
#
#   MEMBER 3 — Camera, UI & Scoring (Mohammed Tashfiqul Islam)
#   Main responsibility: Make the simulation user-friendly and presentable.
#
#   TASKS IMPLEMENTED:
#   - Camera System (Follow, First/Third Person, Zoom, Rotate)
#   - HUD / UI (Timer, Speed, Gear, Collisions)
#   - Game States (Start Screen, Game Over, Win)
#   - Scoring (Collision Tracking)
#
# ############################################################################
# ############################################################################

class CameraSystem:
    def __init__(self):
        # --- FEATURE: CAMERA MODES ---
        self.mode = "THIRD_PERSON"  # THIRD_PERSON, FIRST_PERSON
        self.distance = 300
        self.height = 200
        self.angle_h = 0
        self.angle_v = 30

    def setup_camera(self, car):
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60, 1.25, 0.1, 3000)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        # --- FEATURE: FOLLOW CAMERA (THIRD PERSON) ---
        if self.mode == "THIRD_PERSON":
            cam_angle = math.radians(car.angle + 180 + self.angle_h)
            cam_x = car.x + self.distance * math.cos(cam_angle)
            cam_y = car.y + self.distance * math.sin(cam_angle)
            cam_z = car.z + self.height + self.angle_v

            gluLookAt(cam_x, cam_y, cam_z,
                      car.x, car.y, car.z,
                      0, 0, 1)

        # --- FEATURE: DRIVER VIEW (FIRST PERSON) ---
        else:
            cam_angle = math.radians(car.angle)
            cam_x = car.x + 20 * math.cos(cam_angle)
            cam_y = car.y + 20 * math.sin(cam_angle)
            cam_z = car.z + 40
            look_x = car.x + 100 * math.cos(cam_angle)
            look_y = car.y + 100 * math.sin(cam_angle)
            gluLookAt(cam_x, cam_y, cam_z, look_x, look_y, car.z + 35, 0, 0, 1)

    def mouse_rotate(self, dx, dy):
        self.angle_h += dx * 0.5
        self.angle_v += dy * 0.5
        self.angle_v = max(-30, min(60, self.angle_v))

    def mouse_zoom(self, delta):
        self.distance += delta * 20
        self.distance = max(100, min(600, self.distance))


class GameUI:
    def __init__(self):
        self.start_time = time.time()
        # --- FEATURE: GAME STATES ---
        self.state = "START" # START, PLAYING, GAMEOVER, WIN

    def draw_text(self, x, y, text, font=GLUT_BITMAP_HELVETICA_18, r=1, g=1, b=1):
        glColor3f(r, g, b)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, 1000, 0, 800)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glRasterPos2f(x, y)
        for ch in text:
            glutBitmapCharacter(font, ord(ch))
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def draw_hud(self, car, env, camera):
        elapsed = time.time() - self.start_time

        # --- FEATURE: SPEED, GEAR, TIME, COLLISIONS DISPLAY ---
        self.draw_text(10, 770, f"Level: {env.current_level}/4")
        self.draw_text(200, 770, f"Time: {elapsed:.1f}s")
        self.draw_text(400, 770, f"Speed: {abs(car.speed):.1f}")
        self.draw_text(600, 770, f"Gear: {car.gear}")
        self.draw_text(800, 770, f"Collisions: {env.collision_count}")

        # Controls reminder
        self.draw_text(10, 740, "Controls: Arrows=Move | H=Lights | J=Doors | V=Model | C=Camera")
        self.draw_text(10, 710, "R=Restart Level | T=Restart Game | ESC=Exit")

    def draw_start_screen(self):
        self.draw_text(350, 450, "3D PARKING SIMULATOR", GLUT_BITMAP_TIMES_ROMAN_24, 1, 1, 0)
        self.draw_text(380, 400, "Press SPACE to Start")

    def draw_game_over(self):
        self.draw_text(400, 450, "GAME OVER", GLUT_BITMAP_TIMES_ROMAN_24, 1, 0, 0)
        self.draw_text(350, 400, "Collisions exceeded safety limits!")
        self.draw_text(380, 350, "Press T to Try Again")

    def draw_win_message(self, elapsed):
        self.draw_text(350, 400, "LEVEL COMPLETE!", GLUT_BITMAP_TIMES_ROMAN_24, 0, 1, 0)
        self.draw_text(300, 360, f"Time: {elapsed:.1f}s | Press SPACE for next level")

# ############################################################################
# MEMBER 3 END
# ############################################################################


# ============================================================================
# DRAWING FUNCTIONS
# ============================================================================

def draw_car(car, lights_on, doors_open, model_type):
    glPushMatrix()
    glTranslatef(car.x, car.y, car.z)
    glRotatef(car.angle - 90, 0, 0, 1)

    body_colors = {'sedan': (0.8, 0.2, 0.2), 'suv': (0.2, 0.3, 0.8), 'hatchback': (0.9, 0.7, 0.1), 'sports': (0.1, 0.9, 0.3)}
    color = body_colors.get(model_type, (0.8, 0.2, 0.2))

    if environment.collision_detected: glColor3f(1, 0, 0)
    else: glColor3f(*color)

    glPushMatrix()
    if model_type == 'suv': glScalef(1.2, 1, 1.3)
    elif model_type == 'sports': glScalef(1.1, 1, 0.8)
    glScalef(40, 60, 20)
    glutSolidCube(1)
    glPopMatrix() # Body

    glColor3f(color[0]*0.8, color[1]*0.8, color[2]*0.8)
    glPushMatrix()
    glTranslatef(0, -5, 15)
    glScalef(35, 30, 15)
    glutSolidCube(1)
    glPopMatrix() # Roof

    if lights_on:
        glColor3f(1, 1, 0.8)
        glPushMatrix()
        glTranslatef(15, 30, 0)
        glutSolidSphere(3, 10, 10)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-15, 30, 0)
        glutSolidSphere(3, 10, 10)
        glPopMatrix()

    if doors_open:
        glColor3f(0, 0, 0)
        glPushMatrix()
        glTranslatef(22, 0, 0)
        glScalef(2, 20, 15)
        glutSolidCube(1)
        glPopMatrix()

    glPopMatrix()

def draw_parking_spot(pos, size):
    x, y, z = pos
    w, h = size
    glColor3f(0, 1, 0)
    glLineWidth(3)
    glBegin(GL_LINE_LOOP)
    glVertex3f(x - w/2, y - h/2, z + 1)
    glVertex3f(x + w/2, y - h/2, z + 1)
    glVertex3f(x + w/2, y + h/2, z + 1)
    glVertex3f(x - w/2, y + h/2, z + 1)
    glEnd()

def draw_environment(config):
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    glVertex3f(-1000, -1000, 0)
    glVertex3f(1000, -1000, 0)
    glVertex3f(1000, 1000, 0)
    glVertex3f(-1000, 1000, 0)
    glEnd()

    glColor3f(0.5, 0.5, 0.5)
    for wall in config['walls']:
        x1, y1 = wall['start']
        x2, y2 = wall['end']
        glBegin(GL_QUADS)
        glVertex3f(x1, y1, 0)
        glVertex3f(x2, y2, 0)
        glVertex3f(x2, y2, 50)
        glVertex3f(x1, y1, 50)
        glEnd()

    for obs in config['obstacles']:
        glPushMatrix()
        glTranslatef(obs['pos'][0], obs['pos'][1], obs['pos'][2])
        if obs['type'] == 'cone':
            glColor3f(1, 0.5, 0)
            glutSolidCone(10, 30, 10, 10)
        elif obs['type'] == 'car':
            glColor3f(0.3, 0.3, 0.3)
            glRotatef(obs['angle'], 0, 0, 1)
            glScalef(40, 60, 20)
            glutSolidCube(1)
        elif obs['type'] == 'building':
            glColor3f(0.6, 0.6, 0.7)
            glScalef(80, 80, 150)
            glutSolidCube(1)
        elif obs['type'] == 'tree':
            glColor3f(0.5, 0.3, 0.1) # Trunk
            glPushMatrix()
            glScalef(10, 10, 30)
            glutSolidCube(1)
            glPopMatrix()
            glColor3f(0, 0.8, 0.2) # Leaves
            glPushMatrix()
            glTranslatef(0, 0, 25)
            glutSolidSphere(20, 10, 10)
            glPopMatrix()
        elif obs['type'] == 'lamp':
            glColor3f(0.3, 0.3, 0.3) # Pole
            glPushMatrix()
            glScalef(5, 5, 60)
            glutSolidCube(1)
            glPopMatrix()
            glColor3f(1, 1, 0.8) # Light
            glPushMatrix()
            glTranslatef(0, 0, 30)
            glutSolidSphere(8, 8, 8)
            glPopMatrix()
        glPopMatrix()

# ============================================================================
# GLOBAL VARIABLES & INITIALIZATION
# ============================================================================

car = CarPhysics()
environment = ParkingEnvironment()
camera = CameraSystem()
ui = GameUI()

keys = {'forward': False, 'backward': False, 'left': False, 'right': False, 'brake': False}
lights_on = False
doors_open = False
car_model = 'sedan'
car_models = ['sedan', 'suv', 'hatchback', 'sports']
current_model_index = 0
mouse_x, mouse_y = 0, 0

def reset_level():
    global car, ui
    config = environment.get_level_config()
    car.reset_position(*config['start_pos'])
    environment.collision_detected = False
    environment.parked_successfully = False
    ui.start_time = time.time()
    
    # --- FEATURE: GAME STATE RESET ---
    if ui.state != "START":
        ui.state = "PLAYING"

def next_level():
    if environment.current_level < 4:
        environment.current_level += 1
        reset_level()
    else:
        print("All levels completed!")
        ui.state = "WIN" 

def reset_game():
    environment.current_level = 1
    environment.collision_count = 0
    ui.state = "START"
    reset_level()
    ui.state = "START" # Force start screen

# ============================================================================
# MAIN LOOP
# ============================================================================

def idle():
    # --- FEATURE: GAME STATE LOGIC MEMBER 3 ---
    if ui.state == "PLAYING":
        car.update(keys['forward'], keys['backward'], keys['left'], keys['right'], keys['brake'])
        
        if environment.check_collision(car):
            car.stop()
            # If too many collisions, Game Over
            # if environment.collision_count > 5: ui.state = "GAMEOVER" # Optional rule

        environment.check_parking_success(car)
    
    glutPostRedisplay()

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    # --- FEATURE: UI RENDRING MEMBER 3 ---
    if ui.state == "START":
        ui.draw_start_screen()
    
    elif ui.state == "GAMEOVER":
        camera.setup_camera(car) # Show scene frozen
        config = environment.get_level_config()
        draw_environment(config)
        draw_parking_spot(config['parking_spot'], config['parking_size'])
        draw_car(car, lights_on, doors_open, car_model)
        ui.draw_hud(car, environment, camera)
        ui.draw_game_over()
        
    elif ui.state == "PLAYING" or ui.state == "WIN":
        camera.setup_camera(car)
        config = environment.get_level_config()
        draw_environment(config)
        draw_parking_spot(config['parking_spot'], config['parking_size'])
        draw_car(car, lights_on, doors_open, car_model)
        ui.draw_hud(car, environment, camera)
        
        if environment.parked_successfully:
            ui.draw_win_message(time.time() - ui.start_time)
            
    glutSwapBuffers()

# ============================================================================
# INPUT HANDLERS
# ============================================================================

def keyboard_listener(key, x, y):
    global lights_on, doors_open, car_model, current_model_index

    # --- FEATURE: START SCREEN INPUT MEMBER 3 ---
    if ui.state == "START":
        if key == b' ':
            ui.state = "PLAYING"
            ui.start_time = time.time()
        elif key == b'\x1b': glutLeaveMainLoop()
        return

    if ui.state == "GAMEOVER":
        if key == b't' or key == b'T': reset_game()
        elif key == b'\x1b': glutLeaveMainLoop()
        return

    if key == b'h' or key == b'H': lights_on = not lights_on
    elif key == b'j' or key == b'J': doors_open = not doors_open
    elif key == b'v' or key == b'V':
        current_model_index = (current_model_index + 1) % len(car_models)
        car_model = car_models[current_model_index]
    elif key == b'c' or key == b'C':
        camera.mode = "FIRST_PERSON" if camera.mode == "THIRD_PERSON" else "THIRD_PERSON"
    elif key == b'r' or key == b'R': reset_level()
    elif key == b't' or key == b'T': reset_game()
    elif key == b' ':
        if environment.parked_successfully: next_level()
    elif key == b'\x1b': glutLeaveMainLoop()

def special_key_listener(key, x, y):
    if ui.state != "PLAYING": return
    if key == GLUT_KEY_UP: keys['forward'] = True
    elif key == GLUT_KEY_DOWN:
        keys['backward'] = True
        keys['brake'] = True
    elif key == GLUT_KEY_LEFT: keys['left'] = True
    elif key == GLUT_KEY_RIGHT: keys['right'] = True

def special_key_up_listener(key, x, y):
    if key == GLUT_KEY_UP: keys['forward'] = False
    elif key == GLUT_KEY_DOWN:
        keys['backward'] = False
        keys['brake'] = False
    elif key == GLUT_KEY_LEFT: keys['left'] = False
    elif key == GLUT_KEY_RIGHT: keys['right'] = False

def mouse_listener(button, state, x, y):
    if button == 3: camera.mouse_zoom(-1)
    elif button == 4: camera.mouse_zoom(1)

def motion_listener(x, y):
    global mouse_x, mouse_y
    dx = x - mouse_x
    dy = y - mouse_y
    camera.mouse_rotate(dx, dy)
    mouse_x, mouse_y = x, y

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D Parking Simulator - Final")

    glEnable(GL_DEPTH_TEST)
    glClearColor(0.1, 0.1, 0.2, 1)

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutSpecialUpFunc(special_key_up_listener)
    glutMouseFunc(mouse_listener)
    glutMotionFunc(motion_listener)

    reset_level()
    ui.state = "START" # Initialize state
    glutMainLoop()

if __name__ == "__main__":
    main()
