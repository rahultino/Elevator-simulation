import pygame
import threading
import time
import queue

WIDTH = 700
HEIGHT = 500
FLOORS = 4

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RTOS Elevator Simulator")

floor_height = HEIGHT // FLOORS

current_floor = 0
elevator_position = 0
direction = 1
door_progress = 0

requests = [False]*FLOORS
request_queue = queue.Queue()

tasks = {
"Button Task":"READY",
"Scheduler Task":"WAITING",
"Elevator Task":"WAITING",
"Door Task":"WAITING"
}

font = pygame.font.SysFont(None,24)
big_font = pygame.font.SysFont(None,40)

# ---------------- BUTTON TASK ----------------

def button_task(floor):

    tasks["Button Task"]="RUNNING"

    request_queue.put(floor)

    time.sleep(0.2)

    tasks["Button Task"]="READY"


# ---------------- SCHEDULER TASK ----------------

def scheduler_task():

    while True:

        if not request_queue.empty():

            tasks["Scheduler Task"]="RUNNING"

            floor=request_queue.get()

            requests[floor]=True

            time.sleep(0.2)

            tasks["Scheduler Task"]="WAITING"

        time.sleep(0.1)


# ---------------- DOOR TASK ----------------

def door_task():

    global door_progress

    tasks["Door Task"]="RUNNING"

    for i in range(20):
        door_progress=i
        time.sleep(0.03)

    time.sleep(1)

    for i in range(20):
        door_progress=20-i
        time.sleep(0.03)

    door_progress=0

    tasks["Door Task"]="WAITING"


# ---------------- ELEVATOR TASK ----------------

def elevator_task():

    global current_floor, direction, elevator_position

    while True:

        if requests[current_floor]:

            door_task()

            requests[current_floor]=False

        tasks["Elevator Task"]="RUNNING"

        target_floor=current_floor

        if direction==1:

            if any(requests[current_floor+1:]):
                target_floor=current_floor+1
            elif any(requests[:current_floor]):
                direction=-1

        else:

            if any(requests[:current_floor]):
                target_floor=current_floor-1
            elif any(requests[current_floor+1:]):
                direction=1

        # smooth motion
        while abs(elevator_position-target_floor) > 0.01:

            if elevator_position < target_floor:
                elevator_position += 0.02
            else:
                elevator_position -= 0.02

            time.sleep(0.02)

        current_floor=round(elevator_position)

        tasks["Elevator Task"]="WAITING"

        time.sleep(1)


# ---------------- START THREADS ----------------

threading.Thread(target=scheduler_task,daemon=True).start()
threading.Thread(target=elevator_task,daemon=True).start()


# ---------------- BUTTONS ----------------

buttons=[]

for i in range(FLOORS):

    rect=pygame.Rect(500,HEIGHT-(i+1)*floor_height+10,150,40)

    buttons.append((rect,i))


# ---------------- DRAW FUNCTION ----------------

def draw():

    screen.fill((30,30,30))

    # draw floors
    for i in range(FLOORS):

        y=HEIGHT-(i+1)*floor_height

        pygame.draw.line(screen,(200,200,200),(0,y),(300,y),2)

    # elevator position
    elevator_y=HEIGHT-(elevator_position+1)*floor_height

    elevator_x=100
    elevator_width=80

    # draw elevator
    pygame.draw.rect(screen,(200,120,50),(elevator_x,elevator_y+10,elevator_width,floor_height-20))

    # correct sliding doors
    center = elevator_x + elevator_width//2
    door_width = door_progress*2

    pygame.draw.rect(screen,(50,50,50),
        (center-door_width,elevator_y+10,door_width,floor_height-20))

    pygame.draw.rect(screen,(50,50,50),
        (center,elevator_y+10,door_width,floor_height-20))

    # floor indicator
    arrow="↑" if direction==1 else "↓"
    indicator=big_font.render(f"{arrow} {current_floor}",True,(255,255,255))
    screen.blit(indicator,(110,10))

    # draw buttons
    for rect,floor in buttons:

        color=(100,200,100)

        if requests[floor]:
            color=(255,100,100)

        pygame.draw.rect(screen,color,rect)

        txt=font.render(f"Floor {floor}",True,(0,0,0))

        screen.blit(txt,(rect.x+40,rect.y+10))

    # task monitor
    txt=font.render("RTOS TASK MONITOR",True,(255,255,255))
    screen.blit(txt,(350,40))

    y=80

    for task,state in tasks.items():

        txt=font.render(f"{task} : {state}",True,(255,255,255))

        screen.blit(txt,(350,y))

        y+=30


# ---------------- MAIN LOOP ----------------

running=True

while running:

    for event in pygame.event.get():

        if event.type==pygame.QUIT:
            running=False

        if event.type==pygame.MOUSEBUTTONDOWN:

            pos=pygame.mouse.get_pos()

            for rect,floor in buttons:

                if rect.collidepoint(pos):

                    button_task(floor)

    draw()

    pygame.display.update()