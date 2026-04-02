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
        self.direction = 1
        self.current_index = route_linestring.index(position)

    def advance(self):
        """
        Devuelve la siguiente posicion de la combi
        
        1. Si el indice actual es la ultima posicion en la ruta o esta en la primera posicion y la direccion es negativa:
            direction *= -1
        2. Calcula la siguiente posicion
        3. Actualiza self.position y self.current_index
        """
        at_end = (self.current_index == len(self.route_linestring) -1)
        at_start = (self.current_index == 0)

        if (at_end and self.direction == 1) or (at_start and self.direction == -1):
            self.direction *= -1
    
        next_index = self.current_index + self.direction
        n_position = self.route_linestring[next_index]
        self.position = n_position
        self.current_index = next_index