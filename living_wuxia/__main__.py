"""An independent example. Running it without flags changes no files."""

import argparse
import json
from fractions import Fraction
import os
from pathlib import Path
from sqlite3 import Error as SQLiteError

from .afterlives import song_guest, wrong_house
from .antler_record import antler_record
from .archives import open_book
from .ash_case import ash_case
from .basket_turn import basket_turn
from .bean_lantern import bean_lantern
from .bell_returns import bell_returns
from .bell_silk import bell_silk
from .black_plums import black_plums
from .blue_tiles import blue_tiles
from .borrowed_elbow import borrowed_elbow
from .borrowed_endings import borrowed_endings
from .borrowed_note import borrowed_note
from .both_shoes import both_shoes
from .bread_rule import bread_rule
from .bright_parasols import bright_parasols
from .bronze_hooves import bronze_hooves
from .carved_fish import carved_fish
from .cast_antler import cast_antler
from .census import Census, Change
from .chronicle import Chronicle, _unique_fields
from .campaign import CharacterDraft, new_draft
from .save_files import read_journal, save_new
from .playtests import OPENINGS, playtest
from .verification import verify_campaign
from .origins import catalogue
from .exploration import WAYS
from .clay_fish import clay_fish
from .clay_voice import clay_voice
from .cliff_bells import cliff_bells
from .cold_silk import cold_silk
from .coloured_shadows import coloured_shadows
from .cohorts import BLOODLINE, CONSTITUTIONS, ROOTS, TALENT
from .continents import TIERS
from .comb_deer import comb_deer
from .cosmology import REED_SKY, SCALE, WORLD_CLASSES
from .crane_tide import crane_tide
from .crooked_hinge import crooked_hinge
from .dawn_basket import dawn_basket
from .dawn_plum import dawn_plum
from .demography import (CONTINENT_TOTALS, HABITATS, LAND_BANDS, LAND_DENSITY, PEOPLES, POLITIES,
                         SETTLEMENT_TYPES, SETTLEMENTS, WORLD_TOTAL)
from .drum_yard import drum_yard
from .duan_orchards import duan_orchards
from .dying_star import dying_star
from .eighty_winters import eighty_winters
from .empty_oar import empty_oar
from .empty_scabbard import empty_scabbard
from .empty_shelf import empty_shelf
from .examples import reed_sky
from .fox_stage import fox_stage
from .expressions import guest_house, last_thread, red_ink, returning_flock, travelling_coat
from .falling_chestnuts import falling_chestnuts
from .five_outlines import five_outlines
from .flying_sleeves import flying_sleeves
from .folded_pavilion import folded_pavilion
from .forked_reed import forked_reed
from .frost_broth import frost_broth
from .furnace import last_coals
from .geography import Claim, Environment
from .green_stones import green_stones
from .hanging_lake import hanging_lake
from .heron_register import heron_register
from .hush_reed import hush_reed
from .inner_scale import (INHABITED_TOTAL, INNER_RESIDENTS, PRIMARY_TOTAL, PRIMARY_WORLDS,
                          inner_scale)
from .inner_scenes import funeral_embassy, ordinary_light, red_flakes, winter_sun
from .kiln import kiln_yard
from .kiln_heights import kiln_heights
from .kiln_lion import kiln_lion
from .lacquer_otters import lacquer_otters
from .lamp_yard import lamp_yard
from .landforms import AREAL, LINEAR
from .lantern_court import lantern_court
from .last_court import last_court
from .last_house import last_house
from .last_lantern import last_lantern
from .last_print import last_print
from .laws import OUTCOMES
from .listening_hall import listening_hall
from .low_anchors import low_anchors
from .lower_stone import lower_stone
from .missing_reef import missing_reef
from .mist_rations import mist_rations
from .moon_pears import moon_pears
from .mourning_jar import mourning_jar
from .moving_pier import moving_pier
from .night_market import night_market
from .night_wagons import night_wagons
from .night_watch import night_watch
from .oar_house import oar_house
from .open_ferries import open_ferries
from .opera_mask import opera_mask
from .orchard_bridge import orchard_bridge
from .orchard_fire import orchard_fire
from .orchard_sail import orchard_sail
from .history_views import VIEWS as HISTORY_VIEWS, show_history
from .organisation_views import VIEWS as ORGANISATION_VIEWS, show_organisations
from .oven_snow import oven_snow
from .pale_hoof import pale_hoof
from .panels import glazed_panels
from .presentation import VIEWS
from .paper_wake import paper_wake
from .pear_skin import pear_skin
from .pearskin_ford import pearskin_ford
from .pickle_lots import pickle_lots
from .plum_calendar import plum_calendar
from .porcelain_keys import porcelain_keys
from .quiet_chambers import quiet_chambers
from .quiet_hills import quiet_hills
from .rain_letter import rain_letter
from .rain_wages import rain_wages
from .kinetics import kinetics
from .energy_scale import energy_scale
from .power import benchmark
from .reach import reach
from .reed_race import reed_race
from .tempo import tempo
from .realm_map import (HEAVENLY_DOMAIN, LONG_LOOM, MARTIAL_SPLIT, MIDDLE_REACH, PREVALENCE,
                        REED_SKY as REED_SKY_REALMS, WILLOWWAKE)
from .realms import REALMS, realm
from .red_eaves import red_eaves
from .red_ferry import red_ferry
from .reed_bell import reed_bell
from .reed_lottery import reed_lottery
from .reed_palace import reed_palace
from .reed_quarry import reed_quarry
from .reed_screen import reed_screen
from .renewal import last_shelter, long_night, three_islands
from .returning_steam import returning_steam
from .ribbon_border import ribbon_border
from .rice_basin import rice_basin
from .river_lamps import river_lamps
from .routes import Passage
from .rulebook import rule_text
from .rulings import odds
from .salt_light import salt_light
from .salt_shrine import salt_shrine
from .seasons import white_moth
from .second_frost import second_frost
from .serpent_dock import serpent_dock
from .seven_lamps import seven_lamps
from .seven_poles import seven_poles
from .shade_levy import shade_levy
from .shell_kite import shell_kite
from .shutter_pin import shutter_pin
from .singing_clay import singing_clay
from .sixth_place import sixth_place
from .sleeping_drum import sleeping_drum
from .small_bells import small_bells
from .soft_ladder import soft_ladder
from .soft_thunder import soft_thunder
from .south_wall import hundred_lamps, south_wall
from .spare_hands import spare_hands
from .split_fruit import split_fruit
from .starch_fleet import starch_fleet
from .stepping_hill import stepping_hill
from .storm_perch import storm_perch
from .summer import little_summer
from .summer_attendance import summer_attendance
from .summer_silk import summer_silk
from .surface import REED_GLOBE
from .summit_fires import summit_fires
from .sunset_receipt import sunset_receipt
from .swollen_sheath import swollen_sheath
from .thaw_minutes import thaw_minutes
from .third_bowl import third_bowl
from .three_courts import three_courts
from .toll_district import toll_district
from .travelling_judge import travelling_judge
from .turning_stars import turning_stars
from .twice_paid import twice_paid
from .two_edges import two_edges
from .upland_stakes import upland_stakes
from .valleys import SKILL, next_feast, six_valleys
from .veins import Vein
from .walking_forge import walking_forge
from .warm_ford import PATHS as FORD_PATHS, SEED as FORD_SEED, comparison, simulate
from .warm_handles import warm_handles
from .wedding_bark import wedding_bark
from .western_room import western_room
from .western_terrace import western_terrace
from .wet_cord import belt_only, wet_cord
from .wet_silk import wet_silk
from .white_pines import PRIZE, last_bout, white_pines
from .willow_courier import willow_courier
from .willow_day import closed_ferry, ink_shop, second_flag, south_bank, willow_day
from .wickfire import wickfire
from .willow_fair import willow_fair
from .willow_roll import willow_roll
from .wind_steps import wind_steps
from .winter_geese import winter_geese
from .winter_hound import winter_hound
from .winter_roads import winter_roads
from .wooden_voices import wooden_voices


def example() -> Chronicle:
    c = Chronicle()
    c.add_world("Harbour")
    c.add_world("Basin", 3, parent="Harbour")
    c.add_world("Islet", 2, parent="Basin")
    c.link("outer gate", Passage("Harbour", "Basin", first_opening=20,
                                period=60, opening_duration=5, transit_duration=4))
    c.establish("signal", "The west bell has a cracked lip.")
    c.tell("courier", "signal", "pilot", "I heard a double note.")
    c.advance(25)
    return c


def clock_demo() -> Chronicle:
    session = example()
    print("Reference minutes elapsed", session.now)
    for name in ("Harbour", "Basin", "Islet"):
        print(name, session.reading(name))
    trip = session.preview("outer gate")
    if trip is not None:
        print("Next entry", trip.entry, "and arrival", trip.arrival)
    print("The courier knows")
    for account in session.known("courier"):
        print(account.source, "—", account.statement)
    return session


