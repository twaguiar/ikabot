#! /usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import json

def getIdsOfCities(session, all=False):
    """Gets the user's cities
    Parameters
    ----------
    session : ikabot.web.session.Session
        Session object
    all : bool
        boolean indicating whether all cities should be returned, or only those that belong to the current user

    Returns
    -------
    (ids, cities) : tuple
        a tuple containing the a list of city IDs and a list of city objects
    """
    html = session.get()
    cities_cache = re.search(r'relatedCityData:\sJSON\.parse\(\'(.+?),\\"additionalInfo', html).group(1) + '}'
    cities_cache = cities_cache.replace('\\\\', '')
    cities_cache = cities_cache.replace('city_', '')
    cities_cache = json.loads(cities_cache, strict=False)

    ids_cache = [city_id for city_id in cities_cache]
    ids_cache = sorted(ids_cache)

    # {'coords': '[x:y] ', 'id': idCiudad, 'tradegood': '..', 'name': 'nomberCiudad', 'relationship': 'ownCity'|'occupiedCities'|..}
    if all is False:
        ids_own = [city_id for city_id in cities_cache if cities_cache[city_id]['relationship'] == 'ownCity']
        ids_other = [city_id for city_id in cities_cache if cities_cache[city_id]['relationship'] != 'ownCity']
        own_cities = cities_cache.copy()
        for id in ids_other:
            del own_cities[id]
        return ids_own, own_cities
    else:
        return ids_cache, cities_cache
