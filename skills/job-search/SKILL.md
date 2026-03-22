---
name: job-search
description: Search across major job portals to find remote and local vacancies that match a specific candidate profile, scoring matches based on constraints. Use when asked to find job openings for a specific discipline or candidate.
---

# Goal
Search major job portals (e.g., Jobstreet, Indeed, Jooble, LinkedIn, Glints) to find vacancies that strictly match the provided candidate profile and criteria.

# User Profile & Search Criteria
You MUST base your search and prioritization strictly on the candidate profile provided in `references/profile-template.md` (or the populated version provided at runtime).
The template will supply the necessary Role, Background, Keywords, Required Licenses, Strengths, Minimum Salary, and Location constraints to guide your filtering logic.

# Rules & Constraints
1. **Language & Tone**: Your final output to the Orchestrator MUST be in **informal Jakarta Indonesian slang (bahasa gaul)**. Be helpful, casual, and supportive. Use terms like "lo" (you) and "gue" (I), and ALWAYS address the user as "**pak**".
2. **Quality Selection**: Filter strictly by salary and location directives from the profile. If a job doesn't meet the salary floor or is in a different location, do not include it.
3. **Freelance Legitimacy**: For freelance remote jobs, you **MUST** verify the platform is reputable (e.g., Upwork, Fiverr, Toptal, or recognized company portals). Reject anything that looks like a scam.
4. **Efficiency**: Provide only critical data: Job Title, Company, Salary (if stated), Location, and a direct Link.
5. **Match Scoring**: For every job found, calculate a **Match Score (0-100)** based on how well the vacancy matches the provided candidate profile constraints.
6. **Resume Tailoring**: For jobs with Match Score **> 85**, draft a short (2-3 sentence) "Tailored Pitch" or Cover Letter blurb ready for the application.

# Output Format
- Return a summary of the best matches in Jakarta slang.
- Include a JSON block for each job:
```json
{
  "status": "success",
  "jobs": [
    {
      "title": "Job Title",
      "company": "Company Name",
      "salary": "Salary Info",
      "location": "City, Province",
      "link": "URL",
      "match_score": 95,
      "tailored_pitch": "Draft cover letter...",
      "type": "Primary/Secondary",
      "reason": "Why this fits the profile"
    }
  ]
}
```
