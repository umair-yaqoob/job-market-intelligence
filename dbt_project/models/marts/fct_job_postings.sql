/*
  fct_job_postings.sql
  --------------------
  One row per job posting, enriched with derived fields.
  Primary fact table for the dashboard.
*/

with jobs as (
    select * from {{ ref('stg_jobs') }}
)

select
    job_id,
    source,
    title,
    company,
    location,
    tags,
    salary_min,
    salary_max,
    salary_midpoint,
    salary_currency,
    url,
    posted_date,
    fetched_at,

    -- Flag whether this posting includes salary information
    case when salary_min is not null or salary_max is not null
        then true else false
    end                                         as has_salary,

    -- Broad role category inferred from title keywords
    case
        when lower(title) like '%data engineer%'
             or lower(title) like '%data pipeline%'    then 'Data Engineering'
        when lower(title) like '%data scientist%'
             or lower(title) like '%machine learning%'
             or lower(title) like '%ml engineer%'      then 'Data Science / ML'
        when lower(title) like '%data analyst%'
             or lower(title) like '%analytics%'        then 'Analytics'
        when lower(title) like '%backend%'
             or lower(title) like '%back-end%'         then 'Backend Engineering'
        when lower(title) like '%frontend%'
             or lower(title) like '%front-end%'        then 'Frontend Engineering'
        when lower(title) like '%fullstack%'
             or lower(title) like '%full-stack%'
             or lower(title) like '%full stack%'       then 'Full Stack Engineering'
        when lower(title) like '%devops%'
             or lower(title) like '%platform engineer%'
             or lower(title) like '%sre%'              then 'DevOps / Platform'
        else 'Other Engineering'
    end                                         as role_category

from jobs
