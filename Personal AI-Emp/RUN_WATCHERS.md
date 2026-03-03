# 🚀 How to Run Watchers - Step by Step Guide

**Silver Tier - Personal AI Employee**

---

## 📋 Quick Start (5 Minutes)

### Step 1: Open Terminal
```bash
# Navigate to project folder
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"
```

### Step 2: Start All Watchers
```bash
# Start all watchers with PM2
pm2 start all

# Check if running
pm2 status
```

### Step 3: View Live Logs
```bash
# Watch real-time activity
pm2 logs
```

**✅ Done! Watchers are now monitoring Gmail, WhatsApp, and LinkedIn 24/7**

---

## 📖 Complete Setup Guide

### Prerequisites Check

```bash
# Verify Python is installed
py --version
# Expected: Python 3.x.x

# Verify PM2 is installed
pm2 --version
# Expected: PM2 version

# Verify dependencies
py -m pip list | findstr "google playwright pyyaml"
```

---

## 🔧 First-Time Setup (One-Time Only)

### Step 1: Gmail Authentication

#### 1.1 Download Google Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable **Gmail API**
4. Go to **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID**
5. Download `credentials.json`
6. Place in project root:
   ```
   C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\credentials.json
   ```

#### 1.2 Authenticate Gmail

```bash
# Stop gmail_watcher if running
pm2 stop gmail_watcher

# Run manually for first-time authentication
py watchers/gmail_watcher.py
```

**What happens:**
- Browser window opens
- Sign in with your Google account
- Grant Gmail API permissions
- `token.json` is saved automatically

```bash
# Restart watcher
pm2 start gmail_watcher
```

---

### Step 2: WhatsApp Authentication

```bash
# Stop wtsapp_watcher
pm2 stop wtsapp_watcher

# Run manually - browser opens
py watchers/wtsapp_watcher.py
```

**What happens:**
- Browser opens to WhatsApp Web
- QR code appears on screen
- Open WhatsApp on your phone
- Go to: Settings → Linked Devices → Link a Device
- Scan the QR code
- Session saved to `sessions/wtsapp/`

```bash
# Restart watcher
pm2 start wtsapp_watcher
```

---

### Step 3: LinkedIn Authentication

```bash
# Stop linkin_watcher
pm2 stop linkin_watcher

# Run manually - browser opens
py watchers/linkin_watcher.py
```

**What happens:**
- Browser opens to LinkedIn.com
- Login with your credentials
- Complete 2FA if enabled
- Session saved to `sessions/linkedin/`

```bash
# Restart watcher
pm2 start linkin_watcher
```

---

## 🎯 Daily Operations

### Morning Routine (8 AM)

```bash
# Check watcher status
pm2 status

# View overnight activity
pm2 logs --lines 100

# Check daily briefing (auto-generated)
type AI_Employee_Vault\Logs\daily_briefing_*.md
```

### During Work Day

```bash
# Check new items needing action
dir AI_Employee_Vault\Needs_Action

# Process files
py vault_processor.py

# Or use reasoning loop for complex tasks
py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 5
```

### End of Day

```bash
# Review completed work
dir AI_Employee_Vault\Done

# Check pending approvals
node .qwen/skills/HITLApprovalHandler/hitl_handler.js check Pending_Approval

# Review activity logs
type AI_Employee_Vault\Logs\hitl_*.md
```

---

## 📊 Watcher Details

### Gmail Watcher

| Setting | Value |
|---------|-------|
| **File** | `watchers/gmail_watcher.py` |
| **Interval** | 120 seconds |
| **Keywords** | urgent, invoice, payments, sales |
| **Output** | `AI_Employee_Vault/Needs_Action/*.md` |
| **Auth** | OAuth 2.0 (credentials.json + token.json) |

**Test:**
```bash
# Send yourself an email with subject: "URGENT invoice"
# Wait 2 minutes
# Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action
```

---

### WhatsApp Watcher

| Setting | Value |
|---------|-------|
| **File** | `watchers/wtsapp_watcher.py` |
| **Interval** | 30 seconds |
| **Keywords** | urgent, invoice, payments, sales |
| **Output** | `AI_Employee_Vault/Needs_Action/*.md` |
| **Auth** | QR Code scan (WhatsApp mobile app) |

