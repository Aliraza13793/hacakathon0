# Daily Scheduler - Silver Tier

Automated daily briefing generator that summarizes completed work from `/Done` files.

## Overview

**Schedule:** Daily at 8:00 AM  
**Input:** `/Done` folder (all `.md` files)  
**Output:** `/Logs/daily_briefing_[date].md`

## Files

| File | Platform | Description |
|------|----------|-------------|
| `daily_scheduler.sh` | Linux/Mac | Bash script for cron |
| `daily_scheduler.ps1` | Windows | PowerShell script for Task Scheduler |

## Setup Instructions

### Linux/Mac (cron)

#### 1. Make Script Executable

```bash
cd /path/to/Personal\ AI-Emp/AI_Employee_Vault/Schedulers
chmod +x daily_scheduler.sh
```

#### 2. Test the Script

```bash
./daily_scheduler.sh --test
```

#### 3. Set Up Cron Job

```bash
# Edit crontab
crontab -e

# Add this line (update path to your script):
0 8 * * * /path/to/Personal\ AI-Emp/AI_Employee_Vault/Schedulers/daily_scheduler.sh

# Save and exit
```

#### 4. Verify Cron Job

```bash
# List current cron jobs
crontab -l

# Check cron logs (Mac)
log show --predicate 'process == "cron"' --last 1h

# Check cron logs (Linux)
grep CRON /var/log/syslog | tail -20
```

#### 5. Cron Schedule Examples

```bash
# Daily at 8 AM
0 8 * * * /path/to/daily_scheduler.sh

# Daily at 8 AM with logging
0 8 * * * /path/to/daily_scheduler.sh >> /path/to/scheduler.log 2>&1

# Weekdays only at 8 AM
0 8 * * 1-5 /path/to/daily_scheduler.sh
```

---

### Windows (Task Scheduler)

#### Method 1: GUI Setup

1. **Open Task Scheduler**
   - Press `Win + R`
   - Type `taskschd.msc`
   - Press Enter

2. **Create Basic Task**
   - Click "Create Basic Task..." in right panel
   - Name: `Daily Briefing Scheduler`
   - Description: `Generates daily summary from /Done files`
   - Click Next

3. **Set Trigger**
   - Select "Daily"
   - Start time: `8:00:00 AM`
   - Recur every: `1` days
   - Click Next

4. **Set Action**
   - Select "Start a program"
   - Click Next

5. **Configure Program**
   - Program/script: `powershell.exe`
   - Add arguments: `-ExecutionPolicy Bypass -File "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault\Schedulers\daily_scheduler.ps1"`
   - Start in: `C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault\Schedulers`
   - Click Next

6. **Finish**
   - Review settings
   - Check "Open Properties dialog"
   - Click Finish

7. **Configure Additional Settings** (in Properties)
   - General tab:
     - ☑ Run whether user is logged on or not
     - ☑ Run with highest privileges
   - Conditions tab:
     - ☐ Start only if computer is on AC power (uncheck for laptops)
   - Settings tab:
     - ☑ Allow task to be run on demand
     - ☑ Run task as soon as possible after scheduled start is missed
   - Click OK

#### Method 2: PowerShell Command

Run this in PowerShell (as Administrator):

```powershell
$taskName = "Daily Briefing Scheduler"
$scriptPath = "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault\Schedulers\daily_scheduler.ps1"
$scriptDir = Split-Path $scriptPath

# Create action
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-ExecutionPolicy Bypass -File `"$scriptPath`"" `
    -WorkingDirectory $scriptDir

# Create trigger (daily at 8 AM)
$trigger = New-ScheduledTaskTrigger -Daily -At 8am

# Create settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable:$false

# Register the task
Register-ScheduledTask -TaskName $taskName `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "Generates daily summary from /Done files at 8 AM"

Write-Host "Task '$taskName' created successfully!"
```

#### Test the Task

```powershell
# Run the task manually
Start-ScheduledTask -TaskName "Daily Briefing Scheduler"

# Check task status
Get-ScheduledTask -TaskName "Daily Briefing Scheduler" | Get-ScheduledTaskInfo

# View task history
Get-ScheduledTask -TaskName "Daily Briefing Scheduler" | Get-ScheduledTaskInfo | Select-Object LastRunTime, NextRunTime, LastTaskResult
```

---

## Manual Testing

### Linux/Mac

```bash
# Navigate to schedulers directory
cd /path/to/Personal\ AI-Emp/AI_Employee_Vault/Schedulers

# Run with test mode (verbose output)
./daily_scheduler.sh --test

# Run normally
./daily_scheduler.sh

# Check output
cat ../Logs/daily_briefing_$(date +%Y-%m-%d).md
```

### Windows

```powershell
# Navigate to schedulers directory
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault\Schedulers"

# Run with test mode (verbose output)
.\daily_scheduler.ps1 -Test

# Run normally
.\daily_scheduler.ps1

# Check output
Get-Content "..\Logs\daily_briefing_$(Get-Date -Format 'yyyy-MM-dd').md"
```

---

## Output Format

Generated file: `/Logs/daily_briefing_[date].md`

```markdown
# Daily Briefing - 2024-01-15

**Generated:** 2024-01-15T08:00:00+0000  
**Source:** /Done files  
**Total Items:** 3

---

## Summary

This daily briefing summarizes completed work from the /Done folder.

---

## Completed Items

### 1. completed_task_1.md

**File:** `completed_task_1.md`
**Modified:** 2024-01-15 07:45:00

**Preview:**

Task completed successfully...

---

### 2. completed_task_2.md

...

---

## Statistics

- **Total Completed:** 3
- **Generated At:** 2024-01-15T08:00:00+0000

---

## Notes

- Review completed items for quality assurance
- Move any items needing review to /Needs_Action
- Archive old items as needed

---

*Generated by Daily Scheduler - Silver Tier*
```

---

## Troubleshooting

### Script Not Running

**Linux/Mac:**
```bash
# Check if script is executable
ls -la daily_scheduler.sh

# Make executable if needed
chmod +x daily_scheduler.sh

# Check cron service status
sudo systemctl status cron  # Linux
sudo launchctl list | grep cron  # Mac
```

**Windows:**
```powershell
# Check execution policy
Get-ExecutionPolicy

# If Restricted, set to RemoteSigned (as Admin)
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# Verify task exists
Get-ScheduledTask -TaskName "Daily Briefing Scheduler"
```

### No Output Generated

1. Check if `/Done` folder has `.md` files
2. Verify script has read access to `/Done`
3. Verify script has write access to `/Logs`
4. Check script logs for errors

### Permission Issues

**Linux/Mac:**
```bash
# Ensure proper ownership
chown $USER:$USER daily_scheduler.sh
chmod 755 daily_scheduler.sh
```

**Windows:**
- Run PowerShell as Administrator
- Use `-ExecutionPolicy Bypass` flag
- Ensure Task Scheduler runs with appropriate user permissions

---

## Cron Reference

```
* * * * * command
│ │ │ │ │
│ │ │ │ └─ Day of week (0-7, Sunday=0 or 7)
│ │ │ └─── Month (1-12)
│ │ └───── Day of month (1-31)
│ └─────── Hour (0-23)
└───────── Minute (0-59)
```

### Common Schedules

| Schedule | Description |
|----------|-------------|
| `0 8 * * *` | Daily at 8 AM |
| `0 8 * * 1-5` | Weekdays at 8 AM |
| `0 9 * * 1` | Every Monday at 9 AM |
| `0 8 1 * *` | First day of month at 8 AM |
| `*/30 * * * *` | Every 30 minutes |

---

## License

MIT
