"""Song titles for the games that only have file names: {file name without extension: title}."""


def _table(prefix, text):
    rows = (line.split("|") for line in text.strip().splitlines())
    return {prefix + stem.strip(): title.strip() for stem, title in rows}


DIAMOND_CITY = {
    **_table("mus_radio_diamond_", """
billieholiday_crazyhecallsme | Crazy He Calls Me · Billie Holiday
billieholiday_easyliving | Easy Living · Billie Holiday
bobcrosby_happytimes | Happy Times · Bob Crosby
bobcrosby_waybackhome | Way Back Home · Bob Crosby
coleporter_anythinggoes | Anything Goes · Cole Porter
dannykaye_civilization | Civilization · Danny Kaye & The Andrews Sisters
ellafitzgerald_intoeachlife | Into Each Life Some Rain Must Fall · Ella Fitzgerald & The Ink Spots
theinkspots_idontwanttoset | I Don't Want to Set the World on Fire · The Ink Spots
theinkspots_maybe | Maybe · The Ink Spots
roybrown_butcherpetepart1 | Butcher Pete (Part 1) · Roy Brown
roybrown_mightymightyman | Mighty Mighty Man · Roy Brown
texbenekeawonderfulguy | A Wonderful Guy · Tex Beneke
billywardandthedominoes_sixtyminuteman | Sixty Minute Man · Billy Ward & The Dominoes
bettyhutton_hesademon | He's a Demon, He's a Devil, He's a Doll · Betty Hutton
bettyhutton_itsaman | It's a Man · Betty Hutton
bingcrosby_accentuatethepositive | Ac-Cent-Tchu-Ate the Positive · Bing Crosby & The Andrews Sisters
bingcrosby_pistolpackinmama | Pistol Packin' Mama · Bing Crosby & The Andrews Sisters
ellafitzgerald_undecided | Undecided · Ella Fitzgerald
frankiecarle_onemoretomorrow | One More Tomorrow · Frankie Carle
johnnymercer_personality | Personality · Johnny Mercer
louisjordan_keepaknockin | Keep A-Knockin' · Louis Jordan
connieallen_rocket69 | Rocket 69 · Connie Allen
bigmaybelle_wholelottashakingoinon | Whole Lotta Shakin' Goin' On · Big Maybelle
eltonbritt_uraniumfever | Uranium Fever · Elton Britt
wynonieharris_grandmaplaysthenumbers | Grandma Plays the Numbers · Wynonie Harris
roybrown_butcherpetepart2 | Butcher Pete (Part 2) · Roy Brown
theinkspots_itsalloverbutthecrying | It's All Over but the Crying · The Ink Spots
roybrown_goodrockintonight | Good Rockin' Tonight · Roy Brown
thethreesuns_worryworryworry | Worry, Worry, Worry · The Three Suns
raysmith_rightbehindyoubaby | Right Behind You Baby · Ray Smith
sheldonallman_crawloutthroughthefallout | Crawl Out Through the Fallout · Sheldon Allman
thefivestars_atombombbaby | Atom Bomb Baby · The Five Stars
warrensmith_uraniumrock | Uranium Rock · Warren Smith
natkingcole_orangecoloredsky | Orange Colored Sky · Nat King Cole
skeeterdavis_theendoftheworld | The End of the World · Skeeter Davis
bobcrosby_dearheartsandgentlepeople | Dear Hearts and Gentle People · Bob Crosby
"""),
    **_table("mus_magnolia_", """
babyitsjustyou_radio | Baby It's Just You · Magnolia
goodneighbor_radio | Good Neighbor · Magnolia
imtheoneyourelookinfor_radio | I'm the One You're Looking For · Magnolia
manenough_radio | Man Enough · Magnolia
traintrain_radio | Train Train · Magnolia
"""),
}

