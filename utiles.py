import pygame as pg
#from math import *

def color_swap(image : pg.Surface, old_col, new_col):
    img_copy = pg.Surface(image.get_size())
    img_copy.fill(new_col)
    image.set_colorkey(old_col)
    img_copy.blit(image,(0, 0))
    return(img_copy)

def define_winners(Candidates, number_of_winners, return_best_score = False):
    Scores = []
    Winners = []
    for obj in Candidates:
        Scores.append(obj.score)
    if return_best_score:
        best_score = max(Scores)
    for _ in range(number_of_winners):
        winner_id = Scores.index(max(Scores))
        Scores.pop(winner_id)
        Winners.append(Candidates.pop(winner_id))
    if return_best_score:
        return(Winners, Candidates, best_score)
    else:
        return(Winners, Candidates)


class Track(pg.sprite.Sprite):
    def __init__(self, image):
        pg.sprite.Sprite.__init__(self)
        self.image = pg.image.load(image)
        self.image.set_colorkey((255, 255, 255))
        self.start = self.define_start()
        self.image.set_at(self.start, (255, 255, 255, 255))
        self.mask = pg.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
    
    def define_start(self):
        for x in  range(self.image.get_width()):
            for y in range(self.image.get_height()):
                if self.image.get_at((x, y)) == (255, 0, 0):
                    return(x, y)
        return(0, 0)