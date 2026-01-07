import pygame as pg
#import numpy as np
from math import *
from utiles import *
from network import *
from parameters import *
from car import *

#Variables
level = START_TRACK_N
frame_counter = 1
Fallen_Warriors = []

#Track generation
TRACK = Track(TRACKS[level])
start_x, start_y = TRACK.start

#Screen & Clock 
WIDTH, HEIGHT = TRACK.image.get_size()
Screen = pg.display.set_mode((WIDTH, HEIGHT))
clock = pg.time.Clock()

#Population generation
for _ in range(POPULATION):
    Car(start_x, start_y, ACCELERATION, MAX_VELOCITY, START_ANGLE, CAR_COLOR)

while True:
#event handler

    for event in pg.event.get():
        if event.type == pg.QUIT:
            exit()
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_t:
                level += 1
                if level == len(TRACKS):
                    level = 0 
                TRACK.__init__(TRACKS[level])
                start_x, start_y = TRACK.start
                WIDTH, HEIGHT = TRACK.image.get_size()
                Screen = pg.display.set_mode((WIDTH, HEIGHT))

                frame_counter = 1
                for car in Fallen_Warriors:
                    Cars.add(car)
                Fallen_Warriors = []
                for car in Cars:
                    car.x = start_x
                    car.y = start_y
                    car.angle = START_ANGLE
                    car.velocity = 0
                    car.score = 0
                    car.rect.center = ((start_x, start_y))
                    car.image = car.orig_image


#rendering

    Screen.fill('white')
    Screen.blit(TRACK.image, (0,0))
    Cars.draw(Screen)

#Game Process

    #Cars update
    Cars.update(Screen, TRACK)

    #Collisions
    collisions = pg.sprite.spritecollide(TRACK, Cars, True, pg.sprite.collide_mask)
    if collisions:
        Fallen_Warriors += collisions

    #Round update
    if (len(Cars) <= MIN_POPULATION) or (frame_counter == FRAMES_FOR_RESET):
        Candidates = []
        Candidates += Cars
        Candidates += Fallen_Warriors
        Fallen_Warriors = []
        Cars.empty()
        Winners, Losers, best_score = define_winners(Candidates, NUMBER_OF_WINNERS, True)
        for winner in Winners:
            winner.add(Cars)
        for i in range(NUMBER_OF_WINNERS):
            for j in range(int(POPULATION / NUMBER_OF_WINNERS - 1)):
                loser = Losers.pop()
                loser.network.transit(Winners[i].network)
                loser.network.random_mutate(NUMBER_OF_MUTATING_NEURONS, NUMBER_OF_MUTATIONS, MUTATIVITY, CHANGE_RANGE)
                Cars.add(loser)
        for car in Cars:
            car.x = start_x
            car.y = start_y
            car.angle = START_ANGLE
            car.velocity = 0
            car.score = 0
            car.rect.center = ((start_x, start_y))
            car.image = car.orig_image
        if frame_counter == FRAMES_FOR_RESET:
            print('timeout:', best_score * DELTA_TIME)
        else:
            print('extinct:', best_score * DELTA_TIME)
        frame_counter = 0

#Fps & Display

    frame_counter += 1
    pg.display.update()
    clock.tick(FPS)