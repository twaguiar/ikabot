#! /usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import json
from .getJson import getCity
from .get_data import getIdsOfCities

def getGold(session):
    """
    Parameters
    ----------
    session : ikabot.web.session.Session
    Returns
    -------
    gold : int
    """
    # Gold is global, so we can get it from any city
    city_id = getIdsOfCities(session)[0][0]
    url = 'view=finances&backgroundView=city&currentCityId={}&templateView=finances&ajax=1'.format(city_id)
    data = session.post(url)
    json_data = json.loads(data, strict=False)
    gold = json_data[0][1]['headerData']['gold']
    gold = gold.replace('.', '')
    gold = int(gold)
    return gold
