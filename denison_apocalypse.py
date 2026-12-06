# -*- coding: utf-8 -*-
"""
DENISON APOCALYPSE
CS105 Final Project (Fall 2026)

A zombie survival game set at Denison University, Granville and Newark, Ohio.
You lead a small group of survivors for 31 days: send teams out to scavenge,
craft weapons, upgrade the wall, run your camp, feed your people and listen to
the radio. Repair the wrecked plane at Newark Airport to escape early.

HOW TO RUN  (version 5.1: English and Chinese, switch on the title screen)
  1. Put this file, zh_data.py, zh_radio.py, graphics.py, all the .gif pictures and the
     music files (.ogg and .mp3) in the SAME folder.
  2. Run this file (Spyder: Run file / F5).
  3. Music is optional: run  pip install pygame  once to hear it.

The game needs only the mouse.
"""

import os
import sys
import time
import math
import random
import struct
import wave
import atexit
import subprocess

import re
from graphics import *

try:
    import tkinter.font as tkfont
except Exception:
    tkfont = None

# --------------------------------------------------------------------------
# Window and colours
# --------------------------------------------------------------------------
W = 1000
H = 700

C_BG = "#14110f"
C_PANEL = "#1d1814"
C_BORDER = "#3a3128"
C_PARCH = "#e9dcc0"
C_AMBER = "#e0a53a"
C_GOLD = "#f0c15a"
C_GOLD_SH = "#8a5d17"
C_GREEN = "#8dff6a"
C_GREEN_DK = "#3f8a2e"
C_RED = "#c4393d"
C_BLOOD = "#a3262a"
C_PINK = "#f1a3a3"
C_RUST = "#d97757"
C_WATER = "#4aa3c8"
C_STEEL = "#8f9aa3"
C_WOOD = "#a46a3b"
C_DIM = "#a89a7e"
C_INK = "#0d0b09"
C_BTN = "#2a2520"
C_OFF = "#6b6050"

SANS = "helvetica"
MONO = "courier"

# --------------------------------------------------------------------------
# Game constants (all numbers come from the balance design document)
# --------------------------------------------------------------------------
DAYS = 31
START_ZOMBIES = 170.0
SPREAD_GROWTH = 0.07        # extra growth for every place beyond the first four
SHARE_AT_WALL = 0.30        # share of all zombies that gather at the wall
EARLY_DAYS = 3              # days 1-3 are gentle
EARLY_ZOMBIES = 0.4         # zombies x0.4 in the first days
EARLY_SUPPLY = 1.3          # supply chance x1.3 in the first days
WATER_CHANCE = 2.0
FOOD_CHANCE = 1.2
QUANTITY_X = 2.2            # water and food quantity multiplier
REPEAT_PENALTY = 0.65       # chance x0.65 per recent search of a spot
RECOVER_PER_DAY = 0.4
SURVIVOR_CHANCE = 0.06      # meeting a survivor on a trip
SURVIVOR_INFECTED = 0.30
DIESEL_PER_DAY = 0.5
FARM_FOOD = 3
FARM_MAX = 4
WALL_PER_LEVEL = 45         # wall level L holds 45 * (L + 1) zombies
WALL_MAX = 4
WELL_WATER = 3              # water every night from each well
WELL_MAX = 3
WELL_COST = (10, 4)         # wood, metal
SWAP_WOOD = 5               # 5 wood -> 1 diesel
SALVAGE_FOOD = 3            # a fallen teammate -> 3 food and 1 water
SALVAGE_WATER = 1
PLANE_PER_PERSON = 4        # percent of the plane repaired by one person in a day
PLANE_SPOT = "Wrecked Plane"
CONVOY_LAST_DAY = 24        # the stranded convoy can be reached from day 19 to day 24
RESCUE = {"Stranded Bus": 2, "Camper Van": 1, "Pickup Truck": 1}   # survivors waiting

# nights without diesel before the base is lost (food and water no longer
# end the game at once: only the people who cannot be fed are lost)
LIMIT_FUEL = 3

DIFFS = {
    "Easy": {"p": 1.0, "g": 0.02, "z": 1.00, "t": 0.40, "s": 0.15},
    "Normal": {"p": 0.91, "g": 0.03, "z": 1.00, "t": 0.30, "s": 0.30},
    "Hard": {"p": 0.94, "g": 0.04, "z": 1.15, "t": 0.20, "s": 0.45},
    "Nightmare": {"p": 0.85, "g": 0.05, "z": 1.30, "t": 0.10, "s": 0.60},
}
DIFF_ORDER = ["Easy", "Normal", "Hard", "Nightmare"]

WEAP_KILL = {"unarmed": 1, "club": 2, "knife": 4, "gun": 7, "flame": 10}
WEAP_NAMES = {"unarmed": "Hands", "club": "Club", "knife": "Knife",
              "gun": "Gun", "flame": "Flamer"}
WEAP_ORDER = ["unarmed", "club", "knife", "gun", "flame"]

RES_ORDER = ["water", "food", "wood", "metal", "fuel", "med"]
RES_NAMES = {"water": "Water", "food": "Food", "wood": "Wood",
             "metal": "Metal", "fuel": "Diesel", "med": "Medicine"}
RES_COLOR = {"water": C_WATER, "food": C_AMBER, "wood": C_WOOD,
             "metal": C_STEEL, "fuel": C_RUST, "med": C_GREEN}
SHORT = {"water": "water", "food": "food", "wood": "wood", "metal": "metal",
         "fuel": "diesel", "med": "medicine", "knife": "knife",
         "club": "club", "gun": "gun"}

WALL_UP = {2: (8, 25), 3: (10, 40), 4: (12, 60)}     # level: (wood, metal)

START_NAMES = ["Jayden", "Wuji", "Michael", "Loey"]
NAME_POOL = ["Melissa", "Rain", "Bubble", "Paris", "Xavier", "Danny", "Annie",
             "Lall", "Thu", "Nicholas", "Donglai", "Venessa", "Guanchen", "Boven",
             "Jinshu", "Keikan", "Yuzi", "Ye", "Yunsong", "Murphy", "Oscar",
             "Wonic", "Phyllis"]

# The mystery trader: every offer is (what you give, what you get, his line).
# Supplies are resource keys, weapons are club / knife / gun / flame.
TRADER_OFFERS = [
    ({"wood": 4}, {"food": 3}, "Four planks for some tins. Fair?"),
    ({"food": 2, "water": 2}, {"med": 1}, "Medicine is hard to come by. I can part with one."),
    ({"metal": 8, "fuel": 2}, {"gun": 1}, "Do not ask where it came from."),
    ({"metal": 3}, {"water": 4}, "Clean water. Do not ask where it came from, either."),
    ({"food": 3}, {"fuel": 2}, "Fuel is cheaper than hunger where I come from."),
    ({"water": 3}, {"wood": 5}, "Dry planks for wet throats. A good swap."),
    ({"med": 2}, {"gun": 1}, "Two doses for something that bites back."),
    ({"fuel": 3}, {"knife": 2}, "Sharp things for burning things."),
    ({"wood": 6}, {"med": 1}, "Willow bark was not enough. This is. Take it."),
]

# (area key, display name, marker position, unlock day, zombie weight, spots)
# every spot: (name, {supply: (chance, low, high)})
AREAS = [
    {"key": "teaching", "name": "Teaching Area", "pos": (150, 370),
     "unlock": 1, "w": 1.00, "spots": [
         ("Biology Lab Building", {"water": (.5, 1, 3), "med": (.3, 1, 2), "metal": (.2, 1, 2)}),
         ("Computer Center", {"metal": (.5, 1, 3)}),
         ("Library", {"wood": (.4, 1, 3), "water": (.1, 1, 2)}),
         ("Slayter Union", {"food": (.6, 1, 4), "water": (.5, 1, 3), "knife": (.08, 1, 1)}),
         ("Medical Center", {"med": (.6, 1, 3), "water": (.3, 1, 2)}),
         ("Art Center", {"wood": (.5, 1, 3), "metal": (.2, 1, 2), "club": (.1, 1, 1)}),
     ]},
    {"key": "residence", "name": "Residence Area", "pos": (300, 296),
     "unlock": 1, "w": 1.20, "spots": [
         ("North Residence Hall", {"food": (.45, 1, 3), "water": (.4, 1, 2), "club": (.1, 1, 1)}),
         ("East Residence Hall", {"food": (.45, 1, 3), "water": (.4, 1, 2), "wood": (.2, 1, 2)}),
         ("West Residence Hall", {"food": (.4, 1, 3), "water": (.4, 1, 2), "knife": (.06, 1, 1)}),
         ("South Residence Hall", {"food": (.4, 1, 3), "water": (.4, 1, 2), "metal": (.15, 1, 2)}),
     ]},
    {"key": "woods", "name": "Woods", "pos": (262, 148),
     "unlock": 1, "w": 0.90, "spots": [
         ("Sports Field", {"wood": (.5, 1, 3), "club": (.15, 1, 1), "metal": (.2, 1, 2)}),
         ("Bio Reserve Woods", {"wood": (.8, 2, 5), "water": (.3, 1, 2)}),
     ]},
    {"key": "town", "name": "Town", "pos": (250, 524),
     "unlock": 1, "w": 1.07, "spots": [
         ("Town Hall", {"metal": (.3, 1, 2), "knife": (.05, 1, 1), "gun": (.03, 1, 1)}),
         ("Church Corner", {"food": (.4, 1, 3), "water": (.3, 1, 2), "wood": (.3, 1, 2)}),
         ("Dragon Village Restaurant", {"food": (.7, 2, 5), "water": (.4, 1, 3), "knife": (.1, 1, 1)}),
         ("Bank", {"metal": (.4, 1, 3), "gun": (.05, 1, 1)}),
         ("Coffee Shop", {"food": (.4, 1, 2), "water": (.4, 1, 2)}),
     ]},
    {"key": "highway", "name": "Highway I-70", "pos": (420, 520),
     "unlock": 6, "w": 1.49, "spots": [
         ("Gas Station", {"fuel": (.7, 1, 4), "food": (.5, 1, 3), "water": (.4, 1, 3)}),
         ("Crash Site", {"metal": (.7, 2, 5), "fuel": (.5, 1, 3), "gun": (.06, 1, 1)}),
     ]},
    {"key": "walmart", "name": "Walmart", "pos": (640, 504),
     "unlock": 10, "w": 3.47, "spots": [
         ("Walmart Supply Center", {"food": (.8, 3, 7), "water": (.8, 3, 6), "wood": (.3, 1, 3),
                                    "metal": (.4, 1, 3), "knife": (.2, 1, 1), "club": (.2, 1, 1),
                                    "med": (.3, 1, 3)}),
     ]},
    {"key": "hospital", "name": "Hospital", "pos": (552, 314),
     "unlock": 13, "w": 2.05, "spots": [
         ("Licking Memorial Hospital", {"med": (.9, 2, 5), "water": (.5, 1, 3), "food": (.3, 1, 3)}),
     ]},
    {"key": "police", "name": "Newark Police", "pos": (700, 434),
     "unlock": 17, "w": 1.32, "spots": [
         ("Newark Police Station", {"gun": (.35, 1, 1), "metal": (.4, 1, 3), "med": (.3, 1, 2),
                                    "food": (.4, 1, 3)}),
     ]},
    {"key": "base", "name": "Newark Base", "pos": (690, 152),
     "unlock": 27, "w": 3.64, "spots": [
         ("Newark Base", {"gun": (.5, 1, 1), "fuel": (.6, 2, 5), "food": (.7, 3, 7),
                          "water": (.7, 3, 6), "metal": (.5, 2, 5)}),
     ]},
    {"key": "airport", "name": "Newark Airport", "pos": (630, 638),
     "unlock": 15, "w": 2.4, "spots": [
         ("Airport Terminal", {"food": (.7, 2, 5), "water": (.7, 2, 5)}),
         ("Repair Hangar", {"metal": (.6, 2, 5), "fuel": (.6, 1, 4)}),
         (PLANE_SPOT, {}),
     ]},
    {"key": "convoy", "name": "Stranded Convoy", "pos": (420, 296),
     "unlock": 19, "w": 2.0, "spots": [
         ("Stranded Bus", {"fuel": (.6, 1, 4), "metal": (.5, 1, 3), "water": (.4, 1, 3)}),
         ("Camper Van", {"food": (.7, 2, 5), "water": (.6, 1, 4), "fuel": (.3, 1, 2)}),
         ("Pickup Truck", {"metal": (.5, 1, 3), "gun": (.25, 1, 1), "fuel": (.4, 1, 3),
                           "food": (.3, 1, 3)}),
     ]},
]
# the map numbers follow the day a place opens
AREAS.sort(key=lambda a: a["unlock"])
AREA_BY_KEY = {}
SPOT_TABLE = {}
SPOT_AREA = {}
for _a in AREAS:
    AREA_BY_KEY[_a["key"]] = _a
    for _name, _table in _a["spots"]:
        SPOT_TABLE[_name] = _table
        SPOT_AREA[_name] = _a["key"]
# the airport is not counted here, so the older places keep their zombie numbers
WEIGHT_SUM = sum(_a["w"] for _a in AREAS if _a["key"] not in ("airport", "convoy"))
BASE_BOMBED_DAY = 30        # from this day the Newark Base is destroyed

