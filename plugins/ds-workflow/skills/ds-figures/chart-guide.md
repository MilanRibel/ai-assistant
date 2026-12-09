# Chart guide: the right chart for each message

Each example below starts from an **aggregated** table (never individual members) and uses the
names from the style block in **ds-figures** or the house style: `HIGHLIGHT`, `MUTED`,
`SERIES_COLOURS`, `SEQUENTIAL_CMAP`, `POSITIVE`, `NEGATIVE`, plus `save_figure` from section 2.
Replace the example titles, labels and footnotes with the notebook's own message and numbers.
In a Dutch notebook, format the numbers with `format_nl` from the house style or the notebook's helpers.

All examples were rendered and checked before they were added here.

## 1. Line chart over time

**Use for:** a trend over many periods (≥ 6 points). Highlight the series that carries the message, grey for context, labels at the line ends.

**Input (aggregated):** one row per period per series: `month`, `segment`, `churn_rate`.

```python
# line chart, one highlighted series, labels at the line ends instead of a legend
fig, ax = plt.subplots()
for segment, rows in churn_per_month.groupby("segment"):
    colour = HIGHLIGHT if segment == "Under 30" else MUTED
    ax.plot(rows["month"], rows["churn_rate"], color=colour, linewidth=2.5 if colour == HIGHLIGHT else 1.5)
    ax.annotate(segment, (rows["month"].iloc[-1], rows["churn_rate"].iloc[-1]),   # direct label at the end
                xytext=(6, 0), textcoords="offset points", va="center", color=colour)
ax.set_title("Churn among under-30s keeps rising; other groups are stable")
ax.set_ylabel("Churn rate per month (%)")
ax.set_ylim(bottom=0)
save_figure(fig, "01_line", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 2. Slope chart

**Use for:** a change between two moments (before/after, last year/this year) for several groups.

**Input (aggregated):** one row per group with the value at both moments.

```python
# slope chart for two moments in time
fig, ax = plt.subplots(figsize=(7, 5.6))
for _, row in change.iterrows():
    rising = row["2025"] - row["2024"] > 0.5            # highlight only the meaningful change
    colour = HIGHLIGHT if rising else MUTED
    ax.plot([0, 1], [row["2024"], row["2025"]], color=colour, marker="o", linewidth=2.5 if rising else 1.5)
    ax.text(-0.04, row["2024"], f"{row['sector']}  {row['2024']:.1f}%", ha="right", va="center", color=colour)
    ax.text(1.04, row["2025"], f"{row['2025']:.1f}%", ha="left", va="center", color=colour)
