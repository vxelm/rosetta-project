from scripts.seed_db import WAYPOINTS
from simulator import Combi

def main() -> None:
    combi = Combi(
        id_combi=0,
        position=WAYPOINTS[0],
        route_linestring=WAYPOINTS,
        route_polygon=[]
    )

    combi.emit()

if __name__ == '__main__':
    main()