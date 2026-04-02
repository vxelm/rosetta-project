import random

class Combi():
    def __init__(self, 
                 id_combi: int, 
                 position: tuple[float, float], 
                 route_linestring: list[tuple[float, float]], 
                 route_polygon: list[tuple[float, float]]):
        
        self.id_combi = id_combi
        self.passengers = random.randint(0, 19)
        self.position = position
        self.route_linestring = route_linestring
        self.route_polygon = route_polygon