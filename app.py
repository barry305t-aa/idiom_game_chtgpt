
import os
import uuid

from flask import (
    Flask,
    request,
    render_template_string,
    redirect,
    session,
    g,
    send_from_directory
)

from flask_session import Session
from flask_sqlalchemy import SQLAlchemy

import game


# 顯示目前載入的 game.py 路徑
print("目前載入的 game.py：", game.__file__)


# =====================================
# 一、建立 Flask 網頁應用程式
# =====================================

app = Flask(__name__)

# 設定 Neon PostgreSQL 資料庫
database_url = os.environ.get("DATABASE_URL")
print("是否讀取到 DATABASE_URL：", database_url is not None)

if not database_url:
    raise RuntimeError("尚未設定 DATABASE_URL")

# 調整 PostgreSQL 連線格式
if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql+psycopg2://",
        1
    )

elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =====================================
# 二、設定 Flask-Session
# =====================================

app.config["SESSION_TYPE"] = "sqlalchemy"

app.config["SESSION_SQLALCHEMY"] = db

app.config["SESSION_SQLALCHEMY_TABLE"] = "flask_sessions"

app.config["SESSION_PERMANENT"] = True

app.config["SESSION_USE_SIGNER"] = True

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "idioms-game-secret-key"
)

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get(
        "SESSION_COOKIE_SECURE",
        "false"
    ).lower() == "true"
)

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

Session(app)


# =====================================
# 三、建立玩家累計成績資料表
# =====================================

class Player(db.Model):

    player_id = db.Column(
        db.String(100),
        primary_key=True
    )

    player_wins = db.Column(
        db.Integer,
        default=0
    )

    computer_wins = db.Column(
        db.Integer,
        default=0
    )

    total_games = db.Column(
        db.Integer,
        default=0
    )


# 建立資料庫資料表
with app.app_context():
    db.create_all()


# =====================================
# 四、辨識目前玩家
# =====================================

@app.before_request
def identify_player():

    player_id = request.cookies.get("player_id")

    if not player_id:

        player_id = str(uuid.uuid4())

    g.player_id = player_id


# =====================================
# 五、讀取玩家累計成績
# =====================================

@app.before_request
def load_player():

    player = db.session.get(
        Player,
        g.player_id
    )

    if player is None:

        player = Player(
            player_id=g.player_id
        )

        db.session.add(player)

        db.session.commit()

    g.player = player

    # 將舊有勝場資料補入總遊戲局數
    if player.total_games == 0:

        old_total = (
            session.get("player_wins", 0)
            + session.get("computer_wins", 0)
        )

        if old_total > 0:

            player.total_games = old_total

            db.session.commit()


# =====================================
# 六、保存玩家識別碼
# =====================================

@app.after_request
def save_player_id(response):

    if not request.cookies.get("player_id"):

        response.set_cookie(
            "player_id",
            g.player_id,
            max_age=365 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
            secure=app.config["SESSION_COOKIE_SECURE"]
        )

    return response


# =====================================
# 七、初始化本局遊戲資料
# =====================================

def init_game_session():

    if "used_idioms" not in session:
        session["used_idioms"] = []

    if "idiom_history" not in session:
        session["idiom_history"] = []

    if "next_word" not in session:
        session["next_word"] = ""

    if "game_over" not in session:
        session["game_over"] = False

    if "game_message" not in session:
        session["game_message"] = ""

    if "game_result" not in session:
        session["game_result"] = ""

    # 從資料庫讀取累計勝場
    if "player_wins" not in session:

        session["player_wins"] = (
            g.player.player_wins
        )

    if "computer_wins" not in session:

        session["computer_wins"] = (
            g.player.computer_wins
        )


# =====================================
# 八、取得目前遊戲狀態
# =====================================

def get_game_state():

    return {

        "used_idioms": set(
            session.get("used_idioms", [])
        ),

        "idiom_history": session.get(
            "idiom_history",
            []
        ),

        "next_word": session.get(
            "next_word",
            ""
        ),

        "game_over": session.get(
            "game_over",
            False
        ),

        "game_message": session.get(
            "game_message",
            ""
        ),

        "game_result": session.get(
            "game_result",
            ""
        ),

        "player_wins": session.get(
            "player_wins",
            0
        ),

        "computer_wins": session.get(
            "computer_wins",
            0
        )
    }


# =====================================
# 九、保存目前遊戲狀態
# =====================================

def save_game_state(state):

    session["used_idioms"] = list(
        state["used_idioms"]
    )

    session["idiom_history"] = (
        state["idiom_history"]
    )

    session["next_word"] = (
        state["next_word"]
    )

    session["game_over"] = (
        state["game_over"]
    )

    session["game_message"] = (
        state["game_message"]
    )

    session["game_result"] = (
        state["game_result"]
    )

    session["player_wins"] = (
        state["player_wins"]
    )

    session["computer_wins"] = (
        state["computer_wins"]
    )

    session.modified = True


# =====================================
# 十、保存玩家累計成績
# =====================================

def save_player_stats(state):

    player = db.session.get(
        Player,
        g.player_id
    )

    player.player_wins = (
        state["player_wins"]
    )

    player.computer_wins = (
        state["computer_wins"]
    )

    player.total_games += 1

    db.session.commit()


# =====================================
# 十一、遊戲首頁
# =====================================

