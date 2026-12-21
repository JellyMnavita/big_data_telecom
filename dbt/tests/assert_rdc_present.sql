-- La RDC (COD) doit être présente dans la dimension pays
-- BigQuery exige un FROM : un SELECT ... WHERE sans table est invalide.
select 1 as fail
from (select 1 as _)
where not exists (
    select 1
    from {{ ref('dim_country') }}
    where iso_code = 'COD'
)