INSTITUTE = _table("mus_institute_", """
bach_suiteineminorbwv996 | Suite en mi menor, BWV 996 · J. S. Bach
brahms_tragicovertureop81 | Obertura trágica, Op. 81 · Brahms
camillesaintsaens_carnivalcuckoos | El carnaval de los animales: el cuco · Saint-Saëns
camillesaintsaens_carnivalelephants | El carnaval de los animales: el elefante · Saint-Saëns
camillesaintsaens_carnivalswan | El carnaval de los animales: el cisne · Saint-Saëns
chechova_troipolkasdessalonop7 | Tres polcas de salón, Op. 7 · Smetana
chopin_introductionpolonaisebrillantincmaj | Introducción y polonesa brillante en do mayor · Chopin
chopin_nocturneeflatmajor | Nocturno en mi bemol mayor · Chopin
debussy_lamer | La mer · Debussy
debussy_nocturnes1nuages | Nocturnos: Nubes · Debussy
elgar_nimrod | Variaciones Enigma: Nimrod · Elgar
elgar_salutdamor | Salut d'amour · Elgar
grieg_peergyntmorningmood | Peer Gynt: La mañana · Grieg
grieg_peergyntmountainking | Peer Gynt: En la gruta del rey de la montaña · Grieg
holst_mars | Los planetas: Marte · Holst
liszt_consolationsno3 | Consolación n.º 3 · Liszt
liszt_hungarianrhapsodyno2 | Rapsodia húngara n.º 2 · Liszt
moravec_balladingminorop23 | Balada en sol menor, Op. 23 · Chopin
mussorgsky_gopak | Gopak · Músorgski
mussorgsky_meditation | Meditación · Músorgski
rimskykorsakov_scheherezade | Scheherezade · Rimski-Kórsakov
scarlatti_sonatainfminor | Sonata en fa menor · Scarlatti
smetana_strqurtetno12eflatmajorop127 | Cuarteto de cuerda n.º 12, Op. 127 (Smetana, según el juego)
strauss_bluedanubewaltz | El Danubio azul · Strauss
tchaikovsky_marcheslave | Marcha eslava · Chaikovski
tchaikovsky_swanlakefinale | El lago de los cisnes: final · Chaikovski
wagner_faustoverture | Obertura Fausto · Wagner
wagner_rideofthevalkyries | La cabalgata de las valquirias · Wagner
""")

MINUTEMEN = {f"mus_radio_minutemen_{i:02d}": f"Tema de los Minutemen n.º {i}" for i in range(1, 12)}

RED_EYE = _table("mus_radio_redeye_", """
01_gimmiewhatyougot | Gimme What You Got · Red Eye
02_quitraidinmyheart | Quit Raidin' My Heart · Red Eye
03_onelastscore | One Last Score · Red Eye
04_thelegendofredeyev1 | The Legend of Red Eye (1.ª versión) · Red Eye
05_thelegendofredeyev2 | The Legend of Red Eye (2.ª versión) · Red Eye
06_thelegendofatlasp1 | The Legend of Atlas (1.ª parte) · Red Eye
07_thelegendofatlasp2 | The Legend of Atlas (2.ª parte) · Red Eye
""")

APPALACHIA = _table("mus_radio_76_general_", """
andrewssisters_straightenupandflyright | Straighten Up and Fly Right · The Andrews Sisters
bobwillis_bubblesinmybeers | Bubbles in My Beer · Bob Wills
benselvin_happydaysarehereagain | Happy Days Are Here Again · Ben Selvin
billieholidaycrazyhecallsme | Crazy He Calls Me · Billie Holiday
bingcrosbyandrewssisters_dontfencemein | Don't Fence Me In · Bing Crosby & The Andrews Sisters
bingcrosbyandrewssisters_pistolpackinmama | Pistol Packin' Mama · Bing Crosby & The Andrews Sisters
blindwilliejohnson_nobodysfaultbutmine | Nobody's Fault but Mine · Blind Willie Johnson
bobcrosby_dearheartsandgentlepeople | Dear Hearts and Gentle People · Bob Crosby
copilot_countryroads | Take Me Home, Country Roads · Copilot
copilot_theringoffire | Ring of Fire · Copilot
bobwills_steelguitarrag | Steel Guitar Rag · Bob Wills
cassdaley_agoodmanishardtofind | A Good Man Is Hard to Find · Cass Daley
chickwebb_icantdanceigotantsinmypants | I Can't Dance (I Got Ants in My Pants) · Chick Webb
chickwebb_midniteinamadhouse | Midnite in a Madhouse · Chick Webb
chickwebb_whenigetlowigethigh | When I Get Low I Get High · Chick Webb & Ella Fitzgerald
chordettes_mrsandman | Mr. Sandman · The Chordettes
coleporter_anythinggoes | Anything Goes · Cole Porter
commodores_uranium | Uranium · The Commodores
countbasie_jumpinatthewoodside | Jumpin' at the Woodside · Count Basie
dannykayeandrewssisters_civilization | Civilization · Danny Kaye & The Andrews Sisters
eddyduchin_olmanmose | Ol' Man Mose · Eddy Duchin
freddieslackandhisorchestra_misterfivebyfive | Mister Five by Five · Freddie Slack
freddieslackandhisorchestra_pigfootpete | Pig Foot Pete · Freddie Slack
freddieslackandhisorchestra_twolefthands | Two Left Hands · Freddie Slack
ernesttubb_walkingtheflooroveryou | Walking the Floor Over You · Ernest Tubb
fatswaller_aintmisbehavin | Ain't Misbehavin' · Fats Waller
fivestars_atombombbaby | Atom Bomb Baby · The Five Stars
glennmiller_jukeboxsaturdaynight | Juke Box Saturday Night · Glenn Miller
henrykingorchestra_justafairweatherfriend | Just a Fair Weather Friend · Henry King
inkspots_idontwanttosettheworldonfire | I Don't Want to Set the World on Fire · The Ink Spots
inkspots_itsalloverbutthecrying | It's All Over but the Crying · The Ink Spots
inkspots_maybe | Maybe · The Ink Spots
inkspots_wethree | We Three · The Ink Spots
ishamjones_dointheuptownlowdown | Doin' the Uptown Lowdown · Isham Jones
jerryirby_answertodrivinnailsinmycoffin | Answer to Drivin' Nails in My Coffin · Jerry Irby
johnnybond_headindownthewronghighway | Headin' Down the Wrong Highway · Johnny Bond
kaykyserorchestra_praisethelordandpasstheammunition | Praise the Lord and Pass the Ammunition · Kay Kyser
louisjordan_saltporkwestvirginia | Salt Pork, West Virginia · Louis Jordan
miltonbrown_keepknockingbutyoucantcomein | Keep Knocking (But You Can't Come In) · Milton Brown
natkingcole_orangecoloredsky | Orange Colored Sky · Nat King Cole
patsymontana_ididntknowthegunwasloaded | I Didn't Know the Gun Was Loaded · Patsy Montana
roybrown_butcherpetepart1 | Butcher Pete (Part 1) · Roy Brown
sonsofthepioneers_ridersinthesky | Riders in the Sky · Sons of the Pioneers
johnnylong_inashantyinoldshantytown | In a Shanty in Old Shanty Town · Johnny Long
tenneseeernieford_darkasadungeon | Dark as a Dungeon · Tennessee Ernie Ford
tenneseeernieford_shenandoah | Shenandoah · Tennessee Ernie Ford
tenneseeernieford_sixteentons | Sixteen Tons · Tennessee Ernie Ford
tommydorsey_opusno1 | Opus No. 1 · Tommy Dorsey
beachboys_wouldntitbenice | Wouldn't It Be Nice · The Beach Boys
""")

