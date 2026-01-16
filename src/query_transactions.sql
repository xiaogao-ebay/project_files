-- SparkSQL Query: 12 Weeks Export Transaction Data Analysis
-- Table: P_zeta_autoetl_V.TDS_EXPORT_TRANS
-- Export Transaction Definition: Transactions where SHIP_FROM_COUNTRY != SHIP_TO_COUNTRY (cross-border transactions)

WITH date_range AS (
    -- Define the 12-week date range
    SELECT 
        MAX(RETAIL_WK_END_DATE) AS max_date,
        DATE_SUB(MAX(RETAIL_WK_END_DATE), 84) AS min_date  -- 12 weeks = 84 days
    FROM P_zeta_autoetl_V.TDS_EXPORT_TRANS
),

top_10_countries AS (
    -- Identify top 10 SHIP_TO_COUNTRY by GMV_USD for export transactions
    SELECT 
        SHIP_TO_COUNTRY,
        SUM(GMV_USD) AS total_gmv
    FROM P_zeta_autoetl_V.TDS_EXPORT_TRANS
    CROSS JOIN date_range
    WHERE RETAIL_WK_END_DATE >= date_range.min_date
      AND RETAIL_WK_END_DATE <= date_range.max_date
      AND SHIP_FROM_COUNTRY IN ('United States', 'United Kingdom', 'Germany')
      AND SHIP_FROM_COUNTRY != SHIP_TO_COUNTRY  -- Export definition: cross-border only
    GROUP BY SHIP_TO_COUNTRY
    ORDER BY total_gmv DESC
    LIMIT 10
),

weekly_metrics AS (
    -- Calculate current week metrics
    SELECT 
        t.RETAIL_WK_END_DATE,
        t.VERTICAL,
        t.C2C_B2C,
        t.SHIPPING_PROGRAM,
        t.SHIP_FROM_COUNTRY,
        t.ORDER_VALUE_BUCKET,
        t.SHIP_TO_COUNTRY,
        COUNT(DISTINCT CONCAT(CAST(t.item_id AS STRING), '_', CAST(t.transaction_id AS STRING))) AS transactions_count,
        SUM(t.GMV_USD) AS gmv_usd
    FROM P_zeta_autoetl_V.TDS_EXPORT_TRANS t
    CROSS JOIN date_range dr
    INNER JOIN top_10_countries tc 
        ON t.SHIP_TO_COUNTRY = tc.SHIP_TO_COUNTRY
    WHERE t.RETAIL_WK_END_DATE >= dr.min_date
      AND t.RETAIL_WK_END_DATE <= dr.max_date
      AND t.SHIP_FROM_COUNTRY IN ('United States', 'United Kingdom', 'Germany')
      AND t.SHIP_FROM_COUNTRY != t.SHIP_TO_COUNTRY  -- Export transactions only
    GROUP BY 
        t.RETAIL_WK_END_DATE,
        t.VERTICAL,
        t.C2C_B2C,
        t.SHIPPING_PROGRAM,
        t.SHIP_FROM_COUNTRY,
        t.ORDER_VALUE_BUCKET,
        t.SHIP_TO_COUNTRY
),

prior_week_metrics AS (
    -- Calculate prior week metrics for comparison
    SELECT 
        DATE_ADD(wm.RETAIL_WK_END_DATE, 7) AS next_week_date,
        wm.VERTICAL,
        wm.C2C_B2C,
        wm.SHIPPING_PROGRAM,
        wm.SHIP_FROM_COUNTRY,
        wm.ORDER_VALUE_BUCKET,
        wm.SHIP_TO_COUNTRY,
        wm.transactions_count AS prior_transactions_count,
        wm.gmv_usd AS prior_gmv_usd
    FROM weekly_metrics wm
)

SELECT 
    wm.RETAIL_WK_END_DATE,
    wm.VERTICAL,
    wm.C2C_B2C,
    wm.SHIPPING_PROGRAM,
    wm.SHIP_FROM_COUNTRY,
    wm.ORDER_VALUE_BUCKET,
    wm.SHIP_TO_COUNTRY,
    -- Current week metrics
    wm.transactions_count,
    wm.gmv_usd,
    -- Prior week metrics
    COALESCE(pwm.prior_transactions_count, 0) AS prior_week_transactions_count,
    COALESCE(pwm.prior_gmv_usd, 0.0) AS prior_week_gmv_usd,
    -- Week-over-week % change calculations
    CASE 
        WHEN COALESCE(pwm.prior_transactions_count, 0) = 0 THEN NULL
        ELSE ROUND(((wm.transactions_count - pwm.prior_transactions_count) * 100.0 / pwm.prior_transactions_count), 2)
    END AS transactions_pct_change,
    CASE 
        WHEN COALESCE(pwm.prior_gmv_usd, 0.0) = 0 THEN NULL
        ELSE ROUND(((wm.gmv_usd - pwm.prior_gmv_usd) * 100.0 / pwm.prior_gmv_usd), 2)
    END AS gmv_pct_change
FROM weekly_metrics wm
LEFT JOIN prior_week_metrics pwm
    ON wm.RETAIL_WK_END_DATE = pwm.next_week_date
    AND wm.VERTICAL = pwm.VERTICAL
    AND wm.C2C_B2C = pwm.C2C_B2C
    AND wm.SHIPPING_PROGRAM = pwm.SHIPPING_PROGRAM
    AND wm.SHIP_FROM_COUNTRY = pwm.SHIP_FROM_COUNTRY
    AND wm.ORDER_VALUE_BUCKET = pwm.ORDER_VALUE_BUCKET
    AND wm.SHIP_TO_COUNTRY = pwm.SHIP_TO_COUNTRY
ORDER BY 
    wm.RETAIL_WK_END_DATE DESC,
    wm.gmv_usd DESC;
