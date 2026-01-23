# Coding Odyssey - Game Prototype Setup Instructions

## ✅ What's Been Created

### 1. **Web-Based Game Integration**
   - Game route: `/play` (requires login)
   - Full Phaser.js game running in browser
   - Connected to existing Flask authentication
   
### 2. **Database Updates**
   - Added `game_data` JSON field to Student model
   - Added `hp`, `max_hp`, `runes_collected` fields
   - Stores inventory, pets, unlocked worlds, position

### 3. **Game API Endpoints**
   - `GET /api/game/load` - Load player game data
   - `POST /api/game/save` - Save game progress
   - `GET /api/game/questions` - Fetch STEM questions for battles
   - `POST /api/game/battle/complete` - Award XP and items after battle

### 4. **Working Prototype Features**
   ✅ Player movement (WASD/Arrow keys)
   ✅ Odyssey Academy hub map with walls
   ✅ NPC interactions (Press E to talk)
   ✅ Dialogue system with multiple messages
   ✅ OmniPad device (Press I to open)
   ✅ Battle system with STEM questions
   ✅ Real-time XP rewards
   ✅ HP system
   ✅ Collision detection

## 🚀 How to Run

### 1. Update Database
```bash
cd c:\Users\yifan\Downloads\stem_star
python
```

Then in Python:
```python
from app import app, db
with app.app_context():
    db.create_all()
exit()
```

### 2. Start Flask Server
```bash
python app.py
```

### 3. Access the Game
1. Go to `http://localhost:5000`
2. Login with your account
3. Click **"🎮 Play Game"** in the navigation
4. Game will load in full screen!

## 🎮 Game Controls

- **WASD** or **Arrow Keys** - Move player
- **E** - Talk to NPCs / Progress dialogue
- **I** - Open/Close OmniPad device
- **B** - Test battle system

## 🎯 Current NPCs

1. **Director Synthesis** (center) - Explains the main mission
2. **Prof. Algorithm** (left side) - Teaches Python

## ⚔️ Battle System

- Press **B** to start a test battle
- Answer STEM questions correctly to deal damage
- Wrong answers = you take damage
- Victory = +50 XP automatically added to your account!

## 📊 What Works

✅ Player data syncs with your existing account
✅ XP earned in battles updates your dashboard
✅ Level ups work
✅ Game saves automatically
✅ NPCs have full dialogue trees
✅ OmniPad shows your stats in real-time

## 🔧 Next Steps to Expand

### Add More Content:
1. Create Universe 1 (Technova) map
2. Add monster encounters in tall grass
3. Implement pet capture system
4. Add more NPCs with quests
5. Create training system
6. Add more STEM questions to database

### Visual Improvements:
1. Replace colored squares with pixel art sprites
2. Add animations (walking, battling)
3. Add particle effects
4. Background music and sound effects

### Game Systems:
1. Quest/mission tracking
2. Item inventory UI
3. Pet management
4. Crafting system
5. Multiplayer sharing platform

## 📁 File Structure

```
stem_star/
├── app.py (added game routes & API)
├── models.py (added game_data fields)
├── templates/
│   ├── game.html (NEW - full Phaser.js game)
│   └── dashboard.html (updated with Play Game link)
└── game/ (old Pygame prototype - can be deleted)
```

## 🎨 Customization

### Add More Questions
Edit the `/api/game/questions` route in `app.py` to add more STEM questions.

### Change Game Size
Edit `config` in `game.html`:
```javascript
width: 1280,  // Change width
height: 720,  // Change height
```

### Adjust Player Speed
In `game.html`, find:
```javascript
const speed = 200;  // pixels per second
```

## 🐛 Troubleshooting

**Game won't load?**
- Check browser console (F12) for errors
- Make sure you're logged in
- Clear browser cache

**XP not updating?**
- Check Flask console for API errors
- Verify database was updated with new fields

**Can't move?**
- Click on the game canvas first
- Make sure no dialogue boxes are open

## 🎉 You Now Have:

A fully playable web-based RPG integrated into your STEM learning platform where:
- Students login with their existing accounts
- Play an adventure game that teaches STEM
- Earn real XP that shows on their dashboard
- Battle monsters by answering questions
- Explore the Academy and talk to NPCs
- Track progress with the OmniPad device

**This is a complete foundation to build the full Coding Odyssey game!** 🚀

