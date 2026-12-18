# Bunny Desktop Pet & Carrot Farm

A retro 16-bit pixel-art **Bunny** desktop companion and **Carrot Meadow Dash** mini-game for **Windows** and **Linux**, featuring 4-sided screen perimeter walking, taskbar/wall/ceiling carrot farming, burrow-hole tunneling, and synthesized retro sound effects.

---

## Quick Start for Windows (1-Click Download — No Coding Required)

1. **[Click Here to Download BunnyPet.exe for Windows](https://github.com)** (or visit the [Releases Page](https://github.com/releases)).
2. Double-click **`BunnyPet.exe`** to launch your bunny onto the taskbar (if Windows SmartScreen prompts once, click **More info** -> **Run anyway**).
3. *(Optional Security Check)* Verify download integrity against **`BunnyPet.exe.sha256`** in PowerShell:
   ```powershell
   Get-FileHash -Algorithm SHA256 .\BunnyPet.exe
   ```

---

## Features & Controls

### 1. Desktop Companion & 4-Sided Screen Walking
- **Floor, Walls & Ceiling:** Your bunny hops across your taskbar, walks up the left and right edges of your screen, and hops upside-down along the top ceiling.
- **Single-Click Cursor Follow:** Single-click the bunny to make it float after your cursor anywhere on screen; single-click again to turn gravity back on.
- **Petting & Tricks:** Rub your cursor over the bunny for happy heart emotes, double-click for a random trick, or right-click to trigger **Joyful Binky Jump**, **360° Backflip Spin**, **Bunny Zoomies**, **Happy Ear Dance**, **Play Dead / Side Flop**, and **Cozy Bunny Loaf (Nap)**.
- **4 Coat Breeds:** Switch anytime between **Snowball White**, **Caramel Lop**, **Oreo Dutch**, and **Strawberry Cream**.

### 2. Carrot Farming & Burrow-Hole Tunneling
- **Plant Anywhere:** Right-click the bunny -> **Plant Carrots (Click Edges / ESC to Exit)** and click along the bottom taskbar, side walls, or top ceiling (`ESC` or Right-Click exits placement mode).
- **Water & Harvest:** Left-click any planted patch to water it for `2x` growth speed. Ripe carrots have a `25s` freshness ring—if unharvested in time (or removed early), the bunny stamps its foot in a grumpy reaction! Eating `4` carrots triggers a cozy **Loaf nap**, while rare **Golden Carrots** trigger a **Super Binky**.
- **Burrow Holes:** Right-click -> **Dig Burrows** to place dirt burrows on any edge so your bunny can tunnel between burrows or curl up inside for a nap (click any burrow to clear it).

### 3. Built-In Mini-Game: Carrot Meadow Dash
- Launch via **Right-Click Bunny -> Play Carrot Meadow Dash**.
- Steer with **Arrow Keys** or **WASD** (`ESC` to exit), collect carrots (`+10 pts`) and **Golden Carrots** (`+50 pts`) to power up and chase garden critters for `+200 pts` bonuses.

---

## Run from Source (Linux / Windows / macOS)

```bash
git clone https://github.com/adon-var/bunny-pet.git
cd bunny-pet
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python bunny_pet.py
```
