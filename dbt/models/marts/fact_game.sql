select
    g.game_id,
    g.game_date,
    g.game_status,
    g.home_team_id,
    ht.team_name as home_team_name,
    g.home_score,
    g.away_team_id,
    at.team_name as away_team_name,
    g.away_score,
    g.venue_id,
    g.venue_name,
    case
        when g.home_score is not null and g.away_score is not null
            then g.home_score > g.away_score
    end as home_team_won
from {{ ref('stg_games') }} g
left join {{ ref('dim_team') }} ht on g.home_team_id = ht.team_id
left join {{ ref('dim_team') }} at on g.away_team_id = at.team_id