# --------------------------------------------------------------------------
# Radio script (English text from the radio design document)
# --------------------------------------------------------------------------
RADIO_LOCAL = {
    1: (
        "Good evening, Licking County. This is Dan Marsh with the evening bulletin. "
        "The county health department reports several cases of violent illness in "
        "Columbus and Newark. Officials call it an isolated outbreak and say there is "
        "no cause for alarm. If you feel unwell, stay home. [static] Tonight's "
        "bulletin is brought to you by Maple Street Diner: hot soup, warm beds, open "
        "until the lights go out. Goodnight, Granville."
    ),
    2: (
        "Denison University has canceled classes for the rest of the week and asks "
        "all students to stay in their residence halls. Police in Columbus are "
        "investigating reports of people attacking strangers. They describe the "
        "attackers as feverish and confused. Do not approach anyone who is injured or "
        "acting strangely. [static] Corner Hardware reminds you: flashlights, "
        "batteries and generators, while supplies last. Stay inside tonight, "
        "Granville."
    ),
    3: (
        "The governor has declared a state of emergency. The National Guard is on "
        "standby, and the situation, we are told, is under control. Licking Memorial "
        "Hospital asks that only critical cases come in. [static] A listener called "
        "to say her neighbor was bitten on Tuesday and ran a fever within hours. We "
        "cannot confirm this. Officials ask that anyone bitten be kept apart from "
        "others and wait for medical staff. Goodnight. Lock your doors."
    ),
    4: (
        "Traffic is backed up for miles on Route 16 as thousands leave Columbus. "
        "Shelves are empty at the Granville grocery. In Newark, crowds marched on the "
        "square tonight demanding answers, and the governor called for calm. [static] "
        "Officials advise everyone to bring water, food and fuel indoors. You may be "
        "inside for a while. Maple Street Diner is now cash only, limited menu. Stay "
        "indoors tonight."
    ),
    5: (
        "The National Guard has closed Route 16 east of Granville. No one in, no one "
        "out. Families are split on both sides of the line. [static] Marchers from "
        "Columbus were turned back at the checkpoint. Gunfire was heard there around "
        "nine o'clock. We repeat: gunfire at the checkpoint. [static] Corner Hardware "
        "is sold out of boards. Plywood arrives tomorrow, if the trucks get through. "
        "[static] A trucker on Interstate 70 says the gas stations along the highway "
        "still have fuel. Nobody has checked them since the roads closed."
    ),
    6: (
        "A pile-up involving dozens of vehicles has closed Interstate 70 near "
        "Granville. Emergency crews cannot reach the scene. [static] Witnesses say "
        "drivers abandoned their cars and ran. Some did not run. A fuel tanker is "
        "among the wreck. Authorities ask everyone to stay away from the highway. "
        "[static] Goodnight, Granville. Keep the lights low."
    ),
    7: (
        "The governor's office is negotiating with federal officials for evacuation "
        "corridors out of central Ohio. Talks continue tonight. [static] Army "
        "engineers say a safe zone will open at the Newark base within days. "
        "Registration points will be announced. Until then, stay where you are. Stay "
        "indoors. Stay quiet. Stay alive."
    ),
    8: (
        "Talks with the federal government have stalled. Washington says Ohio must "
        "hold its own lines. The governor called that an abandonment. [static] "
        "Columbus has lost power. Tonight the sky over the city is dark for the first "
        "time in a hundred years. [static] Corner Hardware has no more generators. "
        "The owner says: check the back room, then check your neighbors' back rooms. "
        "Stay indoors. Stay quiet. Stay alive."
    ),
    9: (
        "Delegates from Columbus and Licking County met at Heath to agree on sharing "
        "supplies. The meeting ended in shouting. There is no agreement. [static] "
        "Field medics report that the infected change within a day. A single dose of "
        "antibiotics will not stop it. They are still looking for something that "
        "will. [static] A caller says trucks were seen leaving the Walmart supply "
        "center in Newark in a hurry. Stay indoors. Stay quiet. Stay alive."
    ),
    10: (
        "The Walmart supply center in Newark was abandoned last night after a riot. "
        "Reports say the shelves are nearly full. Authorities ask that no one go "
        "there. We do not know what happened to those who did. [static] The last call "
        "with the federal representative dropped at noon. He said, \"We will call "
        "back.\" We are still waiting by the phone. Stay indoors. Stay quiet. Stay "
        "alive."
    ),
    11: (
        "The mayor of Newark has not been seen since morning. The police no longer "
        "answer the county line. If you are hearing this, no one is coming to tell "
        "you what to do. [static] Survivors report that the infected are drawn to "
        "light, noise and crowds. Walls will hold them for a while, but not forever. "
        "Keep yours strong. Stay indoors. Stay quiet. Stay alive."
    ),
    12: (
        "Hospitals across Licking County are overwhelmed. Licking Memorial has "
        "ordered a full evacuation. Do NOT travel on Route 16. [static] Staff who "
        "left say the hospital pharmacy was locked, not emptied. [static] Maple "
        "Street Diner: hot soup, warm beds, boarded windows. Stay indoors. Stay "
        "quiet. Stay alive."
    ),
    13: (
        "Radio towers in Newark are failing one by one. Licking Memorial Hospital has "
        "gone silent. If you are near it, do NOT go inside. [static] This hour is "
        "sponsored by Corner Hardware: nails, boards and generators. Ask about our "
        "wall kits. Stay indoors. Stay quiet. Stay alive."
    ),
    14: (
        "All major cities have now fallen. Repeat: there is no government evacuation. "
        "Seal your doors. [static] If anyone can hear this, we are still here. We are "
        "still here. This is the last scheduled news hour. [static] On the aviation "
        "band, Newark Airport reports a jet down on the runway. The hangar has "
        "tools and fuel, the terminal has food and water. Fix her and she can "
        "carry you out."
    ),
    15: (
        "This is Dan Marsh. There are no more scheduled hours. The engineer left "
        "yesterday and I am alone at the station. I will keep talking as long as the "
        "generator holds. [static] Maple Street Diner is closed. Corner Hardware is "
        "closed. Take what you need, and leave a note if you can. Stay indoors. Stay "
        "quiet. Stay alive."
    ),
    16: (
        "No official word tonight. Instead I will read the names that listeners have "
        "called in. If you have seen them, tell us. The Hendersons of Cherry Valley "
        "Road, three of them. Marcus, who drove a school bus. Mrs. Tran from the "
        "bakery. Two students from Shepardson Hall, who left to find water. [static] "
        "That is all the names we have. I wish it were fewer. [static] The police "
        "scanner says the Newark station is being abandoned tonight. Stay indoors. "
        "Stay quiet. Stay alive."
    ),
    17: (
        "A final transmission from the Newark Police Department: \"We are pulling out "
        "to the Newark base. The station is empty. The armory is open. We left what "
        "we could not carry.\" [static] If you go to the station, be careful. They "
        "said they left. I am not sure everything else did. Stay indoors. Stay quiet. "
        "Stay alive."
    ),
    18: (
        "A signal from a state research lab in Columbus. Scientists report a compound "
        "that reversed the infection in a test subject. The subject woke up. The "
        "subject knew his name. [static] They say it works if it is given in time. "
        "Hold on. Hold on. [static] A distress call on the citizen band, repeating: a "
        "bus, a camper and a pickup are stuck on the road between Granville and "
        "Newark. The infected are all around them. Please come. Stay indoors. Stay "
        "quiet. Stay alive."
    ),
    19: (
        "A second subject has recovered at the lab. They ask survivors to report "
        "anyone who was bitten and later got better. The lab runs on generators and "
        "the generators need fuel. [static] I am smiling for the first time in weeks. "
        "Listeners, I know it is a small thing. Let me have it. Stay indoors. Stay "
        "quiet. Stay alive."
    ),
    20: (
        "The lab says the first doses will be sent to the Newark base by convoy. If "
        "you hear engines on the highway tonight, do not wave and do not follow. The "
        "convoy will not stop. [static] Dan again. Someone on the line just said the "
        "word cure. I have not let myself say it. I will say it tomorrow. Stay "
        "indoors. Stay quiet. Stay alive."
    ),
    21: (
        "The lab signal is getting weaker. The last message was garbled. I can make "
        "out the words power, containment and please. [static] I am trying to raise "
        "them on every frequency I have. If you have a radio and a good antenna, try "
        "the lower band. Stay indoors. Stay quiet. Stay alive."
    ),
    22: (
        "The lab is gone. The final transmission was forty seconds long. A woman "
        "said, \"They are inside. Do not send help.\" Then an alarm, then a door, then "
        "nothing. [static] I am sorry. I am so sorry. I told you to hold on. Stay "
        "indoors. Stay quiet. Stay alive."
    ),
    23: (
        "Dan again. I have not slept. On the lower band there is a recording that "
        "repeats every ninety seconds: \"Please stand by. Please stand by.\" No one is "
        "standing by. [static] I tried to answer it. It did not answer back. Stay "
        "indoors. Stay quiet. Stay alive."
    ),
    24: (
        "At three this morning a child came on the air. A small voice, asking if "
        "anyone was there. I answered. I said yes, I am here. The child said, \"It is "
        "quiet outside now,\" and the line closed. [static] If you hear me, little "
        "one, please come back on. I will stay up. Stay indoors. Stay quiet. Stay "
        "alive."
    ),
    25: (
        "Reports from the fields north of Granville. At night, hundreds of the "
        "infected stand in the open. They do not move. They do not make a sound. They "
        "are all facing the same direction, east, toward Newark. [static] We do not "
        "know what they are waiting for. If you live near the fields, do not use "
        "lights tonight. Stay indoors. Stay quiet. Stay alive."
    ),
    26: (
        "A new voice on the air. \"My name is Ruth Alvarez. We are survivors from "
        "Newark and Heath. We have formed the Licking County Survivors' Alliance. We "
        "share fuel, medicine and information. If you can hear this, you are not "
        "alone.\" [static] Ruth says the Newark base is the safest place left, and her "
        "people will open its gates tomorrow. Dan again: I have not been this glad since the "
        "first day. Stay indoors. Stay quiet. Stay alive."
    ),
    27: (
        "The Alliance has reached the Newark base. Ruth's voice: \"It is overrun. The "
        "gates are broken. Inside it is very quiet.\" The armory, the mess hall and "
        "the motor pool are still stocked. [static] Ruth says no one should go in "
        "alone. She did not say why. Stay indoors. Stay quiet. Stay alive."
    ),
    28: (
        "News from the Alliance. A chemist, Dr. Okafor, rebuilt the compound from "
        "notes salvaged at the lost lab. She tested it on a bitten volunteer this "
        "morning. It worked. The volunteer is sitting up and drinking water. [static] "
        "It cannot bring back the dead. It can only save the ones who are still in "
        "between. If you find medicine, bring it to us. Stay indoors. Stay quiet. "
        "Stay alive."
    ),
    29: (
        "Ruth, very fast: \"Something came out of the lab north of Newark, where we "
        "kept the samples. It is not like the others. It is much bigger. It went "
        "through the wall like paper.\" [static] The ground is shaking. In Granville "
        "the windows are rattling in their frames. Buildings in Newark are coming "
        "down. Whatever it is, it does not stop for walls. Stay indoors. Stay quiet. "
        "Stay alive."
    ),
    30: (
        "An automated military message, repeating: \"All civilians in Licking County, "
        "go underground. Air strikes begin at zero four hundred on Newark and the "
        "surrounding area. Armored units are moving along Route 16. Do not approach "
        "them.\" [static] Dan, quietly: they are bombing the base. Our own army is "
        "bombing the base. I do not know if Ruth got out. Stay indoors. Stay quiet. "
        "Stay alive."
    ),
    31: (
        "This is Dan Marsh. Thirty-one nights ago I told you there was no cause for "
        "alarm. I was wrong, and I am sorry. [static] But you are still here. You "
        "made it through all of it. At dawn, from the east, there is a new sound. "
        "Rotors. Many of them. I do not know whose they are. [static] I am leaving "
        "the microphone on. Stay alive."
    ),
}

RADIO_WORLD = {
    1: (
        "Health agencies in London and Tokyo report similar cases. The World Health "
        "Organization says it is monitoring the situation."
    ),
    2: (
        "Airlines across Europe have suspended flights from Asia. Markets in "
        "Frankfurt and New York fell sharply today."
    ),
    3: (
        "Cases are now reported in São Paulo, Lagos and Mumbai. Doctors in each city "
        "describe the same fever and the same violence."
    ),
    4: (
        "Around the world, airports are closing. Thousands are stranded at Heathrow "
        "and Charles de Gaulle. In Sydney, shoppers fought over bottled water."
    ),
    5: (
        "London has shut down the Underground. Berlin has sealed its borders. In "
        "Delhi, the army is on the streets."
    ),
    6: (
        "An emergency session of the United Nations in Geneva ended without "
        "agreement. Beijing and Moscow have closed their borders."
    ),
    7: (
        "The Security Council is in session again tonight. No resolution. Diplomats "
        "say every country is asking for help and none can give it."
    ),
    8: (
        "Lights are going out across the world: Madrid, Mumbai, Seoul. Power plants "
        "cannot keep running without workers."
    ),
    9: (
        "Rome says it has lost control of the city center. In the Mediterranean, "
        "ports are turning away ships full of refugees."
    ),
    10: (
        "Australia has declared its coastline closed. Navy ships are turning boats "
        "back at sea. Tokyo reports that the subway tunnels are no longer safe."
    ),
    11: (
        "State television in Moscow went off the air at noon. Broadcasts from Paris "
        "and Madrid have stopped. We hear fewer voices every day."
    ),
    12: (
        "A shortwave listener in Norway says the last London broadcast went silent at "
        "noon. She heard a man read a list of street names, and then nothing."
    ),
    13: (
        "Seoul, Cairo and Mexico City report that their hospitals have fallen too. It "
        "is the same story everywhere."
    ),
    14: (
        "That includes London, Paris, Tokyo, Cairo and São Paulo. It is not just "
        "Ohio. It is everywhere."
    ),
    15: (
        "I searched the whole dial today for another country. English, Spanish, "
        "something that sounded like Korean. Mostly static."
    ),
    17: (
        "Late last night I caught a few words in Spanish from somewhere in Mexico. "
        "Then nothing. I am sorry I cannot tell you what they said."
    ),
    18: (
        "Scientists in Seoul said last week that they were trying a similar compound. "
        "There has been no word from them since."
    ),
    19: (
        "A fisherman off Norway says an Arctic research station answered his call. "
        "Nine people, alive, behind locked doors."
    ),
    20: (
        "An Antarctic research base reports that it is untouched. The cold seems to "
        "keep the infected away. They sent us their coordinates, in case anyone is "
        "ever able to travel."
    ),
    21: (
        "From orbit, the crew of the International Space Station says the Earth has "
        "gone back to the Middle Ages: dark continents, scattered fires. Only a few "
        "great cities still glow. They name them one by one: Shanghai, New York, "
        "Tokyo, Seoul, Dubai, Paris, Moscow."
    ),
    22: (
        "The International Space Station has lost contact with both Houston and "
        "Moscow. Tonight the crew reached China's space station instead. The two "
        "crews are planning an orbital docking to trade supplies. Four hundred "
        "kilometers above us, it seems, people are still helping each other."
    ),
    23: (
        "A signal from Japan: a woman's voice singing the same lullaby over and over, "
        "in an empty room."
    ),
    25: (
        "Listeners in Spain, India and Peru report the same thing: the infected "
        "standing still in the open, all facing the same way."
    ),
    26: (
        "Ruth says her radio operator has made contact with survivor groups in "
        "Chicago, Toronto and Osaka. For the first time, someone is talking to "
        "someone else across an ocean."
    ),
    27: (
        "Chicago's alliance says their own military base was overrun in the same way. "
        "Nobody can tell us what these places had in common."
    ),
    28: (
        "The formula has gone out on shortwave to Chicago, Toronto, Nairobi and "
        "Osaka. Someone in each city is writing it down as we speak."
    ),
    29: (
        "Osaka reports that something similar left a lab there this morning. Lyon "
        "says the same. This did not start here, and it will not end here."
    ),
    30: (
        "The same orders are being given everywhere. Air strikes on Chicago, on Lyon, "
        "on Seoul. The world is burning its own cities to save them."
    ),
    31: (
        "Tonight there are a dozen voices on the dial, in languages I do not speak. I "
        "do not need a translator. They are all saying what I am saying."
    ),
}


# --------------------------------------------------------------------------
# Game over / victory texts
# --------------------------------------------------------------------------
OVER_TEXT = {
    "wall": {
        "title": "THE WALL FELL",
        "body": "In the night there were more of them than the wall could hold. The boards "
                "cracked one by one. By the time anyone woke, they were already inside "
                "the courtyard.",
        "quote": "\"If anyone is hearing this, the lights at Denison went out tonight. "
                 "I am sorry. I am so sorry.\"",
        "tip": "Check the wall number every day. Upgrade before the zombies reach 80 "
               "percent of what the wall holds."},
    "water": {
        "title": "NO WATER LEFT",
        "body": "The last bottle was shared on the seventh night. Nobody said it aloud, but "
                "everyone had counted. One by one, the people the water could not cover were "
                "lost, and the wall was still standing with nobody left to guard it.",
        "quote": "\"Stay indoors. Stay quiet. Stay alive.\"",
        "tip": "Everyone needs 1 food and 1 water a night. Build a well and farms, and send "
               "someone for whatever runs out first."},
    "food": {
        "title": "NO FOOD LEFT",
        "body": "The cupboards had been empty for a day before anyone admitted it. Hunger "
                "made everyone slow and careless, and slow people do not last in the dark.",
        "quote": "\"Take what you need, and leave a note if you can.\"",
        "tip": "Everyone needs 1 food and 1 water a night. Farms add 3 food every night, so "
               "build them early."},
    "fuel": {
        "title": "NO DIESEL LEFT",
        "body": "The generator coughed twice and stopped. Without power the lights died, "
                "the radio went quiet, and the dark let them in.",
        "quote": "\"I am leaving the microphone on.\"",
        "tip": "The base burns half a diesel a day. The highway gas station and the "
               "crash site are the best places to find more."},
    "lost": {
        "title": "NO ONE LEFT",
        "body": "The teams went out one by one and did not come back. The base stayed "
                "locked, the radio kept talking, and nobody was there to hear it.",
        "quote": "\"Take what you need, and leave a note if you can.\"",
        "tip": "Send bigger teams with better weapons to dangerous places. Keep medicine "
               "for the infected."},
}

WIN_TEXT = {
    "strong": ("A STRONG HOLD", "Most of your people lived. The wall held, the shelves were "
                                "full, and other survivors will follow you now."),
    "fragile": ("A FRAGILE DAWN", "You lost some of your people, but the base lives. "
                                  "Remember their names."),
    "barely": ("BARELY ALIVE", "Few of you remain. You made it, and for now that has to "
                               "be enough."),
}
ESCAPE_RANK = "A FLIGHT OUT OF OHIO"
ESCAPE_LINE = ("The plane coughs, catches and holds. Below you the campus, the wall and the "
               "dark roads of Ohio shrink to nothing. Not everyone could come, but everyone "
               "aboard is alive.")
ESCAPE_CLOSING = ("The engines are loud, and for the first time in many days nobody is "
                  "listening for the wall. You do not know where the fuel will take you. "
                  "Somewhere behind you a voice is still reading the news to an empty town. "
                  "You leave it on the dial, and you are alive.")
WIN_CLOSING = ("The rotors came at dawn. You do not know whose they are, and for now you "
               "do not need to. The wall still stands. Somewhere on the dial a voice says "
               "you are not alone. You held for thirty-one days, which is more than the "
               "world expected of you.")

# --------------------------------------------------------------------------
# Global GUI state
# --------------------------------------------------------------------------
win = None
items = []              # graphics objects of the current screen
hits = []               # clickable rectangles of the current screen
IMAGES = {}
FONTS = {}
PX_PER_PT = 1.333
FONT_SCALE = 1.0
FULLSCREEN = True           # False = normal 1000 x 700 window
SCALE = 1.0                 # how much bigger than 1000 x 700 the picture is drawn
SCALE_FRAC = None           # (n, d) when pictures can only be resized by whole ratios
HERE = os.getcwd()
SOUND_ON = True
AUDIO_OK = False
CURRENT_MUSIC = None
SFX = {}
MUSIC_FILES = {"main": ["The_Last_Pulse_1.ogg", "The_Last_Pulse_1.mp3"],
               "radio": ["Ticking_Through_Static.ogg", "Ticking_Through_Static.mp3"]}
# plain wave files for the Windows fallback that needs no extra package
MUSIC_WAV = {"main": "music_main.wav", "radio": "music_radio.wav"}
BACKEND = None              # "pygame", "winsound" or "afplay"
AUDIO_STATUS = "Music: not started"
MUSIC_PROC = None


# ==========================================================================
# Small helpers
# ==========================================================================
def fmt(v):
    """Format a number: whole numbers without decimals, else one decimal.

    Parameters: v (number)
    Return value: string
    """
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return "%.1f" % v


def clamp(v, lo, hi):
    """Limit v to the range lo..hi.

    Parameters: v, lo, hi (numbers)
    Return value: number
    """
    return max(lo, min(hi, v))


def wall_cap(level):
    """How many zombies a wall of this level holds.

    Parameters: level (int, 1 to 4)
    Return value: int
    """
    return WALL_PER_LEVEL * (level + 1)


def early_factor(day):
    """Zombie multiplier of the gentle first days.

    Parameters: day (int)
    Return value: float
    """
    if day <= EARLY_DAYS:
        return EARLY_ZOMBIES
    return 1.0


def map_stage(day):
    """Which of the six map pictures belongs to this day.

    Parameters: day (int)
    Return value: int from 1 to 6
    """
    if day <= 4:
        return 1
    if day == 5:
        return 2
    if day <= 13:
        return 3
    if day <= 22:
        return 4
    if day <= 28:
        return 5
    return 6


def map_file(day):
    """File name of the map picture for this day.

    The wrecked plane only lies on the runway from the day Newark Airport opens.

    Parameters: day (int)
    Return value: string
    """
    if day == 14:
        return "map_4n.gif"
    if 19 <= day <= CONVOY_LAST_DAY:
        return "map_%dc.gif" % map_stage(day)
    return "map_%d.gif" % map_stage(day)