**Test:**
```bash
# Send yourself a WhatsApp message: "urgent project inquiry"
# Wait 30 seconds
# Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action
```

---

### LinkedIn Watcher

| Setting | Value |
|---------|-------|
| **File** | `watchers/linkin_watcher.py` |
| **Interval** | 60 seconds |
| **Keywords** | client, projects, sales |
| **Output** | `AI_Employee_Vault/Needs_Action/*.md` |
| **Auth** | LinkedIn login (browser) |

**Test:**
```bash
# Have someone send you a LinkedIn message with "project opportunity"
# Wait 60 seconds
# Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action
```

---

## 🔧 PM2 Management Commands

### Start/Stop/Restart

```bash
# Start all watchers
pm2 start all

# Stop all watchers
pm2 stop all

# Restart all watchers
pm2 restart all

# Start specific watcher
pm2 start gmail_watcher

# Stop specific watcher
pm2 stop gmail_watcher

# Restart specific watcher
pm2 restart gmail_watcher
```

### Monitoring

```bash
# View all logs (live)
pm2 logs

# View specific watcher logs
pm2 logs gmail_watcher
pm2 logs wtsapp_watcher
pm2 logs linkin_watcher

# View last 50 lines
pm2 logs --lines 50

# Check status
pm2 status

# View detailed info
pm2 show gmail_watcher
```

### Auto-Start on Boot

```bash
# Save current process list
pm2 save

# Setup PM2 startup (run as Administrator)
pm2 startup

# Copy the command shown and run it
```

### Advanced

```bash
# Delete watcher from PM2
pm2 delete gmail_watcher

# View memory usage
pm2 monit

# Scale instances (not recommended for watchers)
pm2 scale gmail_watcher 2
```

---

## 🧪 Testing the Complete Workflow

### Test 1: Create Test Lead

```bash
# Create test file
echo ---
echo Type: WhatsApp Message
echo From: Test Client
echo Subject: URGENT - Sales Project
echo Received: 2026-02-26 10:00:00
echo Priority: high
echo Keywords: urgent, sales
echo ---
echo.
echo # Urgent Project Inquiry
echo.
echo We need your AI services for an urgent sales project.
echo Budget: $50,000
echo Timeline: 2 weeks
echo.
echo Please contact ASAP.
> AI_Employee_Vault\Needs_Action\test_sales_lead.md

# Verify created
dir AI_Employee_Vault\Needs_Action
```

### Test 2: Auto LinkedIn Poster

```bash
# Run Auto LinkedIn skill
py .qwen/skills/AutoLinkedInPoster/auto_linkedin_poster.py

# Check output
dir AI_Employee_Vault\Plans\linkedin_post_*.md
type AI_Employee_Vault\Plans\linkedin_post_*.md
```

### Test 3: HITL Approval

```bash
# Submit for approval
node .qwen/skills/HITLApprovalHandler/hitl_handler.js submit Plans/linkedin_post_*.md --action post_linkedin --priority high

# Check pending
node .qwen/skills/HITLApprovalHandler/hitl_handler.js check Pending_Approval
```

### Test 4: Approve and Execute

```bash
# Get filename from previous output
node .qwen/skills/HITLApprovalHandler/hitl_handler.js approve approval_post_linkedin_*.md

# Check status
node .qwen/skills/HITLApprovalHandler/hitl_handler.js status
```

### Test 5: Verify Completion

```bash
# Check Done folder
dir AI_Employee_Vault\Done

# Check logs
type AI_Employee_Vault\Logs\hitl_*.md

# Check dashboard
type AI_Employee_Vault\Dashboard.md
```

---

## 📁 Folder Structure

