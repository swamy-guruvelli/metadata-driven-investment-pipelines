select
    source_name,
    count(*) as run_count,
    sum(loaded) as loaded_rows,
    sum(rejected) as rejected_rows,
    max(completed_at) as last_completed_at
from public.pipeline_run
group by 1

