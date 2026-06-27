"""무협환생록 - Python 표준 라이브러리 콘솔 텍스트 RPG."""
from game_state import GameState
from save_load import save_game, load_game
from systems import (
    slow_print, show_status, show_help, show_quests, train, explore, move,
    show_bonds, show_endings, trigger_ending,
)

COMMANDS = {
    "1": "help", "도움말": "help", "help": "help",
    "2": "quest", "퀘스트": "quest", "quest": "quest",
    "3": "status", "상태": "status", "상태창": "status", "status": "status",
    "4": "train", "수련": "train", "train": "train",
    "5": "explore", "탐색": "explore", "explore": "explore",
    "6": "move", "이동": "move", "move": "move",
    "7": "bond", "인연": "bond", "bond": "bond",
    "8": "save", "저장": "save", "save": "save",
    "9": "load", "불러오기": "load", "load": "load",
    "10": "ending", "엔딩": "ending", "엔딩 도감": "ending", "ending": "ending",
    "0": "quit", "종료": "quit", "quit": "quit", "exit": "quit",
}


def prologue() -> None:
    slow_print("""
2080년대의 지구.
너는 지나치게 높은 지능을 타고났으나, 세상은 그것을 축복이라 부르지 않았다.
사람들은 네 말을 이해하지 못했고, 이해하지 못한 것은 곧 두려움이 되었다.
천재라 불리기보다 광인이라 손가락질받던 나날.
시기와 질투, 고립과 침묵 속에서 너는 밤의 도로를 홀로 걸었다.

그리고 한 줄기 헤드라이트.
차가운 충격.
끝났다고 생각한 순간, 너는 낯선 흙냄새 속에서 다시 눈을 떴다.

낡은 초가집, 삐걱이는 문, 먼 산의 운무.
너는 무림이라 불리는 세계의 산골 마을 근처에서 열 살 아이의 몸으로 환생했다.
전생의 머리는 선명하나, 몸은 약하고 단전은 비어 있다.
이제 너는 이 강호에서 살아남아야 한다.
""")
    input("아무 키나 입력하면 상태창이 열립니다. > ")


def main_menu(state: GameState) -> None:
    p = state.player
    print(f"""
==============================
무협환생록
==============================
현재 위치: {p.location}
나이: {p.age}세
경지: {p.realm}
명성: {p.fame}
업보: {p.karma}
==============================
1. 도움말
2. 퀘스트
3. 상태창
4. 수련
5. 탐색
6. 이동
7. 인연
8. 저장
9. 불러오기
10. 엔딩 도감
0. 게임 종료
""", end="")


def after_ending(state: GameState) -> GameState | None:
    while state.game_over:
        choice = input("새 게임을 시작하려면 '새게임', 종료하려면 '종료'를 입력하십시오. > ").strip()
        if choice in {"새게임", "new", "n"}:
            endings = list(state.unlocked_endings)
            new_state = GameState()
            new_state.unlocked_endings = endings
            return new_state
        if choice in {"종료", "quit", "0"}:
            save_game(state)
            print("엔딩 도감을 저장하고 강호를 떠납니다.")
            return None
        print("알 수 없는 입력입니다.")
    return state


def run() -> None:
    state = GameState()
    prologue()
    show_status(state)
    while True:
        main_menu(state)
        raw = input("입력 > ").strip().lower()
        command = COMMANDS.get(raw)
        if command is None:
            print("알아듣지 못한 명령입니다. '도움말' 또는 '1'을 입력해 보십시오.")
            continue
        if command == "help": show_help()
        elif command == "quest": show_quests(state)
        elif command == "status": show_status(state)
        elif command == "train": train(state)
        elif command == "explore": explore(state)
        elif command == "move": move(state)
        elif command == "bond": show_bonds(state)
        elif command == "save": save_game(state); print("savegame.json에 저장했습니다.")
        elif command == "load":
            loaded = load_game()
            if loaded is None:
                print("저장 파일이 없거나 읽을 수 없습니다.")
            else:
                state = loaded; print("저장된 운명을 불러왔습니다.")
        elif command == "ending": show_endings(state)
        elif command == "quit":
            confirm = input("정말 종료하시겠습니까? 저장하지 않은 진행은 사라집니다. (예/아니오) > ").strip()
            if confirm in {"예", "y", "yes"}:
                print("강호의 밤안개 속으로 사라집니다."); break
        if state.game_over:
            state = after_ending(state)
            if state is None:
                break
            prologue(); show_status(state)


if __name__ == "__main__":
    run()
