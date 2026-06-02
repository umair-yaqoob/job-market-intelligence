/*
  stg_jobs.sql
  ------------
  Cleans and standardises raw job postings from all sources.
  Materialised as a view over the raw table.
*/

with source as (
    select * from {{ source('raw', 'raw_jobs') }}
),

cleaned as (
    select
        id                                                      as job_id,
        source,
        source_id,

        -- Normalise title: trim whitespace, title-case
        initcap(trim(title))                                    as title,

        -- Normalise company
        trim(company)                                           as company,

        -- Normalise location: treat blank as Worldwide
        case
            when trim(coalesce(location, '')) = '' then 'Worldwide'
            else trim(location)
        end                                                     as location,

        -- Tags / skills: already comma-separated, lowercase for consistency
        lower(trim(tags))                                       as tags,

        salary_min,
        salary_max,
        salary_currency,

        -- Derive a midpoint salary where both bounds are available
        case
            when salary_min is not null and salary_max is not null
            then (salary_min + salary_max) / 2
        end                                                     as salary_midpoint,

        url,
        posted_at::date                                         as posted_date,
        fetched_at

    from source
    where title is not null
      and trim(title) != ''
)

select * from cleaned
