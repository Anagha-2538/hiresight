from db.database import DatabaseManager

db = DatabaseManager()
jobs = db.get_all_jobs(use_cache=False)
print(f'Jobs in DB: {len(jobs)}')
print(f'Jobs: {len([j for j in jobs if j.get("job_type", "job") == "job"])}')
print(f'Internships: {len([j for j in jobs if j.get("job_type", "job") == "internship"])}')

# Check experience levels
exp_levels = {}
for job in jobs:
    exp = job.get('experience', 'Unknown')
    exp_levels[exp] = exp_levels.get(exp, 0) + 1

print('\nExperience levels:')
for exp, count in sorted(exp_levels.items()):
    print(f'  {exp}: {count}')

db.close()
