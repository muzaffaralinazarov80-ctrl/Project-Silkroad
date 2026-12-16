import random
import os

# this empty command turns on colours in the Windows terminal
os.system("")

# colour codes for the terminal. RESET puts the colour back to normal
GREEN = "\033[92m"
ORANGE = "\033[38;5;208m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

# so we can print the level name in its colour anywhere in the game
LEVEL_COLOURS = {"easy": GREEN, "medium": ORANGE, "hard": RED}

                         #Game data 

# we added Bukhara at the end, it comes right after Samarkand going west
TOWNS = ["Kashgar", "Tash Rabat", "Naryn", "Osh", "Samarkand", "Bukhara"]

# how far each town is from Kashgar by road (in km, we looked these up
# and rounded them). Samarkand to Bukhara is around 270 km
DISTANCE_FROM_KASHGAR = {
    "Kashgar": 0,
    "Tash Rabat": 220,
    "Naryn": 350,
    "Osh": 750,
    "Samarkand": 1300,
    "Bukhara": 1570,
}

# real caravans only did about 30 km a day, but then going to Bukhara
# would take around 50 days, so we made our horse faster
KM_PER_DAY = 200

# prices idea: silk, tea and porcelain come from China so they're cheap in
# Kashgar and get more expensive the further west you go.
# spices come from India/Persia so it's the other way around.
# felt is cheapest in Naryn because that's where the herders make it
BASE_PRICES = {
    "Kashgar":    {"silk": 40, "tea": 15, "spices": 60, "felt": 35, "porcelain": 45},
    "Tash Rabat": {"silk": 55, "tea": 20, "spices": 70, "felt": 25, "porcelain": 55},
    "Naryn":      {"silk": 65, "tea": 25, "spices": 80, "felt": 15, "porcelain": 65},
    "Osh":        {"silk": 75, "tea": 30, "spices": 65, "felt": 30, "porcelain": 75},
    "Samarkand":  {"silk": 90, "tea": 35, "spices": 50, "felt": 45, "porcelain": 95},
    "Bukhara":    {"silk": 100, "tea": 40, "spices": 45, "felt": 50, "porcelain": 110},
}

# our challenge! everything that changes between easy, medium and hard.
# danger is multiplied with the chance of bad stuff in random_road_event
DIFFICULTY = {
    "easy":   {"coins": 800, "cargo": 25, "days": 35, "danger": 0.5, "cart_price": 10},
    "medium": {"coins": 500, "cargo": 20, "days": 30, "danger": 1.0, "cart_price": 15},
    "hard":   {"coins": 300, "cargo": 15, "days": 25, "danger": 1.5, "cart_price": 20},
}

MAX_CARGO = 40  # you can't upgrade the cart past this


                              #Setup 

# asks which level you want. you can type the number or the word
def pick_level():
    print("\nChoose your difficulty:")
    print(GREEN + "1. Easy   - 800 coins, 25 cargo, 35 days, few dangers" + RESET)
    print(ORANGE + "2. Medium - 500 coins, 20 cargo, 30 days, normal dangers" + RESET)
    print(RED + "3. Hard   - 300 coins, 15 cargo, 25 days, many dangers" + RESET)
    while True:
        choice = input("Pick a level (1-3): ").strip().lower()
        if choice in ["1", "easy"]:
            return "easy"
        elif choice in ["2", "medium"]:
            return "medium"
        elif choice in ["3", "hard"]:
            return "hard"
        else:
            print("Please choose 1, 2 or 3.")


# creates the player dictionary. coins, days, cargo etc. now come from
# the level they picked instead of being the same for everyone
def create_trader(name, level):
    settings = DIFFICULTY[level]
    return {
        "name": name,
        "level": level,
        "coins": settings["coins"],
        "day": 1,
        "max_days": settings["days"],
        "town": "Naryn",
        "cargo_limit": settings["cargo"],
        "danger": settings["danger"],
        "cart_price": settings["cart_price"],
        "cargo": {"silk": 0, "tea": 0, "spices": 0, "felt": 0, "porcelain": 0},
    }