def geography_demo() -> Chronicle:
    session = reed_sky(cosmology=True)
    a = session.atlas
    a.locate("Mei", "willowwake", reason="Staying at the ferry market")
    a.report("Mei", "south-road", "Yesterday's road sheet")
    a.set_claim("planks", Claim("white-ox", "Boat association", "Ownership"),
                reason="Causeway deed")
    a.set_claim("seam", Claim("white-ox", "Temple", "Stewardship", "below"),
                reason="Winter agreement")
    session.advance(9 * 60)
    a.set_environment("ford", Environment(
        "willowwake", "Flood", "Blue silt on the road", "Late rains upstream",
        ("south-road", "south-road-return"), closed=True,
    ), reason="The tributary overtopped its banks")
    print("Willowwake at 09:00 — arrivals at Shell Bell Quay")
    for description, options in (
        ("Mei's road sheet", dict(observer="Mei")),
        ("On foot via Teacup Hollow", {}),
        ("Midday boat", dict(modes=("boat",))),
        ("Flight at 40 km/h, ten minutes available",
         dict(modes=("flight",), speeds={"flight": 40}, limits={"flight": 10})),
        ("Flight at 40 km/h, thirty minutes available",
         dict(modes=("flight",), speeds={"flight": 40}, limits={"flight": 30})),
    ):
        trip = a.plan("willowwake", "quay", **options)
        if trip is None:
            print(description, "— out of reach")
        else:
            hour, minute = divmod(int(trip.arrival), 60)
            print(description, f"— {hour:02d}:{minute:02d}")
    courts = a.places_named("sky", "Bell Court")
    print("Bell Court can mean", ", ".join(a.place(k).name for k in courts))
    ledge = a.plan("east-rim", "apricot", modes=("walk", "lift"))
    print("East Cradle to Apricot Walk takes", ledge.arrival - ledge.start, "minutes")
    a.add_vein("mist", "hollow", Vein(reserve=30, capacity=60, renewal=2, outlet=4))
    a.set_draw("mist", {"drying floor": 2, "baths": 1}, reason="The baths open")
    print("Teacup Hollow will run short in", a.preview_flow("mist", 60).shortage_at,
          "minutes if both draws continue")
    return session


def kiln_demo() -> Chronicle:
    session = kiln_yard()
    p = session.people
    maker = p.mind("maker")
    print("The Swallows' Tile Yard at 09:00")
    print("Qiao Lan is speaking in the yard. Her second body is still",
          maker.attachment("hands").hold + ".")
    print("Can she change that grip without shifting attention?", maker.can_direct("hands"))
    print("Can Lu An act independently?", p.mind("apprentice").can_direct("apprentice"))
    print("People in the yard and its workshops", len(p.present("yard")))
    return session


def valleys_demo() -> Chronicle:
    session = six_valleys()
    p = session.people
    print("Six Valleys at 08:00")
    print("Qualified local guides", len(p.specialists(SKILL, residents="valleys")))
    print("At rehearsal", len(p.specialists(SKILL, present="rehearsal")), "guides and",
          len(p.specialists(SKILL, present="rehearsal", qualified=False)), "apprentices")
    print("Frost Gorge — the nearest guide is holding a calf's reflection in place.")
    for key, trip in sorted(p.responders(SKILL, "herd").items(), key=lambda x: x[1].arrival):
        hour, minute = divmod(int(trip.arrival), 60)
        print(key, f"could reach the herd at {hour:02d}:{minute:02d}")
    future = Chronicle.loads(session.dumps())
    next_feast(future)
    select = future.people.specialists
    print("One possible year later —", len(select(SKILL, residents="valleys")),
          "qualified locals,", len(select(SKILL, residents="valleys", travelling=True)),
          "still travelling and", len(select(SKILL, residents="plateau", present="rehearsal")),
          "visiting guides")
    return session


def census_demo() -> Chronicle:
    session = reed_sky()
    session.advance(12 * 60)
    record = session.censuses.record(
        "fair", "willowwake", Census(4200, absent=160, overnight_guests=900, day_visitors=1100),
        boundary="Market town and gardens", meaning="Usual residents and fair visitors",
        source="Ferry and lodging registers",
    )
    print("Willowwake fair —", record.totals.overnight.low, "overnight and",
          record.totals.midday.low, "at noon")
    projection = record.totals.project(Change(births=113, deaths=81, settled=96, left=142))
    print("With the example year's changes —", projection.residents.low, "usual residents")
    return session


def summer_demo() -> Chronicle:
    c = little_summer()
    print("The Little Summer · sixth evening · 18:00")
    if not c.services.quote("floor").possible:
        print("A brush rattles in the flue. Everyone upstairs is still wearing a coat.")
    if not c.services.quote("display").possible:
        arrival = c.atlas.plan("summer", "shop", actor="guest")
        display = c.calendar.next("clasps")
        wait = display.start - c.reading("coast")
        c.calendar.remember("guest", "clasps", display.start, source="Nan",
                            note="Diao usually shows his clasps here.")
        c.atlas.report("guest", "to-shop", "Nan")
        c.tell("guest", "message", "Nan", "You can leave a word with me.")
        print("Nan lifts a ball of thread off the only empty chair.")
        print("“Diao? You can leave a word with me. His shop is",
              arrival.arrival - arrival.start, "minutes along the quay.”")
        print("The next display is due in", wait / 60, "hours.")
    return c


def painting_demo() -> Chronicle:
    c = little_summer()
    c.folds.start("paper", "summer", "The winter fish market", ("nan", "guest", "reader"),
                  teller="father", paper="The back of a parcel wrapper", ink="Pine soot")
    c.folds.draw("paper", "nan", "An enormous fish towing the auction bell",
                 ("a thin black hook", "a wet line tapering to the right"))
    sheet = c.folds.view("paper")
    print(sheet.subject, "·", sheet.paper, "·", sheet.ink)
    print("Nan presses the fold flat with her thumbnail. Two marks cross it.")
    print("You see", " and ".join(sheet.ends) + ".")
    print("“What do you see in those?”")
    return c


def beans_demo() -> Chronicle:
    c = little_summer()
    c.games.start_beans("cups", "guest", "father")
    board = c.games.choose("cups", "father", "market", 2)
    print("Boat, Market, Rain · Round", board.rounds + 1)
    print("Old Luo sets his cup down and takes both hands away.")
    print("You have", board.unused[0], "beans. Hide one or two and choose a sign.")
    print("Boat carries market away. Market sells shelter from rain. Rain fills boat.")
    return c


def oar_demo() -> Chronicle:
    c = empty_oar()
    print("Willowwake · the first ferry · 06:00")
    print(c.known("guest", "bank")[0].statement)
    print("Mei offers the end of a wet rope. “Which of you is going for the oil?”")
    print("Across the landing, four bowls of noodles cost", c.services.quote("noodles", 4).total,
          "coppers.")
    return c


def poles_demo() -> Chronicle:
    c = seven_poles()
    print("Willowwake · Low Practice Yard · 09:00")
    print("Tao balances a tray on one hand. Lin stands inside a chalk outline of a ferry.")
    for subject in ("lesson", "rules", "deck"):
        for account in c.known("guest", subject):
            print(account.source, "—", account.statement)
    return c


def panels_demo() -> Chronicle:
    c = glazed_panels()
    print("Willowwake · Loading rack · 05:30")
    for account in c.known("reed", "panels"):
        print(account.source, "—", account.statement)
    for mode in ("boat", "cart"):
        trip = c.escorts.plan("panels", "reed", ("sun", "moon"), modes=(mode,), observer="reed")
        if trip is not None:
            hour, minute = divmod(int(trip.arrival), 60)
            print(f"Reed expects both panels by {mode} at {hour:02d}:{minute:02d}.")
    return c


def pines_demo() -> Chronicle:
    c = white_pines()
    print("The Last Blanket · Before the lots · 06:00")
    if c.services.quote("shelter", 2).possible:
        print("Han Bora lifts the lid on a pot of turnips. “Two places by the kitchen fire.”")
    entrants = c.meetings.get(PRIZE).entrants
    print("On the slate so far —", ", ".join(c.people.person(p).name for p in entrants))
    print("“A local can still enter. Shall I leave the chalk out?”")
    return c


def blanket_demo() -> Chronicle:
    c = last_bout()
    print("The Last Blanket · Third bout · 15:00")
    for person, marks in c.meetings.get(PRIZE).standings.items():
        print(c.people.person(person).name, "·", marks)
    print("Yun and Dal stand between the woollen lines. Han Bora turns the first glass.")
    print("Ground the other strip and keep yours clear. Three glasses give a draw.")
    return c


def anatomy_demo(scene: str) -> Chronicle:
    """Show the selected character's accounts. Keep diagnoses and hidden causes private."""
    if scene == "roads":
        c, who = oar_house(), "keeper"
        print("Painted Oar House · Night punt · 20:00")
        roads = c.channels.openings(who)
        print(f"{len(roads.independent)} of {roads.total} roads independently open. "
              f"{len(roads.assisted)} assisted. {len(roads.closed)} closed.")
    elif scene == "clay":
        c, who = singing_clay(), "lan"
        print("Pottery School · Autumn rehearsal · 16:00")
    elif scene == "coals":
        c, who = last_coals(), "junior"
        print("Dawn Glaze Workshop · 05:00")
    elif scene == "pearl":
        c, who = quiet_hills(), "grandmother"
        print("Quiet Hills · House under the pear tree · 16:00")
        print("He Wen warms a thumb of beeswax in his hands.")
    elif scene == "mask":
        c, who = opera_mask(), "mask"
        print("Hall of the Two Ferries · A quarter hour before the wake · 18:45")
    else:
        raise ValueError("unknown anatomy example")
    for account in c.known(who):
        print(account.source, "—", account.statement)
    return c


