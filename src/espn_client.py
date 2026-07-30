"""
ESPN Fantasy Baseball data client.

Fetches league/roster/standings data and prints it as JSON so it can be
consumed by a Claude Code skill (see .claude/skills/fantasy-trade-analyzer).

Usage:
    python src/espn_client.py --team "My Team Name"
"""

import argparse
import json
import os
import sys

from dotenv import load_dotenv
from espn_api.baseball import League


def connect_to_league() -> League:
    """Authenticate and return the ESPN league object, using credentials from the environment."""
    load_dotenv()
    league_id = os.getenv("ESPN_LEAGUE_ID")
    season_year = os.getenv("ESPN_SEASON_YEAR")
    espn_s2 = os.getenv("ESPN_S2")
    swid = os.getenv("ESPN_SWID")

    missing = [
        name
        for name, val in [
            ("ESPN_LEAGUE_ID", league_id),
            ("ESPN_SEASON_YEAR", season_year),
            ("ESPN_S2", espn_s2),
            ("ESPN_SWID", swid),
        ]
        if not val
    ]
    if missing:
        raise SystemExit(f"Missing required env vars: {', '.join(missing)} (set them in .env)")

    return League(
        league_id=int(league_id),
        year=int(season_year),
        espn_s2=espn_s2,
        swid=swid,
    )


def _extract_stats(player) -> dict:
    """Pull season-to-date stats from a player object."""
    if not hasattr(player, "stats") or not player.stats:
        return {}
    # espn-api keys the stats dict by scoring period; period 0 is the season total.
    season = player.stats.get(0, {})
    return season.get("breakdown", {})


def serialize_roster(team) -> dict:
    """Convert a team's roster into a clean dict."""
    players = []
    for player in team.roster:
        players.append({
            "name": player.name,
            "position": player.position,
            "eligible_slots": player.eligibleSlots,
            "pro_team": player.proTeam,
            "injured": player.injured,
            "avg_draft_position": getattr(player, "avg_draft_position", None),
            "stats": _extract_stats(player),
        })
    return {"team_name": team.team_name, "record": f"{team.wins}-{team.losses}", "roster": players}


def get_all_rosters(league: League) -> list[dict]:
    """Serialize every team's roster in the league."""
    return [serialize_roster(team) for team in league.teams]


def get_standings_summary(league: League) -> list[dict]:
    """Return a lightweight standings table, sorted by rank."""
    return [
        {"team": t.team_name, "wins": t.wins, "losses": t.losses, "rank": t.standing}
        for t in sorted(league.teams, key=lambda x: x.standing)
    ]


def get_my_roster(all_rosters: list[dict], team_name: str) -> dict:
    """Find a team by name (case-insensitive substring match)."""
    matches = [r for r in all_rosters if team_name.lower() in r["team_name"].lower()]
    if not matches:
        raise SystemExit(
            f"No team matching '{team_name}'. Available teams: "
            + ", ".join(r["team_name"] for r in all_rosters)
        )
    if len(matches) > 1:
        raise SystemExit(
            f"'{team_name}' matches multiple teams: "
            + ", ".join(r["team_name"] for r in matches)
            + ". Be more specific."
        )
    return matches[0]


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch ESPN fantasy baseball league data as JSON.")
    parser.add_argument("--team", required=True, help="Your team name (or a unique substring of it)")
    args = parser.parse_args()

    league = connect_to_league()
    all_rosters = get_all_rosters(league)
    standings = get_standings_summary(league)
    my_roster = get_my_roster(all_rosters, args.team)

    json.dump(
        {
            "league_name": league.settings.name,
            "my_roster": my_roster,
            "all_rosters": all_rosters,
            "standings": standings,
        },
        sys.stdout,
        indent=2,
    )


if __name__ == "__main__":
    main()
