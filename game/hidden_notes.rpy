## =============================================================================
## Hidden notes for Explore mode
## Every chapter has hidden notes that explain the lore of that game. They are not
## listed in a location's menu. Pick "Search carefully" to find them one at a time.
## Everything here is checked against the FNAF wiki and other write-ups of the games.
## Anything that is only a fan theory starts with the tag "(this is only a theory)",
## in the note's title and at the front of its text. That includes who broke
## Glamrock Bonnie, which the games never say.
## Keep text free of square brackets and curly braces, since Explore says it as dialogue.
## =============================================================================

init 1 python:
    H = "Hidden note"

    HIDDEN_NOTES = {
        "ch1": [
            ("ch1_news", "Behind the office poster", H, "Newspaper clippings",
             "A newspaper clipping can show up in the first game as a rare easter egg. The reports describe children vanishing from a pizzeria with no bodies found, and a man in a cartoon mascot costume who lured them into a back room. A suspect was convicted. The game never gives the children's names."),
            ("ch1_missing", "Under the show stage", H, "The five children",
             "The Missing Children Incident left five victims. Which child is inside which animatronic is pieced together from later games: Gabriel with Freddy, Jeremy with Bonnie, Susie with Chica, Fritz with Foxy, and a fifth child with Golden Freddy. The name Cassidy for the fifth child is mostly theorized."),
            ("ch1_year", "The office calendar", H, "When this happens",
             "The first game is generally dated to 1993. Its prequel, Five Nights at Freddy's 2, is set in 1987. In Phone Guy's calls the animatronics have performed the same songs for about twenty years."),
            ("ch1_mike", "The security desk drawer", H, "Mike Schmidt",
             "Mike Schmidt, the guard of the first game, finishes his week and is fired at the end. That is the last the first game says about him."),
        ],
        "ch2": [
            ("ch2_prequel", "Behind the Prize Corner", H, "A prequel",
             "Five Nights at Freddy's 2 looks like a sequel, but the paycheck at the end is dated November 12, 1987, so it takes place before the first game. The Toy animatronics were built to replace the older ones for the re-opening in November 1987."),
            ("ch2_gifts", "The Puppet's box", H, "Give Gifts, Give Life",
             "In one minigame the Puppet gives presents to children, then gives them life. Each child ends up as an animatronic head: Chica top left, Freddy top right, Bonnie bottom left, Foxy bottom right. A fifth child briefly appears in the middle."),
            ("ch2_bite87", "The party room", H, "The Bite of '87",
             "Phone Guy says an animatronic bit a customer at a party, and the victim lost the frontal lobe of their brain. The victim survived. The game never says who the victim was or which animatronic did it."),
            ("ch2_bite_theory", "The Parts and Service shelf", H, "(this is only a theory) Who bit in '87",
             "(this is only a theory) Many fans say the victim was Jeremy Fitzgerald, the guard you play, and that Mangle did the biting. Others blame a different Toy animatronic. The game confirms neither the victim nor the animatronic."),
            ("ch2_fritz", "The custom night", H, "Fritz Smith",
             "The seventh night is played as a different guard, Fritz Smith. He is fired when he completes it."),
        ],
        "ch3": [
            ("ch3_thirty", "Behind the attraction sign", H, "Thirty years later",
             "The third game takes place about thirty years after the old pizzeria. The restaurant's history has turned into a horror legend, and Fazbear's Fright was built as an attraction using salvaged items."),
            ("ch3_afton", "The Night 5 minigame", H, "Who Springtrap is",
             "The Night 5 minigame shows William Afton hiding from the ghosts of the children in an old Spring Bonnie suit. Moisture reaches its springlocks, they fail, and he is crushed inside it. Decades later, staff find the suit and reuse it for the attraction."),
            ("ch3_nights", "The monitor room", H, "The Nights 1 to 4 minigames",
             "After Nights 1 to 4 you play short minigames as Freddy, Bonnie, Chica and Foxy. In each one, a purple figure, William Afton, takes the animatronic apart."),
            ("ch3_endings", "The end of the hallway", H, "Two endings",
             "If you earn the cake in the minigames, the good ending shows the children receiving cake and fading away, leaving their masks behind. In the bad ending the masks' lights stay on. After Night 5 a newspaper says Fazbear's Fright burned down, and Springtrap survives, which Sister Location later confirms."),
        ],
        "ch4": [
            ("ch4_diner", "The party hat on the shelf", H, "Fredbear's Family Diner",
             "The minigames are set at Fredbear's Family Diner, where a yellow bear animatronic called Fredbear performs. The diner is presumed to have closed after the Bite of '83, and Phone Guy later calls it closed for years."),
            ("ch4_brother", "The hallway door", H, "The older brother",
             "In the last minigame the child's older brother and his friends carry him to Fredbear. The brother holds a Foxy mask. They lift the child to Fredbear's mouth, and the suit bites down on his head. It is the clearest picture of the Bite of '83."),
            ("ch4_nightmares", "The closet door", H, "Real or imagined",
             "The nightmare animatronics are Freddy, Bonnie, Chica and Foxy, with Foxy joining on Night 2, then Nightmare Fredbear from Night 5 and a shadowy Nightmare. The wiki says they appear to move but are illusions caused by hallucinogenic gas, and their true forms are suit parts on stands."),
            ("ch4_halloween", "The window", H, "Not everything is canon",
             "The Halloween Edition adds extra nightmare animatronics. According to the wiki, Scott Cawthon said they are non-canon, except Nightmare Balloon Boy, though that statement is unclear because some of them appear in other games."),
        ],
        "ch5": [
            ("ch5_rental", "The reception area", H, "Circus Baby's Entertainment and Rental",
             "The facility in Sister Location is an underground site that rents animatronics out for birthday parties. It was formerly owned by Afton Robotics, LLC. Its animatronics come from Circus Baby's Pizza World, a sister location that shut down after supposed gas leaks."),
            ("ch5_elizabeth", "The Circus Gallery wall", H, "Elizabeth Afton",
             "Circus Baby is haunted by Elizabeth Afton, William Afton's daughter, who died when Baby's claw grabbed her. Sister Location only hints at this. Freddy Fazbear's Pizzeria Simulator says plainly that Baby is Elizabeth."),
            ("ch5_michael", "The elevator panel", H, "Michael's mission",
             "The player is Michael Afton, sent by his father William to the facility to find Elizabeth, Michael's younger sister. The game doesn't tell you who you are until a cutscene unlocked by beating a Golden Freddy preset in the custom night on Very Hard."),
            ("ch5_ennard", "The Scooping Room window", H, "Ennard",
             "Ennard is a tangle of wires made from the scooped endoskeletons of the Funtime animatronics. The pieces share one mind, and the ending shows Ennard crawling into Michael's body to leave the facility."),
        ],
        "ch6": [
            ("ch6_henry", "The cassette tape box", H, "The Cassette Man",
             "The voice on the tapes is Henry Emily, William Afton's old partner and a co-founder of the Fazbear company. He lost his daughter Charlotte, and the Completion ending reveals the new pizzeria is a trap he set."),
            ("ch6_graves", "The back wall", H, "The graves",
             "The Lorekeeper ending shows gravestones with first names only. Their layout matches the animatronic heads in the gift minigame of Five Nights at Freddy's 2, which is why fans use them to name the children's souls."),
            ("ch6_elizabeth", "Scrap Baby's room", H, "Scrap Baby's secret",
             "In the Completion ending Scrap Baby starts talking to the player, until Henry cuts her off and says she is haunted by William's own daughter, Elizabeth."),
            ("ch6_lefty", "The alley floor", H, "Lefty",
             "Lefty is an animatronic built by Henry Emily himself, made to hold the soul of his daughter Charlotte, called Charlie. She is the spirit of the Puppet."),
        ],
        "ch7": [
            ("ch7_gregory", "Freddy's charging station", H, "Gregory and Freddy",
             "Gregory is a boy locked in the Pizzaplex overnight. Glamrock Freddy has a hidden chest cavity behind his stomach plate where Gregory can hide, and at some moments control him."),
            ("ch7_vanessa", "The security office", H, "Vanessa and Vanny",
             "Vanessa the security guard and Vanny, the figure in the rabbit mask, are the same person. A virus called Glitchtrap is manipulating her and has put a virus into the animatronics and the Pizzaplex's computer systems. Audio logs show she has seen several therapists."),
            ("ch7_burntrap", "Below the Pizzaplex", H, "The Afton ending",
             "In one ending, Gregory and Freddy reach the ruins of the old Freddy Fazbear's Pizza under the Pizzaplex and fight Burntrap, William Afton in a burned animatronic body. Set him on fire enough times and the underground pizzeria comes down."),
            ("ch7_roxy", "Roxy Raceway pit", H, "Roxy's eyes",
             "In Ruin, Roxy hunts Gregory because he stole her eyes. After Cassie disables her with the Faz-Wrench, Roxy apologizes, and later she defends Cassie."),
            ("ch7_monty", "Monty's golf course", H, "Monty's claws",
             "In Security Breach, Gregory drops Monty from the catwalks and Freddy takes Monty's claws. In Ruin, Monty is shattered and more feral, and an electrified panel kills him while he chases Cassie through the log ride."),
            ("ch7_eclipse", "The Daycare", H, "Eclipse",
             "In Ruin, Sun and Moon are fighting. Sun asks Cassie to turn on the generators and reboot him with the Faz-Wrench. That creates a third personality, Eclipse, who sends her outside because he thinks the Daycare needs cleaning."),
            ("ch7_mimic", "The Roxy-Talky", H, "The voice that isn't Gregory",
             "In Ruin, Gregory is trapped under Roxy Raceway. The Gregory who talks to Cassie over the Roxy-Talky is the Mimic. The real Gregory only calls near the end, to say he isn't at the Pizzaplex."),
            ("ch7_bonnie_fact", "Behind Bonnie Bowl", H, "Glamrock Bonnie",
             "In Security Breach, Bonnie appears only as a wall advertisement at Bonnie Bowl, and notes suggest he was decommissioned and replaced by Monty. In Ruin a badly damaged Glamrock Bonnie is found in a hidden room behind the bowling alley. The games never say who damaged him."),
            ("ch7_bonnie_theory", "The bowling lanes", H, "(this is only a theory) Who broke Bonnie",
             "(this is only a theory) The most common guess is Monty, since he took Bonnie's place and his claws were upgraded around then. Another reading says Monty looked up to Bonnie, and that the Staff Bot parts and bowling balls in the walls point to a robot, after Security Breach. None of this is confirmed."),
        ],
    }

    for _e in EXPLORE:
        _ids = [i[0] for i in _e[3]]
        for _n in HIDDEN_NOTES.get(_e[0], []):
            if _n[0] not in _ids:
                _e[3].append(_n)
