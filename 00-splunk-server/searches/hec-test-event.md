# Find the HEC test events

Run this in Search & Reporting with the time range set to Last 24 hours:

```spl
index="lab_app"
```

It returns every event in the `lab_app` index. Add the source type to keep only the HEC test events:

```spl
index="lab_app" sourcetype="lab:hectest"
```

Each run of the HEC test command adds one more event, so the count grows by one each time. Screenshot: [B0-02](../screenshots/B0-02-hec-event-search.png).
