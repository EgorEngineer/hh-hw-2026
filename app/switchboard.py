from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser

import re


LOCAL_PHONE_PREFIX = "+7"
_PHONE_RE = re.compile(r"^\+\d+$")
_NAME_RE = re.compile(r"^[\w\s'-]+$", re.UNICODE)


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self.active_calls_count: int = 0
        self.cross_border_calls_count: int = 0

    @staticmethod
    def validate_raw_call(raw_call: str) -> list[str]:
        if not isinstance(raw_call, str):
            raise ValueError("raw_call должен быть строкой.")
        fields = raw_call.split(",")
        if len(fields) != 6:
            raise ValueError(f"Ожидается ровно 6 полей, разделённых запятой. Передано: {len(fields)}.")
        return fields

    @staticmethod
    def validate_id(user_id: str) -> int:
        try:
            uid = int(user_id)
        except ValueError:
            raise ValueError(f"Некорректный id пользователя: '{user_id}'. Ожидается целое число.")
        if uid < 0:
            raise ValueError(f"id пользователя должен быть числом неотрицательным.Получено: {uid}.")
        return uid

    @staticmethod
    def validate_phone(phone: str) -> None:
        if not _PHONE_RE.match(phone) or len(phone) < 7 or len(phone) > 15:
            raise ValueError(f"Некорректный номер телефона: '{phone}'")

    @staticmethod
    def validate_name(name: str) -> None:
        if not name.strip():
            raise ValueError("Имя пользователя не может быть пустым.")
        if not _NAME_RE.match(name):
            raise ValueError(f"Некорректное имя пользователя: '{name}'. ")

    @staticmethod
    def create_user(user_id: str, name: str, phone_number: str) -> User:
        uid = Switchboard.validate_id(user_id)
        Switchboard.validate_name(name)
        Switchboard.validate_phone(phone_number)
        if phone_number.startswith(LOCAL_PHONE_PREFIX):
            return LocalUser(id=uid, fullname=name, phone=phone_number)
        return ForeignUser(id=uid, fullname=name, phone=phone_number)

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        fields = Switchboard.validate_raw_call(raw_call)
        caller_id, caller_name, caller_phone, receiver_id, receiver_name, receiver_phone = fields
        caller = Switchboard.create_user(caller_id,caller_name,caller_phone)
        reciever = Switchboard.create_user(receiver_id,receiver_name,receiver_phone)
        call = ActiveCall(caller,reciever)
        self._active_calls.append(call)

        self.active_calls_count += 1
        if call.is_cross_border:
            self.cross_border_calls_count += 1

        return call

    def get_active_calls_count(self) -> int:
        return self.active_calls_count

    def get_cross_border_calls_count(self) -> int:
        return self.cross_border_calls_count
