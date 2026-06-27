"""게임 진행 상태."""
from dataclasses import dataclass, field, asdict
from player import Player
from data import NPCS

@dataclass
class GameState:
    player: Player = field(default_factory=Player)
    active_quests: dict = field(default_factory=lambda: {"낯선 세계에서 살아남기": {"progress": 0}})
    completed_quests: list[str] = field(default_factory=list)
    npc_relations: dict = field(default_factory=lambda: {name: 0 for name in NPCS})
    unlocked_endings: list[str] = field(default_factory=list)
    flags: dict = field(default_factory=dict)
    game_over: bool = False

    def to_dict(self) -> dict:
        data = asdict(self)
        data["player"] = self.player.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "GameState":
        state = cls()
        state.player = Player.from_dict(data.get("player", {}))
        state.active_quests = data.get("active_quests", state.active_quests)
        state.completed_quests = data.get("completed_quests", [])
        state.npc_relations = data.get("npc_relations", state.npc_relations)
        state.unlocked_endings = data.get("unlocked_endings", [])
        state.flags = data.get("flags", {})
        state.game_over = False
        return state
