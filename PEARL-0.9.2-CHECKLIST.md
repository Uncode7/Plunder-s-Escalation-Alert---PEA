# PEARL 0.9.2 checklist

- Start with no `%LOCALAPPDATA%\\PlunderPEARL\\industry_sde\\industry.sqlite` cache.
- Open Industrial Works > Production.
- Confirm the seven SDE tables download without HTTP 404.
- Confirm the local SQLite cache is built and categories/items populate.
- Search for a T1 ship and generate its material plan.
- Search for a T2 ship and confirm manufacturing/reaction recursion still works.
- Press Update SDE data and confirm a refresh rebuilds the cache.
- Confirm no authenticated ESI scopes changed.
