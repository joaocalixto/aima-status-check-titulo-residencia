# AIMA Portal Status Checker

An automated web scraper that checks your AIMA (Agência para a Integração, Migrações e Asilo) portal renewal request status daily and sends notifications to Discord.

## Features

- 🤖 Automated login to AIMA renewal portal
- 📊 Status extraction from portal dashboard
- 💬 Discord webhook notifications with embedded messages
- 📝 Comprehensive logging with timestamps
- 📸 Automatic screenshots on errors and success
- ⏰ Daily scheduling via cron job (09:00 AM)

## Prerequisites

- Python 3.8 or higher
- Google Chrome browser (for Selenium)
- macOS (for cron scheduling)

## Installation

### 1. Clone or Download the Repository

```bash
cd /Users/joaojosechagas/Documents/GitHub/aima-portal
```

### 2. Install Dependencies

```bash
pip3 install -r requirements.txt
```

This will install:
- `seleniumbase` - Web automation framework
- `requests` - HTTP library for Discord webhooks
- `python-dotenv` - Environment variable management

### 3. Install Chrome Driver

SeleniumBase will automatically download and manage the Chrome driver, but make sure Google Chrome is installed on your system.

### 4. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

```bash
nano .env
```

Required variables:
- `AIMA_EMAIL` - Your email for AIMA portal
- `AIMA_TITULO` - Your título de residência number
- `AIMA_PASSWORD` - Your portal password
- `DISCORD_WEBHOOK_URL` - Your Discord webhook URL
- `PORTAL_URL` - AIMA portal login URL

**Important:** Never commit the `.env` file to git. It's already included in `.gitignore`.

## Usage

### Manual Testing

Run the scraper manually to test it:

```bash
python3 scraper.py
```

The browser will open (non-headless mode for debugging), log in, extract the status, and send a Discord notification.

### Setting Up Daily Automation

Use the provided setup script to configure the cron job:

```bash
chmod +x setup_cron.sh
./setup_cron.sh
```

This script will:
1. Verify your Python installation
2. Check for required files
3. Add a cron job to run daily at 09:00 AM
4. Backup your existing crontab

The cron job will run the scraper automatically every day at 09:00 AM.

### Managing the Cron Job

View your cron jobs:
```bash
crontab -l
```

Edit cron jobs manually:
```bash
crontab -e
```

Remove all cron jobs (use with caution):
```bash
crontab -r
```

Remove only the AIMA scraper job:
```bash
crontab -l | grep -v "scraper.py" | crontab -
```

## Logs

The scraper generates two log files:

1. **scraper.log** - Detailed scraper activity logs
   ```bash
   tail -f scraper.log
   ```

2. **cron.log** - Cron job execution logs
   ```bash
   tail -f cron.log
   ```

## Screenshots

Screenshots are automatically saved in the project directory:
- `success_YYYYMMDD_HHMMSS.png` - Successful status checks
- `error_YYYYMMDD_HHMMSS.png` - Error screenshots
- `no_status_YYYYMMDD_HHMMSS.png` - When status element not found

## Discord Notifications

The scraper sends embedded messages to Discord with:
- ✅ Success notifications (green) with current status
- ❌ Error notifications (red) with error details
- Timestamp of the check
- Formatted status information

## Troubleshooting

### Cron Job Not Running

1. **Check if cron service is running:**
   ```bash
   sudo launchctl list | grep cron
   ```

2. **Verify cron has Full Disk Access:**
   - Go to System Preferences > Security & Privacy > Privacy
   - Select "Full Disk Access"
   - Add `/usr/sbin/cron`

3. **Check cron logs:**
   ```bash
   tail -f cron.log
   ```

### Login Failures

1. **Verify credentials in `.env` file**
2. **Check if portal URL has changed**
3. **Look at error screenshots** in the project directory
4. **Check scraper.log** for detailed error messages

### Element Not Found Errors

The portal structure may have changed. Check the screenshots and update the selectors in `scraper.py`:
- Login fields: `#P9999_USERNAME`, `#P9999_TITULO_RESIDENCIA`, `#P9999_PASSWORD`
- Status element: `.pedido-step.active`

### Discord Notifications Not Sending

1. **Verify webhook URL** in `.env` file
2. **Test webhook manually:**
   ```bash
   curl -X POST -H "Content-Type: application/json" \
   -d '{"content": "Test message"}' \
   YOUR_WEBHOOK_URL
   ```
3. **Check if webhook is still valid** in Discord server settings

### Browser Not Opening

If running in headless mode and you want to see the browser:
- Edit `scraper.py`
- Change `headless=False` to `headless=True` in the `SB()` initialization

### Mac Sleep Issues

If your Mac sleeps, the cron job won't run. Options:
1. Keep your Mac awake using `caffeinate`
2. Adjust Energy Saver settings
3. Use `pmset` to schedule wake times
4. Consider running on a server or Raspberry Pi

## Configuration Options

### Changing Browser Mode

In `scraper.py`, modify the SeleniumBase initialization:

```python
# Visible browser (current setting)
with SB(uc=True, headless=False) as sb:

# Headless mode (invisible)
with SB(uc=True, headless=True) as sb:
```

### Changing Schedule Time

Edit the cron job to run at a different time:

```bash
crontab -e
```

Cron format: `minute hour day month weekday command`

Examples:
- `0 9 * * *` - Daily at 09:00 AM (current)
- `0 14 * * *` - Daily at 02:00 PM
- `0 9 * * 1` - Every Monday at 09:00 AM
- `0 9,18 * * *` - Daily at 09:00 AM and 06:00 PM

## Project Structure

```
aima-portal/
├── scraper.py          # Main scraper script
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (not in git)
├── .env.example        # Example environment file
├── .gitignore          # Git ignore rules
├── setup_cron.sh       # Cron job setup script
├── README.md           # This file
├── scraper.log         # Scraper logs (generated)
├── cron.log            # Cron execution logs (generated)
└── *.png               # Screenshots (generated)
```

## Security Notes

- Never share your `.env` file
- Never commit credentials to git
- Keep your Discord webhook URL private
- Regularly update your dependencies
- Use strong, unique passwords

## Contributing

To modify the scraper:
1. Test changes manually first
2. Check logs for any errors
3. Update documentation if needed
4. Consider backup/restore of crontab

## License

This is a personal automation tool. Use at your own risk.

## Support

If you encounter issues:
1. Check the troubleshooting section
2. Review log files (`scraper.log`, `cron.log`)
3. Check screenshots for visual debugging
4. Verify portal structure hasn't changed

---

**Note:** This scraper is for personal use. Always respect the AIMA portal's terms of service and rate limits.