# shows the day, where you are, your money and what you're carrying
def print_trader_info(player):
    colour = LEVEL_COLOURS[player["level"]]
    level = colour + player["level"].upper() + RESET
    print(f"\n--- Day {player['day']} of {player['max_days']} | {player['town']} | {level} ---")
    print(f"Coins: {player['coins']}")
    used = sum(player["cargo"].values())
    print(f"Cargo ({used}/{player['cargo_limit']}):", end=" ")
    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end="  ")
    print()


                           #Market 

# new prices every time you arrive (base price +/- 20%)
def generate_town_prices(town):
    prices = {}
    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)
    return prices


# prints the market. the :<10 and :>4 are just to make it line up nicely
def display_market(town, prices):
    print(f"\nMarket in {town}:")
    for item, price in prices.items():
        print(f"  {item:<10} {price:>4} coins")


# keeps asking until you actually type a number (no letters, no negatives)
def get_valid_number(message):
    while True:
        try:
            number = int(input(message))
            if number < 0:
                print("Please enter 0 or more.")
            else:
                return number
        except ValueError:
            print("That is not a number. Try again.")


# buying - checks if you have enough money AND enough space first
def buy_goods(player, prices):
    item = input("What do you want to buy? ").strip().lower()
    if item not in prices:
        print("This market does not sell that.")
        return
    amount = get_valid_number(f"How many {item}? ")
    cost = amount * prices[item]
    space_left = player["cargo_limit"] - sum(player["cargo"].values())
    if amount == 0:
        print("You didn't buy anything.")
    elif cost > player["coins"]:
        print("You do not have enough coins.")
    elif amount > space_left:
        print(f"Your horse can only carry {space_left} more.")
    else:
        player["coins"] -= cost
        player["cargo"][item] += amount
        print(f"You bought {amount} {item} for {cost} coins.")


# selling - you can't sell more than you have
def sell_goods(player, prices):
    item = input("What do you want to sell? ").strip().lower()
    if item not in prices:
        print("Nobody here wants to buy that.")
        return
    if player["cargo"][item] == 0:
        print(f"You do not have any {item}.")
        return
    amount = get_valid_number(f"How many {item}? (you have {player['cargo'][item]}) ")
    if amount == 0:
        print("You didn't sell anything.")
    elif amount > player["cargo"][item]:
        print(f"You only have {player['cargo'][item]} {item}.")
    else:
        money = amount * prices[item]
        player["coins"] += money
        player["cargo"][item] -= amount
        print(f"You sold {amount} {item} for {money} coins.")


                         # Travel 

# how many days between two towns. we take the difference in km
# and divide by how far the horse goes in a day
def travel_days(town_from, town_to):
    km = abs(DISTANCE_FROM_KASHGAR[town_from] - DISTANCE_FROM_KASHGAR[town_to])
    days = round(km / KM_PER_DAY)
    if days < 1:  # Tash Rabat to Naryn rounds to 0 otherwise
        days = 1
    return days


# so it says "1 day" and "3 days" instead of "day(s)"
def days_text(days):
    if days == 1:
        return "1 day"
    return f"{days} days"


# travelling to another town. returns True if you actually went somewhere
# (main() needs this to know when to make new prices)
def travel(player):
    print("\nWhere do you want to go?")
    for number, town in enumerate(TOWNS, start=1):
        if town == player["town"]:
            print(f"{number}. {town} (you are here)")
        else:
            days = travel_days(player["town"], town)
            print(f"{number}. {town} - {days_text(days)} away")

    choice = get_valid_number("Town number: ")
    if choice < 1 or choice > len(TOWNS):
        print("There is no town with that number.")
        return False

    new_town = TOWNS[choice - 1]
    if new_town == player["town"]:
        print("You are already here!")
        return False

    days = travel_days(player["town"], new_town)

    # warn them if the trip ends after the last day, because then the game is over
    if player["day"] + days > player["max_days"]:
        print(f"Careful! You will arrive after day {player['max_days']} and the game will end.")
        answer = input("Go anyway? (yes/no) ").strip().lower()
        if answer not in ["yes", "y"]:
            print("You stay where you are.")
            return False

    player["day"] += days
    player["town"] = new_town
    print(f"After {days_text(days)} on the road you arrive in {new_town}.")
    random_road_event(player)
    return True


