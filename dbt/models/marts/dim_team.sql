select
    team_id,
    team_name,
    team_abbreviation,
    team_code,
    team_short_name,
    location_name,
    league_name,
    division_name,
    is_active
from {{ ref('stg_teams') }}
