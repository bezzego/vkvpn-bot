import datetime
import json
import uuid
import requests
import asyncio
from src.database.crud.keys import get_all_keys, update_key, delete_key
from src.database.crud.servers import get_server_by_id
from src.logs import getLogger
from src.utils.utils import get_key_name_without_user_id, get_days_hours_by_ts
from src.utils.utils_async import send_notification_to_user

logger = getLogger(__name__)


class X3UI:
    def __init__(self, server):
        self.server = server
        self.ses = requests.Session()
        self.host = server.host
        self.login = server.login
        self.password = server.password
        self.data = {"username": self.login, "password": self.password}
        self.header = {"Accept": "application/json"}
        self.inbound_id = 1

    def auth(self):
        """Авторизация на сервисе"""
        try:
            response = self.ses.post(f"{self.host}/login", data=self.data).json()
            logger.debug(f"Auth status: {response}")
            return response

        except Exception as e:
            logger.error(f"Error auth to service servers: {e}", exc_info=True)

    def users_list(self):
        """Получение списка пользователей"""
        self.auth()
        resource = self.ses.get(f'{self.host}/panel/api/inbounds/list', json=self.data).json()
        return resource

    def create_key(self, key_name, days):
        """Создание ключа на сервере"""
        epoch = datetime.datetime.utcfromtimestamp(0)
        x_time = int((datetime.datetime.now() - epoch).total_seconds() * 1000.0)
        x_time += 86400000 * (days + 1) - 10800000
        data = {
            "id": self.inbound_id,
            "settings":
                "{\"clients\":"
                "[{\"id\":\"" + str(uuid.uuid1()) + "\","
                                                    "\"alterId\":90,\"email\":\"" + str(key_name) + "\","
                                                                                                    "\"limitIp\":1,\"totalGB\":0,"
                                                                                                    "\"expiryTime\":" + str(
                    x_time) + ",\"enable\":true,\"tgId\":\"" + str(key_name) + "\",\"subId\":\"\"}]}"
        }
        self.auth()
        response = self.ses.post(f'{self.host}/panel/api/inbounds/addClient', headers=self.header, json=data)
        logger.debug(response)
        return response

    def get_user_id(self, key_name):
        users = json.loads(self.users_list()['obj'][0]['settings'])
        logger.debug(users)
        for i in users["clients"]:
            if str(i['email']) == key_name:
                return i['id']

    def turn_off_user(self, key_name):
        """Выключение ключа на панели"""
        epoch = datetime.datetime.utcfromtimestamp(0)
        x_time = int((datetime.datetime.now() - epoch).total_seconds() * 1000.0)
        data = {
            "id": self.inbound_id,
            "settings":
                "{\"clients\":"
                "[{\"id\":\"" + self.get_user_id(key_name) + "\","
                                                             "\"alterId\":90,\"email\":\"" + str(key_name) + "\","
                                                                                                             "\"limitIp\":1,\"totalGB\":0,"
                                                                                                             "\"expiryTime\":" + str(
                    x_time) + ",\"enable\":false,\"tgId\":\"" + str(key_name) + "\",\"subId\":\"\"}]}"
        }
        self.auth()
        response = self.ses.post(f'{self.host}/panel/api/inbounds/updateClient/{self.get_user_id(key_name)}',
                                 headers=self.header, json=data)
        return response

    def turn_on_user(self, key_name, days):
        epoch = datetime.datetime.utcfromtimestamp(0)
        x_time = int((datetime.datetime.now() - epoch).total_seconds() * 1000.0)
        x_time += 86400000 * (days + 1) - 10800000
        data = {
            "id": self.inbound_id,
            "settings":
                "{\"clients\":"
                "[{\"id\":\"" + self.get_user_id(key_name) + "\","
                                                             "\"alterId\":90,\"email\":\"" + str(key_name) + "\","
                                                                                                             "\"limitIp\":1,\"totalGB\":0,"
                                                                                                             "\"expiryTime\":" + str(
                    x_time) + ",\"enable\":true,\"tgId\":\"" + str(key_name) + "\",\"subId\":\"\"}]}"
        }
        self.auth()
        response = self.ses.post(f'{self.host}/panel/api/inbounds/updateClient/{self.get_user_id(key_name)}',
                                 headers=self.header, json=data)
        return response

    def delete_user(self, key_name):
        """Удаление пользователя из панели"""
        self.auth()
        users = json.loads(self.users_list()['obj'][0]['settings'])
        for i in users["clients"]:
            if str(i['email']) == key_name:
                key_name = i['id']
        response = self.ses.post(
            f'{self.host}/panel/api/inbounds/{self.inbound_id}/delClient/{key_name}',
            headers=self.header, json=self.data)
        return response

    def get_key(self, key_name: str):
        """Получение ссылки ключа"""
        key_id = ''
        y = json.loads(self.users_list()['obj'][0]['settings'])
        for i in y["clients"]:
            if str(i['email']) == key_name:
                key_id = i["id"]
        x = json.loads(self.users_list()['obj'][0]['streamSettings'])
        tcp = x['network']
        reality = x['security']
        port = self.users_list()['obj'][0]['port']
        ip = self.host.replace('http://', '').replace('https://', '')
        ip = ip[:ip.find(':')]
        pbk = json.loads(self.users_list()['obj'][0]['streamSettings'])['realitySettings']['settings']['publicKey']
        sni = json.loads(self.users_list()['obj'][0]['streamSettings'])['realitySettings']['serverNames'][0]
        sid = json.loads(self.users_list()['obj'][0]['streamSettings'])['realitySettings']['shortIds'][0]
        val = f"vless://{key_id}@{ip}:{port}?type={tcp}&security={reality}&fp=chrome&pbk={pbk}&sni={sni}&sid={sid}&spx=%2F#vkvpn-{key_name}"
        return val

    def is_active(self, key_name: str):
        """Проверка active статуса ключа"""
        dict_x = {}
        epoch = datetime.datetime.utcfromtimestamp(0)
        x_time = int((datetime.datetime.now() - epoch).total_seconds() * 1000.0)
        y = json.loads(self.users_list()['obj'][0]['settings'])
        for i in y["clients"]:
            if str(i['email']) == key_name:
                print(i)
                if i['enable'] and i['expiryTime'] > x_time:
                    dict_x['activ'] = 'Активен'
                    ts = i['expiryTime']
                    ts /= 1000
                    ts += 10800
                    dict_x['time'] = datetime.datetime.utcfromtimestamp(ts).strftime('%d-%m-%Y %H:%M') + ' МСК'
                    return dict_x
                else:
                    dict_x['activ'] = 'Не Активен'
                    ts = i['expiryTime']
                    ts /= 1000
                    ts += 10800
                    dict_x['time'] = datetime.datetime.utcfromtimestamp(ts).strftime('%d-%m-%Y %H:%M') + ' МСК'
                    return dict_x
        else:
            dict_x['activ'] = 'Не зарегистрирован'
            dict_x['time'] = '-'
        return dict_x


