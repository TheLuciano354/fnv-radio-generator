"""Games and radio stations the generator knows how to rebuild."""
from dataclasses import dataclass, field

from . import titles
from .creation import rotation


@dataclass(frozen=True)
class Game:
    id: str
    name: str
    esm: str             # main plugin, used to recognise the game folder
    creation: bool = field(default=False, kw_only=True)  # Creation Engine: read by creation.py
    folders: tuple       # folder names under steamapps/common


@dataclass(frozen=True)
class Station:
    id: str
    name: str
    plugin: str          # plugin that owns the radio quest
    quest: str           # EditorID of the quest holding the station's dialogue
    game: str = "fnv"
    addons: tuple = ()   # DLC plugins that extend the station, loaded when installed
    # INFO FormID -> song file to use instead of the one in the plugin ("fixed" mode)
    sound_fixes: dict = field(default_factory=dict)
    # song file name (no extension) -> title, for games whose data has no song titles
    titles: dict = field(default_factory=dict)
    # game state the conditions see; anything not listed counts as 0
    profile: dict = field(default_factory=dict)
    # -- Creation Engine games
    scene: str = ""      # EditorID of the scene the station starts (and starts again) with
    program: object = None  # function that writes the scenes when the game's server decides them
    draws: tuple = ()    # (bag name, bag, scene, phase): songs drawn by the quest's script
    # INFO FormID -> extra keys: "script_fixed" or "wrong", used in "fixed" mode
    line_fixes: dict = field(default_factory=dict)


GAMES = {
    "fnv": Game("fnv", "Fallout: New Vegas", "FalloutNV.esm", ("Fallout New Vegas",)),
    "fo3": Game("fo3", "Fallout 3", "Fallout3.esm", ("Fallout 3 goty", "Fallout 3")),
    "fo4": Game("fo4", "Fallout 4", "Fallout4.esm", ("Fallout 4",), creation=True),
    "fo76": Game("fo76", "Fallout 76", "SeventySix.esm", ("Fallout76", "Fallout 76"), creation=True),
}

# The player has just left Vault 111 and reached the Commonwealth.
COMMONWEALTH = {"GameDaysPassed": 1, "GetStage(MQ102)": 10}
# Lines saying that song 11 (Mighty Mighty Man) is by Tex Beneke; the right ones come after them.
DIAMOND_CITY_FIXES = {"00087766": {"wrong": True}, "00061546": {"wrong": True}}

