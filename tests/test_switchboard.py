import pytest

from app.switchboard import Switchboard, ActiveCall
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

def test_register_call_foreign_caller_local_receiver() -> None:
    switchboard = Switchboard()
    active_call = switchboard.register_call(
        "5,John Smith,+15551234567,6,Мария Иванова,+79991234567"
    )
    assert isinstance(active_call.caller, ForeignUser)
    assert isinstance(active_call.receiver, LocalUser)
    assert active_call.is_cross_border

def test_mixed_calls_counts() -> None:
    """Смешанные звонки"""
    switchboard = Switchboard()
    switchboard.register_call("1,А А,+71110000001,2,Б Б,+71110000002")
    switchboard.register_call("3,C C,+11110000003,4,D D,+11110000004")
    switchboard.register_call("5,Е Е,+71110000005,6,F F,+11110000006")
    switchboard.register_call("7,G G,+11110000007,8,З З,+71110000008")

    assert switchboard.get_active_calls_count() == 4
    assert switchboard.get_cross_border_calls_count() == 2

def test_validation_too_few_fields() -> None:
    """Строка с менее чем 6 полями - ValueError."""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+79990000000")

def test_validation_too_many_fields() -> None:
    """Строка с более чем 6 полями - ValueError."""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567,extra_field")

def test_validation_id_zero() -> None:
    """id равный нулю"""
    switchboard = Switchboard()
    call = switchboard.register_call(
        "0,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    assert call.caller.id == 0

def test_validation_id_negative() -> None:
    """Отрицательный id"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("-5,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")

def test_validation_id_not_a_number() -> None:
    """id содержит нечисловое значение - ValueError."""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("abc,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")

def test_validation_empty_caller_name() -> None:
    """Пустое имя звонящего - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,,+79990000000,2,John Smith,+15551234567")

def test_validation_empty_receiver_name() -> None:
    """Пустое имя получателя - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+79990000000,2,,+15551234567")
def test_validation_phone_without_plus() -> None:
    """Номер без '+' в начале - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,79990000000,2,John Smith,+15551234567")

def test_validation_phone_only_plus() -> None:
    """Номер, состоящий только из '+' - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+,2,John Smith,+15551234567")

def test_validation_phone_too_short() -> None:
    """Слишком короткий номер телефона - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+12345,2,John Smith,+15551234567")

def test_validation_phone_too_long() -> None:
    """Слишком длинный номер телефона - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+1234567890123456,2,John Smith,+15551234567")

def test_validation_phone_with_letters() -> None:
    """Буквы в номере телефона - ValueError"""
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call("1,Ivan Ivanov,+7999ABC0000,2,John Smith,+15551234567")

def test_validation_error_does_not_increment_counters() -> None:
    """Ошибка валидации не должна увеличивать счётчики звонков."""
    switchboard = Switchboard()
    switchboard.register_call("1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")

    with pytest.raises(ValueError):
        switchboard.register_call("bad_data")

    assert switchboard.get_active_calls_count() == 1
    assert switchboard.get_cross_border_calls_count() == 1