def area_open(S, a):
    """Is this area open for scavenging today?

    Parameters: S (game state), a (area dictionary)
    Return value: True or False
    """
    if S["day"] < a["unlock"]:
        return False
    if a["key"] == "base" and S["day"] >= BASE_BOMBED_DAY:
        return False
    if a["key"] == "convoy" and S["day"] > CONVOY_LAST_DAY:
        return False
    return True


def spot_hint(table, count=3):
    """Short text listing the most likely supplies of a spot.

    Parameters: table (supply dictionary), count (int)
    Return value: string
    """
    keys = sorted(table, key=lambda r: -table[r][0])[:count]
    return ", ".join(SHORT[k] for k in keys)


# ==========================================================================
# Game state and rules (no graphics in this part)
# ==========================================================================
def new_game(diff):
    """Create a fresh game state.

    Parameters: diff (difficulty name)
    Return value: state dictionary
    """
    pool = NAME_POOL[:]
    random.shuffle(pool)
    visits = {}
    for a in AREAS:
        for name, table in a["spots"]:
            visits[name] = 0.0
    S = {
        "diff": diff,
        "day": 1,
        "survivors": [{"name": n, "inf": False} for n in START_NAMES],
        "everyone": START_NAMES[:],
        "pool": pool,
        "rescued": [],
        "res": {"water": 10, "food": 10, "wood": 6, "metal": 4, "fuel": 6.0, "med": 1},
        "weap": {"club": 1, "knife": 1, "gun": 0, "flame": 0},
        "wall": 1,
        "farms": 0,
        "wells": 0,
        "fallen": 0,
        "plane": 0,
        "trader": None,
        "zombies": START_ZOMBIES * DIFFS[diff]["z"],
        "visits": visits,
        "orders": {},
        "sent": False,
        "used": 0,
        "avail": len(START_NAMES),
        "no_fuel": 0,
        "banner": "",
        "near": 0.0,
        "stats": {"killed": 0, "found": 0, "med_used": 0, "lost": 0, "turned": 0,
                  "starved": 0, "repairs": 0, "trades": 0},
        "last_report": [],
    }
    return S


def healthy_count(S):
    """Number of survivors who are not infected.

    Parameters: S (game state)
    Return value: int
    """
    n = 0
    for s in S["survivors"]:
        if not s["inf"]:
            n += 1
    return n


def free_people(S):
    """Survivors who stay at the base and are not busy today.

    The camp keeper (S["used"] is 1 once anything was built or crafted today)
    counts as busy, but only ONE person, however many jobs are done.

    Parameters: S (game state)
    Return value: int
    """
    ordered = 0
    for spot in S["orders"]:
        ordered += S["orders"][spot]["n"]
    return S["avail"] - ordered - S["used"]


def area_zombies(S, a):
    """Average number of zombies in an area right now.

    Parameters: S (game state), a (area dictionary)
    Return value: float
    """
    return S["zombies"] * (1 - SHARE_AT_WALL) * a["w"] / WEIGHT_SUM * early_factor(S["day"])


def growth_rate(S):
    """Zombie growth per night. The more places are open, the more the zombies
    spread over the map, so the growth rises with every new place.

    Parameters: S (game state)
    Return value: float
    """
    opened = 0
    for a in AREAS:
        if a["unlock"] <= S["day"]:
            opened += 1
    return DIFFS[S["diff"]]["g"] * (1 + SPREAD_GROWTH * (opened - 4))


def zombies_at_wall(S, tonight=True):
    """Zombies that will stand at the wall tonight.

    Parameters: S (game state), tonight (include tonight's growth)
    Return value: float
    """
    z = S["zombies"]
    if tonight:
        z = z * (1 + growth_rate(S))
    return z * SHARE_AT_WALL * early_factor(S["day"])


def weapons_free(S, exclude_spot, extra):
    """Weapons still unassigned.

    Parameters: S (game state), exclude_spot (spot whose order is being edited),
                extra (list of weapons already picked in the editor)
    Return value: dictionary weapon -> count
    """
    free = dict(S["weap"])
    for spot in S["orders"]:
        if spot == exclude_spot:
            continue
        for w in S["orders"][spot]["weap"]:
            if w != "unarmed":
                free[w] -= 1
    for w in extra:
        if w != "unarmed":
            free[w] -= 1
    return free


def auto_weapons(S, spot, n):
    """Give the best free weapons to n people.

    Parameters: S (game state), spot (spot being edited), n (int)
    Return value: list of weapon names
    """
    free = weapons_free(S, spot, [])
    result = []
    for i in range(n):
        pick = "unarmed"
        for w in ["flame", "gun", "knife", "club"]:
            if free[w] > 0:
                pick = w
                free[w] -= 1
                break
        result.append(pick)
    return result


def kill_power(weap):
    """Total kills of a list of weapons.

    Parameters: weap (list of weapon names)
    Return value: int
    """
    total = 0
    for w in weap:
        total += WEAP_KILL[w]
    return total


