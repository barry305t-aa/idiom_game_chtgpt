
import os
import json
import random
import pandas as pd

from opencc import OpenCC


# =====================================
# 一、讀取成語資料庫
# =====================================

folder = os.path.dirname(
    os.path.abspath(__file__)
)

# 讀取 Excel
excel_path = os.path.join(
    folder,
    "dict_idioms_2020_20260929.xlsx"
)

data = pd.read_excel(excel_path)

idiom_set = set(
    data["成語"].dropna().astype(str).str.strip()
)


# 補充常見成語
extra_idioms = {
    "風和日麗",
    "風平浪靜",
    "行遍天下",
    "力大無窮"
}

idiom_set.update(extra_idioms)


# 讀取 JSON
json_path = os.path.join(
    folder,
    "idiom.json"
)

with open(
    json_path,
    "r",
    encoding="utf-8"
) as file:

    idiom_data = json.load(file)


# 簡體轉繁體
converter = OpenCC("s2t")

json_idioms = set()

for item in idiom_data:

    word = item.get("word", "").strip()

    if word:

        traditional_idiom = converter.convert(word)

        json_idioms.add(traditional_idiom)


# 合併成語資料庫
idiom_set.update(json_idioms)


print("成語資料庫載入完成！")
print("成語總數：", len(idiom_set))


# =====================================
# 二、找出符合接龍條件的成語
# =====================================

def find_next_idioms(word, used):

    candidates = []

    for idiom in idiom_set:

        if (
            idiom.startswith(word)
            and idiom not in used
        ):

            candidates.append(idiom)

    return candidates


# =====================================
# 三、玩家接龍
# =====================================

def player_turn(player_idiom, state):

    player_idiom = player_idiom.strip()

    # 檢查是否已經結束
    if state["game_over"]:

        return False

    # 檢查是否輸入成語
    if player_idiom == "":

        state["game_message"] = "請輸入成語！"

        return False

    # 檢查成語是否存在
    if player_idiom not in idiom_set:

        state["game_message"] = (
            "成語無效！資料庫中找不到。"
        )

        return False

    # 檢查是否重複使用
    if player_idiom in state["used_idioms"]:

        state["game_message"] = (
            "這個成語已經使用過了！"
        )

        return False

    # 檢查是否符合接龍規則
    if (
        state["next_word"] != ""
        and not player_idiom.startswith(
            state["next_word"]
        )
    ):

        state["game_over"] = True

        state["computer_wins"] += 1

        state["game_message"] = "接龍失敗！"

        state["game_result"] = "電腦獲勝！"

        return False

    # 記錄玩家使用的成語
    state["used_idioms"].add(player_idiom)

    state["idiom_history"].append(
        ("玩家", player_idiom)
    )

    # 更新下一個接龍字
    state["next_word"] = player_idiom[-1]

    state["game_message"] = (
        "玩家接的成語：" + player_idiom
    )

    return True


# =====================================
# 四、電腦接龍
# =====================================

def computer_turn(state):

    # 遊戲已經結束就不繼續
    if state["game_over"]:

        return None

    # 找出電腦可以使用的成語
    candidates = find_next_idioms(
        state["next_word"],
        state["used_idioms"]
    )

    # 如果找不到成語，玩家獲勝
    if len(candidates) == 0:

        state["game_over"] = True

        state["player_wins"] += 1

        state["game_message"] = (
            "電腦找不到可以接龍的成語！"
        )

        state["game_result"] = "恭喜玩家獲勝！"

        return None

    # 隨機選擇一個成語
    computer_idiom = random.choice(candidates)

    # 記錄已使用成語
    state["used_idioms"].add(computer_idiom)

    state["idiom_history"].append(
        ("電腦", computer_idiom)
    )

    # 更新下一個接龍字
    state["next_word"] = computer_idiom[-1]

    state["game_message"] = (
        "電腦接的成語：" + computer_idiom
    )

    return computer_idiom


# =====================================
# 五、玩家與電腦輪流接龍
# =====================================

def play_round(player_idiom, state):

    # 玩家先接龍
    result = player_turn(
        player_idiom,
        state
    )

    # 玩家接龍失敗，不讓電腦出招
    if result == False:

        return None

    # 如果遊戲已經結束，不讓電腦出招
    if state["game_over"]:

        return None

    # 電腦接龍
    computer_idiom = computer_turn(state)

    return computer_idiom


# =====================================
# 六、玩家認輸
# =====================================

def player_surrender(state):

    # 如果遊戲已經結束，不重複計算
    if state["game_over"]:

        return

    state["game_over"] = True

    state["computer_wins"] += 1

    state["game_message"] = "玩家認輸！"

    state["game_result"] = "電腦獲勝！"
