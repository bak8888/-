"""무협환생록의 주요 시스템 함수."""
import random
from data import ENDING_LIST, LOCATIONS, QUESTS, NPCS

ENDINGS = {code: {"title": title, "text": text} for code, title, text in ENDING_LIST}


def slow_print(text: str) -> None:
    """DOS풍 한 줄 출력. 실제 지연은 빠른 플레이를 위해 생략했다."""
    for line in text.splitlines():
        print(line)


def change_line(changes: dict) -> None:
    if not changes:
        return
    print("\n[능력치 변화]")
    for key, value in changes.items():
        sign = "+" if value >= 0 else ""
        print(f"{key} {sign}{value}")


def show_status(state) -> None:
    p = state.player
    print("\n========== 상태창 ==========")
    print(f"이름: {p.name} | 나이: {p.age}세 | 출신: {p.origin}")
    print(f"현재 위치: {p.location} | 경지: {p.realm}")
    print(f"체력 {p.hp} / 기력 {p.energy} / 피로도 {p.fatigue}")
    print(f"내공 {p.inner_power} / 지능 {p.intelligence} / 정신력 {p.willpower}")
    print(f"근골 {p.physique} / 민첩 {p.agility} / 운 {p.luck}")
    print(f"명성 {p.fame} / 악명 {p.infamy} / 업보 {p.karma} / 은원 {p.grudge} / 돈 {p.money}문")
    print("익힌 무공:", ", ".join(p.martial_arts) if p.martial_arts else "없음")
    print("소지품:", ", ".join(p.inventory) if p.inventory else "없음")
    print("진행 중인 퀘스트:", ", ".join(state.active_quests) if state.active_quests else "없음")
    print("완료한 퀘스트:", ", ".join(state.completed_quests) if state.completed_quests else "없음")
    print("해금한 엔딩:", len(state.unlocked_endings), "개")
    print("============================")


def show_help() -> None:
    print("""
========== 도움말 ==========
숫자 또는 명령어를 입력해 진행한다.
1/도움말/help     : 명령어 설명
2/퀘스트/quest    : 퀘스트 목록
3/상태/status     : 상태창
4/수련/train      : 몸과 내공을 단련
5/탐색/explore    : 현재 위치의 사건 확인
6/이동/move       : 다른 장소로 이동
7/인연/bond       : NPC 관계 확인 및 대화
8/저장/save       : savegame.json 저장
9/불러오기/load   : 저장 파일 불러오기
10/엔딩/ending    : 엔딩 도감
0/종료/quit       : 게임 종료
============================
""")


def show_quests(state) -> None:
    print("\n========== 퀘스트 ==========")
    for name, meta in state.active_quests.items():
        q = QUESTS.get(name, {})
        print(f"[진행] {name} - {q.get('desc', '')}")
        print(f"       힌트: {q.get('hint', '스스로 길을 찾아라.')} / 진행도 {meta.get('progress', 0)}")
    for name in state.completed_quests:
        print(f"[완료] {name}")
    print("============================")


def train(state):
    p = state.player
    if p.hp <= 5 or p.fatigue >= 80:
        return trigger_ending(state, "002")
    gain = 2 if p.intelligence >= 90 else 1
    p.hp += 1; p.energy += 1; p.physique += 1; p.agility += 1; p.inner_power += gain; p.fatigue += 10
    slow_print("\n너는 새벽 찬 이슬 속에서 호흡을 고르고, 어린 뼈에 무리한 자세를 새긴다.")
    change_line({"체력": 1, "기력": 1, "근골": 1, "민첩": 1, "내공": gain, "피로도": 10})
    if p.inner_power >= 1 and "초식 없는 호흡법" not in p.martial_arts:
        p.martial_arts.append("초식 없는 호흡법"); p.realm = "입문 전야"
        slow_print("\n[깨달음] 전생의 계산이 호흡의 결을 붙잡았다. 작은 내기가 단전에 고인다.")
        trigger_ending(state, "019", end_game=False)
    if p.inner_power >= 10 and p.physique >= 13:
        trigger_ending(state, "010")
    update_quests(state)