# random things that can happen on the road. bad ones get more likely on hard
def random_road_event(player):
    danger = player["danger"]
    chance = random.random() 

    # the chances stack on top of each other, like 0 - 0.12 is bandits,
    # 0.12 - 0.20 is storm and so on (these are for medium)
    bandits = 0.12 * danger
    storm = bandits + 0.08 * danger
    lame_horse = storm + 0.06 * danger
    traveller = lame_horse + 0.07
    caravanserai = traveller + 0.06

    if chance < bandits:
        lost = player["coins"] // 5
        if lost > 0:
            player["coins"] -= lost
            print(f"Bandits! They take {lost} coins.")
        else:
            player["coins"] += 50
            print("Bandits stop you, but you have nothing worth taking. They pitied you and gave you 50 coins.")
    elif chance < storm:
        player["day"] += 1
        print("A mountain storm! You lose one extra day.")
    elif chance < lame_horse:
        # our event: you lose 1 random item. first make a list of
        # what you actually have so it doesn't pick something you have 0 of
        owned = []
        for item, amount in player["cargo"].items():
            if amount > 0:
                owned.append(item)
        if len(owned) > 0:
            item = random.choice(owned)
            player["cargo"][item] -= 1
            print(f"Your horse slips on the pass. One {item} falls into the river!")
        else:
            print("Your horse slips on the pass, but luckily you carry nothing.")
    elif chance < traveller:
        gift = random.randint(20, 60)
        player["coins"] += gift
        print(f"You help a lost traveller. He gives you {gift} coins.")
    elif chance < caravanserai:
        # our other event: free tea, but only as much as fits on the horse
        space_left = player["cargo_limit"] - sum(player["cargo"].values())
        tea = min(random.randint(1, 3), space_left)
        if tea > 0:
            player["cargo"]["tea"] += tea
            print(f"You rest at a caravanserai. The owner gives you {tea} tea.")
        else:
            print("You rest at a caravanserai and feel ready for the road.")


                          # Bonus: bigger cart

# pay money to carry more stuff. price per space depends on the level
def visit_cart_workshop(player):
    price = player["cart_price"]
    can_add = MAX_CARGO - player["cargo_limit"]
    print("\n--- Cart Workshop ---")
    print(f"Your cart holds {player['cargo_limit']} items. The biggest cart holds {MAX_CARGO}.")
    if can_add == 0:
        print("Your cart is already as big as it can be!")
        return

    print(f"Price: {price} coins for each extra space.")
    # show some example prices so they know before choosing
    for spaces in [1, 5, 10]:
        if spaces <= can_add:
            if spaces == 1:
                print(f"   1 space  = {price} coins")
            else:
                print(f"  {spaces:>2} spaces = {spaces * price} coins")
    print(f"You can add up to {can_add} spaces.")

    amount = get_valid_number("How many spaces do you want? (0 to cancel) ")
    cost = amount * price
    if amount == 0:
        print("Maybe next time.")
    elif amount > can_add:
        print(f"You can only add {can_add} more spaces.")
    elif cost > player["coins"]:
        print(f"That costs {cost} coins, but you only have {player['coins']}.")
    else:
        player["coins"] -= cost
        player["cargo_limit"] += amount
        print(f"You paid {cost} coins. Your cart now holds {player['cargo_limit']} items.")


                       # Bonus: Camel Bone Toss

