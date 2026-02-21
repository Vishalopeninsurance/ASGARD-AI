SELECT
    id,
    project_id,
    version,
    yc_ready_score,
    created_at,
    score_breakdown::json->>'problem_clarity' AS score_problem_clarity,
    score_breakdown::json->>'differentiation' AS score_differentiation,
    score_breakdown::json->>'market_focus' AS score_market_focus,
    score_breakdown::json->>'execution_plan' AS score_execution_plan,
    score_breakdown::json->>'founder_fit' AS score_founder_fit,
    score_breakdown::json->>'production_readiness' AS score_production_readiness,
    data::json->>'one_liner' AS one_liner
FROM versions
