"""Games and radio stations the generator knows how to rebuild."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Game:
    id: str
    name: str
    esm: str             # main plugin, used to recognise the game folder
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


GAMES = {
    "fnv": Game("fnv", "Fallout: New Vegas", "FalloutNV.esm", ("Fallout New Vegas",)),
    "fo3": Game("fo3", "Fallout 3", "Fallout3.esm", ("Fallout 3 goty", "Fallout 3")),
}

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
}
