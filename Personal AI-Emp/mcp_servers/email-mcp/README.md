# Email MCP Server

Silver Tier MCP server for drafting and sending emails via Gmail API with HITL (Human-In-The-Loop) approval workflow.

## Features

- **draft_email**: Create email drafts saved as `.md` in `/Plans`
- **send_email**: Send emails via Gmail API (only after HITL approval)
- **list_drafts**: List all email drafts in `/Plans`
- **get_draft**: Get a specific draft by filename

## Installation

```bash
# Navigate to project root
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"

# Install dependencies
cd mcp_servers/email-mcp
npm install
```

## Setup

### 1. Google API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download `credentials.json`
6. Place in project root: `Personal AI-Emp/credentials.json`

### 2. Authenticate

First run will require authentication. Follow the OAuth flow to generate `token.json`.

## Running the Server

### As MCP Server (Recommended)

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["mcp_servers/email-mcp/index.js"],
      "cwd": "C:/Users/alira/Desktop/hacakathon/Personal AI-Emp"
    }
  }
}
```

### Standalone Mode

```bash
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"
node mcp_servers/email-mcp/index.js
```

## Usage

### Draft an Email

```json
{
  "tool": "draft_email",
  "arguments": {
    "to": "client@example.com",
    "subject": "Project Proposal",
    "body": "Dear Client,\n\nThank you for your interest in our services...\n\nBest regards,\nYour Name",
    "cc": "manager@example.com",
    "priority": "high"
  }
}
```

**Output:** Draft saved to `Plans/email_draft_2024-01-01T10-00-00.md`

### List Drafts

```json
{
  "tool": "list_drafts"
}
```

### Get Draft

```json
{
  "tool": "get_draft",
  "arguments": {
    "filename": "email_draft_2024-01-01T10-00-00.md"
  }
}
```

### Send Email (HITL Required)

```json
{
  "tool": "send_email",
  "arguments": {
    "draft_file": "email_draft_2024-01-01T10-00-00.md",
    "confirm_send": true
  }
}
```

**Note:** `confirm_send: true` is required as a safety measure to prevent accidental sending.

## HITL Workflow

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────┐
│ draft_email │────▶│  /Plans/     │────▶│   Review    │────▶│ send_email│
│             │     │  email_draft │     │  (Human)    │     │          │
└─────────────┘     └──────────────┘     └─────────────┘     └──────────┘
                                                 │
                                                 ▼
                                          ┌──────────────┐
                                          │  Approved?   │
                                          └──────────────┘
```

### Approval Checklist

Before sending, verify:
- [ ] Recipient email address is correct
- [ ] Subject line is clear and appropriate
- [ ] Body content is professional
- [ ] CC recipients are necessary
- [ ] Priority level is appropriate
- [ ] No sensitive information exposed

## File Structure

```
Personal AI-Emp/
├── mcp.json                          # MCP server configuration
├── mcp_servers/
│   └── email-mcp/
│       ├── index.js                  # Main server
│       ├── package.json              # Dependencies
│       └── README.md                 # This file
├── AI_Employee_Vault/
│   ├── Plans/
│   │   └── email_draft_*.md          # Email drafts
│   └── Logs/
│       └── sent_email_*.md           # Sent email logs
└── credentials.json                  # Google API credentials (user-provided)
```

## Draft File Format

```markdown
---
type: Email Draft
to: client@example.com
subject: Project Proposal
cc: manager@example.com
priority: high
status: draft
created: 2024-01-01T10:00:00Z
hitl_required: true
---

# Email Draft: Project Proposal

**To:** client@example.com  
**CC:** manager@example.com  
**Priority:** high  
**Status:** Draft (requires approval)

---

## Message Body

Dear Client,

Thank you for your interest...

---

## Approval Required (HITL)

- [ ] Review email content
- [ ] Verify recipient address
- [ ] Check tone and attachments
- [ ] Approve for sending
- [ ] Send via send_email function
```

## Testing

### Test Draft

```bash
# Using curl with MCP protocol or use MCP client
# Example with Claude Desktop or similar MCP client

# 1. Draft a test email
call_tool draft_email {
  "to": "test@example.com",
  "subject": "Test Email",
  "body": "This is a test email from MCP Server",
  "priority": "normal"
}

# 2. Verify draft was created
ls AI_Employee_Vault/Plans/email_draft_*.md

# 3. View draft content
cat AI_Employee_Vault/Plans/email_draft_*.md
```

### Test Send (Requires Auth)

```bash
# 1. Ensure credentials.json is in place
# 2. Complete OAuth flow to generate token.json
# 3. Send the draft

call_tool send_email {
  "draft_file": "email_draft_2024-01-01T10-00-00.md",
  "confirm_send": true
}

# 4. Check Logs for sent email
ls AI_Employee_Vault/Logs/sent_email_*.md
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `credentials.json not found` | Missing Google API credentials | Download from Google Cloud Console |
| `Authentication required` | No valid token | Complete OAuth flow |
| `confirm_send must be true` | Safety check failed | Set `confirm_send: true` |
| `Draft file not found` | Invalid filename | Use `list_drafts` to find valid files |
| `Invalid draft format` | Missing YAML frontmatter | Ensure draft has proper format |

## Security Notes

- Never commit `credentials.json` or `token.json` to version control
- Always review drafts before sending
- Use `confirm_send` flag to prevent accidental sends
- Sent emails are logged in `Logs/` for audit trail

## Troubleshooting

### Token Expired

Delete `token.json` and re-authenticate.

### Permission Denied

Ensure Gmail API is enabled in Google Cloud Console.

### Draft Not Sending

Check that:
1. Draft has valid YAML frontmatter
2. `to` and `subject` fields exist
3. `confirm_send` is `true`
4. Internet connection is active

## License

MIT
