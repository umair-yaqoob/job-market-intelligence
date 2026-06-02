/*
  fct_company_hiring.sql
  ----------------------
  One row per company. Shows which companies are hiring most actively,
  what roles they post, and what they pay.

  Use this to answer: "Which companies should I target for applications?"
*/

with jobs as (
    select * from {{ ref('fct_job_postings') }}
),

company_metrics as (
    select
        company,

        count(job_id)                                           as total_postings,

        -- Role mix
        count(case when role_category = 'Data Engineering'     then 1 end) as de_postings,
        count(case when role_category = 'Data Science / ML'    then 1 end) as ds_ml_postings,
        count(case when role_category = 'Analytics'            then 1 end) as analytics_postings,

        -- Salary stats (only for postings with salary data)
        round(avg(salary_midpoint) filter (where salary_midpoint is not null)) as avg_salary_usd,
        min(salary_min)  filter (where salary_min  is not null)                as min_salary_usd,
        max(salary_max)  filter (where salary_max  is not null)                as max_salary_usd,
        count(case when has_salary then 1 end)                                 as postings_with_salary,

        -- Sources seen on
        count(distinct source)                                  as source_count,
        string_agg(distinct source, ', ' order by source)      as sources,

        min(posted_date)                                        as first_posting_date,
        max(posted_date)                                        as latest_posting_date

    from jobs
    where company is not null
      and trim(company) != ''
    group by 1
)

select
    company,
    total_postings,
    de_postings,
    ds_ml_postings,
    analytics_postings,
    avg_salary_usd,
    min_salary_usd,
    max_salary_usd,
    postings_with_salary,
    source_count,
    sources,
    first_posting_date,
    latest_posting_date,
    rank() over (order by total_postings desc)  as hiring_rank
from company_metrics
order by hiring_rank
