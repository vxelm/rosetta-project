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

    def next_position(self):
        """
        Devuelve la siguiente posicion de la combi
        
        1. Revisa la posicion actual
        2. Entienda la direction +1 o -1
        3. Si es la ultima posicion:
            direction *= -1
        4. Calcula la siguiente posicion
        5. Actualiza self.position y self.current_index
        """

        