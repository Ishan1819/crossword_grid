# Self-Improving Crossword Engine

## Setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `NVIDIA_API_KEY`, `NVIDIA_CREATOR_MODEL`, and `NVIDIA_PLAYER_MODEL` in `.env`.
The Creator and all Player personas use their respective configured model.
Test that both configured endpoints are available before training:

```powershell
.\.venv\Scripts\python.exe check_model_connections.py
```

Do not start training unless this reports success for both models.

## Run

```powershell
.\.venv\Scripts\python.exe main.py train
```

This runs five training rounds from the existing `training_news\day1.json`
through `training_news\day5.json`, then persists the creator state and improvement log.
Before each new puzzle, the console reports the previous round's learning and
active creator settings; after each round, it reports any strategy changes.
Answer lengths are selected to fit a connected 9x9 grid rather than a fixed slot pattern.
After supplying three unseen files in `final_news\day1.json` through `day3.json`,
run:

```powershell
.\.venv\Scripts\python.exe main.py final
.\.venv\Scripts\python.exe check_puzzle.py output\final-1.json output\final-2.json output\final-3.json
```

Each news JSON requires `news_date` and an `articles` list. Articles need
`title`, `url`, and `published_date`, plus a `summary` or `text`; `category`
may be sports, entertainment, business, technology, current_affairs, or politics.
