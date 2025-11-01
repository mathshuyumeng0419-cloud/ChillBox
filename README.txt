ChillBox - Code Submission Guide

📌 Project Name: ChillBox
A Sokoban-style puzzle game with ice mechanics, Push-pull mechanism，built using pygame.


🖥️ How to Run
1. Make sure Python 3 is installed (version 3.10+ recommended)
2. Install the required external library:
   pip install pygame
3. Run the game using the terminal:
   python "main pro.py"
(Note: the filename includes a space, so quotation marks are required)


📦 External Libraries Used
- The game uses an external graphics library: **pygame**
- This is a **GUI-based application**, so it **cannot run on Ed**
- Please test it in a local Python environment with GUI support


📁 Included Files & Their Purpose
| File/Folder        | Description                                           |
|--------------------|-------------------------------------------------------|
| main pro.py        | Main Python script and entry point of the game        |
| README.txt         | This instruction file                                 |
| img/               | Image resources: player, wall, box, background, etc.  |
| maps/              | Game level files (`.map` format, 16x16 grid each)     |
| maps/level0.map~3.map | Each `.map` file defines a playable game level     |


🎮 Keyboard Controls
- Arrow keys or W/A/S/D: Move the player  
- Space: Toggle between Push and Pull mode (2 pulls per level)  
- R: Restart the current level

📝 Additional Notes
- Level files (`.map`) use a 16×16 integer grid to define walls, boxes, ice, etc.
- The game displays a graphical window and must be run locally
- No audio, video, or networking features are used


Thanks for reviewing this submission!