CLASSICAL_76 = _table("mus_radio_76_classical_", """
alexandreborodin_inthemonastery | En el monasterio · Borodín
alexandreborodin_onthesteppesofcentralasia | En las estepas de Asia Central · Borodín
alexandreborodin_symphonyno2_mvmt3rd | Sinfonía n.º 2, 3.er movimiento · Borodín
antonbruckner_symphonyno7_mvmt1st | Sinfonía n.º 7, 1.er movimiento · Bruckner
antonbruckner_symphonyno7_mvmt2nd | Sinfonía n.º 7, 2.º movimiento · Bruckner
antonindvorak_slavonicdance2 | Danza eslava n.º 2 · Dvořák
antonindvorak_symphonyno9newworld | Sinfonía n.º 9, «Del Nuevo Mundo» · Dvořák
bedrichsmetana_sketchesop5_friendlylandscape | Bocetos, Op. 5: Paisaje amable · Smetana
bedrichsmetana_sketchesop5_scherzopolka | Bocetos, Op. 5: Scherzo-polca · Smetana
bedrichsmetana_louisaspolka | Polca de Luisa · Smetana
bedrichsmetana_themoldau | El Moldava · Smetana
claudedebussy_clairedelune | Claro de luna · Debussy
claudedebussy_preludealapresmididunfaune | Preludio a la siesta de un fauno · Debussy
claudedebussy_reverie | Rêverie · Debussy
gabrielfaure_berceuse | Berceuse · Fauré
gabrielfaure_sicilienne | Siciliana · Fauré
gabrielfaure_pavaneinfsharpminor | Pavana en fa sostenido menor · Fauré
georgesbizet_larlesienneoverture | La arlesiana: obertura · Bizet
gustavholst_mars | Los planetas: Marte · Holst
gustavholst_venus | Los planetas: Venus · Holst
isaacalbeniz_cataluna | Cataluña · Albéniz
isaacalbeniz_granada | Granada · Albéniz
isaacalbeniz_leyenda | Asturias (Leyenda) · Albéniz
johannesbrahms_hungariandanceno1 | Danza húngara n.º 1 · Brahms
johannesbrahms_waltzinamajor | Vals en la mayor · Brahms
richardwagner_tannhauseroverture | Tannhäuser: obertura · Wagner
richardwagner_rideofthevalkyries | La cabalgata de las valquirias · Wagner
alexanderscriabin_preludeeminor | Preludio en mi menor · Scriabin
alexanderscriabin_preludefmajor | Preludio en fa mayor · Scriabin
alexanderscriabin_preludegmajor | Preludio en sol mayor · Scriabin
amilcareponchielli_danceofthehours | Danza de las horas · Ponchielli
edvardgrieg_anitrasdance | Peer Gynt: Danza de Anitra · Grieg
edvardgrieg_solvejgssong | Peer Gynt: Canción de Solveig · Grieg
edvardgrieg_peergyntmountainking | Peer Gynt: En la gruta del rey de la montaña · Grieg
enriquegranados_dedicatoria | Dedicatoria · Granados
franzschubert_symphonyno3adagio | Sinfonía n.º 3: Adagio · Schubert
franzschubert_dererlkoenig | El rey de los elfos · Schubert
georgtelemann_concertoflautodolce_mvmt2nd | Concierto para flauta dulce, 2.º movimiento · Telemann
jacquesoffenbach_bacarolle | Barcarola · Offenbach
jacquesoffenbach_cancan | Can-can · Offenbach
michailglinka_waltzfantasy | Vals-fantasía · Glinka
modestmussorgsky_nightonbaremountain | Una noche en el Monte Pelado · Músorgski
pyotortchaikovsky_symphonyno5_mvmt2nd | Sinfonía n.º 5, 2.º movimiento · Chaikovski
pyotortchaikovsky_symphonyno6_mvmt1st | Sinfonía n.º 6, 1.er movimiento · Chaikovski
pyotortchaikovsky_symphonyno6_mvmt4th | Sinfonía n.º 6, 4.º movimiento · Chaikovski
robertschumann_kinderszenenamcamin | Escenas de niños: Junto a la chimenea · Schumann
robertschumann_kinderszenenbittendeskind | Escenas de niños: Niño suplicante · Schumann
robertschumann_kinderszenentraumeri | Escenas de niños: Ensueño · Schumann
camillesaintsaens_aquarium | El carnaval de los animales: Acuario · Saint-Saëns
ericsatie_arabesque | Arabesque · Satie
ericsatie_gnossieneno3 | Gnossienne n.º 3 · Satie
franzliszt_orpheussymphonicpoemno4 | Orfeo, poema sinfónico n.º 4 · Liszt
fredericchopin_preludeineminor | Preludio en mi menor · Chopin
johannstrauss_wodiezitronenbluehn | Donde florecen los limoneros · Strauss
jsbach_aironthegstring | Aria para la cuerda de sol · J. S. Bach
jsbach_preludeno1incmajor | Preludio n.º 1 en do mayor · J. S. Bach
ludwigvanbeethoven_symphonyno3_mvmt3rd | Sinfonía n.º 3, «Heroica», 3.er movimiento · Beethoven
luigiboccherini_minuet | Minueto · Boccherini
nikolairimskykorsakov_flightofthebumblebee | El vuelo del moscardón · Rimski-Kórsakov
""")

