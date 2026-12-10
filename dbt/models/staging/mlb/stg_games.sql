with source as (
    select * from {{ source('raw', 'games') }}
),

deduped as (
    select
        *,
        row_number() over (partition by "gamePk" order by "_loaded_at" desc) as _rn
    from source
)

select
    "gamePk" as game_id,
    "officialDate" as game_date,
    "status.detailedState" as game_status,
    "teams.away.team.id" as away_team_id,
    "teams.away.score" as away_score,
    "teams.home.team.id" as home_team_id,
    "teams.home.score" as home_score,
    "venue.id" as venue_id,
    "venue.name" as venue_name
from deduped
where _rn = 1