ax.set_xticks([0, 1], ["2024", "2025"]); ax.set_xlim(-0.6, 1.3)
ax.set_yticks([]); ax.grid(False); ax.spines["left"].set_visible(False)
ax.set_title("Only Education churned clearly more in 2025")
save_figure(fig, "02_slope", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 3. Ranking: sorted horizontal bars

**Use for:** ranking many categories, or categories with long names. Show the top 10–15 plus "Other".

**Input (aggregated):** one row per category with its value.

```python
# ranking with sorted horizontal bars, top N, highlight the top 3
top = ranking.sort_values("clv").tail(10)                 # ascending, so the largest ends up on top
fig, ax = plt.subplots()
colours = [HIGHLIGHT if rank < 3 else MUTED for rank in range(len(top))][::-1]
bars = ax.barh(top["institution"], top["clv"], color=colours)
ax.bar_label(bars, fmt="€ %d", padding=3)
ax.set_title("Three institutions bring in a third of the value")
ax.set_xlabel("Average customer lifetime value (€)")
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
save_figure(fig, "03_ranking", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 4. Diverging bars

**Use for:** how far each group is above or below an average, a target or last year.

**Input (aggregated):** one row per group with its difference from the reference.

```python
# deviation from the average, positive and negative in two colours
vs_avg = vs_avg.sort_values("difference")
fig, ax = plt.subplots()
colours = [POSITIVE if d > 0 else NEGATIVE for d in vs_avg["difference"]]
bars = ax.barh(vs_avg["region"], vs_avg["difference"], color=colours)
ax.bar_label(bars, labels=[f"{d:+.1f} pp" for d in vs_avg["difference"]], padding=3)
ax.axvline(0, color="#444444", linewidth=1)              # the reference: the overall average
ax.margins(x=0.2)                                         # room for the labels on both sides
ax.set_title("Antwerpen churns most above average, Mechelen least")
ax.set_xlabel("Churn rate minus overall average (percentage points)")
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
save_figure(fig, "04_diverging", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 5. 100% stacked bars

**Use for:** how a whole is split into 2–5 parts, compared across groups.

**Input (aggregated):** one row per group, one column per part (percentages adding up to 100).

```python
# composition across groups, 100% stacked horizontal bars, labels inside
fig, ax = plt.subplots(figsize=(10, 4))
left = np.zeros(len(mix))
for colour, channel in zip(SERIES_COLOURS, ["Online", "Office", "Phone"]):
    bars = ax.barh(mix["segment"], mix[channel], left=left, color=colour, label=channel)
    ax.bar_label(bars, labels=[f"{v}%" for v in mix[channel]], label_type="center", color="white")
    left += mix[channel]
ax.set_xlim(0, 100); ax.invert_yaxis(); ax.grid(False)
ax.set_xticks([]); ax.spines["bottom"].set_visible(False)  # the percentages are on the bars already
ax.legend(ncols=3, loc="upper left", bbox_to_anchor=(0, 0.02))    # one short legend below the bars
ax.set_title("Young members mostly come in online, older members at the office")
save_figure(fig, "05_stacked100", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 6. Waterfall

**Use for:** how a total is built up or broken down step by step (e.g. from premiums to net value, or what explains the change between two years).

**Input (aggregated):** one row per step with its amount (+ or −); the last row is the result.

```python
# waterfall, how a total is built up step by step
amounts = steps["amount"].iloc[:-1].astype(int).tolist()   # the steps; the last row is the result
total = sum(amounts)
starts = np.r_[0, np.cumsum(amounts)[:-1]]
fig, ax = plt.subplots()
colours = [POSITIVE if a > 0 else NEGATIVE for a in amounts]
ax.bar(steps["step"].iloc[:-1], amounts, bottom=starts, color=colours)
ax.bar(steps["step"].iloc[-1], total, color=HIGHLIGHT)      # the end result as a full bar
for i, (start, amount) in enumerate(zip(starts, amounts)):
    ax.text(i, start + amount + (15 if amount > 0 else -15), f"€ {amount:+,}", ha="center", va="bottom" if amount > 0 else "top")
ax.text(len(amounts), total + 15, f"€ {total:,}", ha="center", va="bottom", fontweight="bold")
ax.set_ylim(0, max(np.cumsum(amounts)) * 1.12)           # headroom for the labels
ax.set_title("Of € 1,200 in premiums, € 410 remains as net value")
ax.set_ylabel("Average per member per year (€)")
save_figure(fig, "06_waterfall", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 7. Histogram (from binned counts)

**Use for:** the distribution of one measure. Compute the bins in SQL/pandas first; never pass raw values.

**Input (aggregated):** one row per bin: `lower`, `upper`, `n`.

```python
# distribution from pre-aggregated bins (compute the bins in SQL/pandas first)
fig, ax = plt.subplots()
ax.stairs(bins["n"], np.r_[bins["lower"], bins["upper"].iloc[-1]], fill=True, color=HIGHLIGHT, alpha=0.85)
median_years = 13                                          # from the aggregate, e.g. a quantile query
ax.axvline(median_years, color="#444444", linestyle="--", linewidth=1)
ax.set_ylim(0, bins["n"].max() * 1.12)                    # headroom for the median label
ax.text(median_years, bins["n"].max() * 1.08, f" median {median_years} years", color="#444444", va="center")
ax.set_title("Most members have been with us 10 to 20 years")
ax.set_xlabel("Membership length (years)"); ax.set_ylabel("Number of members")
save_figure(fig, "07_histogram", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 8. Box plot (from quantiles)

**Use for:** comparing distributions across groups. Draw it from aggregated quantiles, so no raw values are needed.

**Input (aggregated):** one row per group: `p05`, `p25`, `median`, `p75`, `p95`.

```python
# box plots drawn from aggregated quantiles (no raw values needed)
boxes = [{"label": r.segment, "whislo": r.p05, "q1": r.p25, "med": r.median, "q3": r.p75, "whishi": r.p95, "fliers": []}
         for r in quantiles.itertuples()]
fig, ax = plt.subplots()
ax.bxp(boxes, showfliers=False, patch_artist=True, widths=0.5,
       boxprops={"facecolor": "#D6E2F3", "edgecolor": HIGHLIGHT}, medianprops={"color": HIGHLIGHT, "linewidth": 2.5},
       whiskerprops={"color": HIGHLIGHT}, capprops={"color": HIGHLIGHT})
ax.set_title("Older members cost more, and the spread grows with age")
ax.set_ylabel("Yearly reimbursements (€)")
save_figure(fig, "08_box_quantiles", "Box = middle 50% of members, whiskers = 5th to 95th percentile. Source: example data, 2025.")
plt.show()
```

## 9. Median with a band over time

**Use for:** how a typical value and its spread develop over time.

**Input (aggregated):** one row per period: `p25`, `median`, `p75`.

```python
# spread over time, median line with the middle-50% band
fig, ax = plt.subplots()
ax.fill_between(band["month"], band["p25"], band["p75"], color=HIGHLIGHT, alpha=0.18, linewidth=0, label="middle 50%")
ax.plot(band["month"], band["median"], color=HIGHLIGHT, linewidth=2.5, label="median")
ax.legend(loc="upper left")
ax.set_title("Typical costs rise steadily, and so does the spread")
ax.set_ylabel("Reimbursements per member per month (€)")
save_figure(fig, "09_band", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 10. Heatmap

**Use for:** a rate across two categorical dimensions (e.g. age × sector). Cells below the minimum group size stay empty.

**Input (aggregated):** one row per cell: both dimensions, the rate and `n`.

```python
# heatmap of a rate per cell; cells with too few members are left empty and marked
MIN_GROUP_SIZE = 10
AGE_ORDER = ["Under 30", "30-49", "50-64", "65+"]          # natural order, not alphabetical
grid = cells.pivot(index="age_band", columns="sector", values="rate").reindex(AGE_ORDER)
sizes = cells.pivot(index="age_band", columns="sector", values="n").reindex(AGE_ORDER)
shown = grid.where(sizes >= MIN_GROUP_SIZE)              # hide cells that are too small to show
fig, ax = plt.subplots()
image = ax.imshow(shown, cmap=SEQUENTIAL_CMAP, aspect="auto")
ax.set_xticks(range(len(grid.columns)), grid.columns); ax.set_yticks(range(len(grid.index)), grid.index)
for i in range(grid.shape[0]):
    for j in range(grid.shape[1]):
        value = shown.iat[i, j]
        label = "n < 10" if pd.isna(value) else f"{value:.1f}%"
        ax.text(j, i, label, ha="center", va="center", color="white" if value > 6 else "#222222", fontsize=12)
fig.colorbar(image, ax=ax, label="Churn rate (%)")
ax.grid(False)
ax.set_title("Young members in Retail churn most")
save_figure(fig, "10_heatmap", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 11. Binned scatter

**Use for:** the relationship between two numeric measures without showing individuals: the mean of y per decile of x.

**Input (aggregated):** one row per decile of x: `mean_x`, `mean_y`, `n`.

```python
# relationship between two measures without showing individuals: mean y per decile of x
fig, ax = plt.subplots()
ax.plot(binned["mean_x"], binned["mean_y"], color=HIGHLIGHT, marker="o", markersize=8, linewidth=2)
ax.set_title("Churn drops fast in the first years of membership, then levels off")
ax.set_xlabel("Membership length (years), mean per tenth of members")
ax.set_ylabel("Churn rate (%)")
ax.set_ylim(bottom=0)
save_figure(fig, "11_binned_scatter", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 12. Cumulative gains curve

**Use for:** how many positives a model catches at each list size, vs random selection.

**Input (aggregated):** share contacted vs share of positives found, per percentile of the score.

```python
# cumulative gains, how many churners each list size catches vs random
fig, ax = plt.subplots(figsize=(8, 5.6))
ax.plot(share_contacted, share_found, color=HIGHLIGHT, linewidth=2.5, label="model")
ax.plot([0, 100], [0, 100], color=MUTED, linestyle="--", label="random selection")
list_size = 10
found_at_list = np.interp(list_size, share_contacted, share_found)
ax.scatter([list_size], [found_at_list], color=HIGHLIGHT, zorder=3)
ax.annotate(f"top {list_size}% catches {found_at_list:.0f}% of churners", (list_size, found_at_list),
            xytext=(12, -4), textcoords="offset points", va="center")
ax.set_xlabel("Members contacted (% of all, highest score first)")
ax.set_ylabel("Churners caught (%)")
ax.legend(loc="lower right")
ax.set_title("Calling the top 10% reaches a quarter of all churners")
save_figure(fig, "12_gains", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 13. Lift per period vs baselines

**Use for:** whether a model beats the simple rules in every period, at the actionable list size.

**Input (aggregated):** one row per period with the lift of the model and of each baseline.

```python
# model performance per month against the best simple rule and random (lift = 1)
fig, ax = plt.subplots()
ax.plot(lift["period"], lift["model"], color=HIGHLIGHT, marker="o", linewidth=2.5)
ax.plot(lift["period"], lift["best simple rule"], color=MUTED, marker="o", linewidth=1.5)
ax.axhline(1, color="#444444", linestyle=":", linewidth=1)
for column, colour in [("model", HIGHLIGHT), ("best simple rule", MUTED)]:
    ax.annotate(column, (lift["period"].iloc[-1], lift[column].iloc[-1]), xytext=(8, 0), textcoords="offset points", va="center", color=colour)
ax.annotate("random", (lift["period"].iloc[0], 1), xytext=(0, 5), textcoords="offset points", color="#444444")
ax.set_ylim(0, 4)
ax.set_title("The model beats the best simple rule in every month")
ax.set_ylabel("Lift in the top 5% (× random)")
save_figure(fig, "13_lift_per_month", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 14. Calibration plot

**Use for:** whether predicted probabilities match what really happens (only needed when probabilities, not just rankings, are used).

**Input (aggregated):** one row per decile of the score: mean predicted and observed rate.

```python
# are the predicted probabilities right? predicted vs observed per decile
fig, ax = plt.subplots(figsize=(7, 6))
ax.plot([0, 20], [0, 20], color=MUTED, linestyle="--", label="perfect")
ax.plot(calib["predicted"], calib["observed"], color=HIGHLIGHT, marker="o", linewidth=2, label="model, per tenth of members")
ax.set_xlabel("Predicted churn probability (%)"); ax.set_ylabel("Observed churn (%)")
ax.legend(loc="upper left")
ax.set_title("Predictions are slightly too high for low-risk members")
save_figure(fig, "14_calibration", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 15. Retention or survival curves

**Use for:** how long members stay, per cohort or group.

**Input (aggregated):** one row per cohort per year: share still a member (from an aggregated retention table).

```python
# share still a member after x years, per cohort (from an aggregated retention table)
fig, ax = plt.subplots()
for (cohort, rows), colour in zip(retention.groupby("cohort", sort=False), [HIGHLIGHT, MUTED]):
    ax.step(rows["year"], rows["still_member"], where="post", color=colour, linewidth=2.5)
    ax.annotate(cohort, (rows["year"].iloc[-1], rows["still_member"].iloc[-1]), xytext=(6, 0), textcoords="offset points", va="center", color=colour)
ax.set_ylim(0, 100)
ax.set_xlabel("Years since joining"); ax.set_ylabel("Still a member (%)")
ax.set_title("Half of the online joiners have left after five years")
save_figure(fig, "15_retention", "Source: <source>, <period>. n = <n> members.")
plt.show()
```

## 16. Small multiples

**Use for:** many series over time (more than ~5): one small chart per series with the same axes, the others in light grey.

**Input (aggregated):** one row per series per period.

```python
# many series over time, one small chart per series with the same axes
fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True, sharey=True)
for ax, (region, rows) in zip(axes.flat, multi.groupby("region", sort=False)):
    for other, other_rows in multi.groupby("region"):         # all regions in grey as context
        ax.plot(other_rows["month"], other_rows["rate"], color="#E3E3E3", linewidth=1)
    ax.plot(rows["month"], rows["rate"], color=HIGHLIGHT, linewidth=2)
    ax.set_title(region, fontsize=13, fontweight="normal")
    ax.tick_params(axis="x", labelrotation=45, labelsize=10)
fig.suptitle("Churn is highest in Mechelen and Hasselt all year", x=0.01, ha="left", fontsize=16, fontweight="bold")
fig.supylabel("Churn rate (%)")
fig.tight_layout()
save_figure(fig, "16_small_multiples", "Source: <source>, <period>. n = <n> members.")
plt.show()
print("rendered", len(list(OUT.glob("*.png"))), "charts")
```
