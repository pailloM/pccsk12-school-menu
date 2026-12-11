# PCCSK12 School Menu

A Home Assistant custom integration that adds a MenuLogic school menu as a calendar.

The integration fetches menu data from MenuLogic and creates calendar events for each day with menu items.

## Features

- Adds a **School Menu** calendar to Home Assistant.
- Lets you enter a school name and MenuLogic site ID during setup.
- Fetches menus for meal IDs `1` and `2`.
- Schedules meal ID `1` at 8:55 AM and meal ID `2` at 11:45 AM.
- Groups menu items by category in each event description.
- Refreshes menu data periodically.

## Requirements

- Home Assistant 2026.11 or newer for the built-in Marketplace.
- A MenuLogic school site ID.
- A MenuLogic menu that is publicly accessible.

For Plymouth-Canton Community Schools, the default site ID is `801` for Fied Elementary.

## Installation

### Install from the Home Assistant Marketplace

After this repository has been accepted into the Marketplace catalog:

1. In Home Assistant, go to **Settings → Marketplace**.
2. Search for **MenuLogic School Menu**.
3. Open the repository page and select **Install**.
4. Follow any prompts to restart Home Assistant.
5. Go to **Settings → Devices & services → Add integration**.
6. Search for **MenuLogic School Menu**.
7. Enter the school name and its MenuLogic site ID.

The Marketplace is built into Home Assistant 2026.11 and newer. Once the integration is installed, add it through **Settings → Devices & services** if its setup flow does not open automatically.

### Install by GitHub link

Use this method if the repository is not yet in the Marketplace catalog.

1. In Home Assistant, go to **Settings → Marketplace**.
2. Select **Add from link**.
3. Enter this repository’s GitHub address: `https://github.com/pailloM/pccsk12-school-menu`, or use the `owner/repository` format.
4. Select **Add**, then open the repository in the Marketplace and select **Install**.
5. Restart Home Assistant if prompted.
6. Go to **Settings → Devices & services → Add integration**.
7. Search for **MenuLogic School Menu**.
8. Enter the school name and its MenuLogic site ID.

The repository must be public and include `hacs.json` for this installation method.

### Manual installation

1. Download or clone this repository.
2. Copy the `custom_components/pccsk12_school_menu` folder into your Home Assistant configuration directory:

   ```text
   config/
   └── custom_components/
       └── pccsk12_school_menu/
   ```

3. Restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration**.
5. Search for **MenuLogic School Menu**.
6. Enter the school name and its MenuLogic site ID.

## Configuration

During setup, provide:

- **School** — a display name for the calendar.
- **Site ID** — the numeric MenuLogic site ID for that school.

The site ID is available from the MenuLogic calendar page’s network request. The integration currently uses meal IDs `1` and `2` and assigns their calendar times as follows:

| MenuLogic meal ID | Calendar start time |
| --- | --- |
| `1` | 8:55 AM |
| `2` | 11:45 AM |

Times use Home Assistant’s configured time zone. Each event is currently configured to last 30 minutes.

## Calendar events

Each day with menu items appears as a calendar event titled **School menu**. The description lists items grouped by category, for example:

```text
Entree: Breakfast Biscuit, Egg & Cheese Bagel Sandwich
Fruits: Apple Slices, Banana
Milk: Milk - 1%, Milk - Chocolate FF
```

## Troubleshooting

- **The calendar is empty:** Check the Home Assistant logs for `pccsk12_school_menu` errors. Confirm that the site ID is correct and that the MenuLogic menu is available for the selected meal IDs.
- **The integration does not appear after copying files:** Confirm the folder is named `pccsk12_school_menu`, contains `manifest.json`, and Home Assistant has been restarted.
- **The calendar times are wrong:** Check the Home Assistant time zone in **Settings → System → General**.
- **MenuLogic changes its API:** The integration may need an update if the endpoint or response format changes.

## Reporting issues

Please open an issue in this repository and include:

- Your Home Assistant version.
- The integration version.
- Relevant log messages.
- The school site ID, if it is not sensitive.

Do not include cookies, authorization headers, or other credentials.

## Disclaimer

This is a community-created integration and is not affiliated with or supported by MenuLogic or Home Assistant. MenuLogic may change its public website or API without notice.