def explore(state):
    p = state.player
    p.fatigue += 5
    state.flags["explore_count"] = state.flags.get("explore_count", 0) + 1
    events = ["herb", "ronin", "manual", "bandit", "hermit", "village"]
    event = random.choice(events)
    if p.location == "폐허 사당": event = random.choice(["manual", "hermit", "ronin"])
    if event == "herb":
        slow_print("\n[새로운 단서] 산비탈에서 푸른 맥이 도는 약초를 발견했다.")
        p.inventory.append("청맥초"); p.money += 2; state.npc_relations["약초꾼 소녀"] += 2
        change_line({"돈": 2, "약초꾼 소녀 호감도": 2, "피로도": 5})
        if state.npc_relations["약초꾼 소녀"] >= 5: trigger_ending(state, "004")
    elif event == "ronin":
        slow_print("\n떠돌이 낭인이 빗속에서 검자루를 쥔 채 쓰러져 있다. 너는 상처를 묶어 주었다.")
        state.npc_relations["떠돌이 낭인"] += 3; p.fame += 1
        if "낭인의 검흔" not in state.active_quests and "낭인의 검흔" not in state.completed_quests:
            state.active_quests["낭인의 검흔"] = {"progress": 0}
        change_line({"명성": 1, "떠돌이 낭인 호감도": 3, "피로도": 5})
        if state.npc_relations["떠돌이 낭인"] >= 6 and p.inner_power >= 3: trigger_ending(state, "006")
    elif event == "manual":
        slow_print("\n[새로운 단서] 폐허의 벽 틈에서 불완전한 비급 조각이 나온다.")
        p.inventory.append("찢어진 비급 조각"); p.inner_power += 1; state.flags["secret_seen"] = True
        change_line({"내공": 1, "피로도": 5})
        if p.location == "폐허 사당": trigger_ending(state, "005", end_game=False)
    elif event == "bandit":
        slow_print("\n도적 둘이 낡은 칼을 들고 길을 막는다.")
        if p.hp + p.agility + p.inner_power < 45:
            trigger_ending(state, "003")
        else:
            p.fame += 3; p.money += 5; state.flags["village_saved"] = True
            change_line({"명성": 3, "돈": 5, "피로도": 5})
            trigger_ending(state, "007", end_game=False)
    elif event == "hermit":
        slow_print("\n웃는지 우는지 모를 은거기인의 흔적이 바위 위에 남아 있다.")
        p.willpower += 1; state.flags["hermit_mark"] = True
        change_line({"정신력": 1, "피로도": 5})
        if p.intelligence >= 99 and p.willpower >= 90: trigger_ending(state, "015")
    else:
        slow_print("\n마을 아이 하나가 우물에 빠질 뻔했다. 너는 계산보다 먼저 손을 뻗었다.")
        p.fame += 2; state.npc_relations["초가집 노인"] += 2
        change_line({"명성": 2, "초가집 노인 호감도": 2, "피로도": 5})
    update_quests(state)
    check_special_endings(state)


def move(state) -> None:
    p = state.player
    current = LOCATIONS[p.location]
    available = []
    for name, info in LOCATIONS.items():
        if name in current["neighbors"] and (info["unlock"] is None or state.flags.get(info["unlock"])):
            available.append(name)
    print("\n이동 가능한 장소:")
    for i, name in enumerate(available, 1):
        print(f"{i}. {name} - {LOCATIONS[name]['desc']}")
    choice = input("이동할 곳 > ").strip()
    try:
        dest = available[int(choice) - 1]
    except (ValueError, IndexError):
        print("그 길은 아직 보이지 않는다."); return
    p.location = dest; p.fatigue = max(0, p.fatigue - 5)
    print(f"\n너는 {dest}(으)로 향했다.")
    if dest == "정파 문파": trigger_ending(state, "011")
    if dest == "사파 흑시" and p.fame < 3: trigger_ending(state, "012")
    if dest == "마교 변방": trigger_ending(state, "013")


def show_bonds(state) -> None:
    print("\n========== 인연 ==========")
    for name, desc in NPCS.items():
        print(f"{name}: 호감도 {state.npc_relations.get(name, 0)} - {desc}")
    choice = input("대화할 인물 이름(엔터: 돌아가기) > ").strip()
    if choice in state.npc_relations:
        state.npc_relations[choice] += 1
        print(f"{choice}와 짧은 이야기를 나누었다. 호감도 +1")
        if choice == "초가집 노인" and state.npc_relations[choice] >= 4:
            state.flags["강호행 허가"] = True; print("[해금] 강호 객잔으로 향하는 길을 들었다.")
    elif choice:
        print("그런 인연은 아직 없다.")


def show_endings(state) -> None:
    print("\n========== 엔딩 도감 ==========")
    for code, data in ENDINGS.items():
        mark = "해금" if code in state.unlocked_endings else "미해금"
        title = data["title"] if code in state.unlocked_endings else "????"
        print(f"엔딩 {code}: {title} [{mark}]")
    print("================================")


def trigger_ending(state, code: str, end_game: bool = True) -> None:
    data = ENDINGS[code]
    if code not in state.unlocked_endings:
        state.unlocked_endings.append(code)
    print(f"\n========== 엔딩 {code}: {data['title']} ==========")
    print(data["text"])
    print("====================================")
    if end_game:
        state.game_over = True


def update_quests(state) -> None:
    p = state.player
    if "낯선 세계에서 살아남기" in state.active_quests:
        state.active_quests["낯선 세계에서 살아남기"]["progress"] = state.flags.get("explore_count", 0)
        if state.flags.get("explore_count", 0) >= 3 and p.hp >= 35:
            complete_quest(state, "낯선 세계에서 살아남기")
            state.active_quests.setdefault("강호로 향하는 길", {"progress": 0})
    if "낭인의 검흔" in state.active_quests and p.location == "폐허 사당" and p.inner_power >= 3:
        complete_quest(state, "낭인의 검흔")
        p.martial_arts.append("무명낭인 검결"); state.flags["정파 추천장"] = True
    if "강호로 향하는 길" in state.active_quests and p.fame >= 5 and p.money >= 5:
        complete_quest(state, "강호로 향하는 길"); state.flags["강호행 허가"] = True; state.flags["도시 소문"] = True


def complete_quest(state, name: str) -> None:
    state.active_quests.pop(name, None)
    if name not in state.completed_quests:
        state.completed_quests.append(name)
    print(f"\n[퀘스트 완료] {name}")


def check_special_endings(state) -> None:
    p = state.player
    if p.karma >= 10: trigger_ending(state, "008")
    if p.willpower <= 20: trigger_ending(state, "009")
    if p.intelligence >= 99 and state.flags.get("explore_count", 0) >= 5: trigger_ending(state, "017", end_game=False)
    if p.karma >= 5 and p.fame <= 0: trigger_ending(state, "018")
    if p.fame >= 4 and state.flags.get("village_saved"): state.flags["황실 관심"] = True; trigger_ending(state, "014", end_game=False)
