# Handy SSB tables for demos

| Table | What | Example fetch |
|-------|------|---------------|
| 14711 | Consumer price index per year, 1865– | `14711 ContentsCode=KpiAar Tid=from:2000` |
| 14710 | Consumer price index per month | `14710 ContentsCode=KpiIndMnd Tid=top:24` |
| 10748 | Interest rates on new mortgages, per month | `10748 Utlanstype=70 Sektor=04b Rentebinding=08,12 ContentsCode=RenterNyeBolig Tid=from:2020M01` |
| 05803 | Population 1 January, per year | `05803 ContentsCode=Personer Tid=from:2000` |

To see the dimensions and codes of any table, open
`https://data.ssb.no/api/pxwebapi/v2/tables/<table-id>/metadata?lang=en`.

Selection syntax: a comma list of codes (`08,12`), `*` for all, `top:N` for the latest N, `from:X` for everything from X.