STATIONS = {
    "rnv": Station(
        id="rnv",
        name="Radio New Vegas",
        plugin="FalloutNV.esm",
        quest="RadioNewVegas",
        # "Stars of the Midnight Range" points to Big Iron's sound in the vanilla game.
        sound_fixes={"0016AD03": "sound\\songs\\radionv\\mus_stars_of_the_midnight_range.mp3"},
    ),
    "bm": Station(
        id="bm",
        name="Black Mountain Radio",
        plugin="FalloutNV.esm",
        quest="RadioBlackMountain",
    ),
    "mmr": Station(
        id="mmr",
        name="Mojave Music Radio",
        plugin="FalloutNV.esm",
        quest="vCountryRadioQuest",
    ),
    "owb": Station(
        id="owb",
        name="Mysterious Broadcast",
        plugin="OldWorldBlues.esm",
        quest="NVDLC03RadioBroadcast",
        # every line has the same placeholder text instead of its song title
        titles={
            "mus_blues_for_you": "Blues for You",
            "mus_jazz_blues_gt": "Jazz Blues",
            "mus_jazz_club_blues_cas": "Jazz Club Blues",
            "mus_joe_cool_cas": "Joe Cool",
            "mus_manhattan": "Manhattan",
            "mus_sleepy_town_blues_cas": "Sleepy Town Blues",
            "mus_slow_bounce": "Slow Bounce",
            "mus_slow_sax_kos": "Slow Sax",
            "mus_why_dont_you_do_right": "Why Don't You Do Right",
            "mus_dlc01_veratheme_01": "Begin Again (tema de Vera)",
        },
    ),
    "gnr": Station(
        id="gnr",
        name="Galaxy News Radio",
        plugin="Fallout3.esm",
        quest="RadioGalaxyNewsQuest",
        game="fo3",
        addons=("BrokenSteel.esm",),
        titles={
            "mus_billieholiday_crazy": "Crazy He Calls Me · Billie Holiday",
            "mus_billieholiday_easy": "Easy Living · Billie Holiday",
            "mus_bobcrosby_happy": "Happy Times · Bob Crosby",
            "mus_bobcrosby_way": "Way Back Home · Bob Crosby",
            "mus_coleporter_anything": "Anything Goes · Cole Porter",
            "mus_dannykaye_civilization": "Civilization · Danny Kaye & The Andrews Sisters",
            "mus_ellafitzgerald_into": "Into Each Life Some Rain Must Fall · Ella Fitzgerald & The Ink Spots",
            "mus_generic_boogie": "Boogie Man",
            "mus_generic_fox": "Fox Boogie",
            "mus_generic_jazzy": "Jazzy Interlude",
            "mus_generic_jolly": "Jolly Days",
            "mus_generic_pink": "I'm Tickled Pink",
            "mus_generic_rhythmforyou": "Rhythm for You",
            "mus_generic_sunning": "Let's Go Sunning",
            "mus_generic_swingdoors": "Swing Doors",
            "mus_inkspots_idont": "I Don't Want to Set the World on Fire · The Ink Spots",
            "mus_inkspots_maybe": "Maybe · The Ink Spots",
            "mus_roybrown_butcher": "Butcher Pete · Roy Brown",
            "mus_roybrown_mighty": "Mighty, Mighty Man · Roy Brown",
            "mus_texbeneke_guy": "A Wonderful Guy · Tex Beneke",
        },
        # The player has just left Vault 101 (the game counts days from 1).
        profile={"GameDaysPassed": 1, "GetPCIsSex(0)": 1},
    ),
    "enc": Station(
        id="enc",
        name="Enclave Radio",
        plugin="Fallout3.esm",
        quest="RadioEnclaveQuest",
        game="fo3",
        titles={
            "mus_enclave_america": "America the Beautiful",
            "mus_enclave_battlehymn": "Battle Hymn of the Republic",
            "mus_enclave_dixie": "Dixie",
            "mus_enclave_montezuma": "Marines' Hymn (Halls of Montezuma)",
            "mus_enclave_presidential": "Hail to the Chief",
            "mus_enclave_stars": "The Stars and Stripes Forever",
            "mus_enclave_washington": "The Washington Post",
            "mus_enclave_yankee": "Yankee Doodle",
        },
        profile={"GameDaysPassed": 1, "GetPCIsSex(0)": 1},
    ),
    "aga": Station(
        id="aga",
        name="Agatha's Station",
        plugin="Fallout3.esm",
        quest="MS17Radio",
        game="fo3",
        titles={
            **{f"mus_violin_noodling_0{i}_radio": f"Improvisación de violín n.º {i}" for i in range(1, 7)},
            "mus_violin_partitano3gigue_bach_radio": "Partita n.º 3, Gigue · J. S. Bach",
            "mus_violin_partitano3p_bach_radio": "Partita n.º 3, Preludio · J. S. Bach",
            "mus_violin_sonatano2grave_bach_radio": "Sonata n.º 2, Grave · J. S. Bach",
            "mus_violin_vc_1stmov_dvorak_radio": "Concierto para violín, 1.er mov. · A. Dvořák",
            "mus_violin_vc_2ndmov_dvorak_radio": "Concierto para violín, 2.º mov. · A. Dvořák",
            "mus_violin_z_sarasate_radio": "Zigeunerweisen · P. de Sarasate",
        },
        profile={"GameDaysPassed": 1, "GetPCIsSex(0)": 1},
    ),
    "dcr": Station(
        id="dcr",
        name="Diamond City Radio",
        plugin="Fallout4.esm",
        quest="RadioDiamondCity",
        game="fo4",
        scene="DiamondCityRadioMusicScene",
        profile=COMMONWEALTH,
        titles=titles.DIAMOND_CITY,
        line_fixes=DIAMOND_CITY_FIXES,
    ),
    "dct": Station(
        id="dct",
        name="Diamond City Radio (Travis seguro)",
        plugin="Fallout4.esm",
        quest="RadioDiamondCity",
        game="fo4",
        scene="DiamondCityRadioMusicScene",
        # after the quest that gives Travis some confidence, which starts in Diamond City
        profile={**COMMONWEALTH, "RadioDCTravisConfident": 1, "GetStageDone(MQ103, 100)": 1},
        titles=titles.DIAMOND_CITY,
        line_fixes=DIAMOND_CITY_FIXES,
    ),
    "cl4": Station(
        id="cl4",
        name="Classical Radio",
        plugin="Fallout4.esm",
        quest="RadioInstituteQuest",
        game="fo4",
        scene="RadioInstituteQuestScene01",
        titles=titles.INSTITUTE,
        line_fixes={
            # song 11 has no script, so the game plays the previous song again
            "0019B4DC": {"script_fixed": "\n".join(
                ["set CurrentSong to 11"]
                + [f"set LastSongPlayed{i:02d} to LastSongPlayed{i - 1:02d}" for i in range(18, 1, -1)]
                + ["set LastSongPlayed01 to CurrentSong"])},
            "0019B4E4": {"wrong": True},  # Mozart's Lacrimosa, whose file isn't in the game
        },
    ),
    "frd": Station(
        id="frd",
        name="Radio Freedom",
        plugin="Fallout4.esm",
        quest="MinutemenCentralQuest",
        game="fo4",
        scene="MinutemenRadioMainLoop",
        # The script shuffles the 11 songs; meaning to avoid the last one, it avoids the next.
        draws=(("NextSong", {"items": list(range(1, 12)), "guard": 1, "guard_fixed": 0}, "MinutemenRadioMainLoop", 4),),
        titles=titles.MINUTEMEN,
        # song 8 points to a test file that isn't in the game, but the song is
        sound_fixes={"MUSRadioMinutemen08": "sound\\fx\\mus\\radio\\minutemen\\mus_radio_minutemen_08.xwm"},
        profile={"GameHour": -1},  # only the lines that don't say what time it is
    ),
    "rdr": Station(
        id="rdr",
        name="Raider Radio",
        plugin="DLCNukaWorld.esm",
        quest="DLC04RadioQuest",
        game="fo4",
        scene="DLC04RadioQuestStationIdentScene01",
        titles=titles.RED_EYE,
        # the player has just become the Overboss
        profile={"GetStageDone(DLC04MQ01, 1000)": 1, "GetIsSex(0)": 1},
    ),
    # Fallout 76: the scenes are in the game's files, the order is decided by Bethesda's servers.
    # What the scripts leave visible: lists that empty and fill up again, the last piece played
    # and, in Pirate Radio, turns of songs, commercials and dramas.
    "apr": Station(
        id="apr",
        name="Appalachia Radio",
        plugin="SeventySix.esm",
        quest="SQ_RadioAppalachia",
        game="fo76",
        program=rotation(("songsData", 1, 0)),
        titles=titles.APPALACHIA,
    ),
    "cl7": Station(
        id="cl7",
        name="Classical Radio",
        plugin="SeventySix.esm",
        quest="SQ_RadioClassical",
        game="fo76",
        program=rotation(("songsData", 1, 0)),
        titles=titles.CLASSICAL_76,
    ),
    "prt": Station(
        id="prt",
        name="Pirate Radio",
        plugin="SeventySix.esm",
        quest="SQ_RadioPirate",
        game="fo76",
        program=rotation(("songsData", 1, 0), ("commercialsData", 1, 0), ("dramasData", 1, 0)),
        titles=titles.PIRATE,
    ),
    "deb": Station(
        id="deb",
        name="The Debunker",
        plugin="SeventySix.esm",
        quest="SDOW_SQ_DebunkerRadio",
        game="fo76",
        program=rotation(("songsData", 3, 2), ("GenericReports", 1, 0)),
        titles=titles.DEBUNKER,
    ),
}
