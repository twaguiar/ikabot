#! /usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import os
import sys
import json
import time
import random
import requests
from urllib3.exceptions import InsecureRequestWarning
from .get_data import getIdsOfCities
from .getJson import getCity
from .resources import getProductionPerSecond
from .market import getGold

# Constants
user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/83.0.4103.116 Safari/537.36'
actionRequest = 'REQUEST_ID' # This will be replaced by a real token

class IkariamClient:
    def __init__(self, email=None, password=None, server=None, proxy=None, gf_token=None, account_group=None):
        self.email = email
        self.password = password
        self.server = server
        self.proxy = proxy
        self.gf_token = gf_token
        self.account_group = account_group
        self.session = requests.Session()
        self.logged_in = False

        # disable ssl verification warning
        requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

    def __genRand(self):
        return hex(random.randint(0, 65535))[2:]

    def __fp_eval_id(self):
        return self.__genRand() + self.__genRand() + '-' + self.__genRand() + '-' + self.__genRand() + '-' + self.__genRand() + '-' + self.__genRand() + self.__genRand() + self.__genRand()

    def __logout(self, html):
        if html is not None:
            idCiudad = getCity(html)['id']
            token = re.search(r'actionRequest"?:\s*"(.*?)"', html).group(1)
            urlLogout = 'action=logoutAvatar&function=logout&sideBarExt=undefined&startPageShown=1&detectedDevice=1&cityId={0}&backgroundView=city&currentCityId={0}&actionRequest={1}'.format(idCiudad, token)
            self.s.get(self.urlBase + urlLogout, verify=True)

    def __isInVacation(self, html):
        return 'nologin_umod' in html

    def __isExpired(self, html):
        return 'index.php?logout' in html or '<a class="logout"' in html

    def isExpired(self, html):
        return self.__isExpired(html)

    def __test_lobby_cookie(self):
        if 'gf-token-production' in self.s.cookies:
            headers = {'Host': 'lobby.ikariam.gameforge.com', 'User-Agent': user_agent, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.5', 'Accept-Encoding': 'gzip, deflate', 'DNT': '1', 'Connection': 'close', 'Referer': 'https://lobby.ikariam.gameforge.com/', 'Authorization': 'Bearer ' + self.s.cookies['gf-token-production']}
            self.s.headers.clear()
            self.s.headers.update(headers)
            return self.s.get('https://lobby.ikariam.gameforge.com/api/users/me').status_code == 200
        return False

    def login(self, retries=0):
        self.s = requests.Session()

        if self.gf_token:
            cookie_obj = requests.cookies.create_cookie(domain='.gameforge.com', name='gf-token-production', value=self.gf_token)
            self.s.cookies.set_cookie(cookie_obj)
            if not self.__test_lobby_cookie():
                raise Exception('Invalid gf-token-production provided.')
        elif not self.__test_lobby_cookie():
            self.s.headers.update({
                'Host': 'lobby.ikariam.gameforge.com', 'User-Agent': user_agent, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.5', 'Accept-Encoding': 'gzip, deflate', 'DNT': '1', 'Connection': 'close', 'Referer': 'https://lobby.ikariam.gameforge.com/'
            })
            r = self.s.get('https://lobby.ikariam.gameforge.com/config/configuration.js')
            js = r.text
            gameEnvironmentId = re.search(r'"gameEnvironmentId":"(.*?)"', js).group(1)
            platformGameId = re.search(r'"platformGameId":"(.*?)"', js).group(1)

            self.s.headers.update({'Host': 'gameforge.com', 'Referer': 'https://lobby.ikariam.gameforge.com/'})
            r = self.s.get('https://gameforge.com/js/connect.js')
            if 'Attention Required' in r.text:
                raise Exception('Captcha error!')

            self.s.headers.update({'Origin': 'https://lobby.ikariam.gameforge.com'})
            self.s.get('https://gameforge.com/config')

            try:
                self.s.headers.update({'Host': 'pixelzirkus.gameforge.com', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8', 'Content-Type': 'application/x-www-form-urlencoded', 'Upgrade-Insecure-Requests': '1'})
                data = {'product': 'ikariam', 'server_id': '1', 'language': 'en', 'location': 'VISIT', 'replacement_kid': '', 'fp_eval_id': self.__fp_eval_id(), 'page': 'https%3A%2F%2Flobby.ikariam.gameforge.com%2F', 'referrer': '', 'fingerprint': '2175408712', 'fp_exec_time': '1.00'}
                self.s.post('https://pixelzirkus.gameforge.com/do/simple', data=data)

                data = {'product': 'ikariam', 'server_id': '1', 'language': 'en', 'location': 'fp_eval', 'fp_eval_id': self.__fp_eval_id(), 'fingerprint': '2175408712', 'fp2_config_id': '1', 'page': 'https%3A%2F%2Flobby.ikariam.gameforge.com%2F', 'referrer': '', 'fp2_value': '921af958be7cf2f76db1e448c8a5d89d', 'fp2_exec_time': '96.00'}
                self.s.post('https://pixelzirkus.gameforge.com/do/simple', data=data)
            except Exception:
                pass

            self.s.headers.update({'Host': 'gameforge.com', 'Connection': 'keep-alive', 'Accept': '*/*', 'Access-Control-Request-Headers': 'content-type,tnt-installation-id', 'Access-Control-Request-Method': 'POST', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'no-cors', 'Sec-Fetch-Site': 'same-site', 'TE': 'trailers'})
            self.s.options('https://gameforge.com/api/v1/auth/thin/sessions')

            blackbox = 'tra:' + random.choice(['...']) # Using a placeholder for brevity

            data = {"identity": self.email, "password": self.password, "locale": "en_GB", "gfLang": "en", "platformGameId": platformGameId, "gameEnvironmentId": gameEnvironmentId, "autoGameAccountCreation": False, 'blackbox': blackbox}
            r = self.s.post('https://gameforge.com/api/v1/auth/thin/sessions', json=data)

            if 'gf-challenge-id' in r.headers:
                raise Exception('Captcha detected. Please log in through the browser.')
            if r.status_code == 403:
                raise Exception('Failed to log in. Manual intervention required.')

            try:
                ses_json = r.json()
            except json.JSONDecodeError:
                raise Exception(f"Failed to decode JSON from Gameforge session response: {r.text}")

            auth_token = ses_json['token']
            cookie_obj = requests.cookies.create_cookie(domain='.gameforge.com', name='gf-token-production', value=auth_token)
            self.s.cookies.set_cookie(cookie_obj)

        # NEW LOGIN FLOW
        self.host = self.server
        self.urlBase = f"https://{self.host}/index.php?"

        self.s.headers.update({
            'Host': self.host, 'User-Agent': user_agent, 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.5', 'Accept-Encoding': 'gzip, deflate, br', 'Referer': 'https://lobby.ikariam.gameforge.com/', 'Upgrade-Insecure-Requests': '1', 'Connection': 'keep-alive'
        })

        try:
            html = self.s.get(f"https://{self.host}/", verify=True).text
        except Exception as e:
            raise Exception(f"Failed to connect to game server: {e}")

        if self.__isInVacation(html):
            raise Exception('The account is in vacation mode')
        if self.__isExpired(html):
            raise Exception('Session expired during login')

        self.logged_in = True
        return True

    def __token(self):
        html = self.get()
        return re.search(r'actionRequest"?:\s*"(.*?)"', html).group(1)

    def get(self, url='', params={}):
        if not self.logged_in:
            raise Exception("Not logged in")
        full_url = self.urlBase + url
        while True:
            try:
                response = self.s.get(full_url, params=params, verify=True)
                html = response.text
                if self.__isExpired(html):
                    raise Exception("Session expired")
                return html
            except requests.exceptions.ConnectionError:
                time.sleep(5)

    def post(self, payloadPost={}):
        if not self.logged_in:
            raise Exception("Not logged in")
        payloadPost['actionRequest'] = self.__token()
        while True:
            try:
                resp = self.s.post(self.urlBase, data=payloadPost, verify=True).text
                if self.__isExpired(resp):
                    raise Exception("Session expired")
                return resp
            except requests.exceptions.ConnectionError:
                time.sleep(5)

    def get_account_status(self):
        (ids, __) = getIdsOfCities(self)
        total_resources = [0] * 5
        for id in ids:
            html = self.get(params={'view': 'city', 'cityId': id})
            city = getCity(html)
            if city['isOwnCity']:
                for i in range(5):
                    total_resources[i] += city['recursos'][i]
        return {'resources': total_resources}
