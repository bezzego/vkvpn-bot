from sqlalchemy import BigInteger, Numeric, Boolean, JSON, String, Integer, Text, TIMESTAMP, ARRAY, ForeignKey, text
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy.ext.mutable import MutableList
from datetime import datetime
from src.database.database import Base


class UsersOrm(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str] = mapped_column(Text, nullable=True)
    balance: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    test_sub: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    used_promo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    enter_start_text: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=text("now()"))

    info: Mapped[dict] = mapped_column(JSON)


class AdminsOrm(Base):
    __tablename__ = "admins"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=text("now()"))


class BannedOrm(Base):
    __tablename__ = "banned"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    ban_reason: Mapped[str] = mapped_column(Text, nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=text("now()"))


class TariffsOrm(Base):
    __tablename__ = "tariffs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    days: Mapped[int] = mapped_column(Integer, nullable=False)
    discount: Mapped[int] = mapped_column(Integer, nullable=True)


class PromoOrm(Base):
    __tablename__ = "promo"

    code: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    users_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    finish_time: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
    users: Mapped[list] = mapped_column(MutableList.as_mutable(ARRAY(BigInteger)), default=[])
    tariffs: Mapped[list] = mapped_column(MutableList.as_mutable(ARRAY(BigInteger)), default=[])


class ServersOrm(Base):
    __tablename__ = "servers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    host: Mapped[str] = mapped_column(String, nullable=False)
    login: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    max_users: Mapped[int] = mapped_column(Integer, nullable=False, default=20)
    is_test: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class KeysOrm(Base):
    __tablename__ = "keys"

    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.id'), nullable=False)
    server_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    key: Mapped[str] = mapped_column(String, nullable=False)
    device: Mapped[str] = mapped_column(String, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=True, default=True)
    alerted: Mapped[bool] = mapped_column(Boolean, nullable=True, default=False)
    start: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False)
    finish: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    is_test: Mapped[bool] = mapped_column(Boolean, nullable=False)


class TextSettingsOrm(Base):
    __tablename__ = "text_settings"

    iphone_video: Mapped[str] = mapped_column(Text, default="BAACAgIAAxkBAAOCZ5acW_rIbe0U5CnPJccDRXoxINcAAtdsAAKBr7hIkNFQUjRFl_Q2BA", nullable=True)
    iphone_url: Mapped[str] = mapped_column(Text, default="https://apps.apple.com/ru/app/streisand/id6450534064", nullable=True)

    android_video: Mapped[str] = mapped_column(Text, default="BAACAgIAAxkBAAOCZ5acW_rIbe0U5CnPJccDRXoxINcAAtdsAAKBr7hIkNFQUjRFl_Q2BA", nullable=True)
    android_url: Mapped[str] = mapped_column(Text, default="https://play.google.com/store/apps/details?id=com.v2ray.ang", nullable=True)

    macos_video: Mapped[str] = mapped_column(Text, default="BAACAgIAAxkBAAJYwWWXvpkxxgVJsLgjm9Km6s8YPQABKwAC4z4AArntwUilAdot2TtUQjQE", nullable=True)
    macos_url: Mapped[str] = mapped_column(Text, default="https://apps.apple.com/ru/app/streisand/id6450534064", nullable=True)

    windows_video: Mapped[str] = mapped_column(Text, default="BAACAgIAAxkBAAJZDmWZY4D2OTOynOdcIKdTqbFFqk5NAALfRAACjpHRSEZfmtGQIVMtNAQ", nullable=True)
    windows_url: Mapped[str] = mapped_column(Text, default="https://github.com/MatsuriDayo/nekoray/releases/download/3.26/nekoray-3.26-2023-12-09-windows64.zip", nullable=True)

    faq_list: Mapped[str] = mapped_column(MutableList.as_mutable(ARRAY(Text)), default=list)
    test_hours: Mapped[int] = mapped_column(Integer, default=48)
