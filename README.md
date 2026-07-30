# AutoGM

AI-backed Fantasy Baseball Assistant for ESPN Fantasy Baseball, built as a
Claude Code skill — no separate app or LLM API key required, Claude Code
itself does the analysis.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Create `src/.env` with your ESPN credentials:
   ```
   ESPN_LEAGUE_ID=your_league_id
   ESPN_SEASON_YEAR=2025
   ESPN_SWID={XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX}
   ESPN_S2=your_espn_s2_cookie
   ```
   Get `espn_s2` and `SWID` from your browser cookies at espn.com (logged
   in to your league) via DevTools → Application → Cookies.

## Usage

In a Claude Code session in this repo, just ask about your team, e.g.:

- "Check my fantasy team and suggest some trades"
- "Should I trade Player A for Player B?"
- "Who should I start this week?"

Claude Code will fetch your live league data via `src/espn_client.py` and
analyze it directly — see `.claude/skills/fantasy-trade-analyzer/`.
