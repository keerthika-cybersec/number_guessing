
import sqlite3
import random

from flask import Flask, request, jsonify
from flask_cors import CORS

from database import get_connection, init_db


app = Flask(__name__)
CORS(app)


# =================================
# PLAYER GAME SESSIONS
# =================================

# Each player has an independent game session.
game_sessions = {}


# =================================
# HELPER: VALIDATE PLAYER
# =================================

def get_player(player_id):

    if type(player_id) is not int or player_id <= 0:
        return None

    connection = get_connection()

    try:
        player = connection.execute(
            "SELECT id, username FROM players WHERE id = ?",
            (player_id,)
        ).fetchone()

        return player

    finally:
        connection.close()


# =================================
# HELPER: GET TOTAL SCORE
# =================================

def get_total_score(player_id):

    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT COALESCE(SUM(score), 0) AS total_score
            FROM games
            WHERE player_id = ?
            """,
            (player_id,)
        ).fetchone()

        return result["total_score"]

    finally:
        connection.close()


# =================================
# START GAME
# =================================

@app.route("/start", methods=["POST"])
def start_game():

    data = request.get_json() or {}

    player_id = data.get("player_id")
    difficulty = data.get("difficulty", "easy")

    player = get_player(player_id)

    if player is None:
        return jsonify({
            "error": "Valid player ID is required"
        }), 404

    levels = {
        "easy": {
            "max_number": 10,
            "max_attempts": 5,
            "base_points": 10
        },
        "medium": {
            "max_number": 50,
            "max_attempts": 7,
            "base_points": 20
        },
        "hard": {
            "max_number": 100,
            "max_attempts": 10,
            "base_points": 30
        }
    }

    if difficulty not in levels:
        return jsonify({
            "error": "Invalid difficulty"
        }), 400

    level = levels[difficulty]

    game_sessions[player_id] = {
        "secret_number": random.randint(
            1, level["max_number"]
        ),
        "difficulty": difficulty,
        "max_number": level["max_number"],
        "max_attempts": level["max_attempts"],
        "base_points": level["base_points"],
        "attempts": 0,
        "game_over": False
    }

    return jsonify({
        "message": "New game started!",
        "player_id": player_id,
        "username": player["username"],
        "difficulty": difficulty,
        "max_number": level["max_number"],
        "max_attempts": level["max_attempts"],
        "attempts": 0,
        "total_score": get_total_score(player_id)
    })


# =================================
# CHECK GUESS AND SAVE GAME
# =================================

@app.route("/guess", methods=["POST"])
def check_guess():

    data = request.get_json() or {}

    player_id = data.get("player_id")
    guess = data.get("guess")

    player = get_player(player_id)

    if player is None:
        return jsonify({
            "error": "Valid player ID is required"
        }), 404

    current_game = game_sessions.get(player_id)

    if current_game is None or current_game["game_over"]:
        return jsonify({
            "error": "Start a new game first"
        }), 400

    if type(guess) is not int:
        return jsonify({
            "error": "Enter a valid whole number"
        }), 400

    if not 1 <= guess <= current_game["max_number"]:
        return jsonify({
            "error": "Number is outside the allowed range"
        }), 400

    current_game["attempts"] += 1

    attempts = current_game["attempts"]
    difficulty = current_game["difficulty"]

    # Determine game result
    if guess == current_game["secret_number"]:

        bonus = (
            current_game["max_attempts"] - attempts
        ) * 2

        round_score = current_game["base_points"] + bonus
        result = "won"
        message = f"Correct! You won {round_score} points!"

    elif attempts >= current_game["max_attempts"]:

        round_score = 0
        result = "lost"

        message = (
            f"Game Over! The number was "
            f"{current_game['secret_number']}."
        )

    else:

        hint = (
            "Too low! Try again."
            if guess < current_game["secret_number"]
            else "Too high! Try again."
        )

        return jsonify({
            "message": hint,
            "result": "continue",
            "attempts": attempts,
            "total_score": get_total_score(player_id)
        })

    # Game has finished. Save its result.
    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT INTO games
            (player_id, difficulty, attempts, result, score)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                player_id,
                difficulty,
                attempts,
                result,
                round_score
            )
        )

        connection.commit()

    finally:
        connection.close()

    current_game["game_over"] = True

    total_score = get_total_score(player_id)

    return jsonify({
        "message": message,
        "result": result,
        "attempts": attempts,
        "round_score": round_score,
        "total_score": total_score
    })


# =================================
# REGISTER PLAYER
# =================================

@app.route("/api/register", methods=["POST"])
def register_player():

    data = request.get_json() or {}

    username = data.get("username", "")

    if not isinstance(username, str):
        return jsonify({
            "error": "Invalid username"
        }), 400

    username = username.strip()

    if not username:
        return jsonify({
            "error": "Username is required"
        }), 400

    if len(username) > 30:
        return jsonify({
            "error": "Username must be 30 characters or less"
        }), 400

    connection = get_connection()

    try:

        cursor = connection.execute(
            "INSERT INTO players (username) VALUES (?)",
            (username,)
        )

        connection.commit()

        return jsonify({
            "message": "Player registered successfully!",
            "player_id": cursor.lastrowid,
            "username": username
        }), 201

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Username already exists"
        }), 409

    finally:
        connection.close()


# =================================
# GET ALL PLAYERS
# =================================

@app.route("/api/players", methods=["GET"])
def get_players():

    connection = get_connection()

    try:

        players = connection.execute(
            """
            SELECT id, username, created_at
            FROM players
            ORDER BY id
            """
        ).fetchall()

        return jsonify([
            {
                "id": player["id"],
                "username": player["username"],
                "created_at": player["created_at"]
            }
            for player in players
        ])

    finally:
        connection.close()


# =================================
# GET PLAYER GAME HISTORY
# =================================

@app.route("/api/history/<int:player_id>", methods=["GET"])
def get_history(player_id):

    player = get_player(player_id)

    if player is None:
        return jsonify({
            "error": "Player not found"
        }), 404

    connection = get_connection()

    try:

        games = connection.execute(
            """
            SELECT id, difficulty, attempts, result, score, played_at
            FROM games
            WHERE player_id = ?
            ORDER BY id DESC
            """,
            (player_id,)
        ).fetchall()

        return jsonify([
            {
                "game_id": game["id"],
                "difficulty": game["difficulty"],
                "attempts": game["attempts"],
                "result": game["result"],
                "score": game["score"],
                "played_at": game["played_at"]
            }
            for game in games
        ])

    finally:
        connection.close()


# =================================
# LEADERBOARD API
# =================================

@app.route("/api/leaderboard", methods=["GET"])
def get_leaderboard():

    connection = get_connection()

    try:

        leaderboard = connection.execute(
            """
            SELECT
                players.id,
                players.username,
                COALESCE(SUM(games.score), 0) AS total_score,
                COUNT(games.id) AS games_played,
                COALESCE(
                    SUM(
                        CASE
                            WHEN games.result = 'won' THEN 1
                            ELSE 0
                        END
                    ),
                    0
                ) AS games_won

            FROM players

            LEFT JOIN games
                ON players.id = games.player_id

            GROUP BY players.id, players.username

            ORDER BY total_score DESC, players.id ASC
            """
        ).fetchall()

        return jsonify([
            {
                "rank": rank,
                "player_id": player["id"],
                "username": player["username"],
                "total_score": player["total_score"],
                "games_played": player["games_played"],
                "games_won": player["games_won"]
            }
            for rank, player in enumerate(leaderboard, start=1)
        ])

    finally:
        connection.close()


# =================================
# PERSONAL BEST API
# =================================

@app.route("/api/best/<int:player_id>", methods=["GET"])
def get_personal_best(player_id):

    player = get_player(player_id)

    if player is None:
        return jsonify({
            "error": "Player not found"
        }), 404

    connection = get_connection()

    try:

        best_game = connection.execute(
            """
            SELECT
                score,
                difficulty,
                attempts,
                played_at
            FROM games
            WHERE player_id = ?
            ORDER BY score DESC, played_at ASC
            LIMIT 1
            """,
            (player_id,)
        ).fetchone()

        if best_game is None:
            return jsonify({
                "message": "No games played yet."
            }), 404

        return jsonify({
            "player_id": player_id,
            "username": player["username"],
            "best_score": best_game["score"],
            "difficulty": best_game["difficulty"],
            "attempts": best_game["attempts"],
            "played_at": best_game["played_at"]
        })

    finally:
        connection.close()


# =================================
# RUN FLASK SERVER
# =================================

if __name__ == "__main__":

    init_db()

    app.run(debug=True)
