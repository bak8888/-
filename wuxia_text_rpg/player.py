"""플레이어 데이터 모델."""
from dataclasses import dataclass, field, asdict

@dataclass
class Player:
    name: str = "이름 없는 아이"
    age: int = 10
    origin: str = "2080년대 미래 지구에서 환생"
    location: str = "산골 마을"
    hp: int = 30
    energy: int = 20
    inner_power: int = 0
    intelligence: int = 99
    willpower: int = 85
    physique: int = 8
    agility: int = 12
    luck: int = 50
    fame: int = 0
    infamy: int = 0
    karma: int = 0
    grudge: int = 0
    money: int = 0
    fatigue: int = 0
    realm: str = "무공 없음"
    martial_arts: list[str] = field(default_factory=list)
    inventory: list[str] = field(default_factory=lambda: ["낡은 옷", "나무 밥그릇"])

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Player":
        base = cls()
        for key, value in data.items():
            if hasattr(base, key):
                setattr(base, key, value)
        return base