_CROSSINGS = {
    "paper": (south_wall, "porter", "South Wall Paper Shop · Second landing · Noon"),
    "lamps": (hundred_lamps, "maker", "Festival road · Second bridge · 19:30"),
    "sleep": (long_night, "founder", "Bell Foundry Loft · 21:00"),
    "islands": (three_islands, "elder", "Harbour watch · First tide · 06:00"),
    "shelter": (last_shelter, "host", "Inn of Unfinished Evenings · 17:00"),
}


_INTERIORS = {
    "stones": (green_stones, "owner", "Mill wheel · First still evening"),
    "pears": (moon_pears, "keeper", "The Eight Beds · First lift"),
    "moth": (white_moth, "visitor", "Halls of the White Moth · Eighteen days in silk"),
    "vale": (split_fruit, "painter", "The Red Scales · A ferry on a sleeve"),
    "flakes": (red_flakes, "owner", "Blue Jar courtyard · The contest for the fair colour"),
    "embassy": (funeral_embassy, "escort", "Warm Sand · The bell maker's funeral"),
    "winter": (winter_sun, "alchemist", "Yellow Ward · The second firing"),
    "light": (ordinary_light, "owner", "Kettle stone · Ten cups of festival tea"),
}


_DAO = {
    "ladder": (soft_ladder, "student", "Above the dye vats · The suspended plank"),
    "watch": (night_watch, "captain", "Night watch · The last link"),
    "rain": (rain_letter, "courier", "The stage door · Twenty minutes to the drum"),
    "clay": (clay_voice, "captain", "The two ferries · Two minutes to dawn"),
    "coat": (travelling_coat, "courier", "Half a House · The missing yard"),
    "ink": (red_ink, "scribe", "Court window · Two letters"),
    "flock": (returning_flock, "herder", "Last wet ford · An answering cry"),
    "guest": (guest_house, "guest", "West window · Supper is served"),
    "star": (dying_star, "caller", "Red sun · Forty-nine hours to the fall"),
    "thread": (last_thread, "mender", "Sleeve shop · A visitor from the ruined sky"),
}


_HEAVEN = {
    "terrace": (western_terrace, "cobbler", "Western terrace · The eve of the handover"),
    "shrine": (salt_shrine, "petitioner", "Salt flats · The first quiet morning"),
    "orchard": (orchard_fire, "sword", "Pear Orchard · A winter name"),
    "ferry": (red_ferry, "guide", "Willowwake · Before the first snow"),
    "drum": (sleeping_drum, "student", "School of the Sleeping Drum · First warning"),
    "kiln": (kiln_heights, "potter", "Kiln Heights · The evening firing"),
    "sixth": (sixth_place, "scribe", "The Sixth Place · Supper at Ferry School"),
    "judge": (travelling_judge, "servant", "Wren Ford · The rope gives way"),
    "lantern": (wrong_house, "widow", "Chestnut yard · The eighth autumn"),
    "ghost": (song_guest, "host", "On the wedding raft · A seat for the singer"),
}


_SECTS = {
    "eaves": (red_eaves, "cook", "Red Eaves · Ten minutes to breakfast"),
    "pier": (moving_pier, "applicant", "The Moving Pier · The lake mirror"),
    "court": (lantern_court, "xiong", "Nine Tails · A turn under two moons"),
    "market": (night_market, "sui", "Nine Tails · The bun seller’s map"),
    "verse": (western_room, "reed", "Western Room · The wick under the tablet"),
    "rooms": (quiet_chambers, "bursar", "House of the Lime Tree · An hour before dusk"),
    "bells": (small_bells, "junior", "Hall of Small Bells · The shepherd’s offer"),
    "hands": (spare_hands, "blade", "Gathering of Spare Hands · Rain at Willow Ford"),
    "chestnuts": (falling_chestnuts, "pupil", "House of Falling Chestnuts · The old pay book"),
    "orchards": (duan_orchards, "heir", "Duan orchards · Ten minutes to dawn"),
    "silk": (summer_silk, "reader", "Summer Loom · Ice at the reunion"),
    "roads": (winter_roads, "steward", "Lantern Court · Half an hour to moonrise"),
}


_TRADE = {
    "sword": (swollen_sheath, "traveller", "The sword before supper"),
    "wages": (rain_wages, "porter", "Five days of rain"),
    "lamp": (river_lamps, "boat", "The fourth night"),
    "silk": (wet_silk, "factor", "The wet landing"),
    "jar": (mourning_jar, "healer", "The unbroken jar"),
    "geese": (winter_geese, "painter", "One flock too long"),
    "antler": (cast_antler, "apprentice", "The split tine"),
    "soundings": (missing_reef, "pilot", "Where the reef went"),
    "reed": (hush_reed, "maker", "The ninety steps"),
    "broth": (frost_broth, "chef", "Winter in the pot"),
    "fish": (clay_fish, "reader", "One move"),
    "lamps": (lamp_yard, "partner", "Willowwake · The reed drying floor"),
    "cups": (dawn_basket, "potter", "Red Kiln · The first empty basket"),
    "song": (borrowed_note, "potter", "Red Kiln · A song for cooled clay"),
    "clappers": (wooden_voices, "carver", "Under the Plum"),
    "receipt": (sunset_receipt, "mender", "Eight minutes at the treasury"),
}


_BEASTS = {
    "ash": (kiln_lion, "walker", "The line of ash"),
    "grotto": (soft_thunder, "child", "The gourd that came home quiet"),
    "ray": (cliff_bells, "founder", "The tenth tower"),
    "otters": (lacquer_otters, "scribe", "Four broken circles"),
    "salt": (pale_hoof, "merchant", "The weight of a step"),
    "kite": (shell_kite, "flute", "A tail around the wind"),
    "names": (summer_attendance, "reader", "The short roll"),
    "bell": (reed_bell, "courier", "A single note"),
    "shadow": (storm_perch, "host", "One pocket of air"),
    "seal": (winter_hound, "guide", "The old dam’s blankets"),
    "fans": (comb_deer, "maker", "The last dry colours"),
    "plum": (dawn_plum, "musician", "An orchard before waking"),
    "stone": (lower_stone, "guide", "The road up the wall"),
    "tide": (orchard_bridge, "ferrier", "Who saved the plum trees?"),
    "ferry": (bright_parasols, "pilot", "The two parasols"),
    "bounty": (five_outlines, "hunter", "Five shapes below"),
    "stars": (turning_stars, "navigator", "The first falling star"),
}


_POLITICS = {
    "stakes": (upland_stakes, "carpenter", "The first hammer mark"),
    "fish": (carved_fish, "pilot", "How long is a year?"),
    "sleep": (thaw_minutes, "reader", "The last nine minutes"),
    "plain": (last_house, "envoy", "The last house on the road"),
    "tiles": (blue_tiles, "tenant", "Three drops through the ceiling"),
    "arch": (toll_district, "scribe", "A debt under the arch"),
    "ford": (pearskin_ford, "teacher", "A room above the wool"),
    "causeway": (stepping_hill, "driver", "The hill that crossed before the carts"),
    "chests": (open_ferries, "pilot", "The sneezing chest"),
    "ribbon": (ribbon_border, "heir", "Three scales for twelve bells"),
    "song": (serpent_dock, "boat", "A storm with credentials"),
    "fires": (summit_fires, "guest", "The sixth drum"),
    "wagons": (night_wagons, "cook", "The porridge line"),
    "roof": (folded_pavilion, "porter", "A roof between storms"),
    "lake": (hanging_lake, "carrier", "The lake above the roof tiles"),
    "truce": (third_bowl, "mule", "Eleven empty halters"),
    "roll": (willow_roll, "baker", "A loaf for the missing"),
    "kilns": (porcelain_keys, "potter", "Keys to a house across the river"),
    "shelf": (empty_shelf, "child", "The empty shelf"),
    "shade": (shade_levy, "reeve", "The price of shade"),
}


_EXPLORATION = {
    "steam": (returning_steam, "visitor", "Where did the towels go?"),
    "plums": (black_plums, "merchant", "The other side of the mountain"),
    "horses": (bronze_hooves, "guest", "What the bronze horses drink"),
    "cups": (warm_handles, "guest", "The last stool in the yard"),
    "quarry": (reed_quarry, "pilot", "Two mats on the quarry floor"),
    "cakes": (mist_rations, "porter", "Who eats the mist?"),
    "gong": (crane_tide, "visitor", "What the cranes sing back"),
    "wedding": (wedding_bark, "scholar", "The third bark rubbing"),
    "lip": (empty_scabbard, "pupil", "A crescent in the lacquer"),
    "reed": (reed_palace, "heir", "The tutor beneath the whistle"),
    "memory": (borrowed_elbow, "guest", "A memory at the elbow"),
    "print": (last_print, "buyer", "The printer’s last copy"),
    "tortoise": (walking_forge, "cousin", "A forge that can walk away"),
    "frost": (second_frost, "walker", "The Orchard of Second Frost"),
    "silk": (cold_silk, "walker", "A letter on folded wings"),
    "pear-skin": (pear_skin, "walker", "Frost on a pear"),
    "sleeves": (flying_sleeves, "guest", "The button nearest the drummer"),
    "endings": (borrowed_endings, "brewer", "A spare ending for the prince"),
    "boats": (starch_fleet, "reed", "The boat named Yesterday"),
    "screen": (listening_hall, "listener", "A song behind blue silk"),
    "yards": (three_courts, "pupil", "A lesson worth inviting back"),
    "shadows": (coloured_shadows, "painter", "A colour that lasts one story"),
    "board": (last_court, "child", "A bean for the baker"),
}