_SERIES = {"rip_daring": "Rip Daring", "underground": "Underground", "dread_island": "Dread Island",
           "inkwell": "Inkwell", "nuka": "Nuka", "zorbosrevenge": "Zorbo's Revenge"}
PIRATE = {
    **{f"mus_radio_pirate_{k}_{i:02d}": f"Serial: {v}, episodio {i}" for k, v in _SERIES.items() for i in range(7)},
    **_table("mus_radio_ad_", """
appa_antiques | Anuncio: Appalachian Antiques
appa_freeze | Anuncio: Appa Freeze
armor_ace_musical | Anuncio: Armor Ace, el musical
demo_derby | Anuncio: Demolition Derby
fancy_lads | Anuncio: Fancy Lads
mentats | Anuncio: Mentats
nuka_cola | Anuncio: Nuka-Cola
radx | Anuncio: Rad-X
roborilla | Anuncio: Roborilla
salisbury_steak | Anuncio: Salisbury Steak
slocums_joe | Anuncio: Slocum's Joe
sonic_squire | Anuncio: Sonic Squire
sugar_bombs_a | Anuncio: Sugar Bombs (1)
sugar_bombs_b | Anuncio: Sugar Bombs (2)
uncanny_caverns | Anuncio: Uncanny Caverns
winding_path | Anuncio: Winding Path
wonderglue | Anuncio: Wonderglue
grognaks_axe | Anuncio: Grognak's Axe
portadiner | Anuncio: Port-A-Diner
yumyum | Anuncio: Yum Yum
s06_gameboard | Anuncio: juego de mesa
behindsilverscreen | Anuncio: Behind the Silver Screen
chartreuseslime | Anuncio: Chartreuse Slime
fightinfuries | Anuncio: Fightin' Furies
honkstab | Anuncio: Honk Stab
marriedmaoist | Anuncio: Married a Maoist
those | Anuncio: Those!
weaponofmassattraction | Anuncio: Weapon of Mass Attraction
"""),
    "mus_radio_corny_capers_a": "Corny Capers",
}

DEBUNKER = {f"mus_radio_slasher_song_{i:02d}": f"Tema n.º {i}" for i in range(1, 17)}
