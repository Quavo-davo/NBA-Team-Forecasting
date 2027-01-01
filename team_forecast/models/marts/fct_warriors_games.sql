SELECT
    g.*,
    l.lg_pts,
    l.lg_fg_pct,
    -- days since the previous game, counting from the start of each season
    date_diff(
        'day',
        lag(g.date) OVER (PARTITION BY g.season ORDER BY g.date),
        g.date
    ) AS days_rest,
    -- rolling averages of the previous 5 games only (never the current game)
    avg(g.team_points) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
    ) AS team_points_avg_5,
    avg(g.opponent_points) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
    ) AS opponent_points_avg_5,
    avg(g.team_fg_pct) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
    ) AS team_fg_pct_avg_5,
    -- same, over the previous 10 games
    avg(g.team_points) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 10 PRECEDING AND 1 PRECEDING
    ) AS team_points_avg_10,
    avg(g.opponent_points) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 10 PRECEDING AND 1 PRECEDING
    ) AS opponent_points_avg_10,
    avg(g.team_fg_pct) OVER (
        PARTITION BY g.season ORDER BY g.date ROWS BETWEEN 10 PRECEDING AND 1 PRECEDING
    ) AS team_fg_pct_avg_10
FROM {{ ref('stg_warriors_games') }} g
JOIN {{ ref('stg_league_avg') }} l
    ON g.season = l.season
ORDER BY g.season, g.game_no