_LIVE = {
    "nan": (oven_snow, "guest", "A folded sketch in the snow"),
    "shoes": (both_shoes, "child", "Both shoes this time"),
    "courier": (willow_courier, "yan", "The White Ox crossing"),
    "draw": (reed_lottery, "student", "The name inside a reed"),
    "elder": (last_lantern, "master", "A lantern lit in daylight"),
    "antlers": (antler_record, "keeper", "Where the antlers catch the rain"),
    "wake": (paper_wake, "pupil", "The wet paper spear"),
    "pickles": (pickle_lots, "guest", "A lottery for the pickles"),
    "edge": (two_edges, "guest", "Which He?"),
    "hinge": (crooked_hinge, "worker", "Six till noon"),
    "reminder": (drum_yard, "worker", "The drum across the canal"),
    "lamps": (seven_lamps, "reader", "Seven nights in a warm room"),
    "heel": (basket_turn, "pupil", "A passenger at the heel"),
    "plum-wood": (plum_calendar, "guest", "The door painted each winter"),
    "fare": (twice_paid, "traveller", "A second seat for the same shadow"),
    "crest": (ash_case, "visitor", "The crest in the ash"),
    "lantern": (bean_lantern, "child", "The first street"),
}


_BALANCE = {
    "willow": willow_day,
    "south": south_bank,
    "block": ink_shop,
    "flag": second_flag,
    "flood": closed_ferry,
    "pin": shutter_pin,
    "cord": wet_cord,
    "belt": belt_only,
    "wind": wind_steps,
    "siege": reed_screen,
    "bell": bell_silk,
    "circuits": forked_reed,
    "returns": bell_returns,
    "herons": heron_register,
    "anchors": low_anchors,
    "basin": rice_basin,
    "granary": eighty_winters,
    "bread": bread_rule,
}


def balance_demo(scene: str) -> Chronicle:
    c = _BALANCE[scene]()
    print(c.scenes.inspect())
    return c


def live_demo(scene: str) -> Chronicle:
    build, player, title = _LIVE[scene]
    c = build()
    if not c.scenes.history(player):
        if scene == "courier":
            moment = c.lives.panel(player, purse=True)
        else:
            moment = "\n".join(f"{a.source} — {a.statement}" for a in c.known(player))
        c.scenes.pause(player, moment, location=title)
    print(c.scenes.resume(player).render())
    return c


def explore_demo(scene: str) -> Chronicle:
    return _opening(*_EXPLORATION[scene])


def politics_demo(scene: str) -> Chronicle:
    return _opening(*_POLITICS[scene])


def beast_demo(scene: str) -> Chronicle:
    return _opening(*_BEASTS[scene])


def trade_demo(scene: str) -> Chronicle:
    return _opening(*_TRADE[scene])


def sect_demo(scene: str) -> Chronicle:
    return _opening(*_SECTS[scene])


def heaven_demo(scene: str) -> Chronicle:
    return _opening(*_HEAVEN[scene])


def show_dao(rank):
    from .dao_scale import INTENT, STAGES, dao_scale
    profile = dao_scale(rank)
    print(f"{profile.rank} · {profile.name} · Dao reference")
    for name, bounds, titles in (("Comprehension", profile.stage, STAGES),
                                 ("Intent", profile.intent, INTENT)):
        levels = (f"{n} {titles[n]}" for n in dict.fromkeys(bounds))
        print(name, " to ".join(levels))
    print("Example ·", profile.expression)
    print("Typical development only. Individual paths need their own history.")


def dao_demo(scene: str) -> Chronicle:
    return _opening(*_DAO[scene])


def progression_demo(scene: str) -> Chronicle:
    return _opening(*_CROSSINGS[scene])


def inner_demo(scene: str) -> Chronicle:
    return _opening(*_INTERIORS[scene])


def _opening(build, perspective, opening) -> Chronicle:
    c = build()
    print(opening)
    for account in c.known(perspective):
        print(account.source, "—", account.statement)
    return c


def show_realm(rank: int) -> None:
    r = realm(rank)
    print(f"{r.section} · {r.name} · {r.family}")
    print(r.achievement)
    print("Example —", r.capability)
    print("Limits —", r.limits)
    print("Optional Reed Sky guidance —", r.longevity)
    print(r.question)
    if r.advancement:
        print("Towards", realm(rank + 1).name, "—", r.advancement)


def show_scale() -> None:
    print("Unformed Expanse · no confirmed boundary")
    print("Many Shores · ongoing creation, total unknown")
    for unit, low, high, typical in reversed(SCALE.references()):
        print(f"{unit} · {low:,}–{high:,} · reference {typical:,}")
    print(f"Independent worlds · {SCALE.worlds_per_sea:,} per Star Sea"
          f" · {SCALE.worlds_per_universe:,} per universe"
          f" · {SCALE.worlds_per_multiverse:,} per multiverse")
    print("World classes ·", ", ".join(WORLD_CLASSES))
    print(f"{REED_SKY.name} · {REED_SKY.classification} World"
          f" · approximately {SCALE.local_worlds:,} independent worlds in its cluster")
    print("Subsidiary realms · thousands to billions around a major world")
    print("A route, a traveller and a return journey each need separate evidence.")


def show_surface() -> None:
    g = REED_GLOBE
    print(f"{REED_SKY.name} · {int(g.surface_earths):,} Earth surface areas"
          f" · {int(g.volume_earths):,} Earth volumes")
    print(f"Mean radius {g.radius_km:,} km · diameter {g.diameter_km:,} km"
          f" · circumference {g.circumference_km:,.0f} km")
    print(f"Territory reference {int(g.reference_area_km2):,} km²"
          f" · smooth sphere {g.area_km2:,.0f} km²")
    print(f"Ordinary gravity {g.gravity_g} g · {g.day_minutes // 60} hours per day"
          f" · {g.year_days} days per year")
    print("Open-water horizon · visibility still depends on conditions and senses")
    for height in (Fraction(9, 5), 2, 10, 100, 1000, 10000):
        print(f"{float(height):,g} m above the water · {float(g.horizon(height)):,.3f} km")


def show_terrain(kind) -> None:
    if kind == "scale":
        for category in ("continent", "island", "ocean", "inland"):
            rows = [t for t in TIERS if t.category == category]
            area = sum(t.area_km2 for t in rows)
            count = sum(t.count or 0 for t in rows)
            name = f"{count:,} {category}s" if count else rows[0].name
            share = 100 * area / REED_GLOBE.reference_area_km2
            print(f"{name} · {share}% · {area:,} km²")
            for t in rows:
                if t.count:
                    print(f"  {t.name} · {t.count:,} · mean {t.average_km2:,} km²")
        return
    bands, unit = (LINEAR, "km") if kind in LINEAR else (AREAL, "km²")
    print(f"{kind.capitalize()} · {unit} · lower edge inclusive")
    def number(x):
        return f"{x:,}" if isinstance(x, int) else f"{float(x):g}"

    for band in bands[kind]:
        upper = f" to below {number(band.high)}" if band.high is not None else " and above"
        print(f"{band.name} · {number(band.low)}{upper}")


def show_population(kind) -> None:
    if kind == "scale":
        print(f"Present of Many Dawns · {WORLD_TOTAL:,} intelligent inhabitants")
        for title, rows in (("Primary residence", HABITATS), ("Continental land", CONTINENT_TOTALS),
                            ("Peoples", PEOPLES), ("Settlement type", SETTLEMENT_TYPES)):
            print(title)
            for name, count in rows.items():
                print(f"  {name} · {count:,}")
        print(f"Dry land · {float(LAND_DENSITY):.2f} residents/km²")
        for row in LAND_BANDS:
            print(f"  {row.name} · {row.residents:,} people · {row.area_km2:,} km²"
                  f" · {float(row.density):.3f} residents/km²")
        return
    print("Usual residents · overlapping descriptions")
    for b in SETTLEMENTS if kind == "settlements" else POLITIES:
        high = f"{b.high:,}" if b.high is not None else f"{b.reference_high:,}+"
        area = "" if b.min_km2 is None else f" · {b.min_km2:,}–{b.max_km2:,} km²"
        print(f"{b.name} · {b.low:,}–{high}{area}")


_ROLLS = {"scale": REED_SKY_REALMS, "long-loom": LONG_LOOM,
          "middle-reach": MIDDLE_REACH, "willowwake": WILLOWWAKE}
_COHORTS = {"roots": ROOTS, "talent": TALENT, "constitutions": CONSTITUTIONS,
            "bloodline": BLOODLINE}


