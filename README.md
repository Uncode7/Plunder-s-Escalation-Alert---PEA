# PEA — Plunder's Escalation Alert

PEA is a **free and open-source companion application for EVE Online**, created to help players monitor escalation trade chats, calculate travel routes, estimate fuel costs, and organize useful information in one lightweight desktop app.

The project began as a simple escalation alert tool and has gradually grown into a collection of practical utilities for everyday gameplay.

> PEA is an independent community project. It is not affiliated with, maintained by, or endorsed by CCP Games.

---

## Main Features

### Escalation Chat Monitor

PEA monitors selected EVE Online chat logs in real time and alerts the player when a relevant escalation offer appears.

You can configure:

- Which chat channel should be monitored.
- The escalation types you are interested in.
- The regions or solar systems you want to detect.
- The maximum price you are willing to pay.
- Different sound alerts and notification preferences.

This allows you to keep playing normally without constantly watching the escalation trade chat.

PEA only reads the chat log files automatically created by EVE Online. It does not modify or interact directly with the game client.

---

### Region and Solar System Detection

PEA can identify the solar system mentioned in a message and determine which region it belongs to.

This makes it possible to monitor entire regions instead of manually adding every system individually.

For example, you can configure PEA to alert you whenever a matching escalation is offered anywhere inside regions such as:

- Catch
- Tenerifis
- Immensea
- Impass
- Feythabolis
- Esoteria

The available regions depend on the current application data and configuration.

---

### Route Calculator

The Route Calculator helps you evaluate the trip between your current location and the escalation system.

It can display useful travel information such as:

- Starting system.
- Destination system.
- Number of jumps.
- Route distance.
- Estimated travel time.
- Return-trip information.

This makes it easier to decide whether an escalation is worth purchasing before contacting the seller.

---

### Fuel Calculator

PEA can estimate the fuel cost of the planned route.

The calculator helps players understand how much fuel may be required for the trip and how that cost affects the real value of the escalation.

Depending on the selected ship and configuration, the calculation may consider:

- Route distance.
- Fuel consumption.
- Outbound and return travel.
- Estimated total fuel requirement.
- Approximate fuel cost.

A small safety reserve is always recommended before beginning a trip.

---

### Escalation Evaluation

By combining the detected message, system location, route information, sale price, and estimated fuel cost, PEA helps the player quickly evaluate whether an escalation offer is worthwhile.

The application is intended to reduce repetitive manual checks and provide the most important information in one place.

---

### Saved Settings

PEA automatically saves its main settings, including:

- Selected chat log folder.
- Monitored chat channel.
- Escalation filters.
- Region preferences.
- Price limits.
- Route and fuel settings.
- Sound and notification preferences.

After the initial configuration, the application can normally be opened and used without repeating the setup.

---

### Lightweight Operation

PEA is designed to remain open alongside EVE Online with minimal impact on system performance.

Version 0.5.0 introduced major internal optimizations, improved responsiveness, lower CPU usage, and a more stable foundation for future updates.

---

## Download

A portable Windows executable is available in the GitHub Releases section:

[Download PEA v0.5.0](https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA/releases/tag/PEA_V0.5.0)

The portable version does not require installation.

1. Open the release page.
2. Download the portable application package.
3. Extract the files into a folder of your choice, if necessary.
4. Run `PEA.exe`.

Python is not required when using the portable executable.

Windows may display a security warning because PEA is an independent open-source application without a commercial code-signing certificate. The complete source code is available in this repository for inspection.

---

## First-Time Setup

When opening PEA for the first time:

1. Allow the application to detect your EVE Online chat log folder.
2. Select the chat channel used for escalation offers.
3. Choose the escalation types you want to monitor.
4. Configure the desired regions or systems.
5. Set your price limits and alert preferences.
6. Configure the Route Calculator and Fuel Calculator when needed.
7. Start monitoring and leave PEA open while playing.

EVE Online usually stores chat logs inside:

```text
Documents\EVE\logs\Chatlogs
```

If the folder is not detected automatically, it can be selected manually inside PEA.

---

## Using the Escalation Monitor

1. Open PEA.
2. Select the escalation trade chat you want to monitor.
3. Configure the escalation types you are interested in.
4. Select the desired regions or systems.
5. Set a maximum purchase price if needed.
6. Enable monitoring.
7. Keep the application open while EVE Online is running.

When a new matching message appears, PEA will notify you according to your configured alert settings.

Only new messages added while monitoring is active are processed.

---

## Using the Route Calculator

1. Open the Route Calculator.
2. Enter or select your starting system.
3. Enter the escalation destination system.
4. Start the calculation.
5. Review the displayed route, distance, jump count, and estimated travel information.

Always check the current in-game route, sovereignty conditions, possible gate camps, and security risks before traveling.

PEA assists with planning but does not replace player judgment or the in-game map.

---

## Using the Fuel Calculator

1. Open the Fuel Calculator.
2. Select the relevant ship or travel configuration.
3. Enter the required route information.
4. Choose whether the calculation should include the return trip.
5. Review the estimated fuel requirement and cost.
6. Carry an additional safety reserve before leaving.

Fuel calculations are intended as planning estimates. Skills, ship bonuses, fittings, game updates, and other modifiers may affect the actual result.

---

## Running from Source

Developers and users who prefer to inspect or modify the application can run PEA directly from its source code.

Example setup:

```bash
git clone https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA.git
cd Plunder-s-Escalation-Alert---PEA

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
python main.py
```

The exact startup command may change depending on the current project structure.

The `.venv` directory is not included in the repository and should be created locally.

---

## Privacy and Safety

PEA works locally on the user's computer.

The application is designed to:

- Read locally generated EVE Online chat logs.
- Store settings locally.
- Perform route and fuel calculations locally.
- Avoid modifying or injecting code into the EVE Online client.
- Avoid automating gameplay or player input.
- Avoid requiring an EVE Online password.

Never enter your EVE Online account password into PEA or any unofficial third-party application.

---

## Free and Open Source

PEA is completely free to download, use, inspect, and modify under the terms of the repository license.

There are no subscriptions, advertisements, premium features, or paid unlocks.

The source code is publicly available so the community can:

- Inspect how the application works.
- Report bugs.
- Suggest improvements.
- Create translations.
- Contribute code.
- Build customized versions.

Please read the repository's `LICENSE` file for the complete licensing terms.

---

## Contributing

Community participation is welcome.

You can contribute by:

- Reporting bugs through GitHub Issues.
- Suggesting useful features.
- Improving translations.
- Improving the documentation.
- Testing new releases.
- Submitting code through Pull Requests.

When reporting a problem, please include:

- Your PEA version.
- Your Windows version.
- What you were doing when the problem occurred.
- The steps needed to reproduce it.
- Any available error message or log.

---

## Project Goals

PEA aims to remain:

- Free and open source.
- Portable and easy to use.
- Lightweight enough to run alongside EVE Online.
- Useful for both new and experienced players.
- Transparent about how it works.
- Focused on practical player needs.
- Shaped by community feedback.

The project will continue to grow through small and useful tools without attempting to automate or replace gameplay.

---

## Disclaimer

EVE Online and all related names, logos, ships, characters, and assets are the property of CCP Games.

PEA is an unofficial fan-made project and is not affiliated with or endorsed by CCP Games.

Use of the application is the responsibility of the user. Always follow the EVE Online EULA and Terms of Service.

---

## Author

Created by **Plunder Skol** for the EVE Online community.
