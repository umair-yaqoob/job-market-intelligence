/*
  dim_skills.sql
  --------------
  Skill demand ranking.

  Unnests the comma-separated tags field so each skill gets its own row,
  then aggregates to show how many job postings mention each skill.

  Use this to answer: "Which skills are most in demand right now?"
*/

with jobs as (
    select * from {{ ref('stg_jobs') }}
),

-- Split comma-separated tags into individual skill rows
unnested as (
    select
        job_id,
        source,
        posted_date,
        trim(skill_raw)                         as skill
    from jobs,
    lateral unnest(string_to_array(tags, ','))  as skill_raw
    where tags is not null
      and trim(tags) != ''
),

filtered as (
    select *
    from unnested
    where skill != ''
      -- Exclude generic category labels that are not actual skills
      and skill not in ('programming', 'data science', 'devops', 'remote')
),

skill_counts as (
    select
        skill,
        count(distinct job_id)                  as total_postings,
        count(distinct case when source = 'remoteok'       then job_id end) as postings_remoteok,
        count(distinct case when source = 'weworkremotely' then job_id end) as postings_wwr,
        min(posted_date)                        as first_seen,
        max(posted_date)                        as last_seen
    from filtered
    group by 1
)

select
    skill,
    total_postings,
    postings_remoteok,
    postings_wwr,
    first_seen,
    last_seen,
    rank() over (order by total_postings desc)  as demand_rank
from skill_counts
order by demand_rank