def show_cultivators(kind):
    if kind in _COHORTS:
        cohort = _COHORTS[kind]
        print(f"{cohort.name} · share at this threshold or higher")
        for name, share in cohort.shares:
            print(f"  {name} · {share.numerator:,} in {share.denominator:,}")
    elif kind == "regions":
        print("Local cultivation estimates · share of the named group")
        for name, (low, high) in PREVALENCE.items():
            print(f"  {name} · {float(100 * low):g}% to {float(100 * high):g}%")
        print("Heavenly Domain or higher · usual residents")
        for name, n in HEAVENLY_DOMAIN.items():
            print(f"  {name} · {n:,}")
    else:
        counts = _ROLLS[kind]
        total = sum(counts)
        name = "Reed Sky" if kind == "scale" else kind.replace("-", " ").title()
        print(f"{name} · opening estimate · {total:,} cultivators")
        print(f"{'Realm':<26} {'At realm':>19} {'At or above':>19}")
        for item, n in zip(REALMS, counts, strict=True):
            print(f"{item.name:<26} {n:>19,} {total:>19,}")
            total -= n
        if kind == "scale":
            print("Dedicated martial practice and cultivation · resident shares")
            for group, n in MARTIAL_SPLIT.items():
                print(f"  {group} · {n:,}")


def _measure(rank, kind, unit):
    def display(value):
        return f"{value:,}" if isinstance(value, int) else str(value)

    values = benchmark(rank, kind)
    if values is None:
        return "individual"
    a, b = values
    return (display(a) if a == b else f"{display(a)}–{display(b)}") + " " + unit


def show_power(kind):
    if kind.isdecimal():
        rank = int(kind)
        print(f"{rank} · {realm(rank).name}")
        for view in ("scale", "reach", "endurance", "authority"):
            show_power_row(rank, view, combined=True)
        return
    for item in REALMS:
        print(f"{item.rank} · {item.name}")
        show_power_row(item.rank, kind)


def show_power_row(rank, view, *, combined=False):
    motion, area, pace = kinetics(rank), reach(rank), tempo(rank)
    if view == "scale":
        print("  Lift", _measure(rank, "lift", "kg"), "· reinforced",
              _measure(rank, "reinforced", "kg"))
        print("  Sustained", _measure(rank, "sustained", "km/h"), "· burst",
              _measure(rank, "burst", "km/h"), "· response", _measure(rank, "reaction", "µs"))
        if motion.guidance:
            print("  Local embodiment ·", motion.guidance)
        print(" ", motion.flight)
    elif view == "reach":
        print("  Directed", _measure(rank, "attack", "m"), "· detail",
              _measure(rank, "detail", "m"), "· disturbance", _measure(rank, "detection", "m"))
        if area.guidance:
            print(" ", area.guidance)
        print("  Broad physical impact radius", _measure(rank, "impact", "m"))
        print("  Technique ·", area.strike)
        print("  Exceptional effort ·", area.exceptional)
    elif view == "endurance":
        print("  Intense ·", pace.intense, "· prolonged ·", pace.prolonged)
        qi = energy_scale(rank)
        if qi.capacity:
            print(f"  Qi capacity {qi.capacity:,} · outlet {qi.outlet:,} · ordinary {qi.ordinary:,}")
            print(f"  Per second · intense {qi.intense_per_second} · regeneration "
                  f"{qi.regeneration_per_second} · absorption {qi.absorption_per_second}")
        else:
            print("  Vital energy · no independent qi reserve")
        print("  Defence ·", area.defence)
        print("  Recovery ·", pace.recovery)
    else:
        print(" ", area.authority)
        if rank >= 4:
            print("  Concentrated radius", _measure(rank, "domain", "m"),
                  "· prepared radius", _measure(rank, "prepared", "m"))
            if area.guidance and not combined:
                print(" ", area.guidance)


def show_worlds(kind):
    if kind == "people":
        print("Reed Sky · opening estimates for primary Inner Worlds")
        print("Interior residents are counted separately. Additional and nested worlds are excluded.")
        for band in PRIMARY_WORLDS:
            name = realm(band.rank).name
            if band.rank == 16:
                name += " and above"
            print(f"{band.rank} · {name}")
            print(f"  {band.primary:,} primary · {band.inhabited:,} permanently inhabited"
                  f" · {band.share.numerator:,} in {band.share.denominator:,}")
            print(f"  {band.mean_residents:,} residents per inhabited world on average"
                  f" · {band.residents:,} residents")
        print(f"Total · {PRIMARY_TOTAL:,} primary · {INHABITED_TOTAL:,} permanently inhabited"
              f" · {INNER_RESIDENTS:,} residents")
        return

    print("Inner Worlds · comparisons only · local time per unit of outside time")
    for item in REALMS if kind == "scale" else (realm(int(kind)),):
        row = inner_scale(item.rank)
        print(f"{item.rank} · {item.name}")
        if row.area_km2:
            low, high = row.area_km2
            start = f"{int(low * 1_000_000):,} m²" if low < 1 else f"{int(low):,}"
            slow, fast = row.ordinary_rate
            ordinary = f"{slow:,}" if slow == fast else f"{slow:,}–{fast:,}"
            print(f"  Area {start}–{int(high):,} km² · ordinary {ordinary}×"
                  f" · exceptional {row.exceptional_rate:,}×")
        if row.residents:
            low, high = row.residents
            beyond = "+" if item.rank == 16 else ""
            print(f"  Intelligent residents · {low:,}–{high:,}{beyond}")
        print(" ", row.guidance)


def _creation_args(parser, examples):
    examples.add_argument("--new", action="store_true", help="start a fresh campaign, default Tern Harbour")
    examples.add_argument("--origins", action="store_true", help="list available starting districts")
    examples.add_argument("--create", type=Path, nargs="?", const=True, metavar="DRAFT",
                          help="begin character creation or continue a private draft")
    group = parser.add_argument_group("Starting a life")
    group.add_argument("--origin", action="append", help="world, tern, sky or a district from --origins")
    group.add_argument("--blueprint", type=Path, help="JSON origin constraints, implies --origin world")
    group.add_argument("--form", action="append", help="choose a form from the regional rolls")
    group.add_argument("--standing", action="append", help="choose a regional household standing")
    group.add_argument("--concept", help="private memo only, use --choose for each binding part of the concept")
    group.add_argument("--choose", nargs=2, action="append", metavar=("FIELD", "VALUE"),
                       help="fix a supplied choice, e.g. --choose household ferry")
    group.add_argument("--draw", action="append", metavar="FIELD", help="draw one open field")
    group.add_argument("--seed", help="make filling the remaining fields reproducible")
    group.add_argument("--reroll", metavar="FIELD", help="replace an authorised draw before play")
    group.add_argument("--reason", help="record why the player requested this reroll")
    group.add_argument("--fill", action="store_true", help="complete the draft for review")
    group.add_argument("--enter", action="store_true", help="finish a draft and start play")
    group.add_argument("--brief", action="store_true", help="begin in the middle of the scene")


