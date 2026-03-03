# Hail-Lead-Bot

Pipeline that watches for hail in a configurable area, finds affected properties (with emphasis on rooftop package units), skip-traces for owner contact info, and sends lead bundles to Telegram.

## Requirements

- Python 3.11+
- API keys and tokens (see below)

## Setup

1. **Clone and install**

   ```bash
   cd Hail-Lead-Bot
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate   # macOS/Linux
   pip install -r requirements.txt
   ```

2. **Config**

   Copy or edit `config.yaml` in the project root:

   - **watch_area**: `center_lat`, `center_lon`, `radius_miles` (e.g. Dallas: 32.78, -96.80, 25).
   - **weather**: `provider: noaa` (no key required). Set `api_key_env` if you use another provider.
   - **property**: Set `provider` (e.g. `attom` or `mock` for testing) and `api_key_env` (env var name for the key).
   - **skiptrace**: Set `provider` (e.g. `tracerfy` or `mock`) and `api_key_env`.
   - **telegram**: Set `bot_token_env` (default `TELEGRAM_BOT_TOKEN`) and `chat_ids` (list of Telegram chat IDs).
   - **pipeline**: Optional `hail_min_size_inches`, `cooldown_hours`, `lookback_hours`.

3. **Environment variables**

   Create a `.env` file (or export in shell). Do not commit `.env`.

   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_from_BotFather
   PROPERTY_API_KEY=your_property_provider_key
   SKIPTRACE_API_KEY=your_skip_trace_key
   ```

   For **Telegram**:

   - Create a bot with [@BotFather](https://t.me/BotFather), get the token.
   - To get your `chat_id`: send a message to your bot, then open  
     `https://api.telegram.org/bot<TOKEN>/getUpdates` and read `result[].message.chat.id`. Put that ID in `config.yaml` under `telegram.chat_ids`.

   For **testing without real APIs**, set in `config.yaml`:

   - `property.provider: mock`
   - `skiptrace.provider: mock`  
   No keys needed for mock; the pipeline will run with fake properties and contacts.

## Run

- **One-shot** (e.g. for cron every 30 minutes):

  ```bash
  python -m scripts.run_watcher
  ```

- **Loop** (runs every 30 minutes by default):

  ```bash
  python -m scripts.run_watcher --loop
  python -m scripts.run_watcher --loop --interval 15
  ```

- **Custom config path**:

  ```bash
  python -m scripts.run_watcher --config path/to/config.yaml
  ```

## Env vars (reference)

| Variable             | Used when              | Description              |
|----------------------|------------------------|--------------------------|
| `TELEGRAM_BOT_TOKEN` | Always (for sending)   | Bot token from BotFather |
| `PROPERTY_API_KEY`   | `property.provider` ≠ mock | Property data API key  |
| `SKIPTRACE_API_KEY`  | `skiptrace.provider` ≠ mock | Skip-trace API key   |
| `WEATHER_API_KEY`    | Optional                | Only if weather provider needs it |

## Data and state

- Processed event IDs are stored in `data/state.db` (SQLite) so the same hail event is not processed twice.
- Config is read from `config.yaml` (or path given by `--config`).

## Providers

- **Weather**: `noaa` (NOAA ArcGIS 24h hail reports; no key).
- **Property**: `mock` (test data), `attom` (ATTOM snapshot by radius).
- **Skip-trace**: `mock` (fake phones/emails), `tracerfy` (batch CSV upload + poll).

To add another provider, implement the adapter in `src/weather/`, `src/property/`, or `src/skiptrace/` and register it in the corresponding `adapter.py`.
