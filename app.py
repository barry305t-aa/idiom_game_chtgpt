from flask import Flask, request, render_template_string,redirect
import game

print("目前載入的 game.py：", game.__file__)

# 建立 Flask 網頁應用程式
app = Flask(__name__)

# 設定首頁
@app.route("/restart")
def restart():
    game.restart_game()
    return redirect("/")


@app.route("/play", methods=["POST"])
def play():
    player_idiom = request.form.get("idiom", "")

    computer_idiom =        game.play_round(player_idiom)
    used_list = list(game.used_idioms)
    history_list = game.idiom_history
    used_count = len(game.used_idioms)
    history_text = ""

    for i, item in enumerate(history_list):
        history_text += "<br>第 " + str(i + 1) + " 筆：" + item[0] + "－" + item[1] + "<hr>"

    return """
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>成語接龍紀錄</title>
<style>
    <div class="container">
    body {
        font-family: "Microsoft JhengHei", sans-serif;
        background-color: #f0f4f8;
        text-align: center;
        padding: 15px;
        line-height: 1.8;
        font-size: 18px;
    }
    h2 {
    color: #2c3e50;
    font-size: 26px;
}

    .container {
        background-color: white;
        max-width: 400px;
        margin: 30px auto;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    </div>
</style>   
</head>
<body>
""" + "<h2>成語接龍紀錄</h2>" + \
       history_text + \
       "<br><br>下一個接龍字：" + game.next_word + \
       "<br><br><strong>目前已使用成語數量：" + str(used_count) + "</strong>" + \
       "<br><br><a href='/'><button type='button'>返回遊戲首頁</button></a>" + \
       """
</body>
</html>
"""
@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="zh-Hant">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>成語接龍遊戲</title>

    <style>
        body {
            font-family: "Microsoft JhengHei", sans-serif;
            background-color: #f0f4f8;
            text-align: center;
            padding: 15px;
        }
        .container {
    background-color: white;
    max-width: 400px;
    margin: 30px auto;
    padding: 25px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

        h1 {
            color: #2c3e50;
            font-size: 28px;
        }
        input {
    width: 100%;
    max-width: 300px;
    padding: 12px;
    font-size: 18px;
    border: 1px solid #ccc;
    border-radius: 8px;
    box-sizing: border-box;
}

input:focus {
    outline: 2px solid #3498db;
    border-color: #3498db;
}
input::placeholder {
    color: #999;
    font-size: 16px;
}
button {
    padding: 15px 24px;
    font-size: 18px;
    border: none;
    border-radius: 8px;
    background-color: #3498db;
    color: white;
    cursor: pointer;
    margin: 8px;
}
button.restart {
    background-color: #e67e22;
}
button:hover {
    background-color: #2980b9;
}
button.restart:hover {
    background-color: #d35400;
}

@media (max-width: 600px) {
    body {
        padding: 10px;
    }

    .container {
        padding: 18px;
        margin: 15px auto;
    }
    h1 {
    font-size: 24px;
    }
    input {
    font-size: 16px;
}
    button {
    min-width: 150px;
}
    a {
    text-decoration: none;
}
}

    </style>
    </head>

    <body>
    <div class="container">
        <h1>成語接龍遊戲</h1>

        <p>請輸入成語：</p>

        

<form action="/play" method="POST">

    <input type="text"
           id="idiom"
           name="idiom"
           placeholder="請輸入四字成語">

    <button type="submit">送出成語</button>

</form>

<br>
<a href="/restart">
    <button type="button" class="restart">重新開始遊戲</button>
</a>

        <p>遊戲結果會顯示在這裡。</p>
    </div>
    </body>
    </html>
    """


# 啟動網頁伺服器
if __name__ == "__main__":
   app.run(debug=False, use_reloader=False)

