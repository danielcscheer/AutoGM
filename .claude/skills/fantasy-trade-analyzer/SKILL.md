---
name: fantasy-trade-analyzer
description: Use when the user asks about their ESPN fantasy baseball team — trade suggestions, evaluating a specific trade, lineup/start-sit advice, waiver targets, or general questions about their roster or league standings. Triggers on phrases like "check my fantasy team", "should I make this trade", "who should I start", "suggest some trades".
---

# Fantasy Baseball Trade Analyzer

Pulls live ESPN Fantasy Baseball data and analyzes it directly — no separate LLM
call is made; you (Claude Code) are the analyst.

## Steps

1. **Fetch league data.** Run:
   ```
   python src/espn_client.py --team "<user's team name>"
   ```
   from the repo root. This reads ESPN credentials from `.env`
   (`ESPN_LEAGUE_ID`, `ESPN_SEASON_YEAR`, `ESPN_S2`, `ESPN_SWID`) and prints
   JSON with `league_name`, `my_roster`, `all_rosters` (every team), and
   `standings`.

   - If `.env` is missing required vars, the script exits with a clear
     message listing what's missing — ask the user for those values and
     help them add it to `.env` (never print cookie values back to them
     verbatim in chat).
   - If the team name doesn't match (or matches more than one team), the
     script lists the actual team names — reprompt with the corrected name.
   - Don't ask the user for their team name if it's already known from a
     prior run in this session.

2. **Analyze based on what the user asked.** Reason directly over the JSON —
   don't build a prompt string or call another model. Depending on the task:

   - **Trade suggestions**: compare `my_roster` against every other team in
     `all_rosters`. Propose 3-5 specific trades. For each: exactly who is
     given up and received, which team to target, why that team would
     realistically accept (their needs vs. surplus), and how it improves the
     user's team relative to league weaknesses (see `standings` for context
     on how much ground needs to be made up).
   - **Evaluating a specific proposed trade**: judge fairness of value,
     whether it addresses the user's team's actual weaknesses, whether the
     other team would plausibly accept, and give a direct verdict.
   - **Lineup / start-sit**: use `position`, `eligible_slots`, `injured`,
     and `stats` to recommend starters, bench candidates, and flag injured
     players needing IL cover or replacement.
   - **General questions**: answer directly from the roster/standings data.

3. **Ground every recommendation in the actual data** — name real players
   from the JSON, don't invent stats. If `stats` is empty for a player
   (can happen early in the season or for injured/inactive players), say so
   rather than guessing.

4. Keep the output readable in a terminal/chat context: use headers and
   bullet points, not a dashboard. No need to preserve prior UI concepts
   like tabs or KPI cards.
