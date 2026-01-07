import pygame as pg
from math import *
from network import *
from utiles import *
from parameters import ROTATION_SPEED, CAR_WIDTH, CAR_LENGTH, INFO, DELTA_TIME, CHECK_AREA, SPACING, MIN_DISTANCE, MAX_DISTANCE, FOV, NUMBER_OF_RAYS, BETWEEN_RAY_ARG

class Car(pg.sprite.Sprite):
    def __init__(self, x, y, acceleration, max_velocity, angle = 0, color = (255, 0, 0)):
        pg.sprite.Sprite.__init__(self)
        #Locaton & etc
        self.x = x
        self.y = y
        self.acceleration = acceleration
        self.angle = angle
        self.velocity = 0
        self.max_velocity = max_velocity
        
        #Network
        self.network = Network(INFO, siqmoid, siqmoid_derivative)
        self.score = 0

        #Graphics & collisions
        self.orig_image = pg.transform.scale(color_swap(pg.image.load('Car.png'), (255, 0, 0), color), (CAR_LENGTH, CAR_WIDTH))
        self.orig_image.set_colorkey((255, 255, 255))
        self.image = pg.transform.rotate(self.orig_image, degrees(self.angle))
        self.rect = self.image.get_rect()
        self.rect.center = ((self.x, self.y))
        self.show_view = True
        self.add(Cars)

    def update(self, surf : pg.Surface, track : Track):
        self.move()
        data = self.get_data(track)
        answer = self.network.process(data[:, 0].flatten())
        if answer[0] > answer[1]:
            self.forward(answer[0])
        else:
            self.forward(answer[1])
        if answer[2] > answer[3]:
            self.rotate(answer[2])
        else:
            self.rotate(-answer[3])
        if self.show_view:
            for i in range(NUMBER_OF_RAYS):
                pg.draw.circle(surf, (255, 0, 0), (data[i, 1:3]), 2)

    def move(self):
        self.x += self.velocity * cos(self.angle) * DELTA_TIME
        self.y -= self.velocity * sin(self.angle) * DELTA_TIME
        self.score += self.velocity
        self.rect.center = ((self.x, self.y))

    def rotate(self,steering):
        self.angle += ROTATION_SPEED * steering * DELTA_TIME
        self.image = pg.transform.rotate(self.orig_image, degrees(self.angle))
        self.rect = self.image.get_rect()
        self.rect.center = ((self.x, self.y))

    def forward(self, power):
        if self.velocity < self.max_velocity:
            self.velocity += self.acceleration * power * DELTA_TIME

    def backward(self, power):
        if self.velocity > -self.max_velocity / 2:
            self.velocity -= self.acceleration * power * DELTA_TIME

    def get_data(self, track : Track):
        data_set = np.zeros([NUMBER_OF_RAYS, 3])
        ray = pg.Mask((CHECK_AREA, CHECK_AREA), True)
        for i in range(NUMBER_OF_RAYS):
            arg = self.angle + i * BETWEEN_RAY_ARG - FOV / 2
            distance = MIN_DISTANCE
            x_step = cos(arg) * SPACING
            y_step = -sin(arg) * SPACING
            x = self.x  + x_step * MIN_DISTANCE / SPACING
            y = self.y  + y_step * MIN_DISTANCE / SPACING
            while (distance < MAX_DISTANCE) and not track.mask.overlap(ray, (x, y)):
                distance += SPACING
                x += x_step
                y += y_step
            data_set[i] = np.array([distance / MAX_DISTANCE, x, y])
        return(data_set)

Cars = pg.sprite.Group()