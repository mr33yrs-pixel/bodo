name: recruitment_alert_sync
description: Deterministic Lobster workflow for job alerts.
args:
  min_score: 90
steps:
  - id: fetch_jobs
    skill: job_search
    args:
      action: "crawl"
  
  - id: filter_high_matches
    command: "jq '.jobs[] | select(.match_score >= $min_score)'"
    stdin: "$fetch_jobs.json"
    env:
      min_score: "$args.min_score"

  - id: trigger_alert
    skill: notifications
    condition: "$filter_high_matches.stdout != \"\""
    args:
      message: "🚀 BRO! Nemu loker mantap Match Score $match_score: $title di $company. Sikat!"
      payload: "$filter_high_matches.json"