def resolve_expeditions(S):
    """Send all ordered teams out, fight, search and come back.

    Parameters: S (game state)
    Return value: list of result dictionaries (one per area)
    """
    diff = DIFFS[S["diff"]]
    day = S["day"]
    chance_x = diff["p"]
    if day <= EARLY_DAYS:
        chance_x *= EARLY_SUPPLY
    healthy = [s for s in S["survivors"] if not s["inf"]]
    by_area = {}
    index = 0
    for spot in S["orders"]:
        order = S["orders"][spot]
        for i in range(order["n"]):
            member = healthy[index]
            index += 1
            by_area.setdefault(order["area"], []).append((member, spot, order["weap"][i]))
    zombies_start = S["zombies"]
    results = []
    repairers = 0
    for a in AREAS:
        if a["key"] not in by_area:
            continue
        group = by_area[a["key"]]
        mean = zombies_start * (1 - SHARE_AT_WALL) * a["w"] / WEIGHT_SUM * early_factor(day)
        Z = int(round(mean * random.uniform(0.8, 1.2)))
        K = kill_power([g[2] for g in group])
        n = len(group)
        R = Z - K
        killed = min(K, Z)
        S["zombies"] -= killed
        S["stats"]["killed"] += killed
        members = [g[0] for g in group]
        random.shuffle(members)
        turned = []
        infected = []
        if R <= 0:
            case = 1
        elif R < n:
            case = 2
            infected = members[:(n + 1) // 2]
        elif R < 3 * n:
            case = 3
            turned = members[:n // 2]
            infected = members[n // 2:]
        else:
            case = 4
            turned = members[:]
        for m in turned:
            S["survivors"].remove(m)
            S["zombies"] += 1
            S["stats"]["lost"] += 1
            S["stats"]["turned"] += 1
        for m in infected:
            m["inf"] = True
        loot = {}
        found = []
        fixing = 0
        for member, spot, weapon in group:
            S["visits"][spot] += 1
            mult = REPEAT_PENALTY ** (S["visits"][spot] - 1)
            if member in turned:
                continue
            if spot == PLANE_SPOT:
                fixing += 1
            table = SPOT_TABLE[spot]
            for r in table:
                p, lo, hi = table[r]
                p = p * chance_x * mult
                if r == "water":
                    p *= WATER_CHANCE
                elif r == "food":
                    p *= FOOD_CHANCE
                if random.random() < min(1.0, p):
                    q = random.randint(lo, hi)
                    if r in ("water", "food"):
                        q = int(round(q * QUANTITY_X))
                    if r in S["res"]:
                        S["res"][r] += q
                    else:
                        S["weap"][r] += q
                    loot[r] = loot.get(r, 0) + q
            if spot in RESCUE and spot not in S["rescued"]:
                # one visit saves everybody waiting in this vehicle
                S["rescued"].append(spot)
                for k in range(RESCUE[spot]):
                    if not S["pool"]:
                        break
                    name = S["pool"].pop()
                    sick = random.random() < diff["s"]
                    S["survivors"].append({"name": name, "inf": sick})
                    S["everyone"].append(name)
                    S["stats"]["found"] += 1
                    found.append((name, sick))
            if random.random() < SURVIVOR_CHANCE and S["pool"]:
                name = S["pool"].pop()
                sick = random.random() < SURVIVOR_INFECTED
                S["survivors"].append({"name": name, "inf": sick})
                S["everyone"].append(name)
                S["stats"]["found"] += 1
                found.append((name, sick))
        results.append({"area": a["name"], "spots": sorted(set(g[1] for g in group)),
                        "names": [g[0]["name"] for g in group], "Z": Z, "K": K, "case": case,
                        "turned": [m["name"] for m in turned],
                        "infected": [m["name"] for m in infected],
                        "loot": loot, "found": found, "killed": killed, "repair": fixing * PLANE_PER_PERSON})
        repairers += fixing
    if repairers > 0:
        S["plane"] = min(100, S["plane"] + repairers * PLANE_PER_PERSON)
        S["stats"]["repairs"] += repairers
    S["last_report"] = results
    return results


def night_phase(S):
    """Zombies grow, the wall is checked, everybody eats, medicine is used.

    Parameters: S (game state)
    Return value: dictionary with 'over' (None or the reason), 'lines', 'near', 'cap'
    """
    diff = DIFFS[S["diff"]]
    R = S["res"]
    lines = []
    S["zombies"] *= 1 + growth_rate(S)
    near = S["zombies"] * SHARE_AT_WALL * early_factor(S["day"])
    S["near"] = near
    cap = wall_cap(S["wall"])
    info = {"over": None, "lines": lines, "near": near, "cap": cap}
    if near > cap:
        info["over"] = "wall"
        return info
    lines.append(("Zombies at the wall: %d of %d" % (round(near), cap),
                  C_RED if near > 0.8 * cap else C_PARCH))
    if S["farms"] > 0:
        gain = FARM_FOOD * S["farms"]
        R["food"] += gain
        lines.append(("Farms grew %d food" % gain, C_GREEN))
    if S["wells"] > 0:
        gain = WELL_WATER * S["wells"]
        R["water"] += gain
        lines.append(("Wells gave %d water" % gain, C_GREEN))
    # food and water: only as many people live as the supplies can feed
    pop = len(S["survivors"])
    feed = min(pop, int(R["water"]), int(R["food"]))
    dead = pop - feed
    if dead > 0:
        reason = "water" if R["water"] < R["food"] else "food"
        victims = S["survivors"][:]
        random.shuffle(victims)
        names = []
        for v in victims[:dead]:
            S["survivors"].remove(v)
            names.append(v["name"])
        S["fallen"] += dead
        S["stats"]["lost"] += dead
        S["stats"]["starved"] += dead
        lines.append(("NOT ENOUGH %s! %d of %d could not be fed" % (reason.upper(), dead, pop),
                      C_RED))
        lines.append(("Starved: " + ", ".join(names), C_RED))
        if len(S["survivors"]) == 0:
            R["water"] = 0
            R["food"] = 0
            info["over"] = reason
            return info
    R["water"] -= feed
    R["food"] -= feed
    lines.append(("Water used: %d   Food used: %d" % (feed, feed), C_PARCH))
    if R["fuel"] >= DIESEL_PER_DAY:
        R["fuel"] -= DIESEL_PER_DAY
        S["no_fuel"] = 0
        lines.append(("Diesel used: %s" % fmt(DIESEL_PER_DAY), C_PARCH))
    else:
        R["fuel"] = 0
        S["no_fuel"] += 1
        if S["no_fuel"] > LIMIT_FUEL:
            info["over"] = "fuel"
        lines.append(("NO DIESEL! Night %d of %d" % (S["no_fuel"], LIMIT_FUEL + 1), C_RED))
    if info["over"]:
        return info
    for s in [x for x in S["survivors"] if x["inf"]]:
        if R["med"] >= 1:
            R["med"] -= 1
            s["inf"] = False
            S["stats"]["med_used"] += 1
            lines.append(("%s was cured with medicine" % s["name"], C_GREEN))
        else:
            S["survivors"].remove(s)
            S["zombies"] += 1
            S["stats"]["lost"] += 1
            S["stats"]["turned"] += 1
            lines.append(("%s had no medicine and turned" % s["name"], C_RED))
    if len(S["survivors"]) == 0:
        info["over"] = "lost"
    return info


def start_next_day(S):
    """Move the game to the next morning.

    Parameters: S (game state)
    Return value: None
    """
    S["day"] += 1
    for spot in S["visits"]:
        S["visits"][spot] = max(0.0, S["visits"][spot] - RECOVER_PER_DAY)
    S["orders"] = {}
    S["sent"] = False
    S["used"] = 0
    S["avail"] = len(S["survivors"])
    S["banner"] = ""
    for a in AREAS:
        if a["unlock"] == S["day"] and S["day"] > 1:
            S["banner"] = "NEW PLACE: %s. You heard about it on the radio." % a["name"]
    if S["day"] == EARLY_DAYS + 1:
        S["banner"] = "The quiet days are over. More zombies roam the streets. Check the team power first."
    if S["day"] == CONVOY_LAST_DAY + 1:
        S["banner"] = "The convoy signal went silent. Nobody can reach the stranded vehicles now."
    if S["day"] == BASE_BOMBED_DAY:
        S["banner"] = "The Newark Base was bombed. Nobody can go there now."
    roll_trader(S)
    if S["trader"] is not None:
        S["banner"] = (S["banner"] + " A hooded trader waits at the camp.").strip()


# crafting -----------------------------------------------------------------
def recipe_list(S):
    """All things the workshop can make right now.

    Parameters: S (game state)
    Return value: list of dictionaries (id, name, text, cost, available)
    """
    out = []
    out.append({"id": "club", "name": "Club", "text": "Kills 2 zombies. Wood only.",
                "cost": {"wood": 2}, "ok": True})
    out.append({"id": "knife", "name": "Knife", "text": "Kills 4 zombies.",
                "cost": {"metal": 3}, "ok": True})
    out.append({"id": "flame", "name": "Flamethrower", "text": "Kills 10 zombies.",
                "cost": {"metal": 10, "fuel": 5}, "ok": True})
    if S["wall"] < WALL_MAX:
        wood, metal = WALL_UP[S["wall"] + 1]
        out.append({"id": "wall", "name": "Wall level %d" % (S["wall"] + 1),
                    "text": "Holds %d zombies (now %d)." % (wall_cap(S["wall"] + 1), wall_cap(S["wall"])),
                    "cost": {"wood": wood, "metal": metal}, "ok": True})
    else:
        out.append({"id": "wall", "name": "Wall level 4 (max)",
                    "text": "The wall is as strong as it gets.", "cost": {}, "ok": False})
    if S["farms"] < FARM_MAX:
        out.append({"id": "farm", "name": "Farm (%d of %d)" % (S["farms"], FARM_MAX),
                    "text": "+%d food every night." % FARM_FOOD,
                    "cost": {"wood": 8, "metal": 2, "water": 2}, "ok": True})
    else:
        out.append({"id": "farm", "name": "Farm (%d of %d)" % (S["farms"], FARM_MAX),
                    "text": "No room for more farms.", "cost": {}, "ok": False})
    if S["wells"] < WELL_MAX:
        out.append({"id": "well", "name": "Well (%d of %d)" % (S["wells"], WELL_MAX),
                    "text": "+%d water every night." % WELL_WATER,
                    "cost": {"wood": WELL_COST[0], "metal": WELL_COST[1]}, "ok": True})
    else:
        out.append({"id": "well", "name": "Well (%d of %d)" % (S["wells"], WELL_MAX),
                    "text": "No room for more wells.", "cost": {}, "ok": False})
    return out


def can_afford(S, cost):
    """Does the base have all the materials?

    Parameters: S (game state), cost (dictionary supply -> amount)
    Return value: True or False
    """
    for r in cost:
        if S["res"][r] < cost[r]:
            return False
    return True


def can_build(S):
    """Can a job be done today? The first job needs one free person (the keeper).

    Parameters: S (game state)
    Return value: True or False
    """
    return S["used"] >= 1 or free_people(S) >= 1


def build_item(S, item_id):
    """Pay for and make one item. The first job of the day keeps ONE person at
    the camp (the keeper); further jobs the same day need nobody else.

    Parameters: S (game state), item_id (string)
    Return value: message text
    """
    for rec in recipe_list(S):
        if rec["id"] != item_id:
            continue
        for r in rec["cost"]:
            S["res"][r] -= rec["cost"][r]
        if S["used"] < 1:
            S["used"] = 1
        if item_id in ("club", "knife", "flame"):
            S["weap"][item_id] += 1
            return "Made a %s." % WEAP_NAMES[item_id].lower()
        if item_id == "wall":
            S["wall"] += 1
            return "The wall is now level %d." % S["wall"]
        if item_id == "farm":
            S["farms"] += 1
            return "A new farm is planted."
        if item_id == "well":
            S["wells"] += 1
            return "A new well is dug."
    return ""


# camp exchanges and the mystery trader ------------------------------------
def swap_wood(S):
    """Exchange 5 wood for 1 diesel.

    Parameters: S (game state)
    Return value: message text
    """
    if S["res"]["wood"] < SWAP_WOOD:
        return "Not enough wood."
    S["res"]["wood"] -= SWAP_WOOD
    S["res"]["fuel"] += 1
    return "Swapped %d wood for 1 diesel." % SWAP_WOOD


def salvage_fallen(S):
    """Take what a starved teammate left behind: 3 food and 1 water.

    Parameters: S (game state)
    Return value: message text
    """
    if S["fallen"] < 1:
        return "Nobody has starved."
    S["fallen"] -= 1
    S["res"]["food"] += SALVAGE_FOOD
    S["res"]["water"] += SALVAGE_WATER
    return "You took what the fallen teammate left: +%d food, +%d water." % (SALVAGE_FOOD, SALVAGE_WATER)


def roll_trader(S):
    """Decide whether the mystery trader comes today (chance depends on difficulty).

    Parameters: S (game state)
    Return value: None
    """
    S["trader"] = None
    if S["day"] < 2:
        return
    if random.random() < DIFFS[S["diff"]]["t"]:
        picks = random.sample(range(len(TRADER_OFFERS)), 3)
        S["trader"] = {"offers": picks, "done": [False, False, False]}


def trade_ok(S, offer_index):
    """Can the player accept trader offer number offer_index (0 to 2)?

    Parameters: S (game state), offer_index (int)
    Return value: True or False
    """
    tr = S["trader"]
    if tr is None or tr["done"][offer_index]:
        return False
    give = TRADER_OFFERS[tr["offers"][offer_index]][0]
    return can_afford(S, give)


def do_trade(S, offer_index):
    """Accept trader offer number offer_index.

    Parameters: S (game state), offer_index (int)
    Return value: message text
    """
    if not trade_ok(S, offer_index):
        return ""
    tr = S["trader"]
    give, get, line = TRADER_OFFERS[tr["offers"][offer_index]]
    for k in give:
        S["res"][k] -= give[k]
    for k in get:
        if k in S["res"]:
            S["res"][k] += get[k]
        else:
            S["weap"][k] += get[k]
    tr["done"][offer_index] = True
    S["stats"]["trades"] += 1
    return "Deal done. The stranger tips his hood."


# records file -------------------------------------------------------------
def save_record(S, won):
    """Append the result of a game to records.txt.

    Parameters: S (game state), won (True or False)
    Return value: None
    """
    try:
        f = open(os.path.join(HERE, "records.txt"), "a")
        f.write("%s,%s,%d,%d,%d\n" % (S["diff"], "win" if won else "lose", S["day"],
                                      len(S["survivors"]), len(S["everyone"])))
        f.close()
    except Exception:
        pass


def read_records():
    """Read records.txt and describe the best run so far.

    Parameters: none
    Return value: string (empty if there are no records)
    """
    best = None
    try:
        f = open(os.path.join(HERE, "records.txt"), "r")
        for line in f:
            parts = line.strip().split(",")
            if len(parts) != 5:
                continue
            diff, result, day, alive, total = parts[0], parts[1], int(parts[2]), int(parts[3]), int(parts[4])
            score = (1 if result == "win" else 0, day, alive)
            if best is None or score > best[0]:
                best = (score, diff, result, day, alive, total)
        f.close()
    except Exception:
        return ""
    if best is None:
        return ""
    if best[2] == "win" and best[3] < DAYS:
        return "Best run: escaped by plane on day %d on %s with %d of %d alive" % (best[3], best[1], best[4], best[5])
    if best[2] == "win":
        return "Best run: survived 31 days on %s with %d of %d alive" % (best[1], best[4], best[5])
    return "Best run: lasted %d days on %s" % (best[3], best[1])


# ==========================================================================
# Sound (optional: needs  pip install pygame ; the game also runs silently)
# ==========================================================================
pg = None


def make_wav(path, notes):
    """Write a tiny beep sound file using only the standard library.

    Parameters: path (file name), notes (list of (frequency, seconds, volume))
    Return value: None
    """
    rate = 22050
    frames = []
    for freq, dur, vol in notes:
        n = int(rate * dur)
        for i in range(n):
            fade = 1.0 - i / float(n)
            v = vol * fade * math.sin(2 * math.pi * freq * i / float(rate))
            frames.append(struct.pack("<h", int(v * 32767)))
    f = wave.open(path, "wb")
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(rate)
    f.writeframes(b"".join(frames))
    f.close()


def init_audio():
    """Start the sound system. pygame is used when it is installed. If it is
    not, Windows plays a wave file with winsound and macOS uses afplay.

    Parameters: none
    Return value: None
    """
    global pg, AUDIO_OK, BACKEND, AUDIO_STATUS
    try:
        import pygame
        pygame.mixer.init()
        pg = pygame
        AUDIO_OK = True
        BACKEND = "pygame"
        AUDIO_STATUS = "Music: pygame is working"
    except Exception as err:
        pg = None
        AUDIO_OK = False
        why = "pygame not installed" if isinstance(err, ImportError) else "pygame error: %s" % err
        if sys.platform.startswith("win"):
            try:
                import winsound
                AUDIO_OK = True
                BACKEND = "winsound"
                AUDIO_STATUS = "Music: simple mode (%s)" % why
            except Exception:
                pass
        elif sys.platform == "darwin":
            AUDIO_OK = True
            BACKEND = "afplay"
            AUDIO_STATUS = "Music: simple mode (%s)" % why
        if not AUDIO_OK:
            AUDIO_STATUS = "No music: " + why + ".  Run: pip install pygame"
        print("(" + AUDIO_STATUS + ")")
    if BACKEND != "pygame":
        return
    defs = {
        "click": [(880, 0.04, 0.35)],
        "good": [(660, 0.08, 0.4), (880, 0.14, 0.4)],
        "bad": [(300, 0.15, 0.45), (200, 0.28, 0.45)],
        "build": [(520, 0.05, 0.4), (520, 0.05, 0.4), (780, 0.12, 0.4)],
        "alarm": [(440, 0.12, 0.5), (330, 0.12, 0.5)] * 3,
    }
    for name in defs:
        path = os.path.join(HERE, "sfx_%s.wav" % name)
        try:
            if not os.path.exists(path):
                make_wav(path, defs[name])
            SFX[name] = pg.mixer.Sound(path)
        except Exception:
            pass


def sfx(name):
    """Play a short sound effect (only with pygame).

    Parameters: name (click, good, bad, build or alarm)
    Return value: None
    """
    if SOUND_ON and BACKEND == "pygame" and name in SFX:
        try:
            SFX[name].play()
        except Exception:
            pass


def music(kind):
    """Play the background music: 'main' or 'radio'.

    Parameters: kind (string)
    Return value: None
    """
    global CURRENT_MUSIC, AUDIO_STATUS, MUSIC_PROC
    if kind == CURRENT_MUSIC and SOUND_ON and AUDIO_OK:
        if BACKEND == "pygame" and pg.mixer.music.get_busy():
            return
        if BACKEND in ("winsound", "afplay") and MUSIC_PROC != "stopped":
            return
    CURRENT_MUSIC = kind
    if not (SOUND_ON and AUDIO_OK):
        return
    music_stop(keep=True)
    if BACKEND == "winsound":
        try:
            import winsound
            path = os.path.join(HERE, MUSIC_WAV[kind])
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
            MUSIC_PROC = "on"
        except Exception as err:
            AUDIO_STATUS = "Music error: %s" % err
            print("(" + AUDIO_STATUS + ")")
        return
    if BACKEND == "afplay":
        try:
            path = os.path.join(HERE, MUSIC_FILES[kind][1])
            MUSIC_PROC = subprocess.Popen(
                ["/bin/sh", "-c", 'while true; do afplay "%s"; done' % path],
                preexec_fn=os.setsid)
        except Exception as err:
            AUDIO_STATUS = "Music error: %s" % err
            print("(" + AUDIO_STATUS + ")")
        return
    if not pg.mixer.get_init():
        try:
            pg.mixer.init()
        except Exception as err:
            AUDIO_STATUS = "Music: sound device could not start (%s)" % err
            print("(" + AUDIO_STATUS + ")")
            return
    last = None
    for fname in MUSIC_FILES[kind]:
        path = os.path.join(HERE, fname)
        if not os.path.exists(path):
            last = "file not found: " + fname
            continue
        try:
            pg.mixer.music.load(path)
            pg.mixer.music.set_volume(0.55)
            pg.mixer.music.play(-1)
            AUDIO_STATUS = "Music: playing %s" % fname
            return
        except Exception as err:
            last = "%s: %s" % (fname, err)
    AUDIO_STATUS = "Music could not play - %s" % last
    print("(" + AUDIO_STATUS + ")")


def music_stop(keep=False):
    """Stop the music.

    Parameters: keep (True when another song starts right away)
    Return value: None
    """
    global MUSIC_PROC
    if not AUDIO_OK:
        return
    try:
        if BACKEND == "pygame":
            pg.mixer.music.stop()
        elif BACKEND == "winsound":
            import winsound
            winsound.PlaySound(None, winsound.SND_PURGE)
        elif BACKEND == "afplay" and MUSIC_PROC not in (None, "stopped"):
            import signal
            os.killpg(os.getpgid(MUSIC_PROC.pid), signal.SIGTERM)
            subprocess.call(["pkill", "-x", "afplay"])
    except Exception:
        pass
    if not keep:
        MUSIC_PROC = "stopped"


atexit.register(music_stop)


def toggle_sound():
    """Switch sound on or off.

    Parameters: none
    Return value: None
    """
    global SOUND_ON
    SOUND_ON = not SOUND_ON
    if SOUND_ON:
        music(CURRENT_MUSIC or "main")
    else:
        music_stop()


# ==========================================================================
# Drawing helpers
# ==========================================================================
def real_size(size):
    """Convert a design font size to the size Tk needs on this computer.

    The layout is designed for a 96 dpi screen; other screens scale the fonts.

    Parameters: size (design points)
    Return value: int between 5 and 36
    """
    return int(clamp(round(size * FONT_SCALE * SCALE), 5, 36))      # graphics.py only accepts 5 to 36



# --------------------------------------------------------------------------
# Language: English or Chinese (button on the title screen)
# --------------------------------------------------------------------------
LANG = "en"
try:
    import zh_data
    import zh_radio
    ZH_OK = True
except Exception:
    ZH_OK = False
if sys.platform.startswith("win"):
    ZH_FACE = "Microsoft YaHei"
elif sys.platform == "darwin":
    ZH_FACE = "PingFang SC"
else:
    ZH_FACE = "Noto Sans CJK SC"
CJK = re.compile("[\u3000-\u9fff\uff00-\uffef]")
NO_LINE_START = "，。！？；：、”’）》…"
if ZH_OK:
    _names = [k for k in zh_data.ZH if k[:1].isupper() and k.lower() != k and "  " not in k
              and len(k) < 30 and k.upper() != k and not k.endswith(".")]
    NAME_RE = re.compile("|".join(r"(?<![A-Za-z])" + re.escape(k) + r"(?![A-Za-z])"
                                  for k in sorted(_names, key=len, reverse=True)))
    LONG_KEYS = sorted([k for k in zh_data.ZH if len(k) > 25], key=len, reverse=True)
    PAT_LIST = [(re.compile(p), t) for p, t in zh_data.PATS if t is not None]


def lang_file():
    return os.path.join(HERE, "language.txt")


def load_language():
    """Read the saved language (language.txt) if there is one.

    Parameters: none
    Return value: None
    """
    global LANG
    try:
        with open(lang_file()) as f:
            if f.read().strip() == "zh" and ZH_OK:
                LANG = "zh"
    except Exception:
        pass


def toggle_language():
    """Switch between English and Chinese and remember the choice.

    Parameters: none
    Return value: None
    """
    global LANG
    if not ZH_OK:
        return
    LANG = "zh" if LANG == "en" else "en"
    try:
        with open(lang_file(), "w") as f:
            f.write(LANG)
    except Exception:
        pass


def tr(s):
    """Translate a piece of text into the current language (English is unchanged).

    Parameters: s (string)
    Return value: string
    """
    if LANG != "zh" or not ZH_OK or s == "" or CJK.search(s):
        return s
    z = zh_data.ZH.get(s)
    if z is not None:
        return z
    for pat, tmpl in PAT_LIST:
        m = pat.match(s)
        if m:
            inner = [tr(g) if g and not g.isdigit() else g for g in m.groups("")]
            out = tmpl
            for i in range(len(inner), 0, -1):
                out = out.replace("\\%d" % i, inner[i - 1])
            return NAME_RE.sub(lambda mm: zh_data.ZH[mm.group(0)], out)
    if "\n" in s:
        return "\n".join(tr(x) for x in s.split("\n"))
    # several known sentences joined together
    out = re.sub(r"NEW PLACE: (.+?)\. You heard about it on the radio\.",
                 lambda mm: "新地点：" + tr(mm.group(1)) + "。你在广播里听说了它。", s)
    for k in LONG_KEYS:
        if k in out:
            out = out.replace(k, zh_data.ZH[k])
    if out != s:
        return NAME_RE.sub(lambda mm: zh_data.ZH[mm.group(0)], out)
    # lists such as "food, water, knife"
    if re.fullmatch("[a-z, ]+", s):
        return re.sub("[a-z]+", lambda mm: zh_data.ZH.get(mm.group(0), mm.group(0)), s).replace(", ", "、")
    return NAME_RE.sub(lambda mm: zh_data.ZH[mm.group(0)], s)


def set_face(t, face):
    """Give a Text object a font. graphics.py only knows four fonts, so any other
    font (the Chinese one) is put in directly.

    Parameters: t (Text object), face (font name)
    Return value: None
    """
    try:
        t.setFace(face)
    except GraphicsError:
        f, sz, st = t.config["font"]
        t.config["font"] = (face, sz, st)


def pick_face(s, face):
    """Chinese text needs a font that has Chinese characters.

    Parameters: s (string), face (font name)
    Return value: font name
    """
    if CJK.search(s):
        return ZH_FACE
    return face

def text_width(s, size, face, bold):
    """Width in pixels of a string in the given font.

    Parameters: s (string), size (design points), face (font name), bold (True/False)
    Return value: int
    """
    s = tr(s)
    face = pick_face(s, face)
    rs = real_size(size)
    if tkfont is not None:
        key = (face, rs, bold)
        try:
            f = FONTS.get(key)
            if f is None:
                f = tkfont.Font(family=face, size=rs, weight="bold" if bold else "normal")
                FONTS[key] = f
            return f.measure(s) / SCALE
        except Exception:
            pass
    factor = 0.60 if face == MONO else 0.56
    return int(len(s) * rs * PX_PER_PT * factor / SCALE)


def set_width(obj, w):
    """Set the outline width of a shape, scaled with the picture.

    Parameters: obj (graphics object), w (design pixels)
    Return value: None
    """
    obj.setWidth(max(1, int(round(w * SCALE))))


def add(obj):
    """Draw a graphics object and remember it so the screen can be cleared.

    Parameters: obj (graphics object)
    Return value: the same object
    """
    obj.draw(win)
    items.append(obj)
    return obj


def new_screen():
    """Clear everything from the window.

    Parameters: none
    Return value: None
    """
    global hits
    for obj in items:
        obj.undraw()
    del items[:]
    hits = []


def box(x1, y1, x2, y2, fill=None, outline=None, w=1):
    """Draw a rectangle.

    Parameters: corners, fill color, outline color, outline width
    Return value: the rectangle
    """
    r = Rectangle(Point(x1, y1), Point(x2, y2))
    if fill is not None:
        r.setFill(fill)
    if outline is not None:
        r.setOutline(outline)
        set_width(r, w)
    else:
        r.setOutline(fill if fill is not None else C_BG)
        set_width(r, 1)
    return add(r)


def line(x1, y1, x2, y2, color, w=1):
    """Draw a line.

    Parameters: end points, color, width
    Return value: the line
    """
    ln = Line(Point(x1, y1), Point(x2, y2))
    ln.setOutline(color)
    set_width(ln, w)
    return add(ln)


def dot(x, y, r, fill, outline=None, w=1):
    """Draw a circle.

    Parameters: center, radius, fill, outline, outline width
    Return value: the circle
    """
    c = Circle(Point(x, y), r)
    c.setFill(fill)
    if outline is not None:
        c.setOutline(outline)
        set_width(c, w)
    else:
        c.setOutline(fill)
        set_width(c, 1)
    return add(c)


def label(x, y, s, size=11, color=C_PARCH, bold=False, face=MONO, anchor="c"):
    """Draw text. anchor 'c' centers it on x, 'w' starts at x, 'e' ends at x.

    Parameters: position, text, size, color, bold, font, anchor
    Return value: the Text object
    """
    s = tr(s)
    face = pick_face(s, face)
    if anchor != "c":
        wd = text_width(s, size, face, bold)
        if anchor == "w":
            x = x + wd / 2.0
        else:
            x = x - wd / 2.0
    t = Text(Point(x, y), s)
    set_face(t, face)
    t.setSize(real_size(size))
    t.setTextColor(color)
    if bold:
        t.setStyle("bold")
    return add(t)


def wrap(s, width, size, face=MONO, bold=False):
    """Split text into lines that fit in a pixel width.

    Parameters: s (string), width (pixels), size (points), face, bold
    Return value: list of strings
    """
    s = tr(s)
    if LANG == "zh" and CJK.search(s):
        return wrap_cjk(s, width, size, face, bold)
    lines = []
    for chunk in s.split("\n"):
        cur = ""
        for word in chunk.split(" "):
            trial = word if cur == "" else cur + " " + word
            if cur == "" or text_width(trial, size, face, bold) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def wrap_cjk(s, width, size, face, bold):
    """Wrap Chinese text: a line may break after any character.

    Parameters: s (string), width (pixels), size (points), face, bold
    Return value: list of strings
    """
    lines = []
    for chunk in s.split("\n"):
        cur = ""
        tokens = re.findall(r"[^\s\u3000-\u9fff\uff00-\uffef]+|\s+|[\u3000-\u9fff\uff00-\uffef]", chunk)
        for tok in tokens:
            if cur == "" and tok.isspace():
                continue
            if cur != "" and tok not in NO_LINE_START and \
                    text_width(cur + tok, size, face, bold) > width:
                lines.append(cur.rstrip())
                cur = "" if tok.isspace() else tok
            else:
                cur += tok
        lines.append(cur.rstrip())
    return lines


def para(x, y, width, s, size=11, color=C_PARCH, lh=18, face=MONO, bold=False, anchor="w"):
    """Draw wrapped text; anchor 'w' = left aligned at x, 'c' = centered on x.

    Parameters: position, pixel width, text, size, color, line height, font
    Return value: y position below the last line
    """
    for ln in wrap(s, width, size, face, bold):
        label(x, y + lh / 2.0, ln, size, color, bold, face, anchor)
        y += lh
    return y


def button(x1, y1, x2, y2, text, key, style="dark", size=12, enabled=True):
    """Draw a retro button and register its click area.

    Parameters: corners, text, key (returned when clicked), style, size, enabled
    Return value: None
    """
    if style == "gold":
        fill, fg, shadow = C_AMBER, C_BG, C_GOLD_SH
    elif style == "red":
        fill, fg, shadow = C_RED, C_PARCH, C_BLOOD
    else:
        fill, fg, shadow = C_BTN, C_PARCH, C_INK
    if not enabled:
        fill, fg, shadow = C_BTN, C_OFF, C_INK
    box(x1 + 3, y1 + 4, x2 + 3, y2 + 4, fill=shadow, outline=shadow)
    box(x1, y1, x2, y2, fill=fill, outline=C_INK, w=3)
    label((x1 + x2) / 2.0, (y1 + y2) / 2.0, text, size, fg, True, SANS)
    if enabled:
        hits.append((x1, y1, x2, y2, key))


def scale_image(img, path):
    """Make a picture as big as the rest of the drawing (full screen mode).

    Parameters: img (graphics Image), path (file name)
    Return value: None
    """
    if SCALE == 1.0:
        return
    if SCALE_FRAC is None:
        from PIL import Image as PilImage, ImageTk
        pic = PilImage.open(path).convert("RGB")
        pic = pic.resize((int(round(pic.width * SCALE)), int(round(pic.height * SCALE))),
                         PilImage.LANCZOS)
        img.img = ImageTk.PhotoImage(pic)
    else:
        n, d = SCALE_FRAC
        img.img = img.img.zoom(n).subsample(d)


def background(fname, cx=W / 2.0, cy=H / 2.0, fallback=C_BG):
    """Draw a picture (GIF). If the file is missing a plain color is used.

    Parameters: file name, center x, center y, fallback color
    Return value: None
    """
    key = (fname, cx, cy)
    img = IMAGES.get(key)
    if img is None:
        try:
            img = Image(Point(cx, cy), os.path.join(HERE, fname))
            scale_image(img, os.path.join(HERE, fname))
            IMAGES[key] = img
        except Exception:
            img = False
            IMAGES[key] = False
    if img:
        add(img)
    else:
        box(0, 0, W, H, fill=fallback)


def wait_click():
    """Wait until the player clicks a registered button.

    Parameters: none
    Return value: the key given to that button
    """
    win.update()
    while True:
        p = win.getMouse()
        x = p.getX()
        y = p.getY()
        for (x1, y1, x2, y2, key) in reversed(hits):
            if x1 <= x <= x2 and y1 <= y <= y2:
                sfx("click")
                return key


def chip(x, y, text, fill, size=9):
    """Small colored tag with text.

    Parameters: left x, center y, text, fill color, size
    Return value: width of the chip
    """
    text = tr(text)
    wd = text_width(text, size, MONO, True) + 10
    box(x, y - 9, x + wd, y + 9, fill=fill, outline=C_INK, w=2)
    label(x + wd / 2.0, y, text, size, C_BG, True)
    return wd


# ==========================================================================
# Title, story and rules
# ==========================================================================
def title_loop(diff):
    """Show the title screen until the player starts or quits.

    Parameters: diff (current difficulty name)
    Return value: (choice, difficulty)  choice is 'start' or 'quit'
    """
    while True:
        new_screen()
        background("bg_title.gif")
        button(350, 350, 650, 406, "START GAME", ("start",), "gold", 18)
        button(350, 418, 650, 462, "HOW TO PLAY", ("help",), "dark", 13)
        button(350, 474, 650, 518, "DIFFICULTY: " + diff.upper(), ("diff",), "dark", 13)
        button(350, 530, 650, 574, "SOUND: " + ("ON" if SOUND_ON else "OFF"), ("sound",), "dark", 13)
        label(500, 590, AUDIO_STATUS, 9, C_DIM, False, MONO)
        button(880, 646, 978, 684, "QUIT", ("quit",), "dark", 11)
        if ZH_OK:
            button(770, 14, 986, 54, "LANGUAGE: ENGLISH  >  \u4e2d\u6587" if LANG == "en"
                   else "\u8bed\u8a00\uff1a\u4e2d\u6587  >  ENGLISH", ("lang",), "gold", 11)
        rec = read_records()
        if rec != "":
            label(500, 612, rec, 10, C_DIM)
        label(22, 688, "CS105 Final Project", 9, C_DIM, anchor="w")
        label(500, 688, "Granville and Newark, Ohio", 9, C_DIM)
        key = wait_click()[0]
        if key == "start":
            return "start", diff
        if key == "quit":
            return "quit", diff
        if key == "help":
            intro_screens(False)
        elif key == "diff":
            diff = DIFF_ORDER[(DIFF_ORDER.index(diff) + 1) % len(DIFF_ORDER)]
        elif key == "sound":
            toggle_sound()
        elif key == "lang":
            toggle_language()


def intro_screens(begin):
    """Story page and how-to-play page.

    Parameters: begin (True when a new game follows, False when opened from the menu)
    Return value: None
    """
    page = 1
    while True:
        new_screen()
        box(0, 0, W, H, fill=C_BG)
        label(22, 36, "DAY ZERO" if page == 1 else "HOW TO PLAY", 24, C_GOLD, True, SANS, "w")
        button(732, 14, 850, 52, "1 STORY", ("page", 1), "gold" if page == 1 else "dark", 10)
        button(858, 14, 978, 52, "2 HOW TO PLAY", ("page", 2), "gold" if page == 2 else "dark", 10)
        box(22, 64, 978, 67, fill=C_BORDER)
        if page == 1:
            draw_story()
        else:
            draw_rules()
        box(22, 636, 978, 639, fill=C_BORDER)
        label(22, 668, "Page %d of 2" % page, 10, C_DIM, anchor="w")
        if page == 1:
            button(700, 648, 978, 692, "NEXT: HOW TO PLAY", ("next",), "gold", 13)
        elif begin:
            button(700, 648, 978, 692, "BEGIN DAY 1", ("begin",), "gold", 14)
        else:
            button(700, 648, 978, 692, "BACK TO MENU", ("begin",), "gold", 13)
        key = wait_click()
        if key[0] == "page":
            page = key[1]
        elif key[0] == "next":
            page = 2
        else:
            return


def draw_story():
    """Draw the story page.

    Parameters: none
    Return value: None
    """
    y = 82
    label(22, y + 8, "DAY ZERO.", 12, C_GOLD, True, MONO, "w")
    y += 24
    texts = [
        "Denison University sits quiet on its hill above Granville, Ohio. Something is "
        "spreading out of Columbus, and the radio keeps saying there is no cause for alarm.",
        "One person did not believe the radio: your friend. A biology experiment in the "
        "campus lab used the bodies of small animals that had died strangely nearby, and "
        "what they found in those bodies was enough to frighten them. They told you before "
        "the first broadcast.",
        "You only half believed it. But you began to collect water, food and diesel anyway, "
        "and you got three other students to stay and help. That is why your base is ready "
        "while everyone else is still saying it is nothing.",
        "Every morning you send teams out to scavenge. Every night you listen to the radio, "
        "the last voice left in the world.",
    ]
    for tx in texts:
        y = para(22, y, 545, tx, 11, C_PARCH, 19) + 9
    para(22, y, 545, "Hold the wall. Feed your people. Find the others. Survive thirty-one days.",
         11, C_GOLD, 19, bold=True)
    box(600, 84, 978, 560, fill=C_PANEL, outline=C_BORDER, w=3)
    label(614, 104, "WHAT YOU START WITH", 10, C_DIM, True, MONO, "w")
    yy = 126
    for tx in ["4 survivors", "A wall that holds 90 zombies",
               "Water, food and diesel you hoarded", "One radio",
               "A club, a knife and your bare hands"]:
        label(614, yy, tx, 11, C_PARCH, False, MONO, "w")
        yy += 22
    box(614, yy + 4, 964, yy + 6, fill=C_BORDER)
    yy += 22
    label(614, yy, "YOUR FRIEND, THE NIGHT BEFORE", 10, C_DIM, True, MONO, "w")
    yy += 12
    box(614, yy, 964, yy + 88, fill=C_PARCH, outline=C_INK, w=3)
    para(624, yy + 8, 330, "\"I ran it three times. It is real. Fill every bottle you can and "
                           "lock the doors. Please do not wait for the news to tell you.\"",
         10, C_BG, 16)
    yy += 106
    box(614, yy, 964, yy + 2, fill=C_BORDER)
    yy += 18
    label(614, yy, "THE VOICE ON THE RADIO", 10, C_DIM, True, MONO, "w")
    yy += 12
    box(614, yy, 964, yy + 96, fill=C_INK, outline=C_BORDER, w=2)
    para(624, yy + 8, 330, "\"Officials call it an isolated outbreak and say there is no cause "
                           "for alarm. If you feel unwell, stay home.\"", 10, C_GREEN, 15)
    label(624, yy + 80, "Dan Marsh, day 1", 9, C_DIM, False, MONO, "w")


def draw_rules():
    """Draw the how-to-play page.

    Parameters: none
    Return value: None
    """
    label(22, 84, "ONE DAY", 10, C_DIM, True, MONO, "w")
    steps = [
        ("1", "MORNING: SEND TEAMS",
         "Click a place on the map. Pick how many people go and what each one carries."),
        ("2", "REPORT",
         "See what the teams found, who was hurt and how many zombies are at the wall."),
        ("3", "CAMP",
         "Craft weapons, upgrade the wall, build farms and wells, swap, trade. The "
         "workshop keeps only ONE person home, however much you build."),
        ("4", "NIGHT: THE RADIO",
         "Listen. The news unlocks new places and tells the story. Then end the day."),
    ]
    y = 100
    for n, t, d in steps:
        box(25, y + 3, 465, y + 91, fill=C_INK)
        box(22, y, 462, y + 88, fill=C_PARCH, outline=C_INK, w=3)
        label(44, y + 24, n, 20, C_BG, True, SANS)
        label(70, y + 18, t, 11, C_BG, True, SANS, "w")
        para(70, y + 30, 380, d, 10, C_BG, 15)
        y += 100
    para(22, y - 4, 440, "Each survivor goes to one place a day. Survivors in the same place "
                         "form a team. Lower a team to 0 to cancel it.", 9, C_DIM, 14)
    x = 490
    w = 488
    label(x, 84, "HOW YOU LOSE", 10, C_DIM, True, MONO, "w")
    box(x, 96, x + w, 252, fill=C_PANEL, outline=C_BORDER, w=3)
    yy = 104
    for t, d in [("Starvation.", "Each night every survivor needs 1 food and 1 water. If you "
                                 "are short, only as many people as the supplies cover live "
                                 "on. The rest are lost."),
                 ("No diesel.", "Three nights without it and the base goes dark."),
                 ("The wall falls.", "Zombies gather at the wall (the count is always on "
                                     "screen). Over capacity, it breaks. Upgrade it in the camp."),
                 ("Nobody left.", "If every survivor is lost, it is over.")]:
        label(x + 10, yy + 6, t, 10, C_PINK, True, MONO, "w")
        yy = para(x + 10, yy + 14, w - 24, d, 9, C_PARCH, 12) + 1
    label(x, 270, "WHEN YOUR TEAM MEETS ZOMBIES", 10, C_DIM, True, MONO, "w")
    box(x, 282, x + w, 480, fill=C_PANEL, outline=C_BORDER, w=3)
    yy = para(x + 10, 288, w - 24, "Weapons kill zombies: hands 1, club 2, knife 4, gun 7, "
                                    "flamethrower 10. Left over = zombies minus kills.", 9, C_PARCH, 13)
    yy += 6
    for a, b, c in [("none left", "Everyone is safe.", C_GREEN),
                    ("less than S", "Half the team is infected.", C_AMBER),
                    ("S to 3S", "Half turn into zombies, half infected.", C_RUST),
                    ("3S or more", "The whole team turns.", C_RED)]:
        chip(x + 10, yy + 9, a, c, 9)
        label(x + 120, yy + 9, b, 9, C_PARCH, False, MONO, "w")
        yy += 24
    para(x + 10, yy + 2, w - 24, "S = team size. Medicine cures one infected person. Uncured "
                                  "ones turn the next day.", 9, C_DIM, 13)
    label(x, 498, "HOW YOU WIN", 10, C_DIM, True, MONO, "w")
    box(x, 510, x + w, 630, fill=C_PANEL, outline=C_BORDER, w=3)
    label(x + 10, 526, "Live to the end of day 31.", 10, C_GREEN, True, MONO, "w")
    yy = para(x + 10, 538, w - 24, "The more you save, the better the ending.", 9, C_PARCH, 13)
    label(x + 10, yy + 10, "Or escape early:", 10, C_GOLD, True, MONO, "w")
    para(x + 10, yy + 20, w - 24, "From day 15 you can send people to the wrecked plane at "
                                  "Newark Airport. Each person repairs 4% a day. At 100% "
                                  "before day 31, you fly out.", 9, C_PARCH, 13)


# ==========================================================================
# The map screen
# ==========================================================================
def draw_hud(S):
    """Top bar: day, supplies, crew and the three main buttons.

    Parameters: S (game state)
    Return value: None
    """
    box(0, 0, W, 52, fill=C_BG)
    box(0, 50, W, 53, fill=C_BORDER)
    box(6, 6, 98, 46, fill=C_PANEL, outline=C_BORDER, w=2)
    label(52, 17, "DAY", 8, C_DIM, True, SANS)
    label(52, 35, "%d / %d" % (S["day"], DAYS), 12, C_GOLD, True, SANS)
    pop = len(S["survivors"])
    for i, r in enumerate(RES_ORDER):
        x1 = 102 + i * 70
        val = S["res"][r]
        color = RES_COLOR[r]
        if r in ("water", "food") and val < pop:
            color = C_RED
        if r == "fuel" and val < 1.5:
            color = C_RED
        box(x1, 6, x1 + 66, 46, fill=C_PANEL, outline=C_BORDER, w=2)
        label(x1 + 33, 17, RES_NAMES[r].upper(), 8, C_DIM, True, SANS)
        label(x1 + 33, 35, fmt(val), 13, color, True, SANS)
    box(524, 6, 600, 46, fill=C_PANEL, outline=C_BORDER, w=2)
    label(562, 17, "CREW", 8, C_DIM, True, SANS)
    sick = len(S["survivors"]) - healthy_count(S)
    txt = str(pop) if sick == 0 else "%d (%d sick)" % (pop, sick)
    label(562, 35, txt, 10, C_PARCH, True, SANS)
    draw_wall_chip(S, 604, 6, 744, 46)
    button(752, 8, 826, 44, "CAMP", ("camp",), "dark", 10)
    button(832, 8, 904, 44, "CREW", ("roster",), "dark", 9)
    button(910, 8, 992, 44, "END DAY", ("end",), "gold", 10, S["sent"])


def draw_wall_chip(S, x1, y1, x2, y2):
    """Small panel with the wall level and the zombies standing at the wall.

    Parameters: S (game state), x1, y1, x2, y2 (corners)
    Return value: None
    """
    near = zombies_at_wall(S)
    cap = wall_cap(S["wall"])
    ratio = near / float(cap)
    color = C_GREEN
    if ratio > 0.8:
        color = C_RED
    elif ratio > 0.6:
        color = C_AMBER
    box(x1, y1, x2, y2, fill=C_PANEL, outline=C_BORDER, w=2)
    label((x1 + x2) / 2.0, y1 + 10, "WALL L%d  ZOMBIES" % S["wall"], 8, C_DIM, True, SANS)
    label((x1 + x2) / 2.0, y1 + 24, "%d / %d" % (round(near), cap), 12, color, True, SANS)
    box(x1 + 8, y2 - 9, x2 - 8, y2 - 5, fill=C_BTN, outline=C_INK, w=1)
    box(x1 + 8, y2 - 9, x1 + 8 + (x2 - x1 - 16) * min(1.0, ratio), y2 - 5, fill=color,
        outline=color, w=1)


def draw_markers(S, ui):
    """Place the area markers on the map.

    Parameters: S (game state), ui (screen state)
    Return value: None
    """
    ordered = {}
    for spot in S["orders"]:
        o = S["orders"][spot]
        ordered[o["area"]] = ordered.get(o["area"], 0) + o["n"]
    for a in AREAS:
        x, y = a["pos"]
        opened = area_open(S, a)
        selected = (ui["area"] == a["key"])
        if opened:
            if selected:
                dot(x, y, 24, C_GOLD)
            dot(x, y, 19, C_AMBER if a["w"] < 2.0 else C_RUST, C_INK, 3)
            label(x, y, str(AREAS.index(a) + 1), 12, C_BG, True, SANS)
            name = a["name"]
        else:
            dot(x, y, 19, "#3a3128", C_INK, 3)
            gone = (a["key"] == "base" and S["day"] >= BASE_BOMBED_DAY)
            lost = (a["key"] == "convoy" and S["day"] > CONVOY_LAST_DAY)
            label(x, y, "X" if (gone or lost) else "?", 12, C_DIM, True, SANS)
            name = "Bombed" if gone else ("Lost" if lost else "???")
        wd = text_width(name, 9, SANS, True) + 10
        box(x - wd / 2.0, y + 22, x + wd / 2.0, y + 38, fill=C_BG, outline=C_BORDER, w=1)
        label(x, y + 30, name, 9, C_PARCH if opened else C_DIM, True, SANS)
        if opened and S["day"] == a["unlock"] and S["day"] > 1:
            chip(x - 14, y - 32, "NEW", C_GOLD, 8)
        if a["key"] in ordered:
            dot(x + 20, y - 18, 10, C_RED, C_INK, 2)
            label(x + 20, y - 18, str(ordered[a["key"]]), 9, C_PARCH, True, SANS)
        hits.append((x - 26, y - 26, x + 26, y + 40, ("area", a["key"])))


def team_power(S, ui, a):
    """Kill power of everyone going to this area (orders plus the editor).

    Parameters: S (game state), ui (screen state), a (area dictionary)
    Return value: int
    """
    total = 0
    for spot in S["orders"]:
        o = S["orders"][spot]
        if o["area"] == a["key"] and spot != ui["spot"]:
            total += kill_power(o["weap"])
    if ui["spot"] is not None and SPOT_AREA[ui["spot"]] == a["key"]:
        total += kill_power(ui["weap"])
    return total


def draw_side_panel(S, ui):
    """The right panel: area details, team editor, orders and the send button.

    Parameters: S (game state), ui (screen state)
    Return value: None
    """
    x0 = 760
    x1 = 992
    box(750, 52, W, H, fill=C_PANEL, outline=C_BORDER, w=2)
    a = AREA_BY_KEY.get(ui["area"])
    if S["sent"]:
        label(x0, 74, "TEAMS ARE BACK", 12, C_GOLD, True, SANS, "w")
        yy = para(x0, 90, 230, "Open the CAMP to craft, build and trade, then press END DAY "
                               "to hear the radio.", 10, C_PARCH, 15)
        button(x0, yy + 10, x1, yy + 44, "VIEW REPORT", ("report",), "dark", 10)
    elif a is None:
        label(x0, 74, "PLAN YOUR DAY", 12, C_GOLD, True, SANS, "w")
        yy = para(x0, 90, 230, "Click a place on the map. Each survivor goes to one place "
                               "a day. People in the same place form a team.", 10, C_PARCH, 15)
        if S["banner"] != "":
            yy = para(x0, yy + 8, 230, S["banner"], 10, C_GOLD, 15, bold=True)
        yy = para(x0, yy + 8, 230, "Weapons: club %d, knife %d, gun %d, flamer %d." % (
            S["weap"]["club"], S["weap"]["knife"], S["weap"]["gun"], S["weap"]["flame"]),
            9, C_DIM, 13)
    elif not area_open(S, a):
        label(x0, 74, "LOCKED", 12, C_RED, True, SANS, "w")
        if a["key"] == "convoy" and S["day"] > CONVOY_LAST_DAY:
            para(x0, 90, 230, "The signal is gone. The road is empty now.", 10, C_PARCH, 15)
        else:
            para(x0, 90, 230, "Nobody knows how to get there yet. Listen to the radio at night "
                              "for news.", 10, C_PARCH, 15)
    else:
        draw_area_panel(S, ui, a)
    # ---- orders list (bottom part) ----
    label(x0, 530, "ORDERS", 9, C_DIM, True, SANS, "w")
    shown = 0
    for spot in S["orders"]:
        o = S["orders"][spot]
        if shown >= 4:
            break
        nm = tr(spot)
        nm = nm if len(nm) <= 21 else nm[:20] + "."
        label(x0, 546 + shown * 16, "%dx %s K%d" % (o["n"], nm, kill_power(o["weap"])), 9, C_PARCH,
              False, MONO, "w")
        if not S["sent"]:
            button(966, 538 + shown * 16, 988, 553 + shown * 16, "x", ("cancel", spot), "red", 8)
        shown += 1
    if len(S["orders"]) > 4:
        label(x0, 546 + 4 * 16, "+ %d more" % (len(S["orders"]) - 4), 9, C_DIM, False, MONO, "w")
    if len(S["orders"]) == 0:
        label(x0, 546, "(nobody sent yet)", 9, C_DIM, False, MONO, "w")
    # ---- camp status ----
    label(x0, 606, "People free: %d of %d" % (free_people(S), S["avail"]), 10, C_PARCH, True,
          MONO, "w")
    extra = ""
    if S["day"] >= AREA_BY_KEY["airport"]["unlock"]:
        extra = "  Plane %d%%" % S["plane"]
    label(x0, 622, "Farms %d/%d  Wells %d/%d%s" % (S["farms"], FARM_MAX, S["wells"], WELL_MAX, extra),
          9, C_DIM, False, MONO, "w")
    if S["trader"] is not None:
        label(x0, 638, "A TRADER is waiting at the camp!", 9, C_GOLD, True, MONO, "w")
    elif S["used"] >= 1:
        label(x0, 638, "Camp keeper: 1 person at home", 9, C_DIM, False, MONO, "w")
    if not S["sent"]:
        text = "SEND TEAMS" if len(S["orders"]) > 0 else "STAY AT BASE"
        button(x0, 654, x1, 692, text, ("send",), "gold", 12)


def draw_area_panel(S, ui, a):
    """Spot list, people counter and weapon slots of the chosen area.

    Parameters: S (game state), ui (screen state), a (area dictionary)
    Return value: None
    """
    x0 = 760
    x1 = 992
    label(x0, 74, a["name"].upper(), 12, C_GOLD, True, SANS, "w")
    lo = int(round(area_zombies(S, a) * 0.8))
    hi = int(round(area_zombies(S, a) * 1.2))
    power = team_power(S, ui, a)
    label(x0, 93, "Zombies here: about %d to %d" % (lo, hi), 10, C_PARCH, False, MONO, "w")
    if power >= hi:
        pcol, word = C_GREEN, "safe"
    elif power >= lo:
        pcol, word = C_AMBER, "risky"
    else:
        pcol, word = C_RED, "deadly"
    label(x0, 108, "Team power %d (%s)" % (power, word), 10, pcol, True, MONO, "w")
    y = 122
    if a["key"] == "airport":
        label(x0, y + 6, "WRECKED PLANE %d%%" % S["plane"], 9, C_GREEN, True, MONO, "w")
        if ui["spot"] == PLANE_SPOT and ui["n"] > 0:
            label(x1, y + 6, "+%d%% today" % (PLANE_PER_PERSON * ui["n"]), 9, C_GOLD, True, MONO, "e")
        else:
            label(x1, y + 6, "+4% per person", 8, C_DIM, False, MONO, "e")
        box(x0, y + 15, x1, y + 25, fill=C_BTN, outline=C_INK, w=2)
        if S["plane"] > 0:
            box(x0 + 2, y + 17, x0 + 2 + (x1 - x0 - 4) * S["plane"] / 100.0, y + 23,
                fill=C_GREEN, outline=C_GREEN, w=1)
        y += 32
    for name, table in a["spots"]:
        selected = (ui["spot"] == name)
        box(x0, y, x1, y + 34, fill=C_BTN if selected else C_BG,
            outline=C_GOLD if selected else C_BORDER, w=2)
        nm = tr(name)
        nm = nm if len(nm) <= 22 else nm[:21] + "."
        label(x0 + 6, y + 10, nm, 9, C_PARCH, True, SANS, "w")
        if name == PLANE_SPOT:
            label(x0 + 6, y + 25, "repair job, no loot", 8, C_DIM, False, MONO, "w")
        else:
            label(x0 + 6, y + 25, spot_hint(table), 8, C_DIM, False, MONO, "w")
            yld = int(round(100 * REPEAT_PENALTY ** S["visits"][name]))
            if name in RESCUE:
                if name in S["rescued"]:
                    label(x1 - 5, y + 10, "rescued", 8, C_DIM, True, MONO, "e")
                else:
                    label(x1 - 5, y + 10, "%d waiting" % RESCUE[name], 8, C_GREEN, True, MONO, "e")
            else:
                label(x1 - 5, y + 10, "yield %d%%" % yld, 8, C_GREEN if yld >= 80 else C_AMBER,
                      False, MONO, "e")
        if name in S["orders"]:
            label(x1 - 5, y + 25, "ordered", 8, C_GOLD, True, MONO, "e")
        hits.append((x0, y, x1, y + 34, ("spot", name)))
        y += 38
    y += 6
    if ui["spot"] is None or SPOT_AREA[ui["spot"]] != a["key"]:
        para(x0, y, 230, "Pick a place to search.", 10, C_DIM, 15)
        return
    spot = ui["spot"]
    existing = 0
    if spot in S["orders"]:
        existing = S["orders"][spot]["n"]
    limit = min(free_people(S) + existing, 12)
    label(x0, y + 12, "People:", 10, C_PARCH, True, MONO, "w")
    button(826, y, 854, y + 24, "-", ("n", -1), "dark", 12, ui["n"] > 0)
    label(876, y + 12, str(ui["n"]), 13, C_GOLD, True, SANS)
    button(896, y, 924, y + 24, "+", ("n", 1), "dark", 12, ui["n"] < limit)
    label(932, y + 12, "of %d" % limit, 9, C_DIM, False, MONO, "w")
    y += 36
    label(x0, y + 4, "Weapons (click):", 9, C_DIM, False, MONO, "w")
    button(930, y - 6, x1, y + 14, "AUTO", ("auto",), "dark", 8)
    y += 18
    for i in range(ui["n"]):
        col = i % 4
        row = i // 4
        sx = x0 + col * 58
        sy = y + row * 26
        weapon = ui["weap"][i]
        fills = {"unarmed": C_BTN, "club": C_WOOD, "knife": C_STEEL, "gun": "#4a4f55",
                 "flame": C_RUST}
        box(sx, sy, sx + 54, sy + 22, fill=fills[weapon], outline=C_INK, w=2)
        label(sx + 27, sy + 11, "%d %s" % (i + 1, WEAP_NAMES[weapon]), 8, C_PARCH if weapon in
              ("unarmed", "gun") else C_BG, True, MONO)
        hits.append((sx, sy, sx + 54, sy + 22, ("slot", i)))
    y += ((ui["n"] - 1) // 4 + 1) * 26 + 6
    if ui["n"] == 0:
        if spot in S["orders"]:
            button(x0, y, x1, y + 28, "CANCEL THIS ORDER", ("assign",), "red", 10)
        else:
            button(x0, y, x1, y + 28, "NOBODY GOING HERE", ("none",), "dark", 10, False)
    else:
        text = "UPDATE ORDER" if spot in S["orders"] else "ASSIGN %d PEOPLE" % ui["n"]
        button(x0, y, x1, y + 28, text, ("assign",), "gold", 10, limit >= 1)


def draw_map(S, ui):
    """Draw the whole planning screen.

    Parameters: S (game state), ui (screen state)
    Return value: None
    """
    new_screen()
    background(map_file(S["day"]), 375, 52 + 324, "#1f2a1c")
    draw_markers(S, ui)
    draw_side_panel(S, ui)
    draw_hud(S)
    win.update()


def fit_slots(S, ui):
    """Make the weapon list match the number of people.

    Parameters: S (game state), ui (screen state)
    Return value: None
    """
    while len(ui["weap"]) > ui["n"]:
        ui["weap"].pop()
    while len(ui["weap"]) < ui["n"]:
        free = weapons_free(S, ui["spot"], ui["weap"])
        pick = "unarmed"
        for w in ["flame", "gun", "knife", "club"]:
            if free[w] > 0:
                pick = w
                break
        ui["weap"].append(pick)


def cycle_weapon(S, ui, i):
    """Give slot i the next weapon that is still free.

    Parameters: S (game state), ui (screen state), i (slot number)
    Return value: None
    """
    others = ui["weap"][:i] + ui["weap"][i + 1:]
    free = weapons_free(S, ui["spot"], others)
    pos = WEAP_ORDER.index(ui["weap"][i])
    for step in range(1, len(WEAP_ORDER) + 1):
        w = WEAP_ORDER[(pos + step) % len(WEAP_ORDER)]
        if w == "unarmed" or free[w] > 0:
            ui["weap"][i] = w
            return


def choose_spot(S, ui, spot):
    """Open the team editor for a spot.

    Parameters: S (game state), ui (screen state), spot (spot name)
    Return value: None
    """
    ui["spot"] = spot
    if spot in S["orders"]:
        ui["n"] = S["orders"][spot]["n"]
        ui["weap"] = list(S["orders"][spot]["weap"])
    else:
        ui["n"] = 1
        ui["weap"] = []
        fit_slots(S, ui)


def play_day(S):
    """Run the planning screen of one day until the player ends the day.

    Parameters: S (game state)
    Return value: 'lost' if everybody died, otherwise None
    """
    ui = {"area": None, "spot": None, "n": 1, "weap": ["unarmed"]}
    while True:
        draw_map(S, ui)
        key = wait_click()
        kind = key[0]
        if kind == "area":
            ui["area"] = key[1]
            ui["spot"] = None
            a = AREA_BY_KEY[key[1]]
            if area_open(S, a) and len(a["spots"]) == 1 and not S["sent"]:
                choose_spot(S, ui, a["spots"][0][0])
        elif kind == "spot":
            choose_spot(S, ui, key[1])
        elif kind == "n":
            spot = ui["spot"]
            existing = S["orders"][spot]["n"] if spot in S["orders"] else 0
            limit = min(free_people(S) + existing, 12)
            ui["n"] = int(clamp(ui["n"] + key[1], 0, max(0, limit)))
            fit_slots(S, ui)
        elif kind == "slot":
            cycle_weapon(S, ui, key[1])
        elif kind == "auto":
            ui["weap"] = auto_weapons(S, ui["spot"], ui["n"])
        elif kind == "assign":
            spot = ui["spot"]
            existing = S["orders"][spot]["n"] if spot in S["orders"] else 0
            if ui["n"] == 0:
                if spot in S["orders"]:
                    del S["orders"][spot]
                ui["n"] = 1
                fit_slots(S, ui)
            elif free_people(S) + existing >= ui["n"]:
                S["orders"][spot] = {"area": SPOT_AREA[spot], "n": ui["n"], "weap": list(ui["weap"])}
        elif kind == "cancel":
            if key[1] in S["orders"]:
                del S["orders"][key[1]]
            ui["spot"] = None
        elif kind == "send":
            results = resolve_expeditions(S)
            S["sent"] = True
            ui["area"] = None
            ui["spot"] = None
            report_screen(S, results)
            if len(S["survivors"]) == 0:
                return "lost"
            if S["plane"] >= 100:
                return "escape"
        elif kind == "report":
            report_screen(S, S["last_report"])
        elif kind == "camp":
            camp_screen(S)
        elif kind == "roster":
            roster_screen(S)
        elif kind == "none":
            pass
        elif kind == "end":
            return None


# ==========================================================================
# Report, workshop, crew
# ==========================================================================
def report_screen(S, results):
    """Show what the teams found and suffered.

    Parameters: S (game state), results (list from resolve_expeditions)
    Return value: None
    """
    new_screen()
    box(0, 0, W, H, fill=C_BG)
    label(30, 36, "DAY %d REPORT" % S["day"], 24, C_GOLD, True, SANS, "w")
    box(30, 62, 970, 65, fill=C_BORDER)
    if len(results) == 0:
        label(500, 300, "Nobody went out today. The base is quiet.", 14, C_PARCH)
    outcome = {1: ("All zombies killed. Nobody hurt.", C_GREEN),
               2: ("Zombies left over: %d. Someone was bitten.", C_AMBER),
               3: ("Zombies left over: %d. The team was hit hard.", C_RUST),
               4: ("Zombies left over: %d. The whole team turned.", C_RED)}
    cards = []
    for r in results:
        rows = []
        rows.append(("%s  (%s)" % (r["area"], ", ".join(r["spots"])), C_GOLD, True))
        rows.append(("Team: " + ", ".join(r["names"]), C_PARCH, False))
        text, col = outcome[r["case"]]
        if r["case"] > 1:
            text = text % (r["Z"] - r["K"])
        rows.append(("Zombies %d, team kills %d.  %s" % (r["Z"], r["K"], text), col, False))
        if r["turned"]:
            rows.append(("Turned: " + ", ".join(r["turned"]), C_RED, False))
        if r["infected"]:
            rows.append(("Infected: " + ", ".join(r["infected"]) + " (need medicine tonight)",
                         C_AMBER, False))
        if r["loot"]:
            parts = []
            for k in sorted(r["loot"]):
                nm = RES_NAMES[k] if k in RES_NAMES else WEAP_NAMES[k]
                parts.append("%s %d" % (nm, r["loot"][k]))
            rows.append(("Found: " + ", ".join(parts), C_GREEN, False))
        else:
            rows.append(("Found nothing.", C_DIM, False))
        if r["repair"] > 0:
            rows.append(("Plane repaired +%d%%  (now %d%%)" % (r["repair"], S["plane"]),
                         C_GOLD, True))
        for name, sick in r["found"]:
            rows.append(("%s joined you%s!" % (name, " but is infected" if sick else ""),
                         C_AMBER if sick else C_GREEN, True))
        cards.append(rows)
    size, lh = 9, 13
    for s_try, l_try in [(12, 19), (11, 17), (10, 15)]:
        total = 0
        for rows in cards:
            total += len(rows) * l_try + 18
        if total <= 520:
            size, lh = s_try, l_try
            break
    y = 80
    for rows in cards:
        h = len(rows) * lh + 12
        box(30, y, 970, y + h, fill=C_PANEL, outline=C_BORDER, w=2)
        yy = y + 6
        for text, col, bold in rows:
            label(42, yy + lh / 2.0, text, size, col, bold, MONO, "w")
            yy += lh
        y += h + 6
    killed = 0
    for r in results:
        killed += r["killed"]
    near = zombies_at_wall(S)
    cap = wall_cap(S["wall"])
    label(30, 618, "Zombies killed today: %d     Zombies at the wall tonight: about %d of %d" %
          (killed, round(near), cap), 11, C_PARCH, True, MONO, "w")
    button(380, 640, 620, 686, "BACK TO BASE", ("back",), "gold", 13)
    bad = False
    for r in results:
        if r["case"] >= 3:
            bad = True
    sfx("bad" if bad else "good")
    wait_click()


def cost_text(cost):
    """Readable list of costs.

    Parameters: cost (dictionary)
    Return value: list of (text, supply)
    """
    out = []
    for r in RES_ORDER:
        if r in cost:
            out.append(("%s %s" % (RES_NAMES[r], fmt(cost[r])), r))
    return out


# the six places of the camp: key, number, name, verb, description, needs the keeper, x, y
CAMP_ZONES = [
    ("workshop", 1, "WORKSHOP", "craft weapons",
     "Craft weapons here. Each survivor carries one weapon on trips.", True, 145, 236),
    ("wall", 2, "WALL", "upgrade",
     "A higher wall holds more zombies before it breaks.", True, 280, 96),
    ("farm", 3, "FARMS", "food each night",
     "Every farm gives +3 food each night. Up to 4 farms.", True, 420, 238),
    ("well", 4, "WELL", "water each night",
     "Every well gives +3 water each night. Up to 3 wells.", True, 420, 406),
    ("swap", 5, "SWAP POST", "trade inside camp",
     "Turn one kind of supply into another. Needs no keeper and no people.", False, 140, 406),
    ("trader", 6, "TRADER", "mystery visitor",
     "A stranger who barters. He may come on any day, and leaves at dawn.", False, 405, 568),
]
CAMP_ICONS = {"club": "CLUB", "knife": "KNIFE", "flame": "FLAME", "wall": "WALL",
              "farm": "FARM", "well": "WELL"}


def ring(x, y, r, color, w=1):
    """Draw an empty circle.

    Parameters: center, radius, color, width
    Return value: the circle
    """
    c = Circle(Point(x, y), r)
    c.setOutline(color)
    set_width(c, w)
    return add(c)


def small_zombie(x, y):
    """A tiny zombie figure (13 x 18 pixels) for the wall.

    Parameters: left x, top y
    Return value: None
    """
    box(x + 3, y + 8, x + 10, y + 16, fill="#7d8f5a", outline=C_INK, w=1)
    dot(x + 6.5, y + 5, 4, "#9fb27a", C_INK, 1)
    box(x + 4, y + 4, x + 5, y + 5, fill=C_BLOOD, outline=C_BLOOD, w=1)
    box(x + 8, y + 4, x + 9, y + 5, fill=C_BLOOD, outline=C_BLOOD, w=1)


def camp_wall_zombies(S):
    """Draw the zombies standing around the wall of the camp picture.

    Parameters: S (game state)
    Return value: None
    """
    slots = []
    for i in range(16):
        slots.append((50 + i * 28, 72))
    for i in range(12):
        slots.append((532, 124 + i * 40))
    for i in range(15, -1, -1):
        slots.append((50 + i * 28, 618))
    for i in range(11, -1, -1):
        slots.append((10, 124 + i * 40))
    count = min(28, int(math.ceil(zombies_at_wall(S) / 5.0)))
    for i in range(count):
        px, py = slots[(i * len(slots)) // max(1, count)]
        small_zombie(px, py)


def camp_overlays(S):
    """Draw the parts of the camp that change: farms, wells, graves, the trader's cart.

    Parameters: S (game state)
    Return value: None
    """
    plots = [(340, 128), (424, 128), (340, 176), (424, 176)]
    for i, (px, py) in enumerate(plots):
        if i < S["farms"]:
            box(px, py, px + 78, py + 42, fill="#4a5524", outline=C_INK, w=3)
            for k in (10, 20, 30):
                line(px + 3, py + k, px + 75, py + k, "#7a8a35", 3)
        else:
            box(px, py, px + 78, py + 42, fill=None, outline="#7d7360", w=1)
    if S["wells"] >= 1:
        dot(420, 342, 21, C_WATER, C_INK, 3)
        line(406, 338, 434, 338, "#bfe6f5", 2)
        line(392, 314, 392, 370, C_INK, 5)
        line(448, 314, 448, 370, C_INK, 5)
        line(388, 314, 452, 314, C_WOOD, 6)
        box(415, 330, 425, 338, fill=C_WOOD, outline=C_INK, w=2)
        chip(448, 300, "x%d" % S["wells"], C_WATER, 8)
    else:
        ring(420, 342, 34, C_AMBER, 1)
    for i in range(min(4, S["fallen"])):
        gx = 238 + (i % 2) * 18
        gy = 504 + (i // 2) * 24
        box(gx, gy, gx + 4, gy + 16, fill=C_DIM, outline=C_INK, w=1)
        box(gx - 5, gy + 4, gx + 9, gy + 8, fill=C_DIM, outline=C_INK, w=1)
    if S["trader"] is not None:
        box(352, 488, 456, 528, fill="#7a4a27", outline=C_INK, w=3)
        for k in (10, 20, 30):
            line(354, 488 + k, 454, 488 + k, "#5a3519", 2)
        cp = Polygon(Point(356, 488), Point(380, 462), Point(404, 454), Point(428, 462),
                     Point(452, 488))
        cp.setFill("#8c8573")
        cp.setOutline(C_INK)
        set_width(cp, 3)
        add(cp)
        dot(372, 532, 11, "#3a3128", C_INK, 3)
        dot(436, 532, 11, "#3a3128", C_INK, 3)
        box(468, 496, 476, 508, fill=C_AMBER, outline=C_INK, w=2)
        fig = Polygon(Point(326, 552), Point(340, 504), Point(354, 552))
        fig.setFill(C_PANEL)
        fig.setOutline(C_INK)
        set_width(fig, 2)
        add(fig)
        dot(340, 498, 7, C_PANEL, C_INK, 2)
        dot(337, 499, 1, C_GOLD)
        dot(343, 499, 1, C_GOLD)
    else:
        box(360, 492, 452, 528, fill=None, outline="#7d7360", w=1)
        label(406, 510, "?", 16, "#7d7360", True, SANS)


def camp_card(y, icon, title, tag, chips, note, btn_text, key, enabled):
    """One parchment card of the camp panel.

    Parameters: top y, icon text, title, small tag, chips [(text, fill)], note,
                button text, button key, button enabled
    Return value: None
    """
    box(577, y + 4, 989, y + 90, fill=C_INK)
    box(574, y, 986, y + 86, fill=C_PARCH, outline=C_INK, w=3)
    box(582, y + 10, 636, y + 50, fill="#c9bb98", outline=C_INK, w=2)
    label(609, y + 30, icon, 8, C_BG, True, SANS)
    label(646, y + 16, title, 11, C_BG, True, SANS, "w")
    label(886, y + 16, tag, 8, "#5a2b13", False, MONO, "e")
    x = 646
    for text, fill in chips:
        x += chip(x, y + 38, text, fill, 8) + 5
    para(646, y + 50, 236, note, 8, "#5a2b13", 12)
    if enabled:
        button(896, y + 24, 978, y + 62, btn_text, key, "gold", 10)
    else:
        button(896, y + 24, 978, y + 62, btn_text, ("none",), "dark", 9, False)


def cost_chips(S, cost):
    """Cost chips: green when the camp has enough, red when it does not.

    Parameters: S (game state), cost (dictionary)
    Return value: list of (text, color)
    """
    out = []
    for text, r in cost_text(cost):
        out.append((text, C_GREEN if S["res"][r] >= cost[r] else C_RED))
    return out


def gain_chips(gain):
    """Chips for what a swap gives.

    Parameters: gain (dictionary supply or weapon -> amount)
    Return value: list of (text, color)
    """
    out = [("=", C_PARCH)]
    for k in gain:
        if k in RES_NAMES:
            out.append(("%s %s" % (RES_NAMES[k], fmt(gain[k])), RES_COLOR[k]))
        else:
            out.append(("%s %d" % (WEAP_NAMES[k], gain[k]), C_STEEL))
    return out


def camp_cards(S, zone):
    """Draw the cards of one camp place and the note under them.

    Parameters: S (game state), zone (place key)
    Return value: None
    """
    y = 188
    can = can_build(S)
    if zone in ("workshop", "wall", "farm", "well"):
        wanted = {"workshop": ["club", "knife", "flame"], "wall": ["wall"],
                  "farm": ["farm"], "well": ["well"]}[zone]
        for rec in recipe_list(S):
            if rec["id"] not in wanted:
                continue
            tag = ""
            if rec["id"] in WEAP_KILL:
                tag = "kills %d | have %d" % (WEAP_KILL[rec["id"]], S["weap"][rec["id"]])
            elif rec["id"] == "farm":
                tag = "built %d" % S["farms"]
            elif rec["id"] == "well":
                tag = "built %d" % S["wells"]
            elif rec["id"] == "wall":
                tag = "zombies at wall: %d" % round(zombies_at_wall(S))
            icon = CAMP_ICONS[rec["id"]]
            if not rec["ok"]:
                camp_card(y, icon, rec["name"], tag, [], rec["text"], "DONE", ("none",), False)
            else:
                afford = can_afford(S, rec["cost"])
                if not afford:
                    btn, note = "MISSING", "Not enough supplies yet. " + rec["text"]
                elif not can:
                    btn, note = "NO KEEPER", "Nobody is free to keep the camp today."
                else:
                    btn, note = "BUILD" if zone != "workshop" else "CRAFT", rec["text"]
                camp_card(y, icon, rec["name"], tag, cost_chips(S, rec["cost"]), note, btn,
                          ("build", rec["id"]), afford and can)
            y += 96
        if zone == "workshop":
            para(580, y + 2, 400, "Guns cannot be crafted. Most likely finds: the police station, the base, "
                                  "the stranded pickup and the trader. The crash site, bank and town hall "
                                  "sometimes have one.", 8, C_DIM, 12)
    elif zone == "swap":
        ok = S["res"]["wood"] >= SWAP_WOOD
        camp_card(y, "5W>1D", "Wood into Diesel", "repeat any time",
                  cost_chips(S, {"wood": SWAP_WOOD}) + gain_chips({"fuel": 1}),
                  "Burn planks to keep the generator going.", "SWAP", ("swap",), ok)
        y += 96
        ok = S["fallen"] > 0
        camp_card(y, "FALLEN", "Fallen teammate", "%d starved" % S["fallen"],
                  [("Fallen 1", C_PINK)] + gain_chips({"food": SALVAGE_FOOD, "water": SALVAGE_WATER}),
                  "Take what a starved teammate left behind." if ok else "Nobody has starved. Good.",
                  "SALVAGE", ("salvage",), ok)
        y += 100
        para(580, y, 400, "Teammates only starve when food or water runs short in the night. "
                          "Those who cannot be fed are lost; the rest live on.", 8, C_DIM, 12)
    elif zone == "trader":
        tr = S["trader"]
        if tr is None:
            camp_card(y, "?", "No trader today", "", [], "The cart is empty. He may come "
                      "back on another day.", "EMPTY", ("none",), False)
            y += 96
        else:
            for i in range(3):
                give, get, line_text = TRADER_OFFERS[tr["offers"][i]]
                done = tr["done"][i]
                ok = trade_ok(S, i)
                chips = cost_chips(S, give) + gain_chips(get)
                camp_card(y, "DEAL", "Offer %d" % (i + 1), "done" if done else "one time",
                          chips, "\"" + line_text + "\"", "DONE" if done else "TRADE",
                          ("trade", i), ok)
                y += 96
        chance = int(round(100 * DIFFS[S["diff"]]["t"]))
        para(580, 572, 400, "Chance the trader visits on any day: Easy 40%%, Normal 30%%, Hard "
                            "20%%, Nightmare 10%%. You play on %s (%d%%)." % (S["diff"], chance),
             8, C_DIM, 12)


def camp_screen(S):
    """The camp: workshop, wall, farms, well, swap post and the mystery trader.

    Parameters: S (game state)
    Return value: None
    """
    zone = "workshop"
    msg = "Click a numbered place in the camp. The first job each day keeps ONE person at home."
    while True:
        new_screen()
        box(0, 0, W, H, fill=C_BG)
        background("bg_camp.gif", 280, 52 + 302, "#26311f")
        camp_wall_zombies(S)
        camp_overlays(S)
        # markers
        for key, n, name, verb, sub, keeper, x, y in CAMP_ZONES:
            on = (key == zone)
            dim = (key == "trader" and S["trader"] is None)
            if on:
                dot(x, y, 22, C_GOLD)
            dot(x, y, 16, C_STEEL if dim else C_AMBER, C_INK, 3)
            label(x, y, str(n), 12, C_BG, True, SANS)
            wd = max(text_width(name, 9, SANS, True), text_width(verb, 8, MONO, False)) + 14
            box(x - wd / 2.0, y + 21, x + wd / 2.0, y + 49, fill=C_GOLD if on else C_BG,
                outline=C_INK, w=2)
            label(x, y + 30, name, 9, C_BG if on else C_PARCH, True, SANS)
            label(x, y + 42, verb, 8, "#5a2b13" if on else C_DIM, False, MONO)
            hits.append((x - 28, y - 26, x + 28, y + 50, ("zone", key)))
        box(8, 636, 552, 654, fill=C_BG, outline=C_BORDER, w=2)
        near = zombies_at_wall(S)
        label(14, 645, "Click a numbered place.", 8, C_DIM, False, MONO, "w")
        label(546, 645, "%d zombies at the wall / holds %d" % (round(near), wall_cap(S["wall"])),
              9, C_PINK, True, MONO, "e")
        # top bar
        box(0, 0, W, 52, fill=C_BG)
        box(0, 50, W, 53, fill=C_BORDER)
        label(22, 26, "CAMP", 20, C_GOLD, True, SANS, "w")
        label(104, 28, "DAY %d" % S["day"], 10, C_DIM, True, SANS, "w")
        for i, r in enumerate(RES_ORDER):
            x1 = 170 + i * 70
            val = S["res"][r]
            box(x1, 6, x1 + 66, 46, fill=C_PANEL, outline=C_BORDER, w=2)
            label(x1 + 33, 17, RES_NAMES[r].upper(), 8, C_DIM, True, SANS)
            label(x1 + 33, 35, fmt(val), 13, RES_COLOR[r], True, SANS)
        box(600, 6, 810, 46, fill=C_AMBER if S["used"] >= 1 else C_PARCH, outline=C_INK, w=3)
        if S["used"] >= 1:
            label(705, 26, "KEEPER AT HOME: 1", 9, C_BG, True, SANS)
        else:
            label(705, 26, "FREE TO SEND: %d of %d" % (free_people(S), S["avail"]), 9, C_BG, True, SANS)
        box(818, 6, 992, 46, fill=C_GREEN, outline=C_INK, w=3)
        label(905, 26, "%d SURVIVORS" % len(S["survivors"]), 9, C_BG, True, SANS)
        # right panel
        box(560, 52, W, 656, fill=C_PANEL, outline=C_BORDER, w=2)
        for key, n, name, verb, sub, keeper, x, y in CAMP_ZONES:
            if key != zone:
                continue
            dot(592, 82, 14, C_AMBER, C_INK, 3)
            label(592, 82, str(n), 12, C_BG, True, SANS)
            label(616, 82, name, 14, C_GOLD, True, SANS, "w")
            yy = para(574, 104, 408, sub, 9, C_DIM, 14)
            if keeper:
                if S["used"] >= 1:
                    txt, col = "Keeper: one of your people stays at camp today. Build and craft as much as you like.", C_GREEN
                elif not can_build(S):
                    txt, col = "Nobody is free to keep the camp today. Lower a team on the map first.", C_RED
                else:
                    txt, col = "The first job today keeps ONE person at home. After that, building needs no more people.", C_PARCH
                box(574, yy + 4, 986, yy + 42, fill=C_BG, outline=col, w=2)
                para(582, yy + 8, 396, txt, 9, col, 13)
        camp_cards(S, zone)
        # bottom bar
        box(0, 656, W, H, fill=C_PANEL)
        box(0, 654, W, 657, fill=C_BORDER)
        label(14, 678, msg, 10, C_PARCH, False, MONO, "w")
        button(840, 662, 992, 694, "BACK TO MAP", ("back",), "gold", 11)
        key = wait_click()
        if key[0] == "back":
            return
        if key[0] == "zone":
            zone = key[1]
        elif key[0] == "build":
            msg = build_item(S, key[1])
            sfx("build")
        elif key[0] == "swap":
            msg = swap_wood(S)
            sfx("build")
        elif key[0] == "salvage":
            msg = salvage_fallen(S)
            sfx("bad")
        elif key[0] == "trade":
            msg = do_trade(S, key[1])
            sfx("good")


def roster_screen(S):
    """List the survivors and the lost.

    Parameters: S (game state)
    Return value: None
    """
    new_screen()
    box(0, 0, W, H, fill=C_BG)
    label(30, 36, "YOUR CREW", 24, C_GOLD, True, SANS, "w")
    box(30, 62, 970, 65, fill=C_BORDER)
    y = 96
    for i, s in enumerate(S["survivors"]):
        col = i % 3
        row = i // 3
        x = 40 + col * 310
        yy = y + row * 44
        box(x, yy, x + 290, yy + 36, fill=C_PANEL, outline=C_BORDER, w=2)
        dot(x + 20, yy + 18, 10, C_RED if s["inf"] else C_GREEN, C_INK, 2)
        label(x + 40, yy + 18, s["name"], 12, C_PARCH, True, MONO, "w")
        label(x + 280, yy + 18, "infected" if s["inf"] else "healthy", 10,
              C_RED if s["inf"] else C_GREEN, False, MONO, "e")
    alive = [s["name"] for s in S["survivors"]]
    lost = [n for n in S["everyone"] if n not in alive]
    if lost:
        para(40, 540, 920, "Lost: " + ", ".join(lost), 11, C_DIM, 18)
    para(40, 580, 920, "Survivors found so far: %d.  Medicine used: %d.  Zombies killed: %d." %
         (S["stats"]["found"], S["stats"]["med_used"], S["stats"]["killed"]), 11, C_DIM, 18)
    button(380, 640, 620, 686, "BACK TO MAP", ("back",), "gold", 13)
    wait_click()


# ==========================================================================
# The radio at night
# ==========================================================================
def radio_segments(day):
    """The text of one night's broadcast as a list of (text, kind).

    Parameters: day (int, 1 to 31)
    Return value: list of (string, 'news' or 'world' or 'static')
    """
    if LANG == "zh" and ZH_OK:
        local_text = zh_radio.LOCAL[day - 1]
    else:
        local_text = RADIO_LOCAL[day]
    local = local_text.split("[static]")
    local = [s.strip() for s in local]
    out = []
    for i, seg in enumerate(local):
        out.append((seg, "news"))
        if i == 0 and day in RADIO_WORLD:
            out.append(("", "static"))
            if LANG == "zh" and ZH_OK:
                out.append((tr("WORLD NEWS: ") + zh_radio.WORLD[day], "world"))
            else:
                out.append(("WORLD NEWS: " + RADIO_WORLD[day], "world"))
        if i < len(local) - 1:
            out.append(("", "static"))
    return out


def radio_lines(day, width):
    """Wrap the broadcast into display lines, choosing a size that fits.

    Parameters: day (int), width (pixels)
    Return value: (lines, size, line height); lines are (text, color)
    """
    segs = radio_segments(day)
    for size in range(11, 6, -1):
        lh = int(size * 1.3333 * 1.3) + 1
        lines = []
        for text, kind in segs:
            if kind == "static":
                lines.append(("~ ~ ~ static ~ ~ ~", C_GREEN_DK))
                continue
            col = C_GREEN if kind == "news" else C_AMBER
            for ln in wrap(text, width, size):
                lines.append((ln, col))
        if len(lines) * lh <= 258:
            break
    return lines, size, lh


def draw_calendar(S):
    """The day calendar on the wall.

    Parameters: S (game state)
    Return value: None
    """
    box(62, 52, 312, 252, fill=C_PANEL, outline=C_BORDER, w=3)
    label(72, 70, "SURVIVAL CALENDAR", 10, C_DIM, True, MONO, "w")
    for i in range(DAYS):
        d = i + 1
        col = i % 7
        row = i // 7
        x = 72 + col * 34
        y = 88 + row * 32
        if d == S["day"]:
            box(x, y, x + 30, y + 28, fill=C_GOLD, outline=C_RED, w=3)
            label(x + 15, y + 14, str(d), 10, C_BG, True)
        elif d < S["day"]:
            box(x, y, x + 30, y + 28, fill=C_BG, outline=C_BORDER, w=1)
            label(x + 15, y + 14, str(d), 9, C_DIM)
            line(x + 3, y + 3, x + 27, y + 25, C_RED, 3)
            line(x + 27, y + 3, x + 3, y + 25, C_RED, 3)
        else:
            box(x, y, x + 30, y + 28, fill=C_BG, outline=C_BORDER, w=1)
            label(x + 15, y + 14, str(d), 10, C_PARCH)


def type_out(lines, x, y, lh, size):
    """Type the broadcast one letter at a time; a click shows everything at once.

    Parameters: lines (list of (text, color)), x (left edge), y (first line top),
                lh (line height), size (points)
    Return value: None
    """
    skipped = False
    win.checkMouse()            # forget any old click
    for text, col in lines:
        cy = y + lh / 2.0
        if skipped or text.startswith("~ ~"):
            label(x, cy, text, size, col, False, MONO, "w")
        else:
            current = None
            for k in range(1, len(text) + 1):
                if current is not None:
                    current.undraw()
                    items.remove(current)
                part = text[:k]
                cx = x + text_width(part, size, MONO, False) / 2.0
                current = Text(Point(cx, cy), part)
                set_face(current, pick_face(part, MONO))
                current.setSize(real_size(size))
                current.setTextColor(col)
                add(current)
                update(80)
                if win.checkMouse() is not None:
                    skipped = True
                    current.undraw()
                    items.remove(current)
                    label(x, cy, text, size, col, False, MONO, "w")
                    break
        y += lh
    win.update()


def radio_screen(S, info):
    """The night screen: the radio talks, the tonight panel shows what happened.

    Parameters: S (game state), info (dictionary from night_phase)
    Return value: None
    """
    music("radio")
    new_screen()
    background("bg_radio.gif")
    draw_calendar(S)
    # tonight panel
    box(722, 52, 985, 340, fill=C_PANEL, outline=C_BORDER, w=3)
    label(734, 70, "TONIGHT", 10, C_DIM, True, MONO, "w")
    y = 84
    for text, col in info["lines"]:
        y = para(734, y, 236, text, 9, col, 14)
        y += 2
    # radio display
    box(330, 40, 705, 372, fill="#07140a", outline=C_GREEN_DK, w=4)
    dot(350, 60, 5, C_RED, C_INK, 1)
    label(364, 60, "EMERGENCY BROADCAST", 11, C_RED, True, MONO, "w")
    label(692, 60, "DAY %d" % S["day"], 11, C_GREEN, True, MONO, "e")
    box(342, 74, 693, 76, fill=C_GREEN_DK)
    # tags
    box(72, 404, 214, 430, fill=C_PANEL, outline=C_BORDER, w=2)
    label(143, 417, "MEDICINE x %d" % S["res"]["med"], 10, C_GREEN, True)
    box(560, 606, 985, 632, fill=C_PANEL, outline=C_BORDER, w=2)
    label(772, 619, "CLUB %d  KNIFE %d  GUN %d  FLAMER %d" % (S["weap"]["club"], S["weap"]["knife"],
                                                            S["weap"]["gun"], S["weap"]["flame"]),
          9, C_PARCH, True)
    box(0, 644, W, H, fill=C_BG)
    box(0, 642, W, 645, fill=C_BORDER)
    label(22, 672, "FM 91.3  Licking County Emergency Radio", 10, C_DIM, False, MONO, "w")
    label(500, 672, "click to skip the typing", 9, C_DIM, False, MONO)
    win.update()
    lines, size, lh = radio_lines(S["day"], 346)
    type_out(lines, 344, 84, lh, size)
    if S["day"] >= DAYS:
        text = "DAY %d: SEE THE DAWN" % S["day"]
    else:
        text = "END DAY %d - SLEEP" % S["day"]
    button(700, 650, 978, 694, text, ("sleep",), "gold", 12)
    wait_click()


# ==========================================================================
# The end of the game
# ==========================================================================
def stat_tile(x, y, w, value, name, vsize=20):
    """A small statistics tile.

    Parameters: left x, top y, width, value text, caption
    Return value: None
    """
    box(x, y, x + w, y + 62, fill=C_PANEL, outline=C_BORDER, w=3)
    label(x + w / 2.0, y + 22, value, vsize, C_GOLD, True, SANS)
    label(x + w / 2.0, y + 46, name, 8, C_DIM, False, MONO)


def tile_row(tiles, y, w, gap):
    """Center a row of stat tiles.

    Parameters: tiles (list of (value, caption)), y, tile width, gap
    Return value: None
    """
    total = len(tiles) * w + (len(tiles) - 1) * gap
    x = (W - total) / 2.0
    for value, name in tiles:
        stat_tile(x, y, w, value, name)
        x += w + gap


def game_over_screen(S, reason, info):
    """Show why the game was lost.

    Parameters: S (game state), reason (wall, water, food, fuel or lost), info (night info)
    Return value: 'again' or 'menu'
    """
    music_stop()
    save_record(S, False)
    sfx("alarm")
    t = OVER_TEXT[reason]
    new_screen()
    background("bg_over.gif")
    label(500, 70, t["title"], 34, C_RED, True, MONO)
    label(500, 124, "You lasted %d days" % S["day"], 14, C_PARCH, True, SANS)
    y = para(500, 150, 620, t["body"], 12, C_PARCH, 20, anchor="c") + 12
    quote_lines = wrap(t["quote"], 590, 11)
    h = len(quote_lines) * 17 + 40
    box(190, y, 810, y + h, fill=C_INK, outline=C_BORDER, w=3)
    yy = y + 8
    for ln in quote_lines:
        label(204, yy + 8, ln, 11, C_GREEN, False, MONO, "w")
        yy += 17
    label(204, yy + 10, "Dan Marsh, last transmission", 9, C_DIM, False, MONO, "w")
    y += h + 20
    lost = S["stats"]["lost"]
    if reason == "wall":
        tiles = [(str(int(round(info["near"]))), "zombies at the wall"),
                 (str(info["cap"]), "wall capacity"), (str(lost), "survivors lost")]
    elif reason in ("water", "food"):
        built = S["wells"] if reason == "water" else S["farms"]
        tiles = [("0", RES_NAMES[reason].lower()), (str(S["stats"]["starved"]), "starved"),
                 (str(built), "wells built" if reason == "water" else "farms built")]
    elif reason == "fuel":
        tiles = [("0", "diesel"), (str(LIMIT_FUEL + 1), "nights without"),
                 (str(lost), "survivors lost")]
    else:
        tiles = [(str(lost), "survivors lost"), (str(S["stats"]["turned"]), "turned"),
                 (str(S["res"]["med"]), "medicine left")]
    tile_row(tiles, y, 170, 14)
    y += 86
    para(500, y, 620, "TIP: " + t["tip"], 10, C_DIM, 16, anchor="c")
    button(330, 624, 490, 672, "TRY AGAIN", ("again",), "gold", 13)
    button(510, 624, 670, 672, "MAIN MENU", ("menu",), "dark", 13)
    return wait_click()[0]


def victory_screen(S):
    """Show the ending of a won game.

    Parameters: S (game state)
    Return value: 'again' or 'menu'
    """
    music_stop()
    save_record(S, True)
    sfx("good")
    alive_names = [s["name"] for s in S["survivors"]]
    total = len(S["everyone"])
    alive = len(alive_names)
    ratio = alive / float(total)
    if ratio >= 0.7:
        tier = "strong"
    elif ratio >= 0.4:
        tier = "fragile"
    else:
        tier = "barely"
    rank, line_text = WIN_TEXT[tier]
    new_screen()
    background("bg_win.gif")
    label(500, 36, "DAY 31 DAWN", 14, C_PARCH, True, SANS)
    label(500, 84, "YOU SURVIVED", 34, C_GOLD, True, MONO)
    label(500, 276, rank, 18, C_GREEN, True, SANS)
    y = para(500, 296, 660, line_text, 12, C_PARCH, 20, anchor="c") + 10
    st = S["stats"]
    tiles = [("31", "days survived"), ("%d / %d" % (alive, total), "survivors alive"),
             (str(st["killed"]), "zombies killed"), (str(st["found"]), "survivors found"),
             (str(st["med_used"]), "medicine used"), ("L%d" % S["wall"], "wall level")]
    tile_row(tiles, y, 140, 8)
    y += 78
    size = 28 if total <= 16 else 22
    x = (W - total * (size + 4)) / 2.0
    for name in S["everyone"]:
        ok = name in alive_names
        box(x, y, x + size, y + size + 2, fill=C_GREEN if ok else C_BTN, outline=C_INK, w=2)
        label(x + size / 2.0, y + size / 2.0 + 1, name[0] if ok else "x", 10, C_BG if ok else C_RED, True)
        x += size + 4
    y += size + 22
    box(150, y, 850, y + 2, fill=C_BORDER)
    para(500, y + 12, 700, WIN_CLOSING, 11, C_PARCH, 18, anchor="c")
    button(330, 624, 490, 672, "PLAY AGAIN", ("again",), "gold", 13)
    button(510, 624, 670, 672, "MAIN MENU", ("menu",), "dark", 13)
    return wait_click()[0]


def escape_screen(S):
    """Show the ending of a game won by repairing the plane and flying out.

    Parameters: S (game state)
    Return value: 'again' or 'menu'
    """
    music_stop()
    save_record(S, True)
    sfx("good")
    alive_names = [s["name"] for s in S["survivors"]]
    total = len(S["everyone"])
    alive = len(alive_names)
    new_screen()
    background("bg_escape.gif")
    label(500, 36, "DAY %d, FIRST LIGHT" % S["day"], 14, C_PARCH, True, SANS)
    label(500, 84, "YOU ESCAPED", 34, C_GOLD, True, MONO)
    label(500, 276, ESCAPE_RANK, 18, C_GREEN, True, SANS)
    y = para(500, 296, 660, ESCAPE_LINE, 12, C_PARCH, 20, anchor="c") + 10
    st = S["stats"]
    tiles = [(str(S["day"]), "day you flew out"), ("%d / %d" % (alive, total), "survivors aboard"),
             (str(st["killed"]), "zombies killed"), ("100%", "plane repaired"),
             (str(st["repairs"]), "repair crews"), ("L%d" % S["wall"], "wall level")]
    tile_row(tiles, y, 140, 8)
    y += 78
    size = 28 if total <= 16 else 22
    x = (W - total * (size + 4)) / 2.0
    for name in S["everyone"]:
        ok = name in alive_names
        box(x, y, x + size, y + size + 2, fill=C_GREEN if ok else C_BTN, outline=C_INK, w=2)
        label(x + size / 2.0, y + size / 2.0 + 1, name[0] if ok else "x", 10, C_BG if ok else C_RED, True)
        x += size + 4
    y += size + 22
    box(150, y, 850, y + 2, fill=C_BORDER)
    para(500, y + 12, 700, ESCAPE_CLOSING, 11, C_PARCH, 18, anchor="c")
    button(330, 624, 490, 672, "PLAY AGAIN", ("again",), "gold", 13)
    button(510, 624, 670, 672, "MAIN MENU", ("menu",), "dark", 13)
    return wait_click()[0]


# ==========================================================================
# Main program
# ==========================================================================
def run_game(S):
    """Play one whole game.

    Parameters: S (game state)
    Return value: 'again' or 'menu'
    """
    music("main")
    info = {"near": 0, "cap": wall_cap(S["wall"]), "lines": []}
    while True:
        over = play_day(S)
        if over == "escape":
            return escape_screen(S)
        if over is None:
            info = night_phase(S)
            over = info["over"]
        if over is not None:
            return game_over_screen(S, over, info)
        radio_screen(S, info)
        if S["day"] >= DAYS:
            return victory_screen(S)
        start_next_day(S)
        music("main")


def pick_scale(sw, sh):
    """Choose how much to enlarge the 1000 x 700 picture for a screen.

    Parameters: sw, sh (screen size in pixels)
    Return value: (scale, fraction or None)
    """
    limit = min(sw / float(W), sh / float(H))
    try:
        from PIL import ImageTk                     # smooth resizing is possible
        return round(limit * 0.995, 4), None
    except Exception:
        pass
    best = (1, 1)
    for d in (1, 2, 3, 4):                          # otherwise whole ratios only
        for n in range(1, 9 * d):
            if n / float(d) <= limit and n / float(d) > best[0] / float(best[1]):
                best = (n, d)
    return best[0] / float(best[1]), best


def open_window():
    """Open the game window, full screen if possible.

    The picture keeps its 1000 x 700 shape and is centered; the rest of the
    screen stays dark. If anything fails a normal window is used instead.

    Parameters: none
    Return value: None
    """
    global win, SCALE, SCALE_FRAC
    SCALE = 1.0
    SCALE_FRAC = None
    if FULLSCREEN:
        try:
            import graphics as gfx
            sw = gfx._root.winfo_screenwidth()
            sh = gfx._root.winfo_screenheight()
            scale, frac = pick_scale(sw, sh)
            SCALE = scale
            SCALE_FRAC = frac
            win = GraphWin("Denison Apocalypse", sw, sh, autoflush=False)
            win.master.attributes("-fullscreen", True)
            win.setBackground(C_BG)
            extra_x = (sw / scale - W) / 2.0
            extra_y = (sh / scale - H) / 2.0
            win.setCoords(-extra_x, H + extra_y, W + extra_x, -extra_y)
            return
        except Exception as err:
            print("(Full screen is not possible here: %s)" % err)
            SCALE = 1.0
            SCALE_FRAC = None
            try:
                win.close()
            except Exception:
                pass
    win = GraphWin("Denison Apocalypse", W, H, autoflush=False)


def report_crash():
    """Show an error instead of closing silently, and save it in crash_log.txt.

    Parameters: none
    Return value: None
    """
    import traceback
    text = traceback.format_exc()
    print(text)
    try:
        with open(os.path.join(HERE, "crash_log.txt"), "w") as f:
            f.write(text)
    except Exception:
        pass
    try:
        input("The game stopped because of an error (saved in crash_log.txt). Press Enter to close.")
    except Exception:
        pass


def main():
    """Open the window and run the menu and the game.

    Parameters: none
    Return value: None
    """
    global win, HERE, PX_PER_PT, FONT_SCALE, FULLSCREEN
    try:
        HERE = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        HERE = os.getcwd()
    if not os.path.exists(os.path.join(HERE, "bg_title.gif")):
        HERE = os.getcwd()
    if "--window" in sys.argv or os.path.exists(os.path.join(HERE, "windowed.txt")):
        FULLSCREEN = False                  # window mode instead of full screen
    open_window()
    win.setBackground(C_BG)
    try:
        PX_PER_PT = win.winfo_fpixels("1i") / 72.0
    except Exception:
        PX_PER_PT = 1.333
    FONT_SCALE = clamp(1.3333 / PX_PER_PT, 0.6, 1.8)
    init_audio()
    load_language()
    diff = "Normal"
    try:
        while True:
            music("main")
            choice, diff = title_loop(diff)
            if choice == "quit":
                break
            intro_screens(True)
            again = True
            while again:
                S = new_game(diff)
                again = (run_game(S) == "again")
    except GraphicsError:
        try:
            closed = win.isClosed()
        except Exception:
            closed = True
        if not closed:                      # a real problem, not just a closed window
            report_crash()
    music_stop()
    try:
        win.close()
    except Exception:
        pass


main()
