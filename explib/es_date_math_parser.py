from typing import Any, Optional
import json
from json import JSONDecodeError
import datetime as dt


def json_deserialize(value: Any) -> Any:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except (TypeError, JSONDecodeError):
            return value
    return value


class ESDateMathParser:
    def __init__(self, format: Optional[str] = None) -> None:
        self._format = format

    def parse(self, expr: str, roundup_property: bool = False, timezone: Optional[dt.timezone] = None) -> dt.datetime:
        if expr.startswith("now"):
            time = dt.datetime.now(timezone if timezone else dt.timezone.utc)
            math_string = expr.removeprefix("now")
            return self._parse_math(math_string, time, roundup_property, timezone)
        try:
            return dt.datetime.fromisoformat(expr.replace('Z', '+00:00')).astimezone(timezone or dt.timezone.utc)
        except ValueError:
            raise ValueError(f"Invalid date math expression or datetime format: {expr}")

    def _parse_math(
        self, math_string: str, time: dt.datetime, roundup_property: bool, timezone: Optional[dt.timezone]
    ) -> dt.datetime:
        _datetime = time.astimezone(timezone if timezone else dt.timezone.utc)
        iterchar = iter(math_string)
        while (char := next(iterchar, None)) is not None:
            round = False
            sign = 1
            if char == "/":
                round = True
            elif char == "+":
                sign = 1
            elif char == "-":
                sign = -1
            else:
                raise ValueError(f"Operator not supported for date math [{math_string}]")
            if (char := next(iterchar, None)) is None:
                raise ValueError(f"Truncated date math [{math_string}]")
            if not char.isdigit():
                value = 1
            else:
                value_chars = [char]
                while (char := next(iterchar, None)) is not None and char.isdigit():
                    value_chars.append(char)
                value = int("".join(value_chars))
            if round and value != 1:
                raise ValueError(f"Rounding `/` can only be used on single unit types [{math_string}]")
            if char is None:
                raise ValueError(f"Truncated date math [{math_string}]")
            if char == "y":
                if round:
                    _datetime = self._datetime_plus(_datetime, years=1 if roundup_property else 0).replace(
                        month=1, day=1, hour=0, minute=0, second=0, microsecond=0
                    )
                else:
                    _datetime = self._datetime_plus(_datetime, years=sign * value)
            elif char == "M":
                if round:
                    _datetime = self._datetime_plus(_datetime, months=1 if roundup_property else 0).replace(
                        day=1, hour=0, minute=0, second=0, microsecond=0
                    )
                else:
                    _datetime = self._datetime_plus(_datetime, months=sign * value)
            elif char == "w":
                if round:
                    _datetime = self._datetime_plus(_datetime, days=-_datetime.weekday()).replace(
                        hour=0, minute=0, second=0, microsecond=0
                    )
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, weeks=1)
                else:
                    _datetime = self._datetime_plus(_datetime, weeks=sign * value)
            elif char == "d":
                if round:
                    _datetime = _datetime.replace(hour=0, minute=0, second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, days=1)
                else:
                    _datetime = self._datetime_plus(_datetime, days=sign * value)
            elif char in ("h", "H"):
                if round:
                    _datetime = _datetime.replace(minute=0, second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, hours=1)
                else:
                    _datetime = self._datetime_plus(_datetime, hours=sign * value)
            elif char == "m":
                if round:
                    _datetime = _datetime.replace(second=0, microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, minutes=1)
                else:
                    _datetime = self._datetime_plus(_datetime, minutes=sign * value)
            elif char == "s":
                if round:
                    _datetime = _datetime.replace(microsecond=0)
                    if roundup_property:
                        _datetime = self._datetime_plus(_datetime, seconds=1)
                else:
                    _datetime = self._datetime_plus(_datetime, seconds=sign * value)
            else:
                raise ValueError(f"Unit [{char}] not supported for date math [{math_string}]")
            if round and roundup_property:
                _datetime -= dt.timedelta(milliseconds=1)
        return _datetime

    @staticmethod
    def _datetime_plus(
        time: dt.datetime,
        *,
        years: int = 0,
        months: int = 0,
        weeks: int = 0,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
        microseconds: int = 0,
    ) -> dt.datetime:
        # 修复月份计算逻辑
        if months != 0:
            total_months = time.month + months - 1
            year_carry, month = divmod(total_months, 12)
            new_year = time.year + years + year_carry
            new_month = month + 1
            new_day = min(time.day, ESDateMathParser._max_day(new_month, new_year))
            time = time.replace(year=new_year, month=new_month, day=new_day)
        else:
            time = time.replace(year=time.year + years)

        time += dt.timedelta(
            weeks=weeks, days=days, hours=hours, minutes=minutes, seconds=seconds, microseconds=microseconds
        )
        return time

    @staticmethod
    def _max_day(month: int, year: int) -> int:
        if month in (1, 3, 5, 7, 8, 10, 12):
            return 31
        elif month != 2:
            return 30
        else:
            return 29 if year % 4 == 0 and year % 100 != 0 or year % 400 == 0 else 28