def _first_sitting(args):
    if (args.reroll is None) != (args.reason is None):
        raise ValueError("give both --reroll FIELD and --reason TEXT")
    if args.seed is not None and not (args.new or args.fill or args.enter or args.draw):
        raise ValueError("use --seed when filling the remaining fields")
    if args.brief and not (args.enter or args.new):
        raise ValueError("use --brief when entering play")
    choices = dict(args.choose or ())
    if len(choices) != len(args.choose or ()):
        raise ValueError("supply each choice only once")
    if any(len(values) > 1 for values in (args.origin, args.form, args.standing) if values):
        raise ValueError("supply each choice only once")
    origin = args.origin[0] if args.origin else None
    if args.blueprint:
        if origin not in (None, "world") or isinstance(args.create, Path):
            raise ValueError("use a blueprint with a fresh world start")
        origin = "world"
        supplied = json.loads(read_journal(args.blueprint), object_pairs_hook=_unique_fields)
        if not isinstance(supplied, dict) or supplied.keys() & choices.keys():
            raise ValueError("supply one object with no duplicate choices")
        choices = {**supplied, **choices}
    for key, values in (("people", args.form), ("standing", args.standing)):
        if values:
            if key in choices:
                raise ValueError("supply each choice only once")
            choices[key] = values[0]
    if isinstance(args.create, Path):
        if origin is not None:
            if origin in ("sky", "tern", "world") or "origin" in choices:
                raise ValueError("a saved draft already has a sampling population")
            choices["origin"] = origin
        if args.concept is not None:
            raise ValueError("a saved draft already has a concept")
        draft = CharacterDraft.loads(read_journal(args.create))
        for field, value in choices.items():
            draft.choose(field, value)
    else:
        draft = new_draft(origin=origin, concept=args.concept, choices=choices)
    if args.reroll is not None:
        draft.reroll(args.reroll, reason=args.reason)
    for field in args.draw or ():
        draft.draw(field, seed=args.seed)
    if args.new or args.enter or args.fill:
        draft.fill(seed=args.seed)
    if args.new or args.enter:
        c = draft.start(brief=args.brief)
        return c, c.scenes.inspect()
    return draft, draft.preview()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    examples = parser.add_mutually_exclusive_group()
    _creation_args(parser, examples)
    examples.add_argument("--playtest", choices=("all", *OPENINGS), nargs="?", const="all",
                          help="run the two letter-round histories in one district or all seven")
    examples.add_argument("--pine-pass", action="store_true",
                          help="buy medicine, train on the climb and meet a seal carver")
    examples.add_argument("--ink-fan", action="store_true",
                          help="Judge Yan's petitions at the Festival of Moths")
    examples.add_argument("--lantern-weir", nargs="?", choices=("share", "keep"), const="share",
                          help="Let the grove share its spring with the school or keep the flow")
    examples.add_argument("--rain-lock", nargs="?", choices=("paid", "short"), const="paid",
                          help="See how one copper changes the succession at Rain Lock")
    examples.add_argument("--thunder-orchard", nargs="?", choices=("four", "five"), const="four",
                          help="Let Lu pick four or five hush apricots before the morning bell")
    examples.add_argument("--ash-pass", nargs="?", choices=("early", "late"), const="early",
                          help="See how news of a treaty reaches the last ferry")
    examples.add_argument("--silk-tide", nargs="?", choices=("dry", "rain"), const="dry",
                          help="A festival silk run with a dry or rain-damaged cargo")
    examples.add_argument("--drowned-register", nargs="?", choices=("trust", "doubt"), const="trust",
                          help="follow two rivals to a bell revealed by the ebb tide")
    examples.add_argument("--paper-moons", nargs="?", choices=("boast", "quiet"), const="boast",
                          help="judge a ferry race after two lamp makers try to reach Qi Gathering")
    examples.add_argument("--cinder-bell", nargs="?", choices=("believe", "doubt"), const="believe",
                          help="play through a sword school's contested leadership")
    examples.add_argument("--split-oar", nargs="?", choices=("paired", "short"), const="paired",
                          help="see how two rival racers answer each other upstream")
    examples.add_argument("--paper-bell", nargs="?", choices=("trust", "doubt"), const="trust",
                          help="see what a warning changes at the plum stakes")
    examples.add_argument("--living-world", action="store_true",
                          help="run Moth Rice at the North Ferry up to a player decision")
    examples.add_argument("--centuries", choices=(*FORD_PATHS, "compare"), nargs="?", const="stores",
                          help="play Warm Ford after 240 years or compare five local histories")
    parser.add_argument("--blight", action="store_true",
                        help="halve three consecutive millet crops at Warm Ford")
    parser.add_argument("--weather", type=int, metavar="SEED",
                        help="select the harvest weather record for --centuries")
    examples.add_argument("--cosmos", choices=("fox", "scale"), nargs="?", const="fox",
                          help="visit the puppet theatre or inspect the keeper's scale")
    examples.add_argument("--surface", choices=("light", "scale"), nargs="?", const="light",
                          help="watch for a light across the bay or measure the Reed Sky")
    examples.add_argument("--terrain", choices=("sail", "scale", *LINEAR, *AREAL), nargs="?",
                          const="sail", help="visit the Orchard Sea or inspect a scale table")
    examples.add_argument("--population", choices=("fair", "scale", "settlements", "polities"),
                          nargs="?", const="fair", help="visit Willowwake fair or inspect population tables")
    examples.add_argument("--cultivators", choices=("lamps", *_ROLLS, "regions", *_COHORTS),
                          nargs="?", const="lamps", help="visit the lamp yard or inspect realm and talent tables")
    examples.add_argument("--power", choices=("reed", "scale", "reach", "endurance", "authority",
                                            *(str(item.rank) for item in REALMS)),
                          nargs="?", const="reed",
                          help=f"play the red reed spar or inspect a realm from 1 to {len(REALMS)}")
    examples.add_argument("--history", choices=("seal", *HISTORY_VIEWS),
                          nargs="?", const="seal",
                          help="play The square seal or inspect history, lifespans and eras")
    examples.add_argument("--organisations", choices=("tide", *ORGANISATION_VIEWS),
                          nargs="?", const="tide",
                          help="play Returning Tide or compare sects, institutions and armies")
    examples.add_argument("--worlds", choices=("harvest", "scale", "people",
                                              *(str(item.rank) for item in REALMS)),
                          nargs="?", const="harvest",
                          help="play Six Harvests or inspect Inner Worlds by scale, people or rank")
    examples.add_argument("--geography", action="store_true",
                          help="compare routes and preview a spirit vein in the Reed Sky")
    demos = {"kiln": kiln_demo, "valleys": valleys_demo, "census": census_demo}
    examples.add_argument("--people", choices=demos, nargs="?", const="kiln",
                          help="inspect a Phase III example (defaults to the kiln yard)")
    scenes = {"summer": summer_demo, "painting": painting_demo, "beans": beans_demo,
              "oar": oar_demo}
    examples.add_argument("--culture", choices=scenes, nargs="?", const="summer",
                          help="open a Phase IV scene (defaults to the Little Summer)")
    martial = {"poles": poles_demo, "panels": panels_demo, "pines": pines_demo,
               "blanket": blanket_demo}
    examples.add_argument("--martial", choices=martial, nargs="?", const="poles",
                          help="open a Phase V scene (defaults to the Seven Poles)")
    examples.add_argument("--anatomy", choices=("roads", "clay", "coals", "pearl", "mask"),
                          nargs="?", const="roads",
                          help="open a Phase VI scene (defaults to the Oar House)")
    examples.add_argument("--progression", choices=_CROSSINGS, nargs="?", const="paper",
                          help="open a Phase VII scene (defaults to the paper shop)")
    examples.add_argument("--inner", choices=_INTERIORS, nargs="?", const="stones",
                          help="open a Phase VIII scene (defaults to the green stones)")
    examples.add_argument("--workshop", action="store_true",
                          help="rebuild a ruined school and test its first invention")
    examples.add_argument("--creation", nargs=2, type=int, metavar=("GRADE", "REALM"),
                          help="compare creation power 1–44 and cultivation realm 1–30")
    examples.add_argument("--dao", choices=(*_DAO, *map(str, range(len(REALMS) + 1))),
                          nargs="?", const="ladder", help="open a Phase IX scene or inspect Dao by rank")
    examples.add_argument("--heaven", choices=_HEAVEN, nargs="?", const="terrace",
                          help="open a Phase X scene (defaults to the western terrace)")
    examples.add_argument("--sect", choices=_SECTS, nargs="?", const="eaves",
                          help="open a Phase XI scene (defaults to Red Eaves)")
    examples.add_argument("--trade", choices=_TRADE, nargs="?", const="sword",
                          help="open a Phase XII scene (defaults to the used sword)")
    examples.add_argument("--beasts", choices=_BEASTS, nargs="?", const="ash",
                          help="open a Phase XIII scene (defaults to the kiln)")
    examples.add_argument("--politics", choices=_POLITICS, nargs="?", const="stakes",
                          help="open a Phase XIV scene (defaults to the upland warrant)")
    examples.add_argument("--explore", choices=_EXPLORATION, nargs="?", const="frost",
                          help="open a Phase XV scene (defaults to Second Frost)")
    examples.add_argument("--live", choices=_LIVE, nargs="?", const="nan",
                          help="open a Phase XVI scene (defaults to Nan at the oven)")
    examples.add_argument("--balance", choices=_BALANCE, nargs="?", const="willow",
                          help="open a Phase XVII scene (defaults to the north flag yard)")
    examples.add_argument("--rules", nargs="+", metavar="REF",
                          help="print all, index, core, a chapter, scale, R31 or selected sections")
    examples.add_argument("--odds", type=int, metavar="THRESHOLD",
                          help="inspect the six chances for a known minimum d20 face")
    examples.add_argument("--resume", type=Path, metavar="FILE",
                          help="inspect a journal or a verified handover directory")
    examples.add_argument("--journey", type=Path, metavar="FILE",
                          help="take one path or local action in a saved campaign")
    routes = parser.add_argument_group("Exploration")
    routes.add_argument("--way", choices=WAYS, help="one choice from --resume FILE --paths")
    routes.add_argument("--world-seed", help="choose a repeatable world on the first road")
    routes.add_argument("--carry", nargs=2, action="append", type=int, metavar=("CARGO", "UNITS"),
                        help="carry this many units of a numbered item from --paths")
    routes.add_argument("--line", type=int, help="number of the district relay for --way local")
    routes.add_argument("--option", default="", help="choice of activity, practice method or combat intensity")
    routes.add_argument("--order", default="", help="numbered slips in sequence for --way trial")
    routes.add_argument("--within", type=int, help="maximum authorised travel time in minutes")
    examples.add_argument("--turn", type=Path, metavar="FILE",
                          help="run a new GM-authored turn for the saved viewpoint")
    parser.add_argument("--plan", type=Path, metavar="JSON",
                        help="private GM interpretation of the player's words for --turn")
    examples.add_argument("--speak", type=Path, metavar="FILE",
                          help="answer the displayed direct speech or messenger")
    examples.add_argument("--reply", type=Path, metavar="FILE",
                          help="answer the displayed invitation in a new journal")
    examples.add_argument("--clarify", type=Path, metavar="FILE",
                          help="give the GM's spoken clarification of a pending offer")
    examples.add_argument("--play-on", type=Path, metavar="FILE",
                          help="continue an authorised watch to the next stop in a new journal")
    parser.add_argument("--decision", choices=("ask", "accept", "decline"),
                        help="ask without deciding, accept the displayed terms or decline them")
    parser.add_argument("--say", metavar="WORDS", help="the player's exact spoken reply")
    parser.add_argument("--advance", action="store_true",
                        help="after a final reply continue the existing watch to its next stop")
    parser.add_argument("--through", type=int, metavar="EDITION",
                        help="last handover chapter, 17 before scales, 18 to 26 for scales I to IX")
    examples.add_argument("--remember", type=Path, metavar="FILE",
                          help="follow a witnessed line or the current moment in a new journal")
    examples.add_argument("--dismiss", type=Path, metavar="FILE",
                          help="retire a personal reminder without changing any agreement")
    examples.add_argument("--revisit", type=Path, metavar="FILE",
                          help="speak to the original speaker on an earlier subject")
    parser.add_argument("--thread", metavar="NAME", help="a personal name for this thread")
    parser.add_argument("--after", type=int, metavar="MINUTES",
                        help="pause delegated work after this many local minutes")
    parser.add_argument("--subject", action="append", default=[],
                        help="an account topic, repeat for more than one in a context view")
    parser.add_argument("--receipt", type=int, metavar="N",
                        help="zero-based account number for --remember with --subject")
    parser.add_argument("--actor", action="append",
                        help="include this person in a private --keeper view, repeat for others")
    parser.add_argument("--depth", type=int, help="number of memories per context view")
    views = parser.add_mutually_exclusive_group()
    views.add_argument("--verify", action="store_true",
                       help="check a playable save and its views without advancing --resume FILE")
    views.add_argument("--panel", choices=(*VIEWS, "auto", "changes"),
                       help="read a player panel or show changes as you play")
    views.add_argument("--folio", type=Path, metavar="NEW.html",
                       help="export the player panels to a new offline HTML file")
    parser.add_argument("--width", type=int, help="text panel width from 28 to 96 columns")
    parser.add_argument("--page", type=int, help="show one numbered section of a panel")
    parser.add_argument("--since", type=Path, metavar="EARLIER.json",
                        help="compare a saved point with an earlier journal on the same branch")
    views.add_argument("--context", action="store_true", help="recall the scene and unfinished work")
    views.add_argument("--keeper", action="store_true", help="private GM briefing, includes spoilers")
    parser.add_argument("--pacing", action="store_true",
                        help="compare current cultivation and career histories with --keeper")
    parser.add_argument("--course", metavar="KEY", help="focus the private pacing review on one course")
    views.add_argument("--paths", action="store_true", help="view paths and available cargo here")
    views.add_argument("--purse", action="store_true", help="inspect the player's money and time")
    views.add_argument("--recall", metavar="SUBJECT", help="recall only the player's accounts")
    views.add_argument("--record", choices=("narrow", "classic"), help="inspect a character panel")
    examples.add_argument("--realm", type=int, choices=range(1, len(REALMS) + 1), metavar="RANK",
                          help=f"look up the common realm at a rank from 1 to {len(REALMS)}")
    parser.add_argument("--save", type=Path,
                        help="save a new private journal, use .json.gz for compression, never overwrite")
    args = parser.parse_args()
    if (args.weather is not None or args.blight) and not args.centuries:
        parser.error("choose --centuries for weather or blight")
    thread_file = args.remember or args.dismiss or args.revisit
    saved = (args.resume or args.reply or args.clarify or args.play_on or args.speak
             or args.turn or args.journey or thread_file)
    if args.verify and not args.resume:
        parser.error("use --verify with --resume FILE")
    if args.panel and not (saved or args.new or (args.create and args.enter)):
        parser.error("choose a playable campaign before opening a panel")
    if args.folio and (not args.resume or args.folio.suffix.lower() != ".html"):
        parser.error("use --resume FILE --folio NEW.html")
    if args.since and not (args.resume and args.panel == "changes"):
        parser.error("use --since with --resume FILE --panel changes")
    if args.panel == "changes" and not args.since:
        parser.error("give an earlier journal with --since EARLIER.json")
    if args.page is not None and (not args.panel or args.panel in ("auto", "changes") or args.page < 1):
        parser.error("give a positive --page with a named panel")
    if args.width is not None and (not args.panel or not 28 <= args.width <= 96):
        parser.error("choose a --width of 28 to 96 for a panel")
    width = args.width or 42
    context = args.context or args.keeper
    if context and not args.resume:
        parser.error("use --context or --keeper with --resume FILE")
    if args.pacing and not args.keeper:
        parser.error("use --keeper --pacing for a private career review")
    if args.course is not None and not args.pacing:
        parser.error("choose --pacing before selecting a course")
    if args.actor and not args.keeper:
        parser.error("private cast notes require --keeper")
    if args.depth is not None and (not context or args.depth <= 0):
        parser.error("give a positive --depth with a context view")
    if args.subject and not (context or args.remember):
        parser.error("select --context, --keeper or --remember for a subject")
    if args.after is not None and not args.remember:
        parser.error("use --after with --remember FILE")
    if args.receipt is not None and not (args.remember and args.subject):
        parser.error("use --receipt with --remember FILE and --subject")
    if args.remember and len(args.subject) > 1:
        parser.error("choose one subject for a reminder")
    if bool(thread_file) != (args.thread is not None):
        parser.error("pair --thread NAME with --remember, --dismiss or --revisit FILE")
    if args.paths and not args.resume:
        parser.error("use --paths with --resume FILE")
    if args.journey and not args.way:
        parser.error("give a --way for the journey")
    if not args.journey and (args.way or args.world_seed is not None or args.carry
                             or args.within is not None or args.order or args.option or args.line is not None):
        parser.error("use --journey FILE for travel choices")
    if bool(args.turn) != bool(args.plan):
        parser.error("use --turn FILE together with --plan JSON")
    if args.through is not None and (saved is None or not saved.is_dir()):
        parser.error("select an earlier edition only for a handover directory")
    if args.reply is None and (args.decision or args.advance):
        parser.error("use --reply FILE for a spoken decision")
    if args.say is not None and not (args.reply or args.clarify or args.speak or args.revisit):
        parser.error("use --say with --reply, --speak, --revisit or --clarify")
    if (args.clarify or args.speak or args.revisit) and not args.say:
        parser.error("supply the speaker's words with --say")
    if args.reply is not None and (not args.decision or not args.say):
        parser.error("a reply requires both --decision and --say")
    if args.new or args.create:
        if args.record or args.purse or args.recall is not None:
            parser.error("use --resume FILE to inspect a playable campaign")
        try:
            session, view = _first_sitting(args)
            if args.panel:
                panel = "overview" if args.panel == "auto" else args.panel
                view = session.panels.render(panel, width=width, page=args.page) + "\n\n" + view
            if args.save:
                save_new(session, args.save)
            print(view)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            parser.error(str(exc))
        return
    if (args.blueprint or args.concept is not None or args.choose or args.draw or args.seed is not None or args.reroll
            or args.reason or args.fill or args.enter or args.brief
            or args.origin is not None or args.form is not None or args.standing is not None):
        parser.error("select --new or --create for character choices")
    if args.origins:
        if args.save or args.record or args.purse or args.recall is not None:
            parser.error("the starting district list is read only")
        print(catalogue())
        return
    if args.playtest:
        if args.record or args.purse or args.recall is not None:
            parser.error("choose --resume FILE to inspect a saved campaign")
        if args.playtest == "all" and args.save:
            parser.error("select one --playtest district to save a playable result")
        for district in OPENINGS if args.playtest == "all" else (args.playtest,):
            try:
                report, session = playtest(district)
                if args.save:
                    save_new(session, args.save)
            except (ValueError, OSError, SQLiteError, KeyError, TypeError) as exc:
                parser.error(f"{district} playtest stopped · {exc}")
            print(report.render(), flush=True)
        if args.playtest != "all":
            print(session.scenes.resume().render())
        return
    if saved is not None:
        if args.resume and args.save:
            parser.error("resuming is read only")
        if not args.resume and (not args.save or args.record or args.purse or args.recall is not None):
            parser.error("use --save NEW_FILE for play and --resume FILE for inspection")
        try:
            if saved.is_dir():
                rules = Path(__file__).resolve().parents[1] / "rules"
                journal = open_book(saved, rules_dir=rules, through=args.through).journal
            else:
                journal = read_journal(saved)
            if args.verify:
                print(verify_campaign(journal).render())
                return
            c = Chronicle.loads(journal)
            del journal
            if not args.resume:
                before = c.panels.mark() if args.panel == "auto" else None
                if args.remember:
                    c.continuity.remember(args.thread, after=args.after, index=args.receipt,
                                          subject=args.subject[0] if args.subject else None)
                elif args.dismiss:
                    c.continuity.dismiss(args.thread)
                elif args.revisit:
                    c.continuity.revisit(args.thread, args.say)
                elif args.journey:
                    pack = c.exploration.pack()
                    cargo = []
                    for index, units in args.carry or ():
                        if not 1 <= index <= len(pack) or not 1 <= units <= pack[index - 1][2]:
                            raise ValueError("choose units from the cargo available here")
                        cargo.append((pack[index - 1][0], units))
                    # This file is a private working copy. Failure discards it in full.
                    c.exploration._play(args.way, seed=args.world_seed, carry=tuple(cargo),
                                        limit=args.within, line=args.line, order=args.order,
                                        option=args.option)
                elif args.turn:
                    try:
                        plan = json.loads(args.plan.read_text(encoding="utf-8"),
                                          object_pairs_hook=_unique_fields)
                        c.turns.submit(**plan)
                    except (KeyError, TypeError, ZeroDivisionError) as exc:
                        raise ValueError("invalid turn plan or unavailable subject") from exc
                elif args.reply:
                    c.requests.turn(args.decision, args.say, advance=args.advance)
                elif args.speak:
                    c.turns.respond(f"message/{len(c._journal)}", args.say)
                elif args.clarify:
                    c.requests.clarify(args.say)
                else:
                    c.requests.play_on()
                if args.panel:
                    if args.panel == "auto":
                        view = c.panels.present(before, width=width)
                    else:
                        view = c.panels.render(args.panel, width=width, page=args.page)
                        view += "\n\n" + c.scenes.inspect()
                save_new(c, args.save)
            if args.folio:
                html = c.panels.folio()
                with open(args.folio, "x", encoding="utf-8",
                          opener=lambda name, flags: os.open(name, flags, 0o600)) as out:
                    out.write(html)
                print(f"Wrote {args.folio.name}")
            elif args.panel:
                if not args.resume:
                    print(view)
                elif args.panel == "changes":
                    earlier = Chronicle.loads(read_journal(args.since))
                    receipt = c.panels.changes(earlier)
                    print(receipt.render(width=width) if receipt else "No visible changes.")
                else:
                    panel = "overview" if args.panel == "auto" else args.panel
                    print(c.panels.render(panel, width=width, page=args.page))
            elif args.context:
                print(c.continuity.player(*args.subject, limit=args.depth or 6).render())
            elif args.keeper:
                print(c.continuity.keeper(*args.subject, cast=args.actor, limit=args.depth or 4).render())
                if args.pacing:
                    body = c.scenes.body()
                    print(c.lifetime_balance.review(body, args.course).render())
                    if briefing := c.balance.briefing(body, args.course):
                        print(briefing)
            elif args.remember or args.dismiss:
                print(c.continuity.player(*args.subject).render())
            elif args.paths:
                print(c.exploration.guide())
            elif args.record:
                print(c.lives.panel(c.scenes.player(), classic=args.record == "classic",
                                    clock=True, purse=True))
            else:
                print(c.scenes.inspect(purse=args.purse, topic=args.recall))
        except KeyError:
            parser.error("the selected action needs a campaign resident or a known local record")
        except (ValueError, OSError, SQLiteError) as exc:
            parser.error(str(exc))
        return
    if args.purse or args.recall is not None or args.record:
        parser.error("choose a saved point with --resume FILE")
    if (args.rules or args.odds is not None or args.cosmos == "scale" or args.surface == "scale"
            or args.terrain not in (None, "sail") or args.population not in (None, "fair")
            or args.cultivators not in (None, "lamps") or args.power not in (None, "reed")
            or args.worlds not in (None, "harvest") or args.organisations not in (None, "tide")
            or args.history not in (None, "seal")):
        if args.save:
            parser.error("a reference lookup has no session to save")
        if args.cosmos == "scale":
            show_scale()
        elif args.surface == "scale":
            show_surface()
        elif args.terrain:
            show_terrain(args.terrain)
        elif args.population:
            show_population(args.population)
        elif args.cultivators:
            show_cultivators(args.cultivators)
        elif args.power:
            show_power(args.power)
        elif args.worlds:
            show_worlds(args.worlds)
        elif args.history:
            show_history(args.history)
        elif args.organisations:
            show_organisations(args.organisations)
        elif args.rules:
            try:
                print(rule_text(*args.rules), end="")
            except (OSError, ValueError) as exc:
                parser.error(str(exc))
        else:
            spread = odds(args.odds)
            for label, count in zip(OUTCOMES, spread.counts):
                print(f"{label}  {count}/20  ·  {count * 5}%")
            print(f"Full or better  {100 * spread.full}%")
            print(f"Including partial  {100 * spread.at_least_partial}%")
        return
    if args.creation:
        if args.save:
            parser.error("a grade comparison has no campaign to save")
        from .grades import creation_guide
        try:
            g = creation_guide(*args.creation)
        except (TypeError, ValueError) as exc:
            parser.error(str(exc))
        print(f"Grade {g.power.index} · {g.power.name} · usual realms {g.power.realms[0]}–{g.power.realms[1]}")
        print(f"Realm {g.realm} · {realm(g.realm).name} · {g.fit}")
        print(f"Reference qi {g.qi:,} · single release {g.outlet:,}")
        if g.prepared_m:
            print(f"Prepared reach {g.prepared_m[0]:,}–{g.prepared_m[1]:,} m")
        print("Confirm the source, operator, condition and actual cost before resolving the use.")
        return
    if args.realm is not None or args.dao and args.dao.isdecimal():
        if args.save:
            parser.error("a realm lookup has no session to save")
        if args.realm is not None:
            show_realm(args.realm)
        else:
            show_dao(int(args.dao))
        return
    demo = geography_demo if args.geography else demos.get(args.people, clock_demo)
    if args.culture:
        demo = scenes[args.culture]
    if args.martial:
        demo = martial[args.martial]
    if args.workshop:
        from .reed_workshop import rehearsal
        session = rehearsal()
    elif args.pine_pass:
        from .pine_pass import pine_pass
        session = pine_pass()
        print(session.scenes.inspect())
    elif args.ink_fan:
        from .ink_fan import ink_fan
        session = ink_fan()
        print(session.scenes.inspect())
    elif args.lantern_weir:
        from .lantern_weir import lantern_weir
        session = lantern_weir(divert=args.lantern_weir == "share")
        print(session.scenes.inspect())
    elif args.rain_lock:
        from .rain_lock import rain_lock
        session = rain_lock(short=args.rain_lock == "short")
        print(session.scenes.inspect())
    elif args.thunder_orchard:
        from .thunder_orchard import thunder_orchard
        session = thunder_orchard(fifth=args.thunder_orchard == "five")
        print(session.scenes.inspect())
    elif args.ash_pass:
        from .ash_pass import ash_pass
        session = ash_pass(late=args.ash_pass == "late")
        print(session.scenes.inspect())
    elif args.silk_tide:
        from .silk_tide import silk_tide
        session = silk_tide(rain=args.silk_tide == "rain")
        print(session.scenes.inspect())
    elif args.drowned_register:
        from .drowned_register import drowned_register
        session = drowned_register(trust=args.drowned_register == "trust")
        print(session.scenes.inspect())
    elif args.paper_moons:
        from .paper_moons import paper_moons
        session = paper_moons(boast=args.paper_moons == "boast")
        print(session.scenes.inspect())
    elif args.cinder_bell:
        from .cinder_bell import cinder_bell
        session = cinder_bell(believe=args.cinder_bell == "believe")
        print(session.scenes.inspect())
    elif args.split_oar:
        from .split_oar import split_oar
        session = split_oar(helped=args.split_oar == "paired")
        print(session.scenes.inspect())
    elif args.paper_bell:
        from .bell_paper import bell_paper
        session = bell_paper(trusts_runner=args.paper_bell == "trust")
        print(session.scenes.inspect())
    elif args.living_world:
        from .moth_rice import moth_rice
        session = moth_rice()
        print(session.scenes.inspect())
    elif args.centuries:
        seed = FORD_SEED if args.weather is None else args.weather
        if args.centuries == "compare":
            if args.save:
                parser.error("choose a single history to save")
            print(comparison(seed=seed, blight=args.blight))
            return
        session = simulate(args.centuries, seed=seed, blight=args.blight).session
        print(session.scenes.inspect())
    elif args.history == "seal":
        from .square_seal import square_seal
        session = square_seal()
        print(session.scenes.inspect())
    elif args.organisations == "tide":
        from .returning_tide import returning_tide
        session = returning_tide()
        print(session.scenes.inspect())
    elif args.worlds == "harvest":
        from .six_harvests import six_harvests
        session = six_harvests()
        print(session.scenes.inspect())
    elif args.power == "reed":
        session = reed_race()
        print(session.scenes.inspect())
    elif args.cultivators == "lamps":
        session = wickfire()
        print(session.scenes.inspect())
    elif args.population == "fair":
        session = willow_fair()
        print(session.scenes.inspect())
    elif args.terrain == "sail":
        session = orchard_sail()
        print(session.scenes.inspect())
    elif args.surface == "light":
        session = salt_light()
        print(session.scenes.inspect())
    elif args.cosmos == "fox":
        session = fox_stage()
        print(session.scenes.inspect())
    elif args.balance:
        session = balance_demo(args.balance)
    elif args.live:
        session = live_demo(args.live)
    elif args.explore:
        session = explore_demo(args.explore)
    elif args.politics:
        session = politics_demo(args.politics)
    elif args.beasts:
        session = beast_demo(args.beasts)
    elif args.trade:
        session = trade_demo(args.trade)
    elif args.sect:
        session = sect_demo(args.sect)
    elif args.heaven:
        session = heaven_demo(args.heaven)
    elif args.dao:
        session = dao_demo(args.dao)
    elif args.inner:
        session = inner_demo(args.inner)
    elif args.progression:
        session = progression_demo(args.progression)
    elif args.anatomy:
        session = anatomy_demo(args.anatomy)
    else:
        session = demo()
    if args.save:
        try:
            save_new(session, args.save)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        print("Verified private journal", args.save)


if __name__ == "__main__":
    main()
