# -*- coding: utf-8 -*-
"""Chinese texts for Denison Apocalypse (every English string shown on screen)."""
import re

ZH = {
    # difficulty
    "Easy": "简单", "Normal": "普通", "Hard": "困难", "Nightmare": "噩梦",
    "EASY": "简单", "NORMAL": "普通", "HARD": "困难", "NIGHTMARE": "噩梦",
    "Walmart Supply Center": "沃尔玛物流中心",
    "upgrade": "升级",
    "Click a numbered place in the camp. The first job each day keeps ONE person at home.":
        "点击营地里带编号的地点。每天第一项工作会让 1 个人留在家里。",
    "Click a numbered place.": "点击带编号的地点。",
    "Guns cannot be crafted. Most likely finds: the police station, the base, the stranded pickup and the trader. The crash site, bank and town hall sometimes have one.":
        "枪无法制作。最可能找到的地方：警察局、基地、受困的皮卡车，以及商人。车祸现场、银行和镇政厅有时也有。",
    "WATER": "水", "FOOD": "食物", "WOOD": "木材", "METAL": "金属", "DIESEL": "柴油", "MEDICINE": "药品",
    "TEACHING AREA": "教学区", "RESIDENCE AREA": "宿舍区", "WOODS": "树林", "TOWN": "小镇",
    "HIGHWAY I-70": "70号州际公路", "HOSPITAL": "医院", "NEWARK POLICE": "纽瓦克警局",
    "NEWARK BASE": "纽瓦克基地", "NEWARK AIRPORT": "纽瓦克机场", "STRANDED CONVOY": "受困车队",
    "safe": "安全", "risky": "危险", "deadly": "致命", "ordered": "已派人",
    "S to 3S": "S 到 3S", "pygame not installed.  Run: pip install pygame": "未安装 pygame。运行：pip install pygame",
    "No music: pygame not installed.  Run: pip install pygame": "没有音乐：未安装 pygame（运行 pip install pygame 即可）",
    # weapons and supplies
    "Club": "木棒", "Hands": "赤手", "Knife": "刀", "Flamer": "火焰喷射器", "Gun": "枪",
    "Flamethrower": "火焰喷射器",
    "Food": "食物", "Water": "水", "Wood": "木材", "Diesel": "柴油", "Medicine": "药品", "Metal": "金属",
    "water": "水", "food": "食物", "wood": "木材", "metal": "金属", "diesel": "柴油",
    "medicine": "药品", "knife": "刀", "club": "木棒", "gun": "枪",
    "CLUB": "木棒", "KNIFE": "刀", "FLAME": "火焰", "WALL": "围墙", "FARM": "农田", "WELL": "水井",
    # trader
    "Four planks for some tins. Fair?": "四块木板换几罐罐头，公平吧？",
    "Medicine is hard to come by. I can part with one.": "药品可不好找。我能分你一份。",
    "Do not ask where it came from.": "别问这是从哪儿来的。",
    "Clean water. Do not ask where it came from, either.": "干净的水。这个也别问是哪来的。",
    "Fuel is cheaper than hunger where I come from.": "在我那儿，燃油比饥饿便宜。",
    "Dry planks for wet throats. A good swap.": "干木板换湿润的喉咙，划算的交换。",
    "Two doses for something that bites back.": "两剂药，换能咬回去的家伙。",
    "Sharp things for burning things.": "锋利的东西，换会喷火的东西。",
    "Willow bark was not enough. This is. Take it.": "柳树皮不够用，这个够。拿去吧。",
    # areas and spots
    "Teaching Area": "教学区", "Biology Lab Building": "生物实验楼", "Computer Center": "计算机中心",
    "Library": "图书馆", "Slayter Union": "斯莱特学生中心", "Medical Center": "校医中心",
    "Art Center": "艺术中心", "Residence Area": "宿舍区", "North Residence Hall": "北宿舍楼",
    "East Residence Hall": "东宿舍楼", "West Residence Hall": "西宿舍楼", "South Residence Hall": "南宿舍楼",
    "Woods": "树林", "Sports Field": "运动场", "Bio Reserve Woods": "生态保护林",
    "Town": "小镇", "Town Hall": "镇政厅", "Church Corner": "教堂街角",
    "Dragon Village Restaurant": "龙村餐厅", "Bank": "银行", "Coffee Shop": "咖啡店",
    "Highway I-70": "70号州际公路", "Gas Station": "加油站", "Crash Site": "车祸现场",
    "Walmart": "沃尔玛", "Walmart Supply Centre": "沃尔玛物流中心",
    "Hospital": "医院", "Licking Memorial Hospital": "利金纪念医院",
    "Newark Police": "纽瓦克警局", "Newark Police Station": "纽瓦克警察局",
    "Newark Base": "纽瓦克军事基地", "Newark Airport": "纽瓦克机场",
    "Airport Terminal": "机场航站楼", "Repair Hangar": "维修机库", "Stranded Convoy": "受困车队",
    "Wrecked Plane": "坠毁的飞机", "Camper Van": "房车", "Pickup Truck": "皮卡车", "Stranded Bus": "受困巴士",
    # title
    "START GAME": "开始游戏", "HOW TO PLAY": "游戏说明", "QUIT": "退出",
    "CS105 Final Project": "CS105 期末项目", "Granville and Newark, Ohio": "俄亥俄州 格兰维尔与纽瓦克",
    "ON": "开", "OFF": "关",
    "Music: not started": "音乐：未启动",
    "Music: pygame is working": "音乐：pygame 正常",
    "pygame not installed": "未安装 pygame",
    # story / rules
    "DAY ZERO": "第零天", "DAY ZERO.": "第零天",
    "1 STORY": "1 故事", "2 HOW TO PLAY": "2 玩法",
    "NEXT: HOW TO PLAY": "下一页：玩法", "BEGIN DAY 1": "开始第 1 天", "BACK TO MENU": "返回菜单",
    "Denison University sits quiet on its hill above Granville, Ohio. Something is spreading out of Columbus, and the radio keeps saying there is no cause for alarm.":
        "丹尼森大学静静地坐落在俄亥俄州格兰维尔的山坡上。有什么东西正从哥伦布向外蔓延，而收音机还在说不必惊慌。",
    "One person did not believe the radio: your friend. A biology experiment in the campus lab used the bodies of small animals that had died strangely nearby, and what they found in those bodies was enough to frighten them. They told you before the first broadcast.":
        "有一个人不信收音机：你的朋友。校园实验室里的一项生物实验用了附近离奇死亡的小动物的尸体，他们在里面发现的东西足以让人害怕。他们在第一次广播之前就告诉了你。",
    "You only half believed it. But you began to collect water, food and diesel anyway, and you got three other students to stay and help. That is why your base is ready while everyone else is still saying it is nothing.":
        "你只信了一半。但你还是开始囤水、囤食物和柴油，还说服了另外三名同学留下来帮忙。所以当别人还在说没事的时候，你的基地已经准备好了。",
    "Every morning you send teams out to scavenge. Every night you listen to the radio, the last voice left in the world.":
        "每天早上，你派出小队去搜刮物资。每天晚上，你收听收音机，那是世界上仅剩的声音。",
    "Hold the wall. Feed your people. Find the others. Survive thirty-one days.":
        "守住围墙。养活你的人。找到其他幸存者。活过三十一天。",
    "WHAT YOU START WITH": "你的初始资源",
    "4 survivors": "4 名幸存者", "A wall that holds 90 zombies": "一堵能挡住 90 只僵尸的围墙",
    "One radio": "一台收音机", "Water, food and diesel you hoarded": "你囤积的水、食物和柴油",
    "A club, a knife and your bare hands": "一根木棒、一把刀和你的双手",
    "YOUR FRIEND, THE NIGHT BEFORE": "前一晚，你的朋友",
    "\"I ran it three times. It is real. Fill every bottle you can and lock the doors. Please do not wait for the news to tell you.\"":
        "“我做了三遍实验。是真的。把所有能装的瓶子都灌满水，把门锁好。别等新闻来告诉你。”",
    "THE VOICE ON THE RADIO": "收音机里的声音",
    "\"Officials call it an isolated outbreak and say there is no cause for alarm. If you feel unwell, stay home.\"":
        "“官方称这是孤立疫情，不必惊慌。如果你感觉不适，请待在家里。”",
    "Dan Marsh, day 1": "丹·马什，第 1 天",
    "ONE DAY": "一天的流程",
    "MORNING: SEND TEAMS": "早晨：派出小队",
    "Click a place on the map. Pick how many people go and what each one carries.":
        "点击地图上的地点。选择去几个人，以及每人带什么武器。",
    "REPORT": "战报",
    "See what the teams found, who was hurt and how many zombies are at the wall.":
        "查看小队找到了什么、谁受伤了，以及围墙外有多少僵尸。",
    "Craft weapons, upgrade the wall, build farms and wells, swap, trade. The workshop keeps only ONE person home, however much you build.":
        "制作武器、升级围墙、建造农田和水井、交换、交易。无论建多少，工坊只需要留 1 个人在家。",
    "NIGHT: THE RADIO": "夜晚：收音机",
    "Listen. The news unlocks new places and tells the story. Then end the day.":
        "收听广播。新闻会解锁新地点并讲述故事。然后结束这一天。",
    "Each survivor goes to one place a day. Survivors in the same place form a team. Lower a team to 0 to cancel it.":
        "每名幸存者每天只能去一个地点。在同一地点的人组成一支小队。把人数降到 0 即可取消。",
    "HOW YOU LOSE": "失败条件",
    "Each night every survivor needs 1 food and 1 water. If you are short, only as many people as the supplies cover live on. The rest are lost.":
        "每晚每个幸存者需要 1 份食物和 1 份水。如果不够，只有物资够得上的人能活下来，其余的人会死去。",
    "Starvation.": "饥饿。", "No diesel.": "没有柴油。",
    "Three nights without it and the base goes dark.": "连续三晚没有柴油，基地就会陷入黑暗。",
    "The wall falls.": "围墙倒塌。",
    "Zombies gather at the wall (the count is always on screen). Over capacity, it breaks. Upgrade it in the camp.":
        "僵尸会聚集在围墙外（数量始终显示在屏幕上）。超过容量围墙就会崩溃。请在营地里升级它。",
    "If every survivor is lost, it is over.": "如果所有幸存者都死了，游戏结束。",
    "Nobody left.": "无人生还。",
    "WHEN YOUR TEAM MEETS ZOMBIES": "小队遇到僵尸时",
    "Weapons kill zombies: hands 1, club 2, knife 4, gun 7, flamethrower 10. Left over = zombies minus kills.":
        "武器可以杀死僵尸：赤手 1、木棒 2、刀 4、枪 7、火焰喷射器 10。剩余 = 僵尸数 - 击杀数。",
    "Everyone is safe.": "所有人安全。", "none left": "没有剩余",
    "Half the team is infected.": "一半队员被感染。", "less than S": "少于 S",
    "Half turn into zombies, half infected.": "一半变成僵尸，一半被感染。", "3S or more": "3S 或更多",
    "The whole team turns.": "全队变成僵尸。",
    "S = team size. Medicine cures one infected person. Uncured ones turn the next day.":
        "S = 小队人数。一份药品能治好一个被感染的人。没治好的人第二天会变成僵尸。",
    "HOW YOU WIN": "胜利条件",
    "Live to the end of day 31.": "活到第 31 天结束。",
    "The more you save, the better the ending.": "救下的人越多，结局越好。",
    "Or escape early:": "或者提前逃离：",
    "From day 15 you can send people to the wrecked plane at Newark Airport. Each person repairs 4% a day. At 100% before day 31, you fly out.":
        "从第 15 天起，你可以派人去纽瓦克机场的坠毁飞机。每人每天修复 4%。在第 31 天前达到 100%，你就能飞走。",
    # main screens
    "DAY": "天数", "CREW": "队员", "CAMP": "营地", "END DAY": "结束这一天",
    "Bombed": "被轰炸", "Lost": "失联", "NEW": "新",
    "TEAMS ARE BACK": "小队回来了",
    "Open the CAMP to craft, build and trade, then press END DAY to hear the radio.":
        "打开营地制作、建造和交易，然后点击“结束这一天”收听广播。",
    "VIEW REPORT": "查看战报", "PLAN YOUR DAY": "安排今天",
    "Click a place on the map. Each survivor goes to one place a day. People in the same place form a team.":
        "点击地图上的地点。每名幸存者每天去一个地点。同一地点的人组成小队。",
    "LOCKED": "未解锁",
    "The signal is gone. The road is empty now.": "信号消失了。道路上已空无一人。",
    "Nobody knows how to get there yet. Listen to the radio at night for news.":
        "还没有人知道怎么去那里。晚上听听广播有没有消息。",
    "ORDERS": "任务", "(nobody sent yet)": "（还没有派人）",
    "A TRADER is waiting at the camp!": "营地里有一位商人在等你！",
    "Camp keeper: 1 person at home": "守营：1 人留在家",
    "SEND TEAMS": "派出小队", "STAY AT BASE": "留守基地",
    "Pick a place to search.": "选择一个要搜索的地点。",
    "People:": "人员：", "Weapons (click):": "武器（点击）：", "AUTO": "自动",
    "CANCEL THIS ORDER": "取消此任务", "NOBODY GOING HERE": "没有人去这里",
    "UPDATE ORDER": "更新任务",
    "repair job, no loot": "修理工作，没有战利品",
    "+4% per person": "每人 +4%",
    "BACK TO BASE": "回到基地",
    # report
    "Nobody went out today. The base is quiet.": "今天没有人外出。基地很安静。",
    "All zombies killed. Nobody hurt.": "僵尸全部被消灭。无人受伤。",
    "Found nothing.": "什么也没找到。",
    "Starved: ": "饿死：",
    "Lost: ": "死亡：",
    # camp
    "WORKSHOP": "工坊", "craft weapons": "制作武器",
    "Craft weapons here. Each survivor carries one weapon on trips.":
        "在这里制作武器。每名幸存者外出时携带一件武器。",
    "A higher wall holds more zombies before it breaks.": "围墙越高，崩溃前能挡住的僵尸越多。",
    "FARMS": "农田", "food each night": "每晚产出食物",
    "Every farm gives +3 food each night. Up to 4 farms.": "每块农田每晚 +3 食物。最多 4 块。",
    "water each night": "每晚产出水",
    "Every well gives +3 water each night. Up to 3 wells.": "每口水井每晚 +3 水。最多 3 口。",
    "SWAP POST": "交换站", "trade inside camp": "营地内交换",
    "Turn one kind of supply into another. Needs no keeper and no people.":
        "把一种物资换成另一种。不需要守营，也不需要人手。",
    "TRADER": "商人", "mystery visitor": "神秘访客",
    "A stranger who barters. He may come on any day, and leaves at dawn.":
        "一个以物易物的陌生人。他可能在任何一天出现，天亮就走。",
    "DONE": "已完成", "MISSING": "缺少", "Not enough supplies yet. ": "物资还不够。",
    "NO KEEPER": "没人守营", "Nobody is free to keep the camp today.": "今天没有人能留守营地。",
    "BUILD": "建造", "CRAFT": "制作",
    "Guns cannot be crafted: find them at the police station, the bank, the airport or from the trader.":
        "枪无法制作：可以在警察局、银行、机场找到，或者向商人购买。",
    "Wood into Diesel": "木材换柴油", "repeat any time": "可随时重复",
    "Burn planks to keep the generator going.": "烧木板来维持发电机运转。",
    "SWAP": "交换",
    "FALLEN": "牺牲者", "Fallen teammate": "牺牲的队友", "Fallen 1": "牺牲者 1",
    "Nobody has starved. Good.": "没有人饿死。很好。",
    "Take what a starved teammate left behind.": "拿走饿死队友留下的东西。",
    "SALVAGE": "收取",
    "Teammates only starve when food or water runs short in the night. Those who cannot be fed are lost; the rest live on.":
        "只有夜里食物或水不够时队友才会饿死。养不活的人会死去，其余的人继续活下去。",
    "No trader today": "今天没有商人",
    "The cart is empty. He may come back on another day.": "货车是空的。他也许过几天会回来。",
    "EMPTY": "空", "DEAL": "成交", "one time": "仅一次", "TRADE": "交易",
    "Tap a numbered place in the camp. The first job each day keeps ONE person at home.":
        "点击营地里带编号的地点。每天第一项工作会让 1 个人留在家里。",
    "Tap a numbered place.": "点击带编号的地点。",
    "KEEPER AT HOME: 1": "留守：1 人",
    "YOUR CREW": "你的队员", "infected": "已感染", "healthy": "健康",
    "Keeper: one of your people stays at camp today. Build and craft as much as you like.":
        "守营：今天有一个人留在营地。想建造、想制作都可以。",
    "Nobody is free to keep the camp today. Lower a team on the map first.":
        "今天没有人能守营。请先在地图上减少一支小队的人数。",
    "The first job today keeps ONE person at home. After that, building needs no more people.":
        "今天的第一项工作会留 1 个人在家。之后再建造就不需要更多人了。",
    "BACK TO MAP": "返回地图",
    # radio
    "WORLD NEWS: ": "世界新闻：",
    "~ ~ ~ static ~ ~ ~": "~ ~ ~ 杂音 ~ ~ ~",
    "SURVIVAL CALENDAR": "生存日历", "TONIGHT": "今夜",
    "EMERGENCY BROADCAST": "紧急广播",
    "FM 91.3  Licking County Emergency Radio": "FM 91.3  利金县紧急广播",
    "click to skip the typing": "点击跳过打字效果",
    # endings
    "Dan Marsh, last transmission": "丹·马什，最后一次广播",
    "zombies at the wall": "围墙外的僵尸", "survivors lost": "失去的幸存者",
    "wall capacity": "围墙容量", "farms built": "已建农田", "wells built": "已建水井",
    "nights without": "无供给的夜晚", "medicine left": "剩余药品",
    "starved": "饿死", "turned": "变成僵尸",
    "TRY AGAIN": "再试一次", "MAIN MENU": "主菜单",
    "DAY 31 DAWN": "第 31 天黎明", "YOU SURVIVED": "你活下来了",
    "days survived": "存活天数", "survivors alive": "存活人数", "survivors found": "找到的幸存者",
    "zombies killed": "击杀僵尸", "medicine used": "使用药品", "wall level": "围墙等级",
    "PLAY AGAIN": "再玩一次", "YOU ESCAPED": "你逃出来了",
    "day you flew out": "起飞日", "survivors aboard": "机上人数", "plane repaired": "飞机修复度",
    "repair crews": "修理队",
    "The quiet days are over. More zombies roam the streets. Check the team power first.":
        "平静的日子结束了。街上的僵尸更多了。先检查一下小队战力。",
    "The convoy signal went silent. Nobody can reach the stranded vehicles now.":
        "车队的信号中断了。现在没有人能到达那些受困的车辆。",
    "The Newark Base was bombed. Nobody can go there now.": "纽瓦克基地被轰炸了。现在没有人能去那里。",
    " A hooded trader waits at the camp.": " 一位戴兜帽的商人在营地等着。",
    "A hooded trader waits at the camp.": "一位戴兜帽的商人在营地等着。",
    "Kills 2 zombies. Wood only.": "杀死 2 只僵尸。只需木材。",
    "Kills 4 zombies.": "杀死 4 只僵尸。", "Kills 10 zombies.": "杀死 10 只僵尸。",
    "The wall is as strong as it gets.": "围墙已经是最坚固的了。",
    "Wall level 4 (max)": "围墙等级 4（满级）",
    "No room for more farms.": "没有空地再建农田了。",
    "No room for more wells.": "没有空地再挖水井了。",
    "A new farm is planted.": "新农田种好了。", "A new well is dug.": "新水井挖好了。",
    "Not enough wood.": "木材不够。", "Nobody has starved.": "没有人饿死。",
    "Deal done. The stranger tips his hood.": "成交。陌生人压了压兜帽。",
    # endings text
    "THE WALL FELL": "围墙倒塌了",
    "In the night there were more of them than the wall could hold. The boards cracked one by one. By the time anyone woke, they were already inside the courtyard.":
        "夜里，来了太多僵尸，围墙挡不住了。木板一块接一块地裂开。等有人醒来时，它们已经进了院子。",
    "\"If anyone is hearing this, the lights at Denison went out tonight. I am sorry. I am so sorry.\"":
        "“如果有人听到这段话，今晚丹尼森的灯灭了。对不起。真的对不起。”",
    "Check the wall number every day. Upgrade before the zombies reach 80 percent of what the wall holds.":
        "每天都看看围墙的数字。在僵尸达到围墙容量的 80% 之前就升级它。",
    "NO WATER LEFT": "水喝光了",
    "The last bottle was shared on the seventh night. Nobody said it aloud, but everyone had counted. One by one, the people the water could not cover were lost, and the wall was still standing with nobody left to guard it.":
        "最后一瓶水在第七个夜晚被分掉了。没人说出口，但每个人都数过。水不够的人一个接一个地离开了，围墙还立在那里，却没有人再守它。",
    "\"Stay indoors. Stay quiet. Stay alive.\"": "“待在室内。保持安静。活下去。”",
    "Everyone needs 1 food and 1 water a night. Build a well and farms, and send someone for whatever runs out first.":
        "每人每晚需要 1 份食物和 1 份水。建水井和农田，并派人去找最先耗尽的那样东西。",
    "NO FOOD LEFT": "食物吃光了",
    "The cupboards had been empty for a day before anyone admitted it. Hunger made everyone slow and careless, and slow people do not last in the dark.":
        "橱柜空了一天，才有人愿意承认。饥饿让所有人变得迟钝又粗心，而迟钝的人在黑暗里活不久。",
    "\"Take what you need, and leave a note if you can.\"": "“需要什么就拿走，可以的话留张字条。”",
    "Everyone needs 1 food and 1 water a night. Farms add 3 food every night, so build them early.":
        "每人每晚需要 1 份食物和 1 份水。农田每晚增加 3 份食物，所以要早点建。",
    "NO DIESEL LEFT": "柴油用完了",
    "The generator coughed twice and stopped. Without power the lights died, the radio went quiet, and the dark let them in.":
        "发电机咳了两声就停了。没有电，灯灭了，收音机也安静了，黑暗把它们放了进来。",
    "\"I am leaving the microphone on.\"": "“我会一直开着麦克风。”",
    "The base burns half a diesel a day. The highway gas station and the crash site are the best places to find more.":
        "基地每天消耗半份柴油。公路上的加油站和车祸现场是找柴油最好的地方。",
    "NO ONE LEFT": "无人生还",
    "The teams went out one by one and did not come back. The base stayed locked, the radio kept talking, and nobody was there to hear it.":
        "小队一支接一支地出去，再没有回来。基地大门紧锁，收音机还在说话，却没有人在听。",
    "Send bigger teams with better weapons to dangerous places. Keep medicine for the infected.":
        "派更大的小队、带更好的武器去危险的地方。把药品留给被感染的人。",
    "A STRONG HOLD": "坚固的据点",
    "Most of your people lived. The wall held, the shelves were full, and other survivors will follow you now.":
        "你的大部分人都活了下来。围墙守住了，货架是满的，其他幸存者现在会来投奔你。",
    "A FRAGILE DAWN": "脆弱的黎明",
    "You lost some of your people, but the base lives. Remember their names.":
        "你失去了一些人，但基地还活着。记住他们的名字。",
    "BARELY ALIVE": "勉强活着",
    "Few of you remain. You made it, and for now that has to be enough.":
        "剩下的人不多了。你们撑过来了，现在这就足够了。",
    "A FLIGHT OUT OF OHIO": "飞离俄亥俄",
    "The plane coughs, catches and holds. Below you the campus, the wall and the dark roads of Ohio shrink to nothing. Not everyone could come, but everyone aboard is alive.":
        "飞机咳嗽了几声，发动，稳住。脚下的校园、围墙和俄亥俄漆黑的道路缩成了虚无。不是所有人都能来，但机上的每个人都活着。",
    "The engines are loud, and for the first time in many days nobody is listening for the wall. You do not know where the fuel will take you. Somewhere behind you a voice is still reading the news to an empty town. You leave it on the dial, and you are alive.":
        "引擎很响，许多天来第一次没有人在听围墙的动静。你不知道燃油会把你带到哪里。身后的某个地方，一个声音还在对着空荡荡的小镇播报新闻。你把它留在频道上，而你活着。",
    "The rotors came at dawn. You do not know whose they are, and for now you do not need to. The wall still stands. Somewhere on the dial a voice says you are not alone. You held for thirty-one days, which is more than the world expected of you.":
        "旋翼声在黎明到来。你不知道它们属于谁，现在也不必知道。围墙还立着。频道上的某处，有个声音说你并不孤单。你坚持了三十一天，这比全世界对你的预期还要多。",
}