async def keys_control_task(bot):
    """Фоновая задача для контроля сроков действия ключей."""
    await asyncio.sleep(20)
    while True:
        now = datetime.datetime.now()
        keys = await get_all_keys()
        for key in keys:
            try:
                if key.finish >= now:
                    ts = (key.finish - datetime.datetime.now()).total_seconds()
                    days, hours, minutes = get_days_hours_by_ts(ts)
                    hours += days * 60
                    if 1 <= hours <= 24:
                        if not key.alerted:
                            text_test = f"⚠️ Тестовый ключа 🔑{get_key_name_without_user_id(key)} будет отключен через 24 часа, оформите подписку для получения нового ключа"
                            text_not_test = f"⚠️ Срок действия ключа 🔑{get_key_name_without_user_id(key)} истекает через 24 часа, продлите оплату, иначе ключ будет удален"
                            text = text_test if key.is_test else text_not_test
                            await send_notification_to_user(bot, key.user_id, text)
                            key.alerted = True
                            await update_key(key)

                            logger.debug(f"Key get alert: {key}")

                    elif hours == 0:
                        if key.active:
                            text_test = f"⚠️ Тестовый ключ 🔑{get_key_name_without_user_id(key)} был выключен, оформите подписку для получения нового ключа"
                            text_not_test = f"⚠️ Ключ 🔑{get_key_name_without_user_id(key)} был выключен, у вас есть 24 часа, чтобы продлить оплату, иначе ключ будет удален"
                            text = text_test if key.is_test else text_not_test
                            await send_notification_to_user(bot, key.user_id, text)
                            server = await get_server_by_id(key.server_id)
                            x3_class = X3UI(server)
                            x3_class.turn_off_user(key.name)
                            key.active = False
                            await update_key(key)

                            logger.debug(f"Ket turn_off: {key}")
                            logger.info(f"Ключ выключен из-за просроченного срока: {key}")

                else:
                    ts = (datetime.datetime.now() - key.finish).total_seconds()
                    days, hours, minutes = get_days_hours_by_ts(ts)
                    hours += days * 60
                    if hours >= 24:
                        text = f"⚠️ Ключ 🔑{get_key_name_without_user_id(key)} удален из-за неуплаты"
                        await send_notification_to_user(bot, key.user_id, text)
                        server = await get_server_by_id(key.server_id)
                        x3_class = X3UI(server)
                        if key.active:
                            x3_class.turn_off_user(key.name)

                        x3_class.delete_user(key.name)
                        await delete_key(key)

                        logger.debug(f"Key deleted: {key}")
                        logger.info(f"Ключ удален ключ из-за просроченного срока: {key}")
                        continue
            except Exception as e:
                logger.error(e, exc_info=True)

        await asyncio.sleep(60)

