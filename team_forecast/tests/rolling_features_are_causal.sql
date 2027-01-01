-- Any row returned here means a rolling feature is broken (likely leaking).

-- 1. The first game of a season must not have rolling values or days_rest.
select 'first game has rolling values' as problem, season, game_no
from {{ ref('fct_warriors_games') }}
where game_no = 1
  and (team_points_avg_5 is not null or team_points_avg_10 is not null or days_rest is not null)

union all

-- 2. Game 2's 5-game average is the average of one prior game: game 1's points.
select 'game 2 average is wrong' as problem, cur.season, cur.game_no
from {{ ref('fct_warriors_games') }} cur
join {{ ref('fct_warriors_games') }} prev
    on cur.season = prev.season
    and prev.game_no = 1
where cur.game_no = 2
  and cur.team_points_avg_5 is distinct from prev.team_points

union all

-- 3. The league join must not have duplicated or dropped games.
select 'row count differs' as problem, null as season, null as game_no
from (
    select
        (select count(*) from {{ ref('fct_warriors_games') }}) as mart_rows,
        (select count(*) from {{ ref('stg_warriors_games') }}) as staging_rows
) c
where mart_rows <> staging_rows
