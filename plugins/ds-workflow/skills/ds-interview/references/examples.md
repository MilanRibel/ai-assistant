# ds-interview: examples

## A round as a numbered list

  ```
  Round 3: Scope

  3.1 Which members are in the population?
      A) All active members on the snapshot date (recommended: matches the retention team's list)
      B) Only members aged 18 or older
      C) Only members with at least one year of membership
  3.2 Which period do we analyse?
      A) Jan–Jun 2025 (recommended: the most recent complete half-year with known churn)
      B) The full year 2024
      C) Rolling 12 months up to the last snapshot
  ```

## A round on decision rules

```
Round 6: Decision rules for Q1 (does churn differ by age group?)

6.1 Which metric decides Q1?
    A) Gap between the highest age group's churn rate and the overall rate, in pp (recommended: easy to act on)
    B) Ratio of the highest to the lowest group's rate
6.2 From which gap do we call it a real difference?
    A) ≥ 5 pp (recommended: below that the retention team wouldn't change its call list)
    B) ≥ 2 pp
    C) Statistically significant at 5%, whatever the size
6.3 If the gap is ≥ 5 pp (outcome A), what next?
    A) Break the top group down by sector and tenure (recommended: tells the team whom to call)
    B) Go straight to conclusions
6.4 If it's < 5 pp (outcome B), what next?
    A) Check tenure instead of age (recommended: the next likely driver you mentioned in round 2)
    B) Report "age doesn't matter" and stop
```
