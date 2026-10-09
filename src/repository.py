LAST_COMBI_DATA = """
WITH fleet AS (
    SELECT c.id AS id_combi, w.id_route
    FROM combi c
    JOIN workday w ON w.id_combi = c.id
    WHERE w.fecha = CURRENT_DATE
),
latest_status AS (
    SELECT DISTINCT ON (id_combi) id_combi, status
    FROM combi_events
    WHERE timestamp::date = CURRENT_DATE
    ORDER BY id_combi, timestamp DESC
),
latest_position AS (
    SELECT DISTINCT ON (id_combi) id_combi,
        ST_Y(location) AS lat, ST_X(location) AS lng
    FROM telemetry
    ORDER BY id_combi, timestamp DESC
)
SELECT f.id_combi, f.id_route,
    COALESCE(ls.status, 'AT_BASE') AS status,
    lp.lat, lp.lng
FROM fleet f
LEFT JOIN latest_status ls ON ls.id_combi = f.id_combi
LEFT JOIN latest_position lp ON lp.id_combi = f.id_combi;
"""