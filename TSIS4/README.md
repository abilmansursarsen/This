# TSIS4 Snake Game

## Run

```bash
pip3 install pygame psycopg2-binary
createdb snake_db
psql snake_db < schema.sql
python3 main.py
```

If your PostgreSQL username is different, edit `config.py`.

## Controls

- Arrow keys or WASD: move snake
- Main menu: Play, Leaderboard, Settings, Quit

## Features

- PostgreSQL leaderboard
- Username entry
- Personal best display
- Poison food
- Speed boost, slow motion, shield
- Obstacles from level 3
- JSON settings


Sound files are included in assets/: background.wav, eat.wav, poison.wav, powerup.wav, crash.wav, shield.wav, click.wav. Toggle sound in Settings.