@app.route("/")
def home():

    init_game_session()

    player_wins = session["player_wins"]

    computer_wins = session["computer_wins"]

    total_games = g.player.total_games

    next_word = session["next_word"]

    game_over = session["game_over"]

    game_message = session["game_message"]

    game_result = session["game_result"]

    idiom_history = session["idiom_history"]

    return render_template_string("""

<!DOCTYPE html>

<html lang="zh-TW">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>成語接龍遊戲</title>

<link rel="manifest"
href="/static/manifest.json">

<meta name="theme-color"
content="#4a90e2">

<style>

body {
    font-family: "Microsoft JhengHei", sans-serif;
    background: #f0f4f8;
    margin: 0;
    padding: 15px;
}

.container {
    max-width: 400px;
    margin: auto;
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px #cccccc;
}

h1 {
    text-align: center;
    color: #333333;
}

.stats {
    background: #eaf3ff;
    padding: 12px;
    border-radius: 8px;
    line-height: 2;
}

input {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    font-size: 18px;
    margin: 12px 0;
}

button {
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 6px;
    font-size: 17px;
    margin-top: 8px;
    background: #4a90e2;
    color: white;
}

.surrender {
    background: #dc3545;
}

.restart {
    display: block;
    text-align: center;
    margin-top: 18px;
    color: #2878c8;
}

.message {
    margin-top: 15px;
    color: #333333;
    line-height: 1.8;
}

.history {
    margin-top: 15px;
    background: #f7f7f7;
    padding: 12px;
    border-radius: 8px;
    line-height: 1.8;
}

</style>

</head>

<body>

<div class="container">

<h1>成語接龍遊戲</h1>

<div class="stats">

玩家累計獲勝：{{ player_wins }} 次

<br>

電腦累計獲勝：{{ computer_wins }} 次

<br>

總遊戲局數：{{ total_games }} 局

</div>

<h2>成語接龍遊戲</h2>

{% if not game_over %}

<form action="/play" method="POST">

<label>請輸入成語：</label>

<input
type="text"
name="idiom"
placeholder="請輸入四字成語"
required
autocomplete="off"
>

{% if next_word %}

<p>
下一個接龍字：<strong>{{ next_word }}</strong>
</p>

{% endif %}

<button type="submit">
送出成語
</button>

</form>

<form action="/surrender" method="POST">

<button type="submit" class="surrender">
玩家認輸
</button>

</form>

{% else %}

<p>
本局遊戲已結束，請重新開始！
</p>

{% endif %}

<div class="message">

{% if game_message %}

{{ game_message }}

{% endif %}

{% if game_result %}

<h3>{{ game_result }}</h3>

{% endif %}

</div>

{% if idiom_history %}

<div class="history">

<strong>成語接龍紀錄</strong>

{% for item in idiom_history %}

<p>
第 {{ loop.index }} 筆：{{ item[0] }}－{{ item[1] }}
</p>

{% endfor %}

</div>

{% endif %}

<a href="/restart" class="restart">
重新開始遊戲
</a>

</div>

<script>

if ("serviceWorker" in navigator) {

    navigator.serviceWorker.register("/sw.js");

}

</script>

</body>

</html>

""",

        player_wins=player_wins,

        computer_wins=computer_wins,

        total_games=total_games,

        next_word=next_word,

        game_over=game_over,

        game_message=game_message,

        game_result=game_result,

        idiom_history=idiom_history

    )


# =====================================
# 十二、玩家送出成語
# =====================================

@app.route("/play", methods=["POST"])
def play():

    init_game_session()

    player_idiom = request.form.get(
        "idiom",
        ""
    )

    state = get_game_state()

    was_game_over = state["game_over"]

    # 執行玩家與電腦的接龍
    computer_idiom = game.play_round(
        player_idiom,
        state
    )

    # 只有遊戲剛結束時才保存累計成績
    if (
        not was_game_over
        and state["game_over"]
    ):

        save_player_stats(state)

    save_game_state(state)

    return redirect("/")


# =====================================
# 十三、玩家認輸
# =====================================

@app.route("/surrender", methods=["POST"])
def surrender():

    init_game_session()

    state = get_game_state()

    was_game_over = state["game_over"]

    game.player_surrender(state)

    # 只有本局第一次結束才增加總局數
    if (
        not was_game_over
        and state["game_over"]
    ):

        save_player_stats(state)

    save_game_state(state)

    return redirect("/")


# =====================================
# 十四、重新開始遊戲
# =====================================

@app.route("/restart")
def restart():

    init_game_session()

    # 清除本局紀錄
    session["used_idioms"] = []

    session["idiom_history"] = []

    session["next_word"] = ""

    session["game_over"] = False

    session["game_message"] = ""

    session["game_result"] = ""

    # 不清除累計勝場
    # 不增加總遊戲局數

    session.modified = True

    return redirect("/")


# =====================================
# 十五、Service Worker 路由
# =====================================

@app.route("/sw.js")
def service_worker():

    response = send_from_directory(
        "static",
        "sw.js"
    )

    response.headers["Service-Worker-Allowed"] = "/"

    response.headers["Cache-Control"] = "no-cache"

    return response


# =====================================
# 十六、啟動網頁伺服器
# =====================================

if __name__ == "__main__":

    app.run(
        debug=False,
        use_reloader=False
    )
