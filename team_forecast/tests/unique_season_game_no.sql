-- Fails if a season+game pair appears more than once.
select season, game_no, count(*) as rows
from {{ ref('fct_warriors_games') }}
group by season, game_no
having count(*) > 1