# Camel Bone Toss: a camel bone with the numbers 1-6 carved on it.
# pick a number and bet. right number = bet doubled,
# wrong number = you lose half of what you bet
def play_camel_bone_toss(player):
    print("\n--- Camel Bone Toss ---")
    print("Pick a number. If the bone lands on it, your bet is doubled.")
    print("If not, you lose half of your bet.")
    if player["coins"] == 0:
        print("You have no coins to bet.")
        return

    print("Numbers:  1  2  3  4  5  6")
    guess = get_valid_number("Your number: ")
    if guess < 1 or guess > 6:
        print("You must pick a number from 1 to 6.")
        return

    bet = get_valid_number(f"How many coins do you bet? (you have {player['coins']}) ")
    if bet == 0:
        print("You walk away from the table.")
        return
    if bet > player["coins"]:
        print("You cannot bet more than you have.")
        return

    bone = random.randint(1, 6)
    print(f"You toss the camel bone... it lands on {bone}!")
    if bone == guess:
        player["coins"] += bet  # they keep the bet and get the same again, so x2
        print(f"You win! Your {bet} coins became {bet * 2}.")
    else:
        # (bet + 1) // 2 rounds up, otherwise betting 1 coin would lose 0
        lost = (bet + 1) // 2
        player["coins"] -= lost
        print(f"Not this time. You lose {lost} coins.")


                           #End of game 

# final score = your coins + what your cargo would sell for right now
def calculate_final_score(player, prices):
    score = player["coins"]
    for item, amount in player["cargo"].items():
        score += amount * prices[item]
    return score


# adds the score to the end of the file
def save_to_scoreboard(name, score):
    # needed the utf-8 part, it crashed with Cyrillic names like "Фарид" without it
    with open("high_scores.txt", "a", encoding="utf-8") as file:
        file.write(f"{name},{score}\n")


# reads all the scores, sorts them and shows the best 5
def print_scoreboard():
    scores = []
    try:
        with open("high_scores.txt", encoding="utf-8") as file:
            for line in file:
                # skip empty or broken lines so the game doesn't crash
                try:
                    name, score = line.strip().split(",")
                    scores.append((int(score), name))
                except ValueError:
                    continue
    except FileNotFoundError:
        print("No high scores yet.")
        return
    scores.sort(reverse=True)
    print("\n=== Top 5 Merchants ===")
    for rank, (score, name) in enumerate(scores[:5], start=1):
        print(f"{rank}. {name:<20} {score} coins")


                             #Main game

def main():
    # a sun over the desert. we have to write \\ to print one \ in python
    print(YELLOW + "=" * 50)
    print("        \\   |   /")
    print("          .---.            S I L K   R O A D")
    print("     --  (     )  --")
    print("          '---'               T R A D E R")
    print("        /   |   \\")
    print(ORANGE + "   _.~~~~._      _.~~~~~~._        _.~~~._")
    print("~~~        ~~~~~~          ~~~~~~~~       ~~~~~~~")
    print(YELLOW + "=" * 50 + RESET)
    print("   Kashgar > Tash Rabat > Naryn > Osh")
    print("         > Samarkand > Bukhara")
    print(YELLOW + "=" * 50 + RESET)
    name = input("What is your name, merchant? ").strip()
    # remove commas because the score file uses commas to split name and score
    name = name.replace(",", "")
    if name == "":
        name = "Merchant"

    level = pick_level()
    player = create_trader(name, level)
    print(f"\nWelcome, {name}! You start in Naryn with {player['coins']} coins.")
    colour = LEVEL_COLOURS[level]
    print(f"Level: {colour}{level.upper()}{RESET}")
    print(f"You have {player['max_days']} days to make your fortune. Good luck!")

    prices = generate_town_prices(player["town"])

    while player["day"] <= player["max_days"]:
        print_trader_info(player)
        print("1. Market  2. Buy  3. Sell  4. Travel")
        print("5. Upgrade cart  6. Camel Bone Toss  7. Quit")
        choice = input("What will you do? ").strip()

        if choice == "1":
            display_market(player["town"], prices)
        elif choice == "2":
            buy_goods(player, prices)
        elif choice == "3":
            sell_goods(player, prices)
        elif choice == "4":
            if travel(player):
                prices = generate_town_prices(player["town"])
        elif choice == "5":
            visit_cart_workshop(player)
        elif choice == "6":
            play_camel_bone_toss(player)
        elif choice == "7":
            break
        else:
            print("Please choose 1 to 7.")

    score = calculate_final_score(player, prices)
    print(f"\nThe journey is over! Your fortune: {score} coins.")
    save_to_scoreboard(f"{name} ({level})", score)  # level in brackets so people can see it
    print_scoreboard()


if __name__ == "__main__":
    main()
