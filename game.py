import os
import json
import pandas as pd
from opencc import OpenCC

# 取得目前 game.py 所在的資料夾
folder = os.path.dirname(os.path.abspath(__file__))

# 讀取 Excel 成語資料
excel_path = os.path.join(
    folder,
    "dict_idioms_2020_20260929.xlsx"
)

data = pd.read_excel(excel_path)

# 建立 Excel 成語集合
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

# 將補充成語加入資料庫
idiom_set.update(extra_idioms)

# 讀取 JSON 成語資料
json_path = os.path.join(folder, "idiom.json")

with open(json_path, "r", encoding="utf-8") as file:
    idiom_data = json.load(file)

# 將 JSON 成語轉成繁體中文
converter = OpenCC("s2t")
json_idioms = set()

for item in idiom_data:
    word = item.get("word", "").strip()

    if word:
        traditional_idiom = converter.convert(word)
        json_idioms.add(traditional_idiom)

# 合併 JSON 成語
idiom_set.update(json_idioms)

print("成語資料庫載入完成！")
print("成語總數：", len(idiom_set))

# 記錄已經使用過的成語
used_idioms = set()
idiom_history = []

# 記錄下一個接龍所需的字
next_word = ""

# 記錄遊戲是否結束
game_over = False

# 記錄玩家勝場
player_wins = 0

# 記錄電腦勝場
computer_wins = 0

# 重新開始遊戲
def restart_game():
    global next_word, game_over

    used_idioms.clear()
    idiom_history.clear()

    next_word = ""
    game_over = False

    print("新的一局遊戲開始！")

# 找出符合接龍條件的成語
def find_next_idioms(word, used):
    candidates = []

    for idiom in idiom_set:
        if idiom.startswith(word) and idiom not in used:
            candidates.append(idiom)

    return candidates

# 測試電腦接龍搜尋功能
test_result = find_next_idioms("風", used_idioms)

# print("接龍字：風")
# print("找到的成語數量：", len(test_result))
# print("搜尋結果：", test_result[:10])

import random

# 電腦接龍
def computer_turn():
    global next_word, game_over
    global player_wins

    # 找出電腦可以使用的成語
    candidates = find_next_idioms(
        next_word,
        used_idioms
    )

    # 如果找不到成語，玩家獲勝
    if len(candidates) == 0:
        game_over = True
        player_wins += 1        
    
        print("電腦找不到可以接龍的成語！")
        print("恭喜玩家獲勝！")
        return

    # 隨機選擇一個成語
    computer_idiom = random.choice(candidates)

    # 記錄已使用的成語
    used_idioms.add(computer_idiom)
    idiom_history.append(("電腦", computer_idiom))

    # 更新下一個接龍字
    next_word = computer_idiom[-1]

    print("電腦接的成語：", computer_idiom)
    print("下一個接龍字：", next_word)
    
    return computer_idiom
    

# 玩家輸入成語
def player_turn(player_idiom):

    global next_word, game_over
    global computer_wins

    player_idiom = player_idiom.strip()

    # 檢查是否輸入成語
    if player_idiom == "":
        print("請輸入成語！")
        return False

    # 檢查成語是否存在
    if player_idiom not in idiom_set:
        print("成語無效！資料庫中找不到。")
        return False

    # 檢查是否重複使用
    if player_idiom in used_idioms:
        print("這個成語已經使用過了！")
        return False

    # 檢查是否符合接龍規則
    if next_word != "" and not player_idiom.startswith(next_word):

        game_over = True
        computer_wins += 1

        print("接龍失敗！")
        print("你輸掉本局！")
        return False

    # 記錄玩家使用的成語
    used_idioms.add(player_idiom)
    idiom_history.append(("玩家", player_idiom))

    # 更新下一個接龍字
    next_word = player_idiom[-1]
    

    print("玩家接的成語：", player_idiom)
    print("下一個接龍字：", next_word)
    
    return True
    
    # 測試玩家接龍
# next_word = ""
# player_turn("一毛不拔")

# 測試玩家接龍的回傳值
# used_idioms.clear()
# next_word = ""
# game_over = False

# result = player_turn("一毛不拔")

# print("玩家接龍是否成功：", result)

# 玩家與電腦輪流接龍
def play_round(player_idiom):
    
    print("已進入 play_round 函數！")

    # 玩家先接龍
    result = player_turn(player_idiom)

    # 如果玩家接龍失敗，就不讓電腦出招
    if result == False:
        return

    # 如果遊戲已經結束，就不讓電腦出招
    print("目前 game_over 的值：", game_over)
    
    if game_over:
        return

    # 電腦接龍
    computer_idiom = computer_turn()
    return computer_idiom
    
    # 測試玩家與電腦輪流接龍

# used_idioms.clear()
# next_word = ""
# game_over = False

#play_round("一毛不拔")