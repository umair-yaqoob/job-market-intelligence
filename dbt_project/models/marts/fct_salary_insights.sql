/*
  fct_salary_insights.sql
  -----------------------
  Salary distribution by role category and top skills.
  Only includes postings that have salary data.

  Use this to answer: "What does a data engineering role actually pay?"
*/

with jobs as (
    select * from {{ ref('fct_job_postings') }}
),

with_salary as (
    select *
    from jobs
    where has_salary = true
      and salary_midpoint is not null
),

by_role as (
    select
        role_category,
        count(job_id)                           as postings_with_salary,
        round(min(salary_min))                  as salary_floor,
        round(avg(salary_midpoint))             as salary_median,
        round(max(salary_max))                  as salary_ceiling,
        round(percentile_cont(0.25) within group (order by salary_midpoint)) as p25_salary,
        round(percentile_cont(0.75) within group (order by salary_midpoint)) as p75_salary
    from with_salary
    group by 1
)

select
    role_category,
    postings_with_salary,
    salary_floor,
    p25_salary,
    salary_median,
    p75_salary,
    salary_ceiling
from by_role
order by salary_median desc nulls last
