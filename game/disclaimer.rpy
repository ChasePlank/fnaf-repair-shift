## Shown every time the game starts, before the main menu. Click (or press Enter/Space) to continue.
## Edit the text here; the same credit also rolls in game/credits.rpy.

label splashscreen:
    scene black with None
    $ renpy.pause(0.4, hard=True)
    show text "{size=46}{b}FAN GAME{/b}{/size}\n\n{size=30}Fazbear Afterhours is an unofficial, non-commercial fan game.\n\nFive Nights at Freddy's, Sister Location, Security Breach and Ruin,\nand all their characters, names and designs belong to\n{b}Scott Cawthon{/b} and {b}Steel Wool Studios{/b}, and their partners.\n\nThis game is not made, endorsed or sponsored by them.\nPlease support the official games.{/size}\n\n{size=22}Click to continue{/size}" as disclaimer_text with dissolve
    $ renpy.pause()
    hide disclaimer_text with dissolve
    return

# solid white for the chapter 7 flash (Ren'Py only has built-in black)
image white = "#ffffff"