# translated at display time with a pattern: (regex, Chinese template using \1 \2 ...)
PATS = [
    (r"^of (\d+)$", r"共 \1"),
    (r"^L(\d)$", r"\1 级"),
    (r"^(\d+)x (.+) K(\d+)$", r"\1 人 \2 战力\3"),
    (r"^Zombies at the wall: (\d+) of (\d+)$", r"围墙外的僵尸：\1 / \2"),
    (r"^Farms grew (\d+) food$", r"农田产出 \1 食物"),
    (r"^Wells gave (\d+) water$", r"水井产出 \1 水"),
    (r"^NOT ENOUGH (\w+)! (\d+) of (\d+) could not be fed$", r"\1不够！\3 人中有 \2 人没吃上"),
    (r"^Water used: (\d+)   Food used: (\d+)$", r"消耗水：\1   消耗食物：\2"),
    (r"^Diesel used: (.+)$", r"消耗柴油：\1"),
    (r"^NO DIESEL! Night (\d+) of (\d+)$", r"没有柴油！第 \1 夜 / \2"),
    (r"^(.+) was cured with medicine$", r"\1 被药品治好了"),
    (r"^(.+) had no medicine and turned$", r"\1 没有药品，变成了僵尸"),
    (r"^NEW PLACE: (.+)\. You heard about it on the radio\.$", r"新地点：\1。你在广播里听说了它。"),
    (r"^Wall level (\d+)$", r"围墙等级 \1"),
    (r"^Holds (\d+) zombies \(now (\d+)\)\.$", r"可挡 \1 只僵尸（现在 \2）。"),
    (r"^Farm \((\d+) of (\d+)\)$", r"农田（\1 / \2）"),
    (r"^Well \((\d+) of (\d+)\)$", r"水井（\1 / \2）"),
    (r"^\+(\d+) food every night\.$", r"每晚 +\1 食物。"),
    (r"^\+(\d+) water every night\.$", r"每晚 +\1 水。"),
    (r"^Made a (.+)\.$", r"制作了 \1。"),
    (r"^The wall is now level (\d+)\.$", r"围墙现在是 \1 级。"),
    (r"^Swapped (\d+) wood for 1 diesel\.$", r"用 \1 木材换了 1 柴油。"),
    (r"^You took what the fallen teammate left: \+(\d+) food, \+(\d+) water\.$",
     r"你拿走了牺牲队友留下的东西：+\1 食物，+\2 水。"),
    (r"^Best run: escaped by plane on day (\d+) on (.+) with (\d+) of (\d+) alive$",
     r"最佳纪录：在 \2 难度下第 \1 天乘飞机逃出，\4 人中 \3 人存活"),
    (r"^Best run: survived 31 days on (.+) with (\d+) of (\d+) alive$",
     r"最佳纪录：在 \1 难度下存活 31 天，\3 人中 \2 人存活"),
    (r"^Best run: lasted (\d+) days on (.+)$", r"最佳纪录：在 \2 难度下坚持了 \1 天"),
    (r"^DIFFICULTY: (.+)$", r"难度：\1"),
    (r"^SOUND: (.+)$", r"声音：\1"),
    (r"^Page (\d+) of 2$", r"第 \1 页 / 共 2 页"),
    (r"^\+ (\d+) more$", r"还有 \1 个"),
    (r"^People free: (\d+) of (\d+)$", r"空闲人员：\1 / \2"),
    (r"^  Plane (\d+)%$", r"  飞机 \1%"),
    (r"^Farms (\d+)/(\d+)  Wells (\d+)/(\d+)(.*)$", r"农田 \1/\2  水井 \3/\4\5"),
    (r"^Weapons: club (\d+), knife (\d+), gun (\d+), flamer (\d+)\.$",
     r"武器：木棒 \1，刀 \2，枪 \3，火焰喷射器 \4。"),
    (r"^Zombies here: about (\d+) to (\d+)$", r"这里的僵尸：约 \1 到 \2 只"),
    (r"^Team power (\d+) \((.+)\)$", r"小队战力 \1（\2）"),
    (r"^WRECKED PLANE (\d+)%$", r"坠毁的飞机 \1%"),
    (r"^\+(\d+)% today$", r"今天 +\1%"),
    (r"^(\d+) waiting$", r"\1 人在等待"),
    (r"^yield (\d+)%$", r"收获率 \1%"),
    (r"^ASSIGN (\d+) PEOPLE$", r"派出 \1 人"),
    (r"^DAY (\d+) REPORT$", r"第 \1 天战报"),
    (r"^Zombies left over: (\d+)\. Someone was bitten\.$", r"剩余僵尸：\1。有人被咬了。"),
    (r"^Zombies left over: (\d+)\. The team was hit hard\.$", r"剩余僵尸：\1。小队损失惨重。"),
    (r"^Zombies left over: (\d+)\. The whole team turned\.$", r"剩余僵尸：\1。全队变成了僵尸。"),
    (r"^Team: (.+)$", r"小队：\1"),
    (r"^Zombies (\d+), team kills (\d+)\.  (.+)$", r"僵尸 \1，小队击杀 \2。  \3"),
    (r"^Turned: (.+)$", r"变成僵尸：\1"),
    (r"^Infected: (.+) \(need medicine tonight\)$", r"被感染：\1（今晚需要药品）"),
    (r"^Found: (.+)$", r"找到：\1"),
    (r"^Plane repaired \+(\d+)%  \(now (\d+)%\)$", r"飞机修复 +\1%（现在 \2%）"),
    (r"^(.+) joined you( but is infected)?!$", r"\1 加入了你\2！"),
    (r"^Zombies killed today: (\d+)     Zombies at the wall tonight: about (\d+) of (\d+)$",
     r"今天击杀僵尸：\1     今晚围墙外的僵尸：约 \2 / \3"),
    (r"^kills (\d+) \| have (\d+)$", r"击杀 \1 | 拥有 \2"),
    (r"^built (\d+)$", r"已建 \1"),
    (r"^zombies at wall: (\d+)$", r"围墙外僵尸：\1"),
    (r"^(\d+) starved$", r"\1 人饿死"),
    (r"^Offer (\d+)$", r"报价 \1"),
    (r"^Chance the trader visits on any day: Easy 40%, Normal 30%, Hard 20%, Nightmare 10%\. You play on (.+) \((\d+)%\)\.$",
     r"商人每天出现的概率：简单 40%，普通 30%，困难 20%，噩梦 10%。你现在是 \1 难度（\2%）。"),
    (r"^(\d+) zombies at the wall / holds (\d+)$", r"围墙外 \1 只僵尸 / 容量 \2"),
    (r"^FREE TO SEND: (\d+) of (\d+)$", r"可派出：\1 / \2"),
    (r"^(\d+) SURVIVORS$", r"\1 名幸存者"),
    (r"^Survivors found so far: (\d+)\.  Medicine used: (\d+)\.  Zombies killed: (\d+)\.$",
     r"已找到幸存者：\1。  已用药品：\2。  击杀僵尸：\3。"),
    (r"^DAY (\d+)$", r"第 \1 天"),
    (r"^MEDICINE x (\d+)$", r"药品 x \1"),
    (r"^CLUB (\d+)  KNIFE (\d+)  GUN (\d+)  FLAMER (\d+)$", r"木棒 \1  刀 \2  枪 \3  火焰喷射器 \4"),
    (r"^DAY (\d+): SEE THE DAWN$", r"第 \1 天：迎接黎明"),
    (r"^END DAY (\d+) - SLEEP$", r"结束第 \1 天 - 睡觉"),
    (r"^You lasted (\d+) days$", r"你坚持了 \1 天"),
    (r"^TIP: (.+)$", r"提示：\1"),
    (r"^WALL L(\d+)  ZOMBIES$", r"围墙 L\1  僵尸"),
    (r"^DAY (\d+), FIRST LIGHT$", r"第 \1 天，第一缕光"),
    (r"^Plane (\d+)%$", r"飞机 \1%"),
    (r"^Music: simple mode \((.+)\)$", r"音乐：简易模式（\1）"),
    (r"^Music: playing (.+)$", r"音乐：正在播放 \1"),
    (r"^(\d+) \((\d+) sick\)$", r"\1（\2 人生病）"),
    (r"^(Hands|Club|Knife|Gun|Flamer|Water|Food|Wood|Diesel|Medicine|Metal|water|food|wood|diesel|medicine|metal) (\d+)$",
     None),   # handled in code (name + number)
]

# last resort: replace single known words inside a longer text
WORDS = ["Hands", "Club", "Knife", "Gun", "Flamer", "Water", "Food", "Wood", "Diesel", "Medicine", "Metal"]