```
Personal AI-Emp/
├── watchers/                      # Three watchers
│   ├── gmail_watcher.py          # Gmail monitoring
│   ├── wtsapp_watcher.py         # WhatsApp monitoring
│   └── linkin_watcher.py         # LinkedIn monitoring
│
├── .qwen/skills/                  # Agent skills
│   ├── VaultProcessor/           # File processing
│   ├── AutoLinkedInPoster/       # Post drafting
│   └── HITLApprovalHandler/      # Approval workflow
│
├── AI_Employee_Vault/
│   ├── Inbox/                    # New files
│   ├── Needs_Action/             # ← Watchers output here
│   ├── Plans/                    # Generated plans
│   ├── Done/                     # Completed items
│   ├── Logs/                     # Audit logs
│   ├── Pending_Approval/         # Awaiting approval
│   ├── Approved/                 # Approved actions
│   └── Rejected/                 # Rejected actions
│
└── sessions/                      # Browser sessions
    ├── wtsapp/                   # WhatsApp session
    └── linkedin/                 # LinkedIn session
```

---

## 🐛 Troubleshooting

### Watcher Not Starting

```bash
# Check PM2 status
pm2 status

# Check logs for errors
pm2 logs gmail_watcher --lines 50

# Try manual run
py watchers/gmail_watcher.py
```

### Authentication Issues

```bash
# Gmail - Delete token and re-authenticate
del token.json
py watchers/gmail_watcher.py

# WhatsApp - Delete session and re-scan QR
rmdir /s /q sessions\wtsapp
py watchers/wtsapp_watcher.py

# LinkedIn - Delete session and re-login
rmdir /s /q sessions\linkedin
py watchers/linkin_watcher.py
```

### Dependencies Missing

```bash
# Install all dependencies
py -m pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2 playwright pyyaml

# Install Playwright browsers
py -m playwright install chromium
```

### PM2 Issues

```bash
# Update PM2
npm install -g pm2

# Clear PM2 and restart
pm2 kill
pm2 start all
pm2 save
```

### Browser Not Opening

```bash
# Run manually with visible output
py watchers/linkin_watcher.py

# Check Playwright installation
py -m playwright install chromium

# Test browser launch
py test_linkedin_browser.py
```

---

## 📈 Performance Monitoring

```bash
# Real-time monitoring dashboard
pm2 monit

# View memory usage
pm2 status

# View CPU usage
pm2 describe gmail_watcher
```

**Typical Resource Usage:**
- Gmail Watcher: ~50MB RAM
- WhatsApp Watcher: ~150MB RAM (browser)
- LinkedIn Watcher: ~150MB RAM (browser)

---

## 🎯 Quick Reference Card

```bash
# START
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"
pm2 start all

# STATUS
pm2 status
pm2 logs

# STOP
pm2 stop all

# RESTART
pm2 restart all

# AUTH (first time only)
py watchers/gmail_watcher.py
py watchers/wtsapp_watcher.py
py watchers/linkin_watcher.py

# PROCESS
py vault_processor.py

# APPROVAL
node .qwen/skills/HITLApprovalHandler/hitl_handler.js check Pending_Approval
```

---

## 📞 Support

### Check System Health

```bash
# All watchers running?
pm2 status

# Any errors in logs?
pm2 logs --lines 100

# Folders exist?
dir AI_Employee_Vault

# Dependencies installed?
py -m pip list
```

### Validation Commands

```bash
# Test HITL handler
node .qwen/skills/HITLApprovalHandler/hitl_handler.js status

# Test vault processor
py vault_processor.py

# Test daily scheduler
py AI_Employee_Vault\Schedulers\daily_scheduler.ps1

# View completion report
type AI_Employee_Vault\Logs\Silver_Complete.md
```

---

## ✅ Success Checklist

- [ ] All watchers show `online` in `pm2 status`
- [ ] No errors in `pm2 logs`
- [ ] Gmail authentication complete (token.json exists)
- [ ] WhatsApp session saved (sessions/wtsapp/ exists)
- [ ] LinkedIn session saved (sessions/linkedin/ exists)
- [ ] Needs_Action folder receives files from watchers
- [ ] Vault processor can process files
- [ ] HITL approval workflow functional
- [ ] Dashboard.md updates on processing
- [ ] Daily scheduler configured (8 AM)

---

**🎉 Your Silver Tier Watcher System is Ready!**

Run `pm2 start all` and let it work for you 24/7!
