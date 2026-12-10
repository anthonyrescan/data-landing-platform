with source as (
    select * from {{ source('raw', 'teams') }}
),

deduped as (
    select
        *,
        row_number() over (partition by id order by "_loaded_at" desc) as _rn
    from source
)

select
    id as team_id,
    name as team_name,
    "abbreviation" as team_abbreviation,
    "teamCode" as team_code,
    "shortName" as team_short_name,
    "locationName" as location_name,
    "league.name" as league_name,
    "division.name" as division_name,
    active as is_active
from deduped
where _rn = 1